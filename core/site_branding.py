"""Approved shared site branding and sidebar presentation; no data or access changes."""
from pathlib import Path
import base64
CSS = '<style>\n    [data-testid="stMain"][data-testid="stMain"] [data-testid="stMainBlockContainer"]:has(img[alt="WritersBlock Studios"]){padding-top:12px!important;}\n    [data-testid="stHorizontalBlock"]:has(img[alt="WritersBlock Studios"]){margin-top:0!important;margin-bottom:-16px!important;}\n    [data-testid="stMainBlockContainer"]:has(img[alt="WritersBlock Studios"]) [data-testid="stElementContainer"]:has(> [data-testid="stMarkdown"] [data-testid="stMarkdownContainer"] > style){display:none!important;}\n    [data-testid="stMainBlockContainer"]:has(img[alt="WritersBlock Studios"]) [data-testid="stElementContainer"]:has(iframe[height="1"]){display:none!important;}\n    .st-key-wbs_format_visual_surface [data-testid="stColumn"]:has(> [data-testid="stVerticalBlock"] img[alt="Stage 1"]){border:0!important;}\n    .st-key-wbs_format_visual_surface{gap:0!important;padding-top:0!important;}\n    body:has(img[alt="WritersBlock Studios"]) [data-testid="stHeader"]{height:0!important;background:transparent!important;}\n    body:has(img[alt="WritersBlock Studios"]) [data-testid="stToolbar"]{display:none!important;}\n    .st-key-wbs_format_visual_surface button[aria-label^="Help for"],\n    .st-key-wbs_format_visual_surface button[aria-label^="Help for"] svg{color:#185c32!important;stroke:#185c32!important;opacity:1!important;}\n    body:has(img[alt="WritersBlock Studios"]) [data-baseweb="tooltip"],\n    body:has(img[alt="WritersBlock Studios"]) [data-baseweb="tooltip"] > div,\n    body:has(img[alt="WritersBlock Studios"]) [data-testid="stTooltipContent"]{background:#78a97e!important;color:#ffffff!important;border-color:#78a97e!important;}\n    body:has(img[alt="WritersBlock Studios"]) [data-testid="stTooltipContent"] *{color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;}\n    [data-testid="stSidebar"] .st-key-wbs_reference_saved_projects details{border:0!important;border-radius:10px!important;overflow:hidden;}\n    [data-testid="stSidebar"] .st-key-wbs_reference_saved_projects summary{background:#21864d!important;color:#ffffff!important;min-height:46px!important;border-radius:10px!important;}\n    [data-testid="stSidebar"] .st-key-wbs_reference_saved_projects summary *{color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;}\n    [data-testid="stSidebar"] .st-key-wbs_reference_saved_projects{margin:0!important;}\n    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"]:has(> .wbs-sidebar-api-note){margin:0!important;}\n    [data-testid="stSidebar"] [data-testid="stElementContainer"]:has(.wbs-sidebar-api-note){margin:0!important;padding:0!important;}\n    [data-testid="stSidebar"] .st-key-wbs_reference_saved_projects summary{justify-content:center!important;gap:8px!important;}\n    [data-testid="stSidebar"] .st-key-wbs_reference_saved_projects summary [data-testid="stMarkdownContainer"]{flex:0 0 auto!important;width:auto!important;}\n    [data-testid="stSidebar"] .st-key-wbs_reference_saved_projects summary > span{flex:0 0 auto!important;width:auto!important;justify-content:center!important;}\n    [data-testid="stSidebar"] .st-key-wbs_reference_saved_projects summary > span > div{flex:0 0 auto!important;width:auto!important;}\n    [data-testid="stSidebar"] .st-key-global_reset,\n    [data-testid="stSidebar"] [data-testid="stElementContainer"]:has(> [data-testid="stMarkdown"] .wbs-sidebar-api-note),\n    [data-testid="stSidebar"] .st-key-wbs_reference_saved_projects{margin-left:auto!important;margin-right:auto!important;}\n    [data-testid="stSidebar"] .st-key-global_reset button{justify-content:center!important;}\n    [data-testid="stSidebar"] .st-key-wbs_sidebar_action_group{padding:16px 0!important;margin:0!important;gap:8px!important;}\n    .st-key-wbs_license_trial .st-key-wbs_reference_activate_license button{background:#c94141!important;border-color:#c94141!important;color:#ffffff!important;font-weight:700!important;}\n    .st-key-wbs_license_trial .st-key-wbs_reference_activate_license button *{color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;font-weight:700!important;}\n    [data-testid="stSidebar"] .st-key-wbs_license_trial details{border:2px solid #c94141!important;border-radius:8px!important;overflow:hidden;}\n    [data-testid="stSidebar"] .st-key-wbs_sidebar_action_group{border:3px solid #185c32!important;border-radius:10px!important;padding:12px 8px!important;box-sizing:border-box!important;}\n    [data-testid="stSidebar"] .st-key-wbs_sidebar_project_status{border:2px solid #d8c8ae!important;border-radius:10px!important;}\n    body [data-testid="stSidebar"] [class*="st-key-sidebar_saved_version_manager_"] button[kind][data-testid],\n    body [data-testid="stSidebar"] [class*="st-key-sidebar_saved_version_manager_"] button[kind][data-testid]:disabled,\n    body [data-testid="stSidebar"] .st-key-wbs_project_image_library_navigation details{border:2px solid #d8c8ae!important;border-radius:10px!important;}\n    [data-testid="stSidebar"] .st-key-wbs_reference_stage_navigation{border:2px solid #168cff!important;border-radius:10px!important;padding:8px!important;}\n    body [data-testid="stSidebar"] .st-key-wbs_reference_stage_navigation [class*="st-key-nav_"] button{border:0!important;}\n    [data-testid="stSidebar"] .st-key-wbs_reference_status_group{border:2px solid #d8c8ae!important;border-radius:10px!important;padding:10px!important;gap:8px!important;}\n    body [data-testid="stSidebar"] .st-key-wbs_reference_status_group .st-key-wbs_sidebar_project_status,\n    body [data-testid="stSidebar"] .st-key-wbs_reference_status_group [class*="st-key-sidebar_saved_version_manager_"] button[kind][data-testid],\n    body [data-testid="stSidebar"] .st-key-wbs_reference_status_group .st-key-wbs_project_image_library_navigation details{border:0!important;}\n    [data-testid="stSidebar"] [data-testid="stSidebarUserContent"]{padding-top:0!important;}\n    [data-testid="stSidebar"] .st-key-wbs_license_trial{margin-top:4px!important;margin-bottom:32px!important;}\n    [data-testid="stSidebar"] .st-key-wbs_reference_stage_navigation{margin-top:16px!important;margin-bottom:16px!important;}\n    </style>'
OPENING_NOTICE = '<div style="width:100%;text-align:center;color:#ff4b4b;font-size:1.02rem;font-weight:700;line-height:1.45;margin:0 0 10px;">START HERE: Open <strong>License / Trial</strong> in the left sidebar and activate your account.<br>Once login is complete, introduce yourself to your writing assistant, <strong>Quill</strong>, in the right-hand panel.</div>\n'
SIDEBAR_API_NOTICE = '<div class="wbs-sidebar-api-note" style="font-size:0.80rem;line-height:1.45;text-align:center;margin:0;color:#f2f2f2;">\n    <strong style="color:#ff5a5a;">GOOGLE GEMINI API KEY REQUIRED.</strong><br>\n    <span style="font-size:0.60rem;white-space:nowrap;">Google Free tier may be suitable for light/small projects.</span><br>\n    View information at: <a href="https://writersblockstudios.com/google-api-usage.html" target="_blank" style="color:#ff7777;text-decoration:underline;white-space:nowrap;">Google API setup</a>\n    </div>'

def render_site_header(st, *, show_opening=False):
    from core.hosted_display import install
    install(st)
    st.markdown('<style>'+CSS.replace('<style>','').replace('</style>','')+'</style>', unsafe_allow_html=True)
    assets=Path(__file__).resolve().parents[1]/'assets'
    asset=assets/'writersblock-studios-header-blended.svg'
    logo=base64.b64encode(asset.read_bytes()).decode('ascii')
    center, = st.columns([1], gap='small')
    with center:
        st.markdown(f'<img alt="WritersBlock Studios" src="data:image/svg+xml;base64,{logo}" style="display:block;width:560px;max-width:calc(100% - 28px);height:auto;margin:0 0 8px 28px;">', unsafe_allow_html=True)
        if show_opening:
            st.markdown(OPENING_NOTICE, unsafe_allow_html=True)

    # Full workspace navigation; login uses its own pre-use resource subset.
    navigation = ((assets / "short_story" / "header-navigation.html").read_text(encoding="utf-8")
                  if st.session_state.get("licensed_mode") or st.session_state.get("demo_mode") else "")
    st.markdown(navigation + '<span class="wbs-master-theme" data-format="' + str(st.session_state.get("active_format_id") or "") + '" style="display:none"></span>', unsafe_allow_html=True)

    if navigation:
        from core.resource_navigation import render_popup_support
        render_popup_support(st)

def render_sidebar_api_notice(st):
    if st.secrets.get('WBS_WRITER_CREDITS_ENABLED',False) is True:
        st.markdown('Trial includes 25 Writer Credits. No personal API key is needed during the Trial while included credits cover an AI action. Developer and Studio require their own Gemini API keys for AI use. Trial users can continue eligible AI use with a personal key when credits are insufficient. Trial access still ends after seven days, when an upgrade is required. [API setup instructions](https://writersblockstudios.com/google-api-key-setup.html).')
        return
    st.markdown('A personal Google Gemini API key is required before AI use for Trial, Developer and Studio. '
                '[API setup instructions](https://writersblockstudios.com/google-api-key-setup.html). '
                'Google usage charges apply separately.')


CSS += '<style>\nbody [data-testid="stMainBlockContainer"] button[aria-label^="Help for"]:not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *),\nbody [data-testid="stMainBlockContainer"] button[aria-label^="Help for"]:not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) svg{color:#185c32!important;stroke:#185c32!important;opacity:1!important;}\n</style>'

CSS += """<style>
body [data-testid="stSidebar"] .st-key-wbs_license_trial [data-testid="stAlertContainer"],
body [data-testid="stSidebar"] .st-key-wbs_license_trial [role="alert"]{background:#fff0c2!important;border:1px solid #9a6700!important;border-radius:8px!important;}
body [data-testid="stSidebar"] .st-key-wbs_license_trial [data-testid="stAlert"]{background:transparent!important;padding:0!important;}
body [data-testid="stSidebar"] .st-key-wbs_license_trial :is([data-testid="stAlertContainer"],[role="alert"]) *{color:#171717!important;-webkit-text-fill-color:#171717!important;background:transparent!important;opacity:1!important;}
body [data-testid="stSidebar"] .st-key-wbs_license_trial :is([data-testid="stAlertContainer"],[role="alert"]) a{text-decoration:underline!important;font-weight:600!important;}
</style>"""

CSS += """<style>
body [data-testid="stSidebar"] .st-key-wbs_license_trial.st-key-wbs_license_trial.st-key-wbs_license_trial.st-key-wbs_license_trial.st-key-wbs_license_trial [data-testid="stAlert"]{background:#fff0c2!important;padding:0!important;border:0!important;border-radius:8px!important;}
body [data-testid="stSidebar"] .st-key-wbs_license_trial.st-key-wbs_license_trial.st-key-wbs_license_trial.st-key-wbs_license_trial.st-key-wbs_license_trial [data-testid="stAlertContainer"]{background:#fff0c2!important;border:1px solid #9a6700!important;padding:10px!important;height:auto!important;min-height:0!important;max-height:none!important;}
body [data-testid="stSidebar"] .st-key-wbs_license_trial.st-key-wbs_license_trial.st-key-wbs_license_trial.st-key-wbs_license_trial.st-key-wbs_license_trial :is([data-testid="stAlertContainer"],[role="alert"]) *{color:#171717!important;-webkit-text-fill-color:#171717!important;background:transparent!important;opacity:1!important;}
</style>"""

CSS += '<style>\nbody [data-testid="stSidebar"] .st-key-sidebar_saved_projects_versions_selector [data-baseweb="select"] > div{background:#21864d!important;border:1px solid #21864d!important;}\nbody [data-testid="stSidebar"] .st-key-sidebar_saved_projects_versions_selector [data-baseweb="select"] *{color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;}\nbody [data-testid="stSidebar"] .st-key-sidebar_load_saved_item button[kind][data-testid],\nbody [data-testid="stSidebar"] .st-key-sidebar_load_saved_item button[kind][data-testid]:hover{background:#71685d!important;border:2px solid #21864d!important;color:#ffffff!important;}\nbody [data-testid="stSidebar"] .st-key-sidebar_load_saved_item button *{color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;}\n</style>'

CSS += """<style>
body [data-testid="stSidebar"] .st-key-wbs_license_trial .wbs-access-notice{display:block!important;box-sizing:border-box!important;background:#fff0c2!important;color:#171717!important;-webkit-text-fill-color:#171717!important;border:1px solid #9a6700!important;border-radius:8px!important;padding:10px!important;margin:0!important;height:auto!important;min-height:44px!important;max-height:none!important;overflow:visible!important;white-space:normal!important;overflow-wrap:anywhere!important;font-size:0.85rem!important;line-height:1.45!important;}
body [data-testid="stSidebar"] .st-key-wbs_license_trial [data-testid="stMarkdownContainer"]:has(> .wbs-access-notice){margin:0!important;height:auto!important;max-height:none!important;overflow:visible!important;}
</style>"""

CSS += '<style>\nbody [data-testid="stMainBlockContainer"] [data-testid="stHorizontalBlock"]:has(img[alt="WritersBlock Studios"]){background:transparent!important;box-shadow:none!important;isolation:isolate;}\nbody [data-testid="stMainBlockContainer"] [data-testid="stHorizontalBlock"]:has(img[alt="WritersBlock Studios"]) > [data-testid="stColumn"]{background:transparent!important;}\n</style>'

CSS += """<style>
body [data-testid="stSidebar"] .st-key-sidebar_load_saved_item.st-key-sidebar_load_saved_item button,
body [data-testid="stSidebar"] .st-key-sidebar_load_saved_item.st-key-sidebar_load_saved_item button:is(:hover,:focus,:focus-visible,:active,:disabled){background:#c94141!important;background-image:none!important;border:2px solid #c94141!important;color:#fff!important;opacity:1!important;}
body [data-testid="stSidebar"] .st-key-sidebar_load_saved_item.st-key-sidebar_load_saved_item button[kind="secondary"],
body [data-testid="stSidebar"] .st-key-sidebar_load_saved_item.st-key-sidebar_load_saved_item button[kind="secondary"]:is(:hover,:focus,:focus-visible,:active,:disabled){background:#168cff!important;border-color:#168cff!important;}
body [data-testid="stSidebar"] .st-key-sidebar_load_saved_item.st-key-sidebar_load_saved_item button *{color:#fff!important;-webkit-text-fill-color:#fff!important;}
body [data-testid="stSidebar"] .st-key-sidebar_download_selected_version button[kind][data-testid],
body [data-testid="stSidebar"] .st-key-sidebar_download_selected_version button[kind][data-testid]:hover{background:#514539!important;border:2px solid #21864d!important;color:#fff!important;}
body [data-testid="stSidebar"] .st-key-sidebar_download_selected_version button *{color:#fff!important;-webkit-text-fill-color:#fff!important;}
</style>"""

CSS += "<style>.st-key-wbs_activation_bridge{display:none!important;}</style>"

CSS += '<style>body [data-testid="stSidebar"] .st-key-wbs_reference_status_group .st-key-wbs_sidebar_project_status{margin-bottom:16px!important;}</style>'


# Isolated Short Story stylesheet; all original renderers and callbacks retained.
CSS += "<style>" + (Path(__file__).resolve().parents[1] / "themes" / "short_story_overlay.css").read_text(encoding="utf-8") + "</style>"
CSS += '<style>'+(Path(__file__).resolve().parents[1]/'themes'/'universal_final.css').read_text(encoding='utf-8').replace('@master','body:has(.wbs-master-theme)'+':not(#wbs-universal-final79)'*130)+'</style>'

# Owner-authorized format recovery visual corrections, separate from locked master.
CSS += "<style>" + (Path(__file__).resolve().parents[1] / "themes" / "format_recovery.css").read_text(encoding="utf-8") + "</style>"

# Authorized Short Story-only owner refinements; other format styling remains locked.
CSS += "<style>" + (Path(__file__).resolve().parents[1] / "themes" / "short_story_refinements.css").read_text(encoding="utf-8") + "</style>"
