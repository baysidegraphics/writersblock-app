"""Shared customer-owned AI setup, before any writing stage is rendered."""
from core.trial_workspace import valid_gemini_api_key
from html import escape

KEY='_wbs_customer_gemini_key'
OWNER='_wbs_customer_key_owner'
VERIFIED='_wbs_customer_key_verified'


def ready(state, owner):
    return bool(owner and state.get(OWNER)==str(owner) and state.get(VERIFIED)
                and state.get(KEY))


def validate_key(key, client_factory=None):
    """Check access with model metadata only; never generate customer content."""
    key=str(key or '').strip()
    if not valid_gemini_api_key(key):
        raise ValueError('Paste the complete Gemini API key from Google AI Studio.')
    from google import genai
    from google.genai import types
    client=None
    try:
        client=(client_factory or genai.Client)(api_key=key,http_options=types.HttpOptions(
            timeout=15000,retry_options=types.HttpRetryOptions(attempts=1)))
        if next(iter(client.models.list(config={'page_size':1})),None) is None:
            raise ValueError('No models available')
    except Exception:
        raise ValueError('Gemini could not confirm access. Check your key and Google project access, then try again.') from None
    finally:
        if client is not None:
            try:client.close()
            except Exception:pass
    return key


def connect(state, owner, key, client_factory=None):
    if not owner:raise ValueError('Verify your WBS email first.')
    confirmed=validate_key(key,client_factory)
    state.update({KEY:confirmed,OWNER:str(owner),VERIFIED:True})


STYLE='''<style>
body:has(.wbs-onboarding-marker) [data-testid="stSidebar"],
body:has(.wbs-onboarding-marker) [data-testid="stSidebarCollapsedControl"]{display:none!important;}
body:has(.wbs-onboarding-marker) [data-testid="stMain"]{margin-left:0!important;}
body:has(.wbs-onboarding-marker) [data-testid="stAppViewContainer"]{background:#081d34!important;}
.st-key-wbs_customer_setup{background:#f0e9df!important;color:#10263f!important;border:1px solid #cbbfae!important;border-radius:20px!important;padding:30px!important;max-width:760px;margin:20px auto!important;box-shadow:0 14px 38px #0003;}
.st-key-wbs_customer_setup h2,.st-key-wbs_customer_setup h3,.st-key-wbs_customer_setup p,.st-key-wbs_customer_setup label p{color:#10263f!important;}
.st-key-wbs_customer_setup [data-testid="stCaptionContainer"] p{color:#425568!important;}
.st-key-wbs_customer_setup [data-testid="stTextInput"] input{background:#fff!important;color:#10263f!important;-webkit-text-fill-color:#10263f!important;border-radius:8px!important;}
.st-key-wbs_customer_setup button,.st-key-wbs_customer_setup [data-testid="stLinkButton"] a{border-radius:10px!important;min-height:44px;}
.st-key-wbs_customer_setup [data-testid="stForm"]{border:0!important;padding:0!important;}
.st-key-wbs_customer_setup button,.st-key-wbs_customer_setup [data-testid="stLinkButton"] a{background:#123454!important;color:#fff!important;border:1px solid #247ab8!important;}
.st-key-wbs_customer_setup button p,.st-key-wbs_customer_setup [data-testid="stLinkButton"] a p{color:#fff!important;-webkit-text-fill-color:#fff!important;}
.st-key-wbs_customer_setup button[kind="primaryFormSubmit"]{background:#117dd3!important;}
.st-key-wbs_customer_setup .wbs-verified-email{font-size:16px!important;color:#10263f!important;line-height:1.5;padding:12px 14px;background:#e0eee5;border:1px solid #8ab89a;border-radius:10px;overflow-wrap:anywhere;}
.st-key-wbs_customer_setup [data-testid="stCaptionContainer"],.st-key-wbs_customer_setup [data-testid="stCaptionContainer"] p{color:#425568!important;opacity:1!important;}
.wbs-setup-steps{display:flex;gap:12px;margin:6px 0 26px;}
.wbs-setup-step{flex:1;padding:12px 14px;border:1px solid #b3c3d3;border-radius:10px;background:#e1e9f0;font-size:14px;font-weight:600;color:#243f5a;}
.wbs-setup-step.current{background:#123454;color:#fff;border-color:#168cff;}
.wbs-setup-step.complete{background:#e0eee5;color:#185c32;border-color:#8ab89a;}
</style>'''


def require_setup(st, auth, context):
    active=bool(st.session_state.get('licensed_mode') or st.session_state.get('demo_mode'))
    owner=str((st.session_state.get('_wbs_access_row') or {}).get('id','')) if active else ''
    if active and ready(st.session_state,owner):return
    st.markdown(STYLE,unsafe_allow_html=True)
    with st.container(key='wbs_customer_setup'):
        st.markdown('<span class="wbs-onboarding-marker"></span>',unsafe_allow_html=True)
        st.caption('WRITERSBLOCK STUDIOS · ACCOUNT SETUP')
        st.subheader('Your writing studio starts here')
        st.write('Complete these two steps to open your workspace.')
        first='complete' if active else 'current'
        second='current' if active else ''
        st.markdown(f'<div class="wbs-setup-steps"><div class="wbs-setup-step {first}">1 · Verify your email</div><div class="wbs-setup-step {second}">2 · Gemini setup{ " — current step" if active else ""}</div></div>',unsafe_allow_html=True)
        if not active:
            st.markdown('### Verify your email')
            st.write('Choose Trial or Paid access. Enter your email, then enter the verification number sent to your inbox.')
            from core.auth_ui import render_auth_access
            render_auth_access(st,auth,context)
        else:
            st.markdown('<div class="wbs-verified-email"><strong>Email verified:</strong> '+escape(str(auth.email))+'</div>',unsafe_allow_html=True)
            st.markdown('### Step 2: Add your Gemini API key')
            st.write('Both Trial and Paid users use their own Google Gemini API key for Quill and story generation.')
            st.link_button('Open Google AI Studio — Get Your API Key ↗','https://aistudio.google.com/app/apikey',use_container_width=True)
            st.write('1. Sign in to Google AI Studio with your Google account.\n2. Create or copy your Gemini API key.\n3. Return here and paste it below.')
            st.caption('AI usage applies to your Google project and allowance. The key stays in this app session and is not saved with your story. A new session may require reconnecting it.')
            with st.form('wbs_customer_gemini_setup'):
                key=st.text_input('Your Gemini API key',type='password',key='wbs_customer_key_input',autocomplete='off')
                submit=st.form_submit_button('Connect Gemini & Start Stage 1',use_container_width=True,type='primary')
            if submit:
                try:
                    # Recheck real access immediately before accepting credentials.
                    fresh=auth.refresh_account()
                    if not fresh or str(fresh.get('id',''))!=owner:
                        raise ValueError('Your account changed. Verify your WBS email again.')
                    checker=context['is_license_access_valid'] if st.session_state.get('licensed_mode') else context['is_demo_access_valid']
                    if not checker(fresh)[0]:raise ValueError('Your account access is no longer active.')
                    connect(st.session_state,owner,key)
                except ValueError as error:st.error(str(error))
                except Exception:st.error('Account setup could not be confirmed. Please try again.')
                else:
                    st.session_state['project_stage']='Intake'
                    st.session_state['export_view']=False
                    st.rerun()
            if st.button('Use a different email',key='wbs_setup_change_account'):
                auth.sign_out();st.session_state.clear()
                st.session_state['_wbs_browser_clear']=True
                st.rerun()
    st.stop()
