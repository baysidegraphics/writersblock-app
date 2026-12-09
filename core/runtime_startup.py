"""Customer startup boundary: explicit server configuration, no synthetic controls."""
import hashlib,os
from pathlib import Path

def load_local_environment():
    from dotenv import load_dotenv
    # Exact app-local file only. Never discover a parent Commercial .env.
    load_dotenv(dotenv_path=Path(__file__).resolve().parents[1]/'.env',override=False)

def configured_key(secrets,environ=None):
    environ=os.environ if environ is None else environ
    value=environ.get('GEMINI_API_KEY','')
    if not str(value or '').strip():
        try:value=secrets.get('GEMINI_API_KEY','')
        except Exception:value=''
    value=str(value or '').strip()
    if value and (any(ord(c)<33 or ord(c)>126 for c in value) or '"' in value or "'" in value):
        raise ValueError('Writing service configuration is invalid. Contact the application owner.')
    return value

def customer_backend(state,secrets,environ=None,client_factory=None):
    from gemini_backend import GeminiWriterBackend
    for key in list(state):
        if str(key).startswith('_wbs_quill_test_') or key in ('_wbs_quill_force_test_ai','_staging_context','_staging_db','_staging_original'):
            state.pop(key,None)
    from core.trial_access import trial_account, require_trial, TrialAccessBlocked
    auth=state.get('_wbs_auth_controller')
    from core.authentication import AuthenticationError
    try:row=auth.refresh_account() if auth and getattr(auth,'subject',None) else None
    except AuthenticationError:
        # An unverifiable identity gets no provider credential, never a fallback.
        state.pop('backend',None);row={'id':'unverified','demo_expires_at':'invalid','demo_active':False}
    trial=trial_account(row)
    # Both paid and trial accounts supply their own verified session key.
    # Never read the commercial owner's environment, secrets or credential files.
    owner=str((row or {}).get('id',''))
    value=str(state.get('_wbs_customer_gemini_key') or '') if owner and state.get('_wbs_customer_key_owner')==owner and state.get('_wbs_customer_key_verified') else ''
    if trial:
        try:require_trial(row)
        except TrialAccessBlocked:value=''
    fingerprint=hashlib.sha256((str((row or {}).get('id',''))+':'+str(trial)+':'+value).encode()).hexdigest()
    if not isinstance(state.get('backend'),GeminiWriterBackend) or state.get('_wbs_gemini_configuration')!=fingerprint:
        state['backend']=GeminiWriterBackend(api_key=value,client_factory=client_factory)
        state['_wbs_gemini_configuration']=fingerprint
    if row and state['backend'].client is not None and not isinstance(state['backend'].client, TrialProviderClient):
        state['backend'].client=TrialProviderClient(state['backend'].client,auth,owner)
    state['backend'].require_live_generation=True
    return state['backend']


class TrialProviderClient:
    """Recheck real account expiry immediately before every provider request."""
    def __init__(self,client,auth,owner=None):self._client=client;self._auth=auth;self._owner=owner
    @property
    def models(self):return TrialProviderModels(self._client.models,self._auth,self._owner)
    def __getattr__(self,name):
        # No alternate provider endpoints can bypass the trial request guard.
        raise AttributeError('Trial writing uses the guarded models endpoint only.')


class TrialProviderModels:
    def __init__(self,models,auth,owner=None):self._models=models;self._auth=auth;self._owner=owner
    def generate_content(self,*args,**kwargs):
        from core.trial_access import require_trial,paid_account
        row=self._auth.refresh_account()
        if self._owner and str((row or {}).get("id",""))!=self._owner:
            raise PermissionError("The connected Gemini key belongs to another account session.")
        if not paid_account(row):require_trial(row)
        return self._models.generate_content(*args,**kwargs)
