"""Novel Final Manuscript presentation; saved source and export services are retained."""
from copy import deepcopy
from html import escape
class PreviewUI:
    def __init__(self,ui):self.ui=ui
    def __getattr__(self,name):return getattr(self.ui,name)
    def caption(self,text,*args,**kwargs):
        if 'Preview uses export typography' not in str(text):return self.ui.caption(text,*args,**kwargs)
def render(context):
    st=context['st'];state=st.session_state
    from core.saved_scene_state import saved_snapshot_for_session
    from core.publication_layout import render_preview,build_docx,anchors
    from core.image_placement import controls,settings
    from core.text import safe_download_stem
    # Retain the established banner as the first visible workspace element.
    st.header('6. Final Manuscript')
    st.markdown('<div class="wbs-novel-final-marker"></div><style>'+CSS.replace('\n',' ')+'</style>',unsafe_allow_html=True)
    revision=context.get('_wbs_display_revision');label='V-'+str(revision) if revision is not None else 'Revision unverified'
    st.markdown('<div class="wbs-novel-final-title">'+escape(str(state.get('project_title') or 'Untitled Project'))+' — '+escape(label)+'</div>',unsafe_allow_html=True)
    saved=saved_snapshot_for_session(state);display=deepcopy(saved);display['_novel_final_hide_empty_slots']=True
    render_preview(PreviewUI(st),display)
    if not context['wbs_editorial_ready_for_assessment']():st.warning('Approve the exact saved manuscript and Integrity Report in Stage 4 before downloading.')
    elif state.get('demo_mode'):st.info('Downloads require the full Writer Edition.')
    elif settings(state)!=settings(saved):st.warning('Save the adjusted image layout before downloading.')
    else:
        stem=safe_download_stem(saved.get('project_title') or 'manuscript');blob=build_docx(display)
        from core.image_pdf import download
        download(st,blob,stem,'publication_image',show_dependency_note=False)
        text=saved.get('current_draft_output') or ''
        from core.manuscript_structure import configured,export_text
        if configured(saved):text=export_text(saved)
        with st.container(key='wbs_novel_final_download_group',horizontal=True,horizontal_alignment='center',gap='small'):
            st.download_button('Download Formatted Manuscript (.docx)',data=blob,file_name=stem+'.docx',mime='application/vnd.openxmlformats-officedocument.wordprocessingml.document',key='publication_docx')
            st.download_button('Download Manuscript Text (.txt)',data=text,file_name=stem+'.txt',mime='text/plain',key='publication_txt')
    from core.format_services import coach
    coach(context)
CSS="""
body:has(.wbs-novel-final-marker) .st-key-wbs_format_visual_surface .wbs-novel-final-title {display:inline-block!important;width:fit-content!important;max-width:100%;box-sizing:border-box;background:#71685D!important;color:#fff!important;-webkit-text-fill-color:#fff!important;padding:10px 14px;border-radius:5px;font-weight:700;text-align:left;margin-bottom:16px;}
body:has(.wbs-novel-final-marker) .st-key-wbs_format_visual_toolbar {margin-top:16px;border:1px solid #A79D8C!important;background:#F0EBE3!important;}
body:has(.wbs-novel-final-marker) .st-key-wbs_save_continue_footer [data-testid="stHorizontalBlock"] {justify-content:center!important;}
body:has(.wbs-novel-final-marker) .st-key-wbs_save_continue_footer [data-testid="stColumn"]:first-child {display:none!important;}
body:has(.wbs-novel-final-marker) .st-key-wbs_save_continue_footer [data-testid="stColumn"]:nth-child(2) {flex:0 1 172px!important;width:172px!important;margin:0 auto!important;}
body:has(.wbs-novel-final-marker) .st-key-wbs_novel_final_download_group {display:flex!important;flex-direction:row!important;justify-content:center!important;align-items:center!important;gap:16px!important;flex-wrap:wrap!important;width:100%!important;}
body:has(.wbs-novel-final-marker) .st-key-wbs_novel_final_download_group > [data-testid="stElementContainer"] {width:fit-content!important;flex:0 0 auto!important;}
"""
