"""September V1 manager adapted to an owner-bound HTTPS provider broker.

The original accounts, allowance values and ledger remain authoritative.
Customers cannot submit balances, editions, refunds, grants or usage receipts.
"""
from dataclasses import dataclass
from typing import Optional
from urllib.parse import urlsplit

TIER_FREE='free_trial'
TIER_DEVELOPER='developer'
TIER_STUDIO='studio'
TIER_INCLUDED_CREDITS={TIER_FREE:25,TIER_DEVELOPER:150,TIER_STUDIO:300}
TIER_LABELS={TIER_FREE:'7-Day Free Trial',TIER_DEVELOPER:'Developer Edition',TIER_STUDIO:'Studio Edition'}

@dataclass(frozen=True)
class CreditAccount:
    user_id:str
    tier:str
    allowance:int
    balance:int
    @property
    def used(self):return max(0,self.allowance-self.balance)
    @property
    def percent_remaining(self):return max(0,min(1,self.balance/self.allowance)) if self.allowance else 0

@dataclass(frozen=True)
class CreditCharge:
    action_key:str
    credits:int
    balance_after:int
    project_id:Optional[str]=None

class WriterCreditError(RuntimeError):pass
class CreditServiceError(WriterCreditError):
    def __init__(self,code):
        self.code=code
        messages={
            'INSUFFICIENT_CREDITS':'Included Writer Credits are insufficient for this action.',
            'PERSONAL_API_KEY_REQUIRED':'Included Writer Credits are insufficient. Open Project Management → Personal API Key Setup and activate your personal Gemini key to continue.',
            'TRIAL_CREDITS_EXHAUSTED':'Your remaining Trial credits cannot cover this action. Activate your personal Gemini key to continue eligible AI use within the remaining Trial period. After seven days, upgrade to Developer or Studio.',
            'REQUEST_UNRESOLVED':'This AI request has an unresolved outcome. Its reservation remains held; do not repeat it.',
        }
        super().__init__(messages.get(code,'Writer Credit authorization is unavailable. No automatic retry or change to saved writing was made.'))

class WriterCreditManager:
    """V1 account interface; all writes/provider receipts stay inside the broker."""
    def __init__(self,auth,supabase_url,public_key,transport=None):
        self.auth=auth;self.owner=str(auth.owner_id or '');self.subject=str(auth.subject or '')
        parsed=urlsplit(str(supabase_url))
        if (parsed.scheme!='https' or not parsed.hostname or not parsed.hostname.endswith('.supabase.co')
                or parsed.username or parsed.password or parsed.port or parsed.query or parsed.fragment or parsed.path not in ('','/')):
            raise CreditServiceError('INVALID_ENDPOINT')
        self.url=str(supabase_url).rstrip('/')+'/functions/v1/writer-credits'
        self.public_key=public_key;self.transport=transport
        if not self.owner or not self.subject:raise CreditServiceError('ACCOUNT_UNAVAILABLE')

    def request(self,operation,**payload):
        if operation=='finish':self.auth.verify()
        elif str(self.auth.require_owner())!=self.owner:raise CreditServiceError('ACCOUNT_UNAVAILABLE')
        if str(self.auth.subject)!=self.subject:raise CreditServiceError('ACCOUNT_UNAVAILABLE')
        session=self.auth._client.auth.get_session()
        token=session.get('access_token') if isinstance(session,dict) else getattr(session,'access_token',None)
        if not token:raise CreditServiceError('ACCOUNT_UNAVAILABLE')
        try:
            if self.transport:
                response=self.transport({'operation':operation,**payload},token)
            else:
                import httpx
                timeout=8 if operation=='balance' else (45 if operation=='generate' and payload.get('action')=='quill' else 100 if operation=='generate' else 10)
                with httpx.Client(timeout=httpx.Timeout(timeout,connect=3),trust_env=False,follow_redirects=False) as client:
                    result=client.post(self.url,headers={'Authorization':'Bearer '+token,'apikey':self.public_key},json={'operation':operation,**payload})
                    response=result.json()
        except CreditServiceError:raise
        except Exception:raise CreditServiceError('HTTPS_UNAVAILABLE') from None
        if not isinstance(response,dict):raise CreditServiceError('HTTPS_UNAVAILABLE')
        if response.get('ok') is not True:
            allowed={'INSUFFICIENT_CREDITS','REQUEST_UNRESOLVED','REQUEST_ALREADY_EXISTS','MEMBERSHIP_REVIEW_REQUIRED','ACCOUNT_UNAVAILABLE','FUNDING_UNAVAILABLE','FUNDING_SUSPENDED','RATE_LIMIT','INPUT_LIMIT','USAGE_UNRESOLVED','PROVIDER_REQUEST_FAILED'}
            code=response.get('error');raise CreditServiceError(code if code in allowed else 'HTTPS_UNAVAILABLE')
        if response.get('owner_id')!=self.owner:raise CreditServiceError('ACCOUNT_UNAVAILABLE')
        return response

    def balance(self):
        value=self.request('balance')['balance']
        if (value.get('edition') not in ('trial','developer','studio') or value.get('policy_version')!='wbs-credits-20261219-v2'
            or any(type(value.get(k)) is not int or value[k]<0 for k in ('credits_remaining','credits_reserved','allowance'))
            or value['credits_reserved']>value['credits_remaining']):raise CreditServiceError('INVALID_BALANCE')
        return value

    def ensure_account(self,user_id,tier=None):
        # The original method name is retained, but the supplied tier is never
        # trusted. Trusted server provisioning is idempotent and edition-bound.
        return self.get_account(user_id)

    def get_account(self,user_id):
        if str(user_id)!=self.owner:raise CreditServiceError('ACCOUNT_UNAVAILABLE')
        row=self.balance();tier='free_trial' if row['edition']=='trial' else row['edition']
        return CreditAccount(self.owner,tier,row['allowance'],row['credits_remaining'])

    def spend(self,*args,**kwargs):raise CreditServiceError('SERVER_DISPATCH_REQUIRED')
    def refund(self,*args,**kwargs):raise CreditServiceError('SERVER_SETTLEMENT_REQUIRED')
