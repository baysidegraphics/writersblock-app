"""Personal Gemini only. Uses existing verified licenses; no credit/database writes."""
from contextlib import contextmanager
from contextvars import ContextVar
from hashlib import sha256

API_GUIDE='https://writersblockstudios.com/google-api-key-setup.html'
_action=ContextVar('wbs_personal_action',default=None)

class PersonalAPIUnavailable(PermissionError):pass

class MissingPersonalAPIKey(PersonalAPIUnavailable):pass

def resolve_membership(auth,overrides=None,*,access_verified=False):
    # Only the application startup path passes this after sync_access_state
    # has just performed its live account check in the same execution.
    owner=str(auth.owner_id or '') if access_verified else str(auth.require_owner())
    row=auth.account or {}
    if not owner or str(row.get('id',''))!=owner:
        raise PersonalAPIUnavailable('Account identity could not be verified.')
    # Existing licensing/purchase row is returned by the unchanged authenticated
    # account RPC. Never trust query parameters, saved projects or payment amounts.
    tier=str(row.get('plan_tier') or '').strip().lower()
    if tier in ('developer','studio'):
        return owner,tier,'existing account license'
    override=(overrides or {}).get(owner)
    if override in ('developer','studio'):
        return owner,override,'owner-approved legacy exception'
    return owner,None,'legacy edition requires owner review'

def configure(st,auth,client_factory=None,*,access_verified=False):
    state=st.session_state
    state['_wbs_personal_api_launch']=True
    state['_wbs_credits_enabled']=False
    if st.secrets.get('WBS_WRITER_CREDITS_ENABLED',False) is not True:
        for name in ('_wbs_credit_balance','_wbs_credit_balance_owner','_wbs_credit_ledger','_wbs_quill_credit_manager'):
            state.pop(name,None)
    owner,tier,source=resolve_membership(auth,st.secrets.get('wbs_membership_overrides',{}),access_verified=access_verified)
    if state.get('demo_mode'):
        tier,source='trial','existing verified Trial'
    state['_wbs_launch_membership']={'owner':owner,'edition':tier,'source':source}
    personal=state.get('_wbs_personal_gemini') or {}
    if personal.get('owner')!=owner:
        state.pop('_wbs_personal_gemini',None)
        personal={}
    key=personal.get('key','') if personal.get('consent') is True else ''
    fingerprint=sha256((owner+'\0'+key).encode()).hexdigest()
    backend=state['backend']
    cached=getattr(backend,'_wbs_personal_fingerprint',None)
    if cached!=fingerprint or not isinstance(getattr(backend,'client',None),PersonalClient):
        raw=None
        if key:
            from google import genai
            from google.genai import types
            try:
                raw=(client_factory or genai.Client)(api_key=key,http_options=types.HttpOptions(
                    retry_options=types.HttpRetryOptions(attempts=1)))
            except Exception:
                raise PersonalAPIUnavailable('The personal API client could not be configured. Review API Key Setup; no request was sent.') from None
        backend.client=PersonalClient(raw,state,auth,owner)
        backend._wbs_personal_fingerprint=fingerprint
        backend.api_key=''  # No manuscript or ordinary backend metadata stores the key.
    if tier is None:
        st.warning('Your existing account is signed in, but its Developer/Studio edition needs owner review. Existing saved work is preserved; new AI requests require a confirmed edition.')

class PersonalClient:
    def __init__(self,raw,state,auth,owner):
        self.models=PersonalModels(raw.models if raw else None,state,auth,owner)

class PersonalModels:
    def __init__(self,raw,state,auth,owner):
        self.raw,self.state,self.auth,self.owner=raw,state,auth,owner
    def require_key(self):
        personal=self.state.get('_wbs_personal_gemini') or {}
        if (not self.raw or personal.get('owner')!=self.owner or personal.get('consent') is not True or not personal.get('key')):
            raise MissingPersonalAPIKey('Open Project Management → Personal API Key Setup and configure your personal Google Gemini API key before using AI. No Google request was sent. Manual writing and eligible saving remain available.')
    def authorize(self,action=None):
        # Reject a missing local key before any remote account/provider checks.
        self.require_key()
        from core.membership_access import require_action
        owner=str(self.auth.require_owner())
        if owner!=self.owner:raise PersonalAPIUnavailable('Account changed. Configure your personal API key for the current account.')
        row=self.auth.account or {}
        record=self.state.get('_wbs_launch_membership') or {}
        tier='trial' if self.state.get('demo_mode') else str(row.get('plan_tier') or '').strip().lower()
        if tier not in ('trial','developer','studio'):
            tier=record.get('edition') if record.get('owner')==owner and record.get('source')=='owner-approved legacy exception' else None
        if tier not in ('trial','developer','studio'):
            raise PersonalAPIUnavailable('Your membership edition needs owner review before new AI requests.')
        # Refresh permissions on every dispatch, including changes during a session.
        self.state['_wbs_launch_membership']={**record,'owner':owner,'edition':tier}
        if action:require_action(tier,self.state['active_format_id'],action)
    def get(self,**kwargs):
        self.authorize()
        try:return self.raw.get(**kwargs)
        except Exception:raise PersonalAPIUnavailable('Google model information is unavailable. Review your personal key and Google project configuration.') from None
    def count_tokens(self,**kwargs):
        self.authorize()
        try:return self.raw.count_tokens(**kwargs)
        except Exception:raise PersonalAPIUnavailable('Google request preflight failed. Review your personal key, quota and Google project configuration.') from None
    @contextmanager
    def action_scope(self,action):
        if _action.get() is not None:raise ValueError('Nested AI actions are unavailable.')
        token=_action.set({'owner':self.owner,'action':action,'calls':0})
        try:yield
        finally:_action.reset(token)
    def generate_content(self,*,wbs_action=None,**kwargs):
        if not wbs_action:raise PersonalAPIUnavailable('This AI action is not registered. No request was sent.')
        packet=_action.get()
        if packet is None:
            with self.action_scope(wbs_action):return self.generate_content(wbs_action=wbs_action,**kwargs)
        from core.performance_trace import span
        with span('ai_authorization'):self.authorize(wbs_action)
        if packet['owner']!=self.owner or packet['action']!=wbs_action:
            raise PersonalAPIUnavailable('AI request differs from the selected action.')
        if packet['calls']>=(2 if wbs_action=='concept' else 1):
            raise PersonalAPIUnavailable('This action has used its request allowance. No automatic retry was sent.')
        packet['calls']+=1
        try:
            with span('google_response'):return self.raw.generate_content(**kwargs)
        except Exception:
            raise PersonalAPIUnavailable('Google Gemini could not complete this request. Review your personal key, API access, billing and quota. No WBS-funded fallback or automatic retry was made; saved work is unchanged.') from None

def personal_api_controls(st):
    state=st.session_state
    owner=str(state['_wbs_auth_controller'].owner_id or '')
    if not owner:
        st.info('Sign in to configure your personal API key.')
        return
    trial_funded=state.get('_wbs_credits_enabled') and state.get('demo_mode')
    widget='_wbs_personal_key_input_'+owner
    if state.pop('_wbs_clear_personal_key_input',False):state.pop(widget,None)
    configured=(state.get('_wbs_personal_gemini') or {}).get('owner')==owner
    with st.expander('Writer Credits / API Key Setup' if trial_funded else 'Personal API Key Setup',expanded=False):
        if trial_funded:
            st.markdown('Your Trial includes **25 one-time Writer Credits** for Short Story development and Quill in Stages 1–3. **No personal key is needed while included credits cover the action.** Your own key can continue eligible AI use within the remaining Trial period. After seven days, upgrade to Developer or Studio; a key does not extend the Trial.')
        if state.get('_wbs_credits_enabled'):
            st.markdown('Included Writer Credits are used first. A personal Gemini API key is required **only when the included credits cannot cover an AI action**. You can set up or replace your key here at any time, regardless of credit balance. Activating a key does not extend an expired Trial or change membership permissions. Google bills personal-key use separately.')
        st.markdown(
            ('When needed, ' if state.get('_wbs_credits_enabled') else 'To use Quill or other AI features, ')+ '[get a Google Gemini API key]('+API_GUIDE+') or use your existing Gemini key. '
            'Paste the full key into the box below, check the authorization box, then select **Activate My API Key**.\n\n'
            'Google usage charges apply separately from your WBS membership. Your key is held only for this signed-in session. '
            'Manual writing and eligible project saving do not require a key.'
        )
        activation_background='#262730' if configured else '#c62828'
        activation_border='#4b4d55' if configured else '#c62828'
        activation_hover='#34363e' if configured else '#a51f1f'
        # Important rules in a named layer outrank the shared theme's unlayered
        # important rules, including its deliberately high-specificity selectors.
        st.markdown(
            '<style>@layer wbs_api_controls {'
            '.st-key-wbs_api_activation_action button {'
            'background:'+activation_background+' !important;background-image:none !important;'
            'color:#fff !important;border:1px solid '+activation_border+' !important;}'
            '.st-key-wbs_api_activation_action button:hover {'
            'background:'+activation_hover+' !important;}'
            '.st-key-wbs_api_activation_action button * {'
            'color:#fff !important;-webkit-text-fill-color:#fff !important;}'
            ':is(.st-key-wbs_api_activation_action,.st-key-wbs_api_removal_action) {'
            'align-items:center !important;}'
            ':is(.st-key-wbs_api_activation_action,.st-key-wbs_api_removal_action) '
            '[data-testid="stFormSubmitButton"] {'
            'display:flex !important;justify-content:center !important;width:100% !important;}'
            ':is(.st-key-wbs_api_activation_action,.st-key-wbs_api_removal_action) button {'
            'margin-left:auto !important;margin-right:auto !important;'
            'justify-content:center !important;text-align:center !important;}'
            ':is(.st-key-wbs_api_activation_action,.st-key-wbs_api_removal_action) button * {'
            'text-align:center !important;justify-content:center !important;}'
            '.st-key-wbs_api_key_field [data-testid="stWidgetLabel"],'
            '.st-key-wbs_api_key_field [data-testid="stWidgetLabel"] > span,'
            '.st-key-wbs_api_key_field [data-testid="stWidgetLabel"] [data-testid="stMarkdownContainer"] {'
            'width:100% !important;justify-content:center !important;text-align:center !important;}'
            '.st-key-wbs_api_key_field [data-testid="stWidgetLabel"] p {text-align:center !important;}'
            '}</style>',
            unsafe_allow_html=True,
        )
        with st.form('wbs_personal_api_'+owner):
            with st.container(key='wbs_api_key_field'):
                key=st.text_input('Enter Your API Key',type='password',key=widget)
            consent=st.checkbox('I authorize Gemini requests using my key and accept any Google usage charges.',value=False)
            with st.container(key='wbs_api_activation_action'):
                use=st.form_submit_button('Activate My API Key',type='secondary' if configured else 'primary',key='wbs_activate_personal_api')
            with st.container(key='wbs_api_removal_action'):
                remove=st.form_submit_button('Remove My API Key')
        if use:
            key=str(key or '').strip()
            if not consent or len(key)<20 or any(ord(c)<33 or ord(c)>126 for c in key) or any(c in key for c in ('"',"'")):
                st.warning('Enter your personal API key and authorize its use before continuing.')
            else:
                state['_wbs_personal_gemini']={'owner':owner,'key':key,'consent':True}
                state['_wbs_clear_personal_key_input']=True
                st.rerun()
        if remove:
            state.pop('_wbs_personal_gemini',None)
            state['_wbs_clear_personal_key_input']=True
            st.rerun()
        configured=(state.get('_wbs_personal_gemini') or {}).get('owner')==owner
        if configured:
            st.markdown(
                '<div role="status" style="color:#86efac;border:1px solid #fff;border-radius:6px;'
                'padding:10px 12px;margin-top:8px;font-weight:600;">'
                '✓ API key configured for this session. Membership access and Trial expiry still apply.</div>',
                unsafe_allow_html=True,
            )
        elif state.get('_wbs_credits_enabled'):
            st.caption('Included Writer Credits are used first. Enter a personal key only when the credits cannot cover an AI action.')
        else:
            st.caption('Personal key required before AI use. Manual work and eligible saving remain available.')
