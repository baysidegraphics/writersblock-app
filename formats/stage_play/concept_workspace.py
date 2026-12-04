from html import escape
from core.save_continue import WorkingUI
class ConceptUI(WorkingUI):
    def header(self,*args,**kwargs):
        from formats.short_story.stage_banner import render
        render(self.ui,1)
        revision=self.session_state.get('_theatre_display_revision');label='V-'+str(revision) if revision is not None else 'Unsaved'
        self.ui.markdown('<div class="wbs-stage_play-title">'+escape(str(self.session_state.get('project_title') or 'Untitled Project'))+' | '+escape(label)+'</div>',unsafe_allow_html=True)
    def columns(self,spec,*args,**kwargs):
        result=super().columns(spec,*args,**kwargs)
        if isinstance(spec,(list,tuple)) and list(spec)==[2.65,1.15]:self.quill=result[1]
        return result
    def caption(self,*args,**kwargs):return None
    def markdown(self,body,*args,**kwargs):
        if str(body).strip()=='---':return None
        if '<style' in str(body) and kwargs.get('unsafe_allow_html'):return self.ui.html(str(body))
        return super().markdown(body,*args,**kwargs)

def run(namespace):
    from core.workflow_runtime import format_context
    from core.structure_ui import project_header
    from core.shared_presentation import render as shared
    from core.format_presentation import render_style
    from core.save_continue import ScreenComplete
    context=format_context('stage_play',namespace);st=context['st']
    if st.session_state.get('show_saved_version_manager'):
        from core.saved_version_manager import render
        return render(context)
    from .performance_tone import synchronize
    synchronize(st.session_state)
    project_header(context,show=False);st.session_state['_theatre_display_revision']=context.get('_wbs_display_revision')
    shared(st);render_style(st)
    from .workspace_style import CSS
    st.markdown('<style>'+CSS.replace('\n',' ')+' body .st-key-wbs_stage_play_concept.st-key-wbs_stage_play_concept.st-key-wbs_stage_play_concept .wbs-stage_play-title{display:inline-block;background:#71685D!important;color:white!important;-webkit-text-fill-color:white!important;font-weight:bold;padding:10px 14px;border-radius:5px;} </style>',unsafe_allow_html=True)
    ui=ConceptUI(st,'concept_development');context['st']=ui;context['_wbs_universal_stage']='concept_development';ui.can_approve=lambda:True
    context['render_save_as_named_version_control']=lambda *args,**kwargs:None
    with st.container(key='wbs_format_visual_surface'),st.container(key='wbs_stage_play_concept'):
        from .concept_development import _legacy_render
        try:_legacy_render(context)
        except ScreenComplete:pass
        if not (st.session_state.get("licensed_mode") or st.session_state.get("demo_mode")) and getattr(ui,"quill",None) is not None:
            with ui.quill:
                from core.format_services import coach
                coach(context)
    from .workspace import footer
    # The same approved navigation; Stage 1 keeps the established concept save mechanism.
    from core.save_continue import save,clean,requirements,continue_stage,MODES
    with st.container(key='wbs_theatre_navigation',border=True):
        with st.container(key='wbs_theatre_nav_row',horizontal=True,gap='small'):
            clicked=st.button('SAVE',type='primary',key='theatre_stage1_save')
            go=st.button('Continue to Next Stage',key='theatre_stage1_continue',disabled=not(clean(context,'concept_development') and requirements(context,'concept_development')))
        if clicked and save(context,'concept_development',MODES[0]):st.rerun()
        if go:continue_stage(context,'concept_development')
