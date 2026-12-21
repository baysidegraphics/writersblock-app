"""Adapted V1 credits first; approved personal-key transition when insufficient."""
from contextlib import contextmanager
from contextvars import ContextVar
from uuid import uuid4
import time
from core.personal_api import PersonalClient,MissingPersonalAPIKey
from core.wbs_writer_credits import WriterCreditManager,CreditServiceError

_group=ContextVar('wbs_https_credit_action',default=None)

def json_value(value):
    if hasattr(value,'model_dump'):return value.model_dump(mode='json',exclude_none=True)
    return value

def camel(key):
    first,*rest=key.split('_');return first+''.join(v[:1].upper()+v[1:] for v in rest)

def camel_tree(value):
    if isinstance(value,dict):return {camel(k):(v if k in ('response_schema','response_json_schema') else camel_tree(v)) for k,v in value.items()}
    if isinstance(value,list):return [camel_tree(v) for v in value]
    return value

def content(value):
    value=json_value(value)
    if isinstance(value,str):return {'role':'user','parts':[{'text':value}]}
    if isinstance(value,dict):
        if 'parts' in value:return {'role':value.get('role') or 'user','parts':[json_value(v) for v in value['parts']]}
        if 'text' in value:return {'role':'user','parts':[value]}
    raise CreditServiceError('TEXT_ONLY_REQUEST_REQUIRED')

def payload(state,kwargs,action):
    if set(kwargs)-{'model','contents','config'}:raise CreditServiceError('UNSUPPORTED_GENERATION_CONFIG')
    config=dict(json_value(kwargs.get('config')) or {})
    config.pop('http_options',None) # broker has its own fixed timeout/no-retry policy
    system=config.pop('system_instruction',None)
    values=kwargs.get('contents');values=values if isinstance(values,list) else [values]
    result={'model':str(kwargs.get('model','')).removeprefix('models/'),'contents':[content(v) for v in values],
            'generationConfig':camel_tree(config),'action':action,'format':state['active_format_id']}
    if system is not None:
        if isinstance(system,list):result['systemInstruction']={'parts':[p for c in system for p in content(c)['parts']]}
        else:result['systemInstruction']={'parts':content(system)['parts']}
    return result

class FundedModels:
    def __init__(self,manager,personal,state):self.manager=manager;self.personal=personal;self.state=state
    @contextmanager
    def credit_action(self,action):
        if _group.get() is not None:raise CreditServiceError('NESTED_ACTION')
        packet={'models':self,'id':str(uuid4()),'action':action,'calls':0,'mode':None,'attempted':False,'server_finished':False,'balance':None}
        token=_group.set(packet)
        try:
            with self.personal.action_scope(action):yield
        finally:
            import sys
            error_in_flight=sys.exc_info()[0] is not None
            try:
                if packet['mode']=='personal':
                    try:self.state['_wbs_credit_balance']=self.manager.balance()
                    except CreditServiceError:self.state['_wbs_credit_balance']=None
                if packet['server_finished']:
                    self.state['_wbs_credit_balance']=packet['balance']
                    self.state['_wbs_credit_balance_owner']=self.manager.owner
                    self.state['_wbs_credit_balance_time']=time.monotonic()
                if packet['attempted'] and packet['mode']!='personal' and not packet['server_finished']:
                    try:
                        result=self.manager.request('finish',request_id=packet['id'])
                        self.state['_wbs_credit_balance']=result.get('balance')
                        self.state['_wbs_credit_balance_owner']=self.manager.owner
                        self.state['_wbs_credit_balance_time']=time.monotonic()
                    except Exception:
                        try:self.state['_wbs_credit_balance']=self.manager.balance()
                        except Exception:self.state['_wbs_credit_balance']=None
                        # Do not hide an uncertain settlement behind usable prose.
                        if not error_in_flight:raise CreditServiceError('REQUEST_UNRESOLVED') from None
            finally:_group.reset(token)

    def generate_content(self,*,wbs_action=None,**kwargs):
        if not wbs_action:raise CreditServiceError('UNREGISTERED_ACTION')
        if not self.state.get('demo_mode'):
            return self.personal.generate_content(wbs_action=wbs_action,**kwargs)
        packet=_group.get()
        if packet is None:
            with self.credit_action(wbs_action):return self.generate_content(wbs_action=wbs_action,**kwargs)
        if packet['models'] is not self or packet['action']!=wbs_action:raise CreditServiceError('ACTION_MISMATCH')
        if packet['mode']=='personal':return self.personal.generate_content(wbs_action=wbs_action,**kwargs)
        packet['attempted']=True
        try:
            result=self.manager.request('generate',request_id=packet['id'],call=packet['calls']+1,**payload(self.state,kwargs,wbs_action))
        except CreditServiceError as error:
            if error.code!='INSUFFICIENT_CREDITS' or packet['calls']:raise
            packet['attempted']=False
            balance=self.manager.balance();self.state['_wbs_credit_balance']=balance
            try:self.personal.require_key()
            except MissingPersonalAPIKey:raise CreditServiceError('PERSONAL_API_KEY_REQUIRED') from None
            packet['mode']='personal'
            return self.personal.generate_content(wbs_action=wbs_action,**kwargs)
        packet['mode']='included';packet['calls']+=1
        packet['server_finished']=result.get('finished') is True
        packet['balance']=result.get('balance')
        if result.get('usable') is not True:raise CreditServiceError('PROVIDER_INCOMPLETE')
        from google.genai import types
        return types.GenerateContentResponse.model_validate(result['response'])

    def get(self,**kwargs):
        from google.genai import types
        result=self.manager.request('get',model=str(kwargs.get('model','')).removeprefix('models/'))
        return types.Model.model_validate(result['response'])

    def count_tokens(self,**kwargs):
        from google.genai import types
        result=self.manager.request('count',**payload(self.state,kwargs,(_group.get() or {}).get('action','quill')))
        return types.CountTokensResponse.model_validate(result['response'])

class FundedClient(PersonalClient):
    def __init__(self,manager,personal_client,state):
        self.personal_client=personal_client
        self.models=FundedModels(manager,personal_client.models,state)

def configure(st,auth):
    state=st.session_state;backend=state['backend'];active=st.secrets.get('WBS_WRITER_CREDITS_ENABLED',False) is True
    membership=state.get('_wbs_launch_membership') or {}
    trial=state.get('demo_mode') and membership.get('owner')==str(auth.owner_id) and membership.get('edition')=='trial'
    if not active or not trial:
        if isinstance(backend.client,FundedClient):backend.client=backend.client.personal_client
        state['_wbs_credits_enabled']=False
        for name in ('_wbs_credit_balance','_wbs_credit_balance_owner','_wbs_credit_balance_time'):
            state.pop(name,None)
        return
    state['_wbs_credits_enabled']=True
    existing=backend.client
    if not isinstance(existing,FundedClient):
        manager=WriterCreditManager(auth,st.secrets['SUPABASE_URL'],st.secrets['SUPABASE_KEY'])
        backend.client=FundedClient(manager,existing,state)
    manager=backend.client.models.manager
    if (state.get('_wbs_credit_balance_owner')!=manager.owner or
            time.monotonic()-state.get('_wbs_credit_balance_time',0)>15 or state.get('_wbs_credit_balance') is None):
        try:
            state['_wbs_credit_balance']=manager.balance();state['_wbs_credit_balance_owner']=manager.owner
            state['_wbs_credit_balance_time']=time.monotonic()
        except CreditServiceError:
            state['_wbs_credit_balance']=None
            # Manual writing/saving remains available; funded provider calls
            # stay fail-closed at the same broker boundary.

def status_fields(state):
    if not state.get('_wbs_credits_enabled'):return {}
    balance=state.get('_wbs_credit_balance')
    auth=state.get('_wbs_auth_controller')
    if not balance or state.get('_wbs_credit_balance_owner')!=str(getattr(auth,'owner_id','')):
        return {'Writer Credits Remaining':'Unavailable'}
    fields={'Writer Credits Remaining':f"{balance['credits_remaining']} / {balance['allowance']}"}
    if balance['credits_reserved']:fields['Writer Credits Reserved']=str(balance['credits_reserved'])
    return fields

def low_credit_notice(state):
    balance=state.get('_wbs_credit_balance')
    if (not state.get('_wbs_credits_enabled') or not balance or
            state.get('_wbs_credit_balance_owner')!=str(getattr(state.get('_wbs_auth_controller'),'owner_id',''))):return ''
    available=balance['credits_remaining']-balance['credits_reserved']
    if balance['edition']=='trial':
        return ('Your Trial Writer Credits are running low. Prepare your personal Gemini API key to continue eligible AI use when included credits are insufficient. Trial permissions and the seven-day expiry still apply; upgrade after the Trial ends.'
                if available*5<=balance['allowance'] else '')
    from core.writer_credit_policy import low_credit_notice as approved_notice
    return approved_notice(balance['edition'],available)
