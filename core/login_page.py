"""Approved branded entry presentation using the existing email-verification flow."""
from pathlib import Path
import base64

from core.auth_ui import render_auth_access

ROOT = Path(__file__).resolve().parents[1]


def render(st, auth, context):
    from core.hosted_display import install
    install(st)
    background = base64.b64encode((ROOT / 'assets/login-landscape.png').read_bytes()).decode()
    css = (ROOT / 'themes/login_master.css').read_text(encoding='utf-8')
    css = css.replace('__BACKGROUND__', 'data:image/png;base64,' + background)
    css = css.replace('.st-key-wbs_login_gemini', '.st-key-wbs_login_registration')
    st.markdown('<style>' + css + '</style>', unsafe_allow_html=True)
    emblem = base64.b64encode((ROOT / 'assets/wbs-navigation-emblem.svg').read_bytes()).decode()
    st.markdown(
        '<div class="wbs-login-brand"><img alt="WritersBlock Studios emblem" '
        'src="data:image/svg+xml;base64,' + emblem + '"><div class="wbs-login-brand-copy">'
        '<strong>WritersBlock Studios</strong><em>…because “Now what?” is not a plot!</em>'
        '</div></div>', unsafe_allow_html=True,
    )
    from core.resource_navigation import render_login_resources
    render_login_resources(st)
    route = str(st.query_params.get('access', '')).strip().lower()
    if route in {'login', 'trial'} and st.session_state.get('_wbs_login_entry_route') != route:
        st.session_state['access_mode_choice'] = (
            '7-Day Limited Free Trial' if route == 'trial' else 'Licensed User Email'
        )
        st.session_state['_wbs_login_entry_route'] = route
    if st.session_state.get('access_mode_choice') is None:
        st.session_state['access_mode_choice'] = 'Licensed User Email'
    with st.container(key='wbs_login_registration'):
        st.markdown('<div class="wbs-login-description">New to WritersBlock Studios?</div>', unsafe_allow_html=True)
        from core.personal_api_ui import trial_disclosure
        trial_disclosure(st)
        trial, paid = st.columns(2)
        def choose_trial():
            st.session_state['access_mode_choice'] = '7-Day Limited Free Trial'
        with trial:
            st.button('Free Trial Registration', key='wbs_login_start_trial', type='primary',
                      on_click=choose_trial, use_container_width=True)
        with paid:
            st.link_button('Paid Registration', 'https://writersblockstudios.com/overview.html#pricing',
                           use_container_width=True)
    with st.container(key='wbs_login_account'):
        st.markdown(
            '<div class="wbs-login-title">Login to Your Account</div>'
            '<div class="wbs-login-description">Sign in to continue your writing journey.</div>',
            unsafe_allow_html=True,
        )
        render_auth_access(st, auth, context, login_page=True)
        from core.session_controls import clear_login
        st.button('Clear login / Change email', key='wbs_clear_login',
                  on_click=lambda: clear_login(st, auth), use_container_width=True)
