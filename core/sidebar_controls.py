"""Native sidebar controls only; applied explicitly by the shared page entrypoint."""
SIDEBAR_CONTROLS_VERSION = 2

CSS = """<style>
body:has(img[alt="WritersBlock Studios"]) [data-testid="stHeader"]:has([data-testid="stExpandSidebarButton"]){min-height:0!important;overflow:visible!important;pointer-events:none!important;}
body:has(img[alt="WritersBlock Studios"]) [data-testid="stToolbar"]:has([data-testid="stExpandSidebarButton"]){display:flex!important;overflow:visible!important;pointer-events:none!important;background:transparent!important;}
body:has(img[alt="WritersBlock Studios"]) [data-testid="stToolbar"]:has([data-testid="stExpandSidebarButton"]) > div > :not(:has([data-testid="stExpandSidebarButton"])){display:none!important;}
body [data-testid="stExpandSidebarButton"]{position:fixed!important;top:112px!important;left:12px!important;display:flex!important;align-items:center!important;justify-content:center!important;width:40px!important;height:40px!important;visibility:visible!important;opacity:1!important;pointer-events:auto!important;z-index:1000001!important;background:#081d34!important;color:#ffffff!important;border:1px solid #2d3440!important;border-radius:8px!important;}
body [data-testid="stSidebarCollapseButton"]{position:absolute!important;top:12px!important;right:16px!important;left:auto!important;display:flex!important;visibility:visible!important;opacity:1!important;transform:none!important;z-index:1000001!important;}
body [data-testid="stSidebarCollapseButton"] button{display:flex!important;align-items:center!important;justify-content:center!important;width:40px!important;height:40px!important;visibility:visible!important;opacity:1!important;background:#081d34!important;color:#ffffff!important;border:1px solid #2d3440!important;border-radius:8px!important;}
body [data-testid="stExpandSidebarButton"]:hover,body [data-testid="stExpandSidebarButton"]:focus-visible,body [data-testid="stSidebarCollapseButton"] button:hover,body [data-testid="stSidebarCollapseButton"] button:focus-visible{border-color:#0B84FF!important;outline:2px solid #0B84FF!important;outline-offset:2px!important;}
body [data-testid="stExpandSidebarButton"] *,body [data-testid="stSidebarCollapseButton"] button *{color:#ffffff!important;}
</style>"""

def initialize_workspace_panels(st):
    """Open the two side panels on first workspace entry, not on every rerun."""
    if not st.session_state.get('_wbs_initial_panels_open'):
        st.set_page_config(initial_sidebar_state='expanded')
        st.session_state['_wbs_quill_collapsed']=False
        st.session_state['_wbs_initial_panels_open']=True


def render(st):
    st.markdown(CSS,unsafe_allow_html=True)
