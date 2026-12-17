"""Podcast final presentation over existing preview/export/checkpoint services."""
from html import escape
import re

class FinalUI:
    def __init__(self,ui):self.ui=ui
    def __getattr__(self,name):return getattr(self.ui,name)
    def header(self,*args,**kwargs):return None
    def download_button(self,label,*args,**kwargs):
        label={'Download Manuscript PDF':'Download PDF','Download Formatted Manuscript (.docx)':'Download DOCX','Download Manuscript Text (.txt)':'Download TXT'}.get(label,label)
        return self.ui.download_button(label,*args,**kwargs)
    def warning(self,body,*args,**kwargs):
        if str(body)=='Approve the exact saved manuscript and Integrity Report in Stage 4 before downloading.':return None
        return self.ui.warning(body,*args,**kwargs)
    def caption(self,body,*args,**kwargs):
        if 'Preview uses export typography' in str(body):return None
        return self.ui.caption(body,*args,**kwargs)
    def markdown(self,body,*args,**kwargs):
        body=re.sub(r'<div class="wbs-layout-page-label"[^>]*>.*?</div>','',str(body),flags=re.S)
        return self.ui.markdown(body,*args,**kwargs)


def final_save(context):
    st=context['st']
    from core.save_continue import save,clean,requirements,MODES
    if not clean(context,'final_manuscript') or not requirements(context,'final_manuscript') or not context['wbs_editorial_ready_for_assessment']():
        st.warning('Approve and save the exact manuscript and current Integrity Report in Stage 4 before final saving.');return False
    if not save(context,'final_manuscript',MODES[0]):return False
    try:
        result=context['save_manuscript_checkpoint'](status='FINAL',stage_label='Manuscript Output',source_stage='final_output')
        if result.get('status') not in {'saved','unchanged'}:raise ValueError('Final manuscript checkpoint was not confirmed.')
        if not context['save_current_project_session_to_supabase']():raise ValueError('Final checkpoint saved, but its project metadata was not confirmed.')
    except Exception as exc:st.error(str(exc));return False
    st.success('Final manuscript saved.');return True


def run(namespace):
    from core.workflow_runtime import format_context
    context=format_context('podcast_script',namespace);st=context['st'];s=st.session_state
    if s.get('show_saved_version_manager'):
        from core.saved_version_manager import render
        return render(context)
    from core.shared_presentation import render as shared
    from core.format_presentation import render_style
    from core.structure_ui import project_header
    from .presentation import banner,title,install
    shared(st);render_style(st);install(st);project_header(context,show=False)
    from quill.modular_context import prepare
    prepare(s,context.get('_wbs_display_revision'))
    with st.container(key='wbs_format_visual_surface',border=False):
        main,quill=st.columns([2.65,1.15],gap='large')
        with main,st.container(key='wbs_podcast_stage6'):
            banner(st,6);title(context)
            from core.saved_scene_state import saved_snapshot_for_session
            saved=saved_snapshot_for_session(s)
            if not context['wbs_editorial_ready_for_assessment']():
                st.warning('Approve the exact saved manuscript and Integrity Report in Stage 4 before final presentation.');return
            with st.container(key='wbs_podcast_final_panel',border=False):
                from core.publication_layout import render_preview,build_docx
                render_preview(FinalUI(st),saved)
                if s.get('demo_mode'):st.info('Downloads require the full Writer Edition.')
                else:
                    from core.text import safe_download_stem
                    from core.manuscript_structure import configured,export_text
                    from core.image_pdf import download
                    stem=safe_download_stem(saved.get('project_title') or 'podcast_script')
                    payload=build_docx(saved)
                    text=export_text(saved) if configured(saved) else str(saved.get('current_draft_output') or '')
                    from core.final_downloads import render as downloads,optional_pdf
                    downloads(st,payload,text,stem)
                    optional_pdf(st,payload,stem,'publication_image',preserve_paragraph_layout=True)
        with quill:
            from .presentation import coach
            coach(context)


EXTRA_CSS=''  # All interface styling is centralized; professional exports unchanged.
