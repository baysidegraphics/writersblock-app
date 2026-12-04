"""Presentation scoped exclusively to Short Story Final Manuscript."""
import html

def render(context, content):
    st=context['st']
    st.markdown(CSS,unsafe_allow_html=True)
    st.markdown('<style>.st-key-wbs_short_story_final_surface.st-key-wbs_short_story_final_surface h2{background:#1B3658!important;color:white!important;padding:12px 14px;border-radius:5px;}.st-key-wbs_short_story_final_surface.st-key-wbs_short_story_final_surface h2 *{color:white!important;}.st-key-wbs_short_story_final_surface [data-testid="stVerticalBlock"]:has(> .st-key-wbs_final_download_row_marker){display:flex;}.st-key-wbs_short_story_final_surface [data-testid="stHorizontalBlock"]:has([data-testid="stDownloadButton"]){justify-content:center!important;}.st-key-wbs_short_story_final_surface [data-testid="stHorizontalBlock"]:has([data-testid="stDownloadButton"]) [data-testid="stColumn"]{flex:0 1 auto!important;width:auto!important;min-width:0!important;}</style>',unsafe_allow_html=True)
    st.markdown('<style>body:has(.st-key-wbs_short_story_final_surface) .st-key-wbs_save_continue_footer{display:none!important;}</style>',unsafe_allow_html=True)
    st.markdown('<style>.st-key-wbs_short_story_final_surface.st-key-wbs_short_story_final_surface h2{font-size:1.4rem!important;font-weight:700!important;line-height:1.3!important;}.st-key-wbs_short_story_final_surface.st-key-wbs_short_story_final_surface h2 *{font-size:inherit!important;}</style>',unsafe_allow_html=True)
    st.markdown('<style>.st-key-wbs_short_story_final_surface.st-key-wbs_short_story_final_surface h2{margin-top:1.25rem!important;}</style>',unsafe_allow_html=True)
    st.markdown('<style>.st-key-wbs_short_story_final_surface .wbs-short-story-stage-banner{margin-top:16px!important;}</style>',unsafe_allow_html=True)
    with st.container(key='wbs_short_story_final_surface'):
        from formats.short_story.stage_banner import render as render_stage_banner
        render_stage_banner(st,6)
        st.markdown('**Project Title/Revision**')
        revision=context.get('_wbs_display_revision')
        label='V-'+str(revision) if revision is not None else 'Revision unverified'
        title=str(st.session_state.get('project_title') or 'Untitled Project')
        st.markdown('<div class="wbs-final-project-title">'+html.escape(title)+' — '+html.escape(label)+'</div>',unsafe_allow_html=True)
        return content({**context,'_wbs_short_story_final_styled':True,'_wbs_short_story_final_banner_rendered':True})

def working_count(context):
    from core.word_count import working_content
    working=working_content(context,'final_manuscript')
    context['st'].markdown(f'<p class="wbs-final-working-count">Working Manuscript Word Count: {working.words:,} · includes unsaved edits</p>',unsafe_allow_html=True)

CSS='<style>.st-key-wbs_short_story_final_surface.st-key-wbs_short_story_final_surface{background:#F0EBE3!important;color:black;padding:18px;border-radius:14px;}.st-key-wbs_short_story_final_surface.st-key-wbs_short_story_final_surface :is(h2,p,span,label){color:black!important;}.st-key-wbs_short_story_final_surface.st-key-wbs_short_story_final_surface .wbs-final-project-title{display:inline-block;background:#71685D!important;color:white!important;padding:10px 14px;border-radius:6px;}.st-key-wbs_short_story_final_surface.st-key-wbs_short_story_final_surface .wbs-format-publication-page,.st-key-wbs_short_story_final_surface.st-key-wbs_short_story_final_surface .wbs-format-publication-page *{color:black!important;-webkit-text-fill-color:black!important;}.st-key-wbs_short_story_final_surface.st-key-wbs_short_story_final_surface .wbs-format-publication-page{margin-left:auto!important;margin-right:auto!important;}.st-key-wbs_short_story_final_surface.st-key-wbs_short_story_final_surface [data-testid="stElementContainer"]:has(.wbs-format-publication-page) [data-testid="stMarkdownContainer"] > div{margin-left:auto!important;margin-right:auto!important;}.st-key-wbs_short_story_final_surface.st-key-wbs_short_story_final_surface [data-testid="stElementContainer"]:has([data-testid="stCaptionContainer"]){display:none!important;}.st-key-wbs_short_story_final_surface.st-key-wbs_short_story_final_surface button{background:#71685D!important;color:white!important;}.st-key-wbs_short_story_final_surface.st-key-wbs_short_story_final_surface button *{color:white!important;}body:has(.st-key-wbs_short_story_final_surface) .wbs-stage-project-identity{display:none!important;}body:has(.st-key-wbs_short_story_final_surface) section[data-testid="stSidebar"] [class*="st-key-nav_"]:not([class*="_active"]) button,body:has(.st-key-wbs_short_story_final_surface) section[data-testid="stSidebar"] [class*="st-key-sidebar_saved_version_manager_"] button{background:#71685D!important;}body:has(.st-key-wbs_short_story_final_surface) .st-key-wbs_save_continue_footer{background:#F0EBE3!important;padding:12px;border-radius:12px;}body:has(.st-key-wbs_short_story_final_surface) .st-key-wbs_save_continue_footer [data-testid="stElementContainer"]:has([data-testid="stCaptionContainer"]),body:has(.st-key-wbs_short_story_final_surface) .st-key-wbs_save_continue_footer [data-testid="stColumn"]:first-child,body:has(.st-key-wbs_short_story_final_surface) .st-key-wbs_save_continue_footer [class*="_final_checkpoint"]{display:none!important;}body:has(.st-key-wbs_short_story_final_surface) .st-key-wbs_save_continue_footer [data-testid="stHorizontalBlock"]{justify-content:center!important;}body:has(.st-key-wbs_short_story_final_surface) .st-key-wbs_save_continue_footer [data-testid="stColumn"]:nth-child(2){flex:0 0 240px!important;width:240px!important;}body:has(.st-key-wbs_short_story_final_surface) .st-key-wbs_save_continue_footer [data-testid="stColumn"]:nth-child(2) button{width:240px!important;min-height:46px!important;}</style>'

CSS += """<style>
.st-key-wbs_short_story_final_surface.st-key-wbs_short_story_final_surface .wbs-final-working-count {
 text-align:center!important;color:#000000!important;-webkit-text-fill-color:#000000!important;width:100%;margin:1rem 0 .5rem;
}
</style>"""

CSS += """<style>
/* Match both native downloads and their disabled read-only review buttons. */
.st-key-wbs_short_story_final_surface [data-testid="stHorizontalBlock"]:has([class*="publication_docx"]) {
 display:flex!important;justify-content:center!important;align-items:center!important;gap:16px!important;width:100%!important;margin-inline:auto!important;
}
.st-key-wbs_short_story_final_surface [data-testid="stHorizontalBlock"]:has([class*="publication_docx"]) > [data-testid="stColumn"] {
 flex:0 1 auto!important;width:fit-content!important;min-width:0!important;max-width:max-content!important;
}
.st-key-wbs_short_story_final_surface [data-testid="stHorizontalBlock"]:has([class*="publication_docx"]) button {width:max-content!important;max-width:100%!important;}
</style>"""

CSS += """<style>
/* Collapse unavailable PDF slots; center the visible buttons as one group. */
body:has(.st-key-wbs_short_story_final_surface) .st-key-wbs_short_story_final_surface [data-testid="stHorizontalBlock"]:has([class*="publication_docx"]) {
 width:fit-content!important;max-width:100%!important;margin-left:auto!important;margin-right:auto!important;
 justify-content:center!important;gap:16px!important;
}
body:has(.st-key-wbs_short_story_final_surface) .st-key-wbs_short_story_final_surface [data-testid="stHorizontalBlock"]:has([class*="publication_docx"]) > [data-testid="stColumn"]:not(:has(button)) {display:none!important;}
body:has(.st-key-wbs_short_story_final_surface) .st-key-wbs_short_story_final_surface [data-testid="stHorizontalBlock"]:has([class*="publication_docx"]) > [data-testid="stColumn"]:has(button) {
 flex:0 0 auto!important;width:fit-content!important;min-width:0!important;max-width:none!important;
}
</style>"""

CSS += """<style>
/* The two downloads share one full-width native row, centered on the paper. */
.st-key-wbs_short_story_final_surface .st-key-wbs_ss_final_download_group {
 width:100%!important;max-width:100%!important;margin:0!important;align-self:center!important;
 display:flex!important;flex-direction:row!important;justify-content:center!important;align-items:center!important;gap:16px!important;flex-wrap:wrap!important;
}
.st-key-wbs_short_story_final_surface .st-key-wbs_ss_final_download_group > [data-testid="stElementContainer"] {
 width:fit-content!important;flex:0 0 auto!important;margin:0!important;
}
</style>"""
