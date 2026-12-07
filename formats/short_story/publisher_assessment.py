from core.stage_navigation import publisher_review_access
class _PublisherNotes:
    def __init__(self,ui):self.ui=ui
    def __getattr__(self,name):return getattr(self.ui,name)
    def subheader(self,body,*args,**kwargs):
        if str(body)=='📋 Optional Publisher Submission Checklist':return None
        return self.ui.subheader(body,*args,**kwargs)
    def caption(self,body,*args,**kwargs):
        if str(body).startswith('Recommended for submission'):
            from html import escape
            return self.ui.markdown('<div class="wbs-ss-publisher-heading-group"><div class="wbs-ss-publisher-heading">📋 Optional Publisher Submission Checklist</div><div class="wbs-ss-publisher-note">'+escape(str(body))+'</div></div>',unsafe_allow_html=True)
        return self.ui.caption(body,*args,**kwargs)

from core.stage_navigation import after_approval
"""short_story: publisher assessment. Existing engine and widget contracts retained."""

def _render_content(context):
    WBS_FORMAT_IDS = context['WBS_FORMAT_IDS']
    get_active_project_id = context['get_active_project_id']
    get_current_user_id = context['get_current_user_id']
    get_project_title = context['get_project_title']
    get_wbs_format_display_name = context['get_wbs_format_display_name']
    st = context['st']
    supabase = context['supabase']
    wbs_editorial_ready_for_assessment = context['wbs_editorial_ready_for_assessment']
    from core.publisher_assessment import render_stage5
    _wbs_publisher_format = 'short_story'
    if _wbs_publisher_format not in WBS_FORMAT_IDS:
        st.error('Saved writing format is unavailable. Reload the original project.')
    elif not publisher_review_access(context):
        st.warning('Complete and save Stage 4 Editorial Review and Integrity before opening Stage 5.')
    else:
        render_stage5(_PublisherNotes(st), show_banner=False, show_revision_caption=False, on_save_ready=lambda callback:context.__setitem__('_wbs_stage5_save_assessment',callback), approval_check=wbs_editorial_ready_for_assessment, on_saved=lambda: after_approval(context,5), supabase=supabase, backend=st.session_state.get('backend'), project_id=get_active_project_id(), user_id=get_current_user_id(), title=get_project_title(), revision_id=st.session_state.get('_wbs_active_saved_session_row_id'), format_id=_wbs_publisher_format, format_name=get_wbs_format_display_name(_wbs_publisher_format))
    st.stop()


def render(context):
    import html
    st=context['st']
    st.markdown('<style>.st-key-wbs_short_story_publisher_surface.st-key-wbs_short_story_publisher_surface{background:#F0EBE3!important;padding:18px;border-radius:14px;color:black;}.st-key-wbs_short_story_publisher_surface.st-key-wbs_short_story_publisher_surface :is(h2,p,span,label,small,em,strong):not([data-testid="stColumn"]:has(.wbs-quill-v18-marker) *){color:black!important;}.st-key-wbs_short_story_publisher_surface.st-key-wbs_short_story_publisher_surface :is(h3,h4):not([data-testid="stColumn"]:has(.wbs-quill-v18-marker) *){background:#1B3658!important;color:white!important;padding:10px 12px;border-radius:5px;}.st-key-wbs_short_story_publisher_surface.st-key-wbs_short_story_publisher_surface :is(input,textarea,[data-baseweb="select"] > div,button,[data-testid="stExpander"] summary):not([data-testid="stColumn"]:has(.wbs-quill-v18-marker) *){background:#71685D!important;color:white!important;}.st-key-wbs_short_story_publisher_surface.st-key-wbs_short_story_publisher_surface :is(h3,h4,button,[data-baseweb="select"],[data-testid="stExpander"] summary):not([data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) *{color:white!important;}.st-key-wbs_short_story_publisher_surface.st-key-wbs_short_story_publisher_surface .wbs-publisher-title{display:inline-block;background:#71685D!important;color:white!important;padding:10px 14px;border-radius:6px;margin-bottom:16px;}body:has(.st-key-wbs_short_story_publisher_surface) .wbs-stage-project-identity{display:none!important;}body:has(.st-key-wbs_short_story_publisher_surface) section[data-testid="stSidebar"] [class*="st-key-nav_"]:not([class*="_active"]) button,body:has(.st-key-wbs_short_story_publisher_surface) section[data-testid="stSidebar"] [class*="st-key-sidebar_saved_version_manager_"] button{background:#71685D!important;}body:has(.st-key-wbs_short_story_publisher_surface) .st-key-wbs_save_continue_footer{background:#F0EBE3!important;padding:12px 18px;border-radius:12px;}body:has(.st-key-wbs_short_story_publisher_surface) .st-key-wbs_save_continue_footer [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child{display:none!important;}body:has(.st-key-wbs_short_story_publisher_surface) .st-key-wbs_save_continue_footer [data-testid="stColumn"]:last-child button{background:#71685D!important;color:white!important;}body:has(.st-key-wbs_short_story_publisher_surface) .st-key-wbs_save_continue_footer [data-testid="stColumn"]:last-child button *{color:white!important;}</style>',unsafe_allow_html=True)
    st.markdown('<style>.st-key-wbs_short_story_publisher_surface.st-key-wbs_short_story_publisher_surface [data-testid="stAlert"] *{font-weight:700!important;}.st-key-wbs_short_story_publisher_surface.st-key-wbs_short_story_publisher_surface [data-testid="stElementContainer"]:has([data-testid="stAlert"]){margin-top:0!important;margin-bottom:0!important;}.st-key-wbs_short_story_publisher_surface.st-key-wbs_short_story_publisher_surface [data-testid="stVerticalBlock"]{gap:.6rem!important;}.st-key-wbs_short_story_publisher_surface.st-key-wbs_short_story_publisher_surface [data-baseweb="checkbox"]:has(input:not(:checked)) > :nth-child(2),.st-key-wbs_short_story_publisher_surface.st-key-wbs_short_story_publisher_surface label:has(input[type="checkbox"]:not(:checked)) > span:first-of-type{background:transparent!important;border:1px solid #71685D!important;}.st-key-wbs_short_story_publisher_surface.st-key-wbs_short_story_publisher_surface [class*="st-key-wbs_publisher_assess_"]{display:flex!important;justify-content:center!important;}.st-key-wbs_short_story_publisher_surface.st-key-wbs_short_story_publisher_surface [class*="st-key-wbs_publisher_assess_"] button{width:max-content!important;min-width:0!important;padding-left:20px!important;padding-right:20px!important;}body:has(.st-key-wbs_short_story_publisher_surface) .st-key-wbs_save_continue_footer [data-testid="stHorizontalBlock"]{justify-content:center!important;}body:has(.st-key-wbs_short_story_publisher_surface) .st-key-wbs_save_continue_footer [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(2){flex:0 0 auto!important;width:auto!important;min-width:0!important;margin-left:auto!important;}body:has(.st-key-wbs_short_story_publisher_surface) .st-key-wbs_save_continue_footer [data-testid="stColumn"]:nth-child(2) button{width:max-content!important;min-width:0!important;padding:10px 24px!important;}body:has(.st-key-wbs_short_story_publisher_surface) .st-key-wbs_save_continue_footer [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child{flex:0 1 45%!important;margin-left:auto!important;}</style>',unsafe_allow_html=True)
    st.markdown('<style>body:has(.st-key-wbs_short_story_publisher_surface) .st-key-wbs_save_continue_footer [data-testid="stHorizontalBlock"]{position:relative!important;display:flex!important;justify-content:center!important;align-items:center!important;gap:16px!important;min-height:48px;}body:has(.st-key-wbs_short_story_publisher_surface) .st-key-wbs_save_continue_footer [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(2){flex:0 0 240px!important;width:240px!important;margin-left:0!important;margin-right:0!important;}body:has(.st-key-wbs_short_story_publisher_surface) .st-key-wbs_save_continue_footer [data-testid="stColumn"]:nth-child(2) button{width:240px!important;min-height:46px!important;font-weight:700!important;}body:has(.st-key-wbs_short_story_publisher_surface) .st-key-wbs_save_continue_footer [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child{position:absolute!important;right:0!important;flex:0 0 auto!important;width:230px!important;max-width:30%!important;margin-left:0!important;}body:has(.st-key-wbs_short_story_publisher_surface) .st-key-wbs_save_continue_footer [data-testid="stColumn"]:last-child button{min-height:46px!important;width:100%!important;}@media(max-width:900px){body:has(.st-key-wbs_short_story_publisher_surface) .st-key-wbs_save_continue_footer [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child{position:static!important;max-width:none!important;}}</style>',unsafe_allow_html=True)
    st.markdown("""<style>
.st-key-wbs_short_story_publisher_surface.st-key-wbs_short_story_publisher_surface .wbs-ss-publisher-note {background:#D9EAF7!important;color:#000!important;-webkit-text-fill-color:#000!important;padding:9px 12px;border-radius:0 0 5px 5px;line-height:1.35;}
.st-key-wbs_short_story_publisher_surface [data-testid="stElementContainer"]:has(h3) {margin-bottom:0!important;}
.st-key-wbs_short_story_publisher_surface .wbs-ss-publisher-heading-group {display:flex;flex-direction:column;gap:0;border-radius:5px;overflow:hidden;}
.st-key-wbs_short_story_publisher_surface.st-key-wbs_short_story_publisher_surface .wbs-ss-publisher-heading {background:#1B3658!important;color:#FFF!important;-webkit-text-fill-color:#FFF!important;font-size:1.5rem;font-weight:700;padding:10px 12px;}
body:has(.st-key-wbs_short_story_publisher_surface) .st-key-wbs_save_continue_footer {padding:8px 18px!important;}
body:has(.st-key-wbs_short_story_publisher_surface) .st-key-wbs_save_continue_footer [data-testid="stElementContainer"]:has([data-testid="stCaptionContainer"]) {display:none!important;}
body:has(.st-key-wbs_short_story_publisher_surface) .st-key-wbs_save_continue_footer [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(2) {flex:0 1 172px!important;width:172px!important;margin:0!important;}
body:has(.st-key-wbs_short_story_publisher_surface) .st-key-wbs_save_continue_footer [data-testid="stColumn"]:nth-child(2) button {width:100%!important;min-height:40px!important;padding:8px 16px!important;}
body:has(.st-key-wbs_short_story_publisher_surface) .st-key-wbs_save_continue_footer [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child {position:static!important;flex:0 1 465px!important;width:465px!important;max-width:100%!important;margin:0!important;}
body:has(.st-key-wbs_short_story_publisher_surface) .st-key-wbs_save_continue_footer [data-testid="stColumn"]:last-child button {min-height:40px!important;}
</style>""",unsafe_allow_html=True)
    with st.container(key='wbs_short_story_publisher_surface'):
        from formats.short_story.stage_banner import render as render_stage_banner
        render_stage_banner(st,5)
        st.markdown("**Project Title/Revision**")
        revision=context.get('_wbs_display_revision')
        label=("V-"+str(revision)) if revision is not None else "Revision unverified"
        st.markdown('<div class="wbs-publisher-title">'+html.escape(str(context['get_project_title']() or 'Untitled Project'))+' — '+html.escape(label)+'</div>',unsafe_allow_html=True)
        return _render_content(context)
