"""Shared License / Trial presentation; identity and ownership stay in AuthController."""
from core.authentication import AuthenticationError


def sync_access_state(state, auth, license_valid, trial_valid):
    auth.access_check=lambda row: license_valid(row)[0] or trial_valid(row)[0]
    try:
        row=auth.refresh_account()
    except AuthenticationError:
        row=None
    licensed=bool(row and license_valid(row)[0])
    trial=bool(row and not licensed and trial_valid(row)[0])
    state['licensed_mode']=licensed
    state['demo_mode']=trial
    state['licensed_user_row']=row if licensed else None
    state['demo_user_row']=row if trial else None
    state['licensed_email']=auth.email if licensed else ''
    state['demo_email']=auth.email if trial else ''
    return licensed or trial


def bind_workspace(state,auth):
    """A new person must never inherit another person's unsaved workspace."""
    previous=state.get('_wbs_workspace_subject')
    if previous!=auth.subject:
        state.clear()
        state['_wbs_auth_controller']=auth
    state['_wbs_workspace_subject']=auth.subject


# Only the original access expander is affected, never the writing workspace.
ACCESS_STYLE='''<style>
.st-key-wbs_license_trial {background:#262730!important;border-radius:8px!important;}
.st-key-wbs_license_trial summary {background:#191d24!important;color:#fafafa!important;border-radius:7px 7px 0 0;}
.st-key-wbs_license_trial [data-testid="stExpanderDetails"] {padding:16px!important;}
.st-key-wbs_license_trial label p,.st-key-wbs_license_trial [data-testid="stWidgetLabel"] p {color:#fafafa!important;}
.st-key-wbs_license_trial [data-testid="stRadio"] label[data-baseweb="radio"] {background:#fff!important;color:#111!important;width:fit-content!important;border-radius:4px!important;padding:8px 10px!important;margin-bottom:0!important;}
.st-key-wbs_license_trial [data-testid="stRadio"] label[data-baseweb="radio"] p {color:#111!important;font-size:0.8rem!important;}
.st-key-wbs_license_trial [data-testid="stWidgetLabel"] p {font-size:0.8rem!important;}
.st-key-wbs_license_trial [data-testid="stRadio"] [role="radio"] {border-color:#262730!important;}
.st-key-wbs_license_trial [data-testid="stRadio"] [aria-checked="true"] {border-color:#ff4b4b!important;}
.st-key-wbs_license_trial [data-testid="stTextInput"] input {background:#0e1117!important;color:#fafafa!important;-webkit-text-fill-color:#fafafa!important;}
.st-key-wbs_license_trial [role="radiogroup"] {gap:8px!important;}
.st-key-wbs_license_trial .wbs-upgrade-card {color:#339cff!important;opacity:1!important;}
.st-key-wbs_license_trial [data-testid="stTextInput"] input::placeholder {color:#9ca0a6!important;-webkit-text-fill-color:#9ca0a6!important;}
.st-key-wbs_license_trial [data-testid="stForm"] {border:0!important;padding:0!important;}
.st-key-wbs_license_trial button {background:#262730!important;color:#fafafa!important;border:1px solid #555660!important;min-height:40px;}
.st-key-wbs_license_trial button p {color:#fafafa!important;}
.st-key-wbs_license_trial [data-testid="stAlert"] {background:#D9EAF7!important;padding:8px!important;}
.st-key-wbs_license_trial [data-testid="stAlert"] p {color:#000!important;font-size:0.8rem!important;}
</style>'''

def render_trial_notice(st,context,*,active=False):
    """Trial-only explanation; no activation or account changes."""
    from core.resource_navigation import TRIAL_NOTICE
    text=TRIAL_NOTICE if st.secrets.get('WBS_WRITER_CREDITS_ENABLED',False) is True else (
          'Seven days of Short Story development in Stages 1–3. '
          '[Limited stages available](https://writersblockstudios.com/trial-guide.html). '
          'A personal Gemini API key is required for AI use. Upgrade after seven days to continue.')
    message='**7-Day Trial — Limited Access**\n\n'+text
    url=str(context.get('PURCHASE_URL') or '')
    if url.startswith(('https://buy.stripe.com/','https://checkout.stripe.com/')):
        builder=context.get('build_affitor_purchase_url')
        if callable(builder):url=builder(url)
        message+='\n\n[Upgrade to Full Registration]('+url+')'
    st.warning(message)


def render_auth_access(st,auth,context,*,login_page=False):
    """Original entry controls; email possession is verified inline before access."""
    import time
    if st.session_state.pop('_wbs_clear_email_code',False):
        st.session_state.pop('wbs_auth_email_code',None)
    notice=st.session_state.pop('_wbs_email_notice',None)
    if notice:
        from html import escape
        role='alert' if notice[0] else 'status'
        st.markdown('<div class="wbs-access-notice" role="'+role+'">'+escape(str(notice[1]))+'</div>',unsafe_allow_html=True)
    panel=st.empty()
    with panel.container():
        mode=st.radio('Access Type',['7-Day Limited Free Trial','Licensed User Email'],index=None,key='access_mode_choice')
        pending=st.session_state.get('_wbs_email_access_pending')
        if pending and (pending['mode']!=mode or time.monotonic()-pending['sent_at']>600):
            st.session_state.pop('_wbs_email_access_pending',None)
            pending=None
        if mode is None:
            st.caption('Select an access type to continue.')
            return
        trial=mode=='7-Day Limited Free Trial'
        if trial:
            render_trial_notice(st,context)
        else:
            st.warning("Your current account stays signed in in this browser for up to 24 hours. **Switch User / Logout ends this login immediately.** Returning to an account after switching requires email verification again.")
        with st.form('wbs_access_signin',clear_on_submit=False):
            email=st.text_input('Email for 7-Day Limited Free Trial' if trial else 'Email Used for Writer Edition Purchase',
                key='trial_email_input' if trial else 'licensed_email_input',placeholder='you@example.com' if trial else None)
            resend=st.form_submit_button('Resend email code' if pending else 'Send Verification Code',use_container_width=True,
                **({'type':'primary'} if login_page and not pending else {}))
            # A phone may reconnect while its owner switches to their email app.
            # The provider validates the challenge; local pending state is UX only.
            code=st.text_input('Email verification code',type='default',autocomplete='one-time-code',key='wbs_auth_email_code')
            label = 'Login Now  →' if login_page else ('Start / Resume 7-Day Trial' if trial else 'Activate License')
            activate=st.form_submit_button(label,use_container_width=True,key='wbs_reference_activate_license',**({'type':'primary'} if login_page else {}))
        if activate or resend:
            try:
                email=auth._registration_email(email)
                if resend:
                    auth.request_email_code(email)
                    st.session_state['_wbs_email_access_pending']={'email':email,'mode':mode,'sent_at':time.monotonic()}
                    _email_notice(st,'Check your email for a verification code.')
                if not code.strip():
                    raise AuthenticationError('Enter the verification code sent to your email, or select Send Verification Code to request one.')
                auth.verify_email_code(email,code)
                if trial:
                    auth.start_trial(auth.email)
                else:
                    row=auth.refresh_account()
                    if not context['is_license_access_valid'](row)[0]:
                        raise AuthenticationError('No active Writer Edition license is available for this confirmed account.')
                panel.empty()
                bind_workspace(st.session_state,auth)
                sync_access_state(st.session_state,auth,context['is_license_access_valid'],context['is_demo_access_valid'])
                st.session_state.pop('_wbs_email_access_pending',None)
                st.session_state['_wbs_clear_email_code']=True
                st.rerun()
            except AuthenticationError as error:
                auth.sign_out()
                _email_notice(st,str(error),error=True)


def _email_notice(st,message,error=False):
    st.session_state['_wbs_clear_email_code']=True
    st.session_state['_wbs_email_notice']=(error,message)
    st.rerun()
