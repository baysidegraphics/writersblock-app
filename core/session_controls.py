"""Visible controls for the existing local sign-out and browser-clear flow."""


def clear_login(st, auth=None):
    if auth is not None:
        # AuthController also revokes this browser's remembered activation grant.
        auth.sign_out()
    st.session_state.clear()
    st.session_state.update(
        _wbs_browser_clear=True, demo_mode=False, licensed_mode=False,
        demo_access_code='', demo_email='', demo_user_row=None,
        licensed_user_row=None, licensed_email='', access_success_message='',
    )


def render_workspace_logout(st, auth):
    st.markdown('''<style>
.st-key-wbs_workspace_logout{position:fixed!important;right:16px!important;top:68px!important;width:auto!important;z-index:2000003!important;margin:0!important;}
.st-key-wbs_workspace_logout button{min-height:28px!important;padding:3px 10px!important;white-space:nowrap!important;}
.st-key-wbs_workspace_logout button p{font-size:13px!important;font-weight:400!important;}
</style>''', unsafe_allow_html=True)
    st.button('Log out', key='wbs_workspace_logout',
        help='Save any unsaved work before logging out. Ends this browser’s remembered login.',
        on_click=lambda: clear_login(st, auth))
