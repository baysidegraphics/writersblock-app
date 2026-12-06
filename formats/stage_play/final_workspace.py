"""Theatre final presentation over existing preview/export/checkpoint services."""
from html import escape
import re

class FinalUI:
    def __init__(self,ui):self.ui=ui
    def __getattr__(self,name):return getattr(self.ui,name)
    def header(self,*args,**kwargs):return None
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
    context=format_context('stage_play',namespace);st=context['st'];s=st.session_state
    if s.get('show_saved_version_manager'):
        from core.saved_version_manager import render
        return render(context)
    from core.shared_presentation import render as shared
    from core.format_presentation import render_style
    from core.structure_ui import project_header
    from .workspace_style import CSS
    shared(st);render_style(st)
    st.markdown('<style>'+CSS.replace('.st-key-wbs_stage_play_workspace','.st-key-wbs_theatre_stage6').replace('wbs_stage_play_navigation','wbs_theatre_navigation').replace('theatre_stage3_','theatre_stage6_').replace('\n',' ')+EXTRA_CSS+'</style>',unsafe_allow_html=True)
    project_header(context,show=False)
    from quill.modular_context import prepare
    prepare(s,context.get('_wbs_display_revision'))
    with st.container(key='wbs_format_visual_surface',border=False):
        main,quill=st.columns([2.65,1.15],gap='large')
        with main,st.container(key='wbs_theatre_stage6'):
            from formats.short_story.stage_banner import render as banner
            banner(st,6)
            revision=context.get('_wbs_display_revision');label='V-'+str(revision) if revision is not None else 'Unsaved'
            st.markdown('<div class="wbs-stage_play-title">'+escape(str(s.get('project_title') or 'Untitled Project'))+' | '+escape(label)+'</div>',unsafe_allow_html=True)
            with st.container(key='wbs_theatre_final_panel',border=True):
                content=dict(context);content['st']=FinalUI(st);content['render_quill_for_current_stage']=lambda **kwargs:None
                from core.publication_layout import render_final,render_preview
                from core.saved_scene_state import saved_snapshot_for_session
                from core.manuscript_structure import approved_payload
                if s.get('_reference_story_preview') and not approved_payload(saved_snapshot_for_session(s)):
                    render_preview(content['st'],s)
                else:render_final(content)
        with quill:
            from core.format_services import coach
            coach(context)
    from core.save_continue import clean,requirements
    with st.container(key='wbs_theatre_navigation',border=True):
        with st.container(key='wbs_theatre_final_save_row',horizontal=True,horizontal_alignment='center',gap='small'):
            clicked=st.button('SAVE',type='primary',key='theatre_stage6_save',disabled=bool(s.get('demo_mode')) or not(clean(context,'final_manuscript') and requirements(context,'final_manuscript') and context['wbs_editorial_ready_for_assessment']()))
        if clicked and final_save(context):st.rerun()

EXTRA_CSS="""
.st-key-wbs_theatre_final_panel{background:#E3DACA!important;border-color:#A79D8C!important;border-radius:12px;padding:12px!important;}
.st-key-wbs_theatre_final_save_row{display:flex!important;justify-content:center!important;align-items:center!important;}
.st-key-wbs_theatre_final_save_row > .st-key-theatre_stage6_save{flex:0 0 172px!important;width:172px!important;}
"""
