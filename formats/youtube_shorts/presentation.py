"""YouTube Shorts Pass 1 presentation. Existing stage engines and data contracts retained."""
from html import escape
import re
from core.save_continue import WorkingUI

NAMES={'concept_development':1,'plot_architecture':2,'scene_scripting':3,'editorial_review':4,'publisher_assessment':5,'final_manuscript':6}
class StageUI(WorkingUI):
    def __init__(self,ui,stage,context):
        super().__init__(ui,stage);self.context=context;self.banner_done=False;self.quill=None;self.group=None;self.phase=None
    def finish(self):
        if self.group is not None:self.group.__exit__(None,None,None);self.group=None
    def section(self,name):
        if self.phase==name:return
        self.finish();self.phase=name;self.group=self.ui.container(key='wbs_youtube_'+name,border=False);self.group.__enter__()
    def selectbox(self,label,*args,**kwargs):
        if self.stage=='publisher_assessment' and label=='Saved assessment reports':self.section('assessment_section')
        return self.ui.selectbox(label,*args,**kwargs)
    def subheader(self,label,*args,**kwargs):
        if self.stage=='publisher_assessment' and str(label)=='\U0001f4cb Optional Publisher Submission Checklist':self.section('checklist_section')
        return self.ui.subheader(label,*args,**kwargs)
    def radio(self,label,*args,**kwargs):
        if self.stage=='editorial_review' and label=='After editorial approval and save:':
            formatter=kwargs.get('format_func',str)
            kwargs['format_func']=lambda value:'Skip optional assessment \u2014 Final Manuscript' if str(value).startswith('Skip optional assessment') else formatter(value)
        return self.ui.radio(label,*args,**kwargs)
    def header(self,body,*args,**kwargs):
        if re.match(r'^\W*(?:(?:Step|Stage)\s+)?[1-6](?:[.:\s])',str(body),re.I):return None
        return self.ui.header(body,*args,**kwargs)
    def caption(self,body,*args,**kwargs):
        if self.stage=='publisher_assessment' and str(body).startswith('YouTube Shorts \u00b7 Optional assessment'):return None
        if any(word in str(body).lower() for word in ('probability','sales guarantee','paid-api')):
            return self.ui.html('<div class="wbs-yt-essential-note">'+escape(str(body))+'</div>')
        return None
    def info(self,body,**kwargs):
        if str(body).startswith('Choose a plot. Nothing changes in the database'):return None
        return self.ui.html('<div class="wbs-yt-essential-note">'+escape(str(body))+'</div>')
    def warning(self,body,**kwargs):
        return self.ui.html('<div class="wbs-yt-warning">'+escape(str(body))+'</div>')
    def success(self,body,**kwargs):
        from core.starting_storyline_preview import SAVED_SOURCE_NOTE
        if str(body)==SAVED_SOURCE_NOTE:return None
        return self.ui.success(body,**kwargs)
    def markdown(self,body,*args,**kwargs):
        value=str(body)
        if self.stage=='editorial_review' and value==str(self.session_state.get('project_integrity_report') or '') and value.strip():return self.ui.markdown(self.context['render_project_integrity_report_html'](value),unsafe_allow_html=True)
        if self.stage=='plot_architecture' and value.startswith('**Saved Option:'):return None
        if self.stage=='scene_scripting' and 'class="wbs-novel-scene-note"' in value:return None
        if value.strip()=='---' or value.startswith('##### Shape the first'):return None
        if '<style' in value and kwargs.get('unsafe_allow_html'):return self.ui.html(value)
        return self.ui.markdown(body,*args,**kwargs)
    def data_editor(self,data,*args,**kwargs):
        if self.stage=='scene_scripting':
            from copy import deepcopy
            return deepcopy(data)
        return self.ui.data_editor(data,*args,**kwargs)
    def download_button(self,label,*args,**kwargs):
        if self.stage=='scene_scripting' and label=='Download Organization Plan (.txt)':return False
        return self.ui.download_button(label,*args,**kwargs)
    def button(self,label,*args,**kwargs):
        if self.stage=='scene_scripting' and label=='Save Organization Settings':return False
        if self.stage=='editorial_review' and label=='Run Project Integrity Report':self.section('integrity_section')
        if label=='Approve And Save Editorial Review':kwargs['type']='primary'
        return super().button(label,*args,**kwargs)
    def columns(self,spec,*args,**kwargs):
        result=super().columns(spec,*args,**kwargs)
        if isinstance(spec,(list,tuple)) and list(spec)==[2.65,1.15]:self.quill=result[1]
        return result

class ConceptUI(StageUI):
    def header(self,body,*args,**kwargs):
        if not self.banner_done:
            self.banner_done=True
            from formats.short_story.stage_banner import render
            return render(self.ui,1)


def footer(context,stage):
    if stage==6:return
    ui=context['st'];st=ui.ui
    from core.save_continue import save,clean,requirements,continue_stage,MODES
    with st.container(key='wbs_youtube_navigation',border=True):
        key='wbs_youtube_final_row' if stage==6 else 'wbs_youtube_nav_row'
        with st.container(key=key,horizontal=True,horizontal_alignment='center' if stage==6 else 'left',gap='small'):
            clicked=st.button('SAVE',type='primary',key='youtube_stage'+str(stage)+'_save',disabled=bool(ui.session_state.get('demo_mode')))
            go=st.button('Continue to Next Stage',key='youtube_stage'+str(stage)+'_continue',disabled=not(clean(context,ui.stage) and requirements(context,ui.stage))) if stage<6 else False
        if clicked:
            if stage==6:
                if save(context,ui.stage,MODES[0]):
                    if clean(context,ui.stage) and requirements(context,ui.stage):
                        try:
                            result=context['save_manuscript_checkpoint'](status='FINAL',stage_label='Manuscript Output',source_stage='final_output')
                            if result.get('status') not in {'saved','unchanged'}:raise ValueError('Final manuscript checkpoint was not confirmed.')
                            if not context['save_current_project_session_to_supabase']():raise ValueError('Final checkpoint saved, but project metadata was not confirmed.')
                        except Exception as exc:st.error(str(exc))
                        else:st.rerun()
                    else:st.rerun()
            elif save(context,ui.stage,MODES[0]):st.rerun()
        if go:continue_stage(context,ui.stage)


def run(name,namespace):
    from core.workflow_runtime import format_context
    context=format_context('youtube_shorts',namespace);st=context['st'];state=st.session_state
    if state.get('show_saved_version_manager'):
        from core.saved_version_manager import render
        return render(context)
    if name=='editorial_review' and state.get('export_view'):name='final_manuscript'
    if name not in NAMES:
        from core.workflow_runtime import execute_format_workflow
        return execute_format_workflow('youtube_shorts',name,namespace)
    stage=NAMES[name]
    from core.structure_ui import project_header
    project_header(context,show=False)
    from core.shared_presentation import render as shared
    from core.format_presentation import render_style
    shared(st);render_style(st)
    st.markdown('<style>'+CSS.replace('\n',' ')+'</style>',unsafe_allow_html=True)
    ui=(ConceptUI if stage==1 else StageUI)(st,name,context);context['st']=ui
    context['_wbs_universal_stage']=name;context['_wbs_rendered_workflow']=name
    from core.save_continue import clean,ScreenComplete
    ui.can_approve=lambda:clean(context,name)
    context['render_save_as_named_version_control']=lambda *args,**kwargs:None
    context['render_project_title_banner']=lambda *args,**kwargs:None
    from quill.modular_context import prepare
    prepare(state,context.get('_wbs_display_revision'))
    with st.container(key='wbs_format_visual_surface',border=False),st.container(key='wbs_youtube_stage'+str(stage)):
        if stage==1:
            from .concept_development import _legacy_render
            try:_legacy_render(context)
            except ScreenComplete:pass
            if not (state.get('licensed_mode') or state.get('demo_mode')) and ui.quill is not None:
                with ui.quill:
                    from core.format_services import coach
                    coach(context)
        else:
            main,quill=st.columns([2.65,1.15],gap='large')
            with main,st.container(key='wbs_youtube_content',border=False):
                from formats.short_story.stage_banner import render as banner
                banner(st,stage)
                revision=context.get('_wbs_display_revision');label='V-'+str(revision) if revision is not None else 'Unsaved'
                st.markdown('<div class="wbs-youtube-title">'+escape(str(state.get('project_title') or 'Untitled Project'))+' | '+escape(label)+'</div>',unsafe_allow_html=True)
                with st.container(key='wbs_youtube_working_panel',border=True):
                    try:
                        if stage==2:
                            saved=str(state.get('chosen_option') or '').split(':',1)[0].strip()
                            letter=saved[-1] if saved in ('Option A','Option B','Option C') else ''
                            st.markdown('<div class="wbs-youtube-selection-instruction">Select a plot. Nothing changes until you click SAVE.</div>',unsafe_allow_html=True)
                            if letter:st.markdown('<div class="wbs-youtube-saved-option wbs-youtube-saved-'+letter.lower()+'">Saved: Option '+letter+'</div>',unsafe_allow_html=True)
                            from .plot_architecture import _legacy_render
                            _legacy_render(context)
                        elif stage==3:
                            from .scene_workspace import render
                            render(context)
                        elif stage==4:
                            from core.structure_ui import _review
                            _review(context)
                        elif stage==5:
                            from .publisher_assessment import _legacy_render
                            _legacy_render(context)
                        elif stage==6:
                            from core.publication_choices import controls
                            controls(context)
                            final=dict(context);final['render_quill_for_current_stage']=lambda **kwargs:None
                            from core.publication_layout import render_final
                            render_final(final)
                    except ScreenComplete:pass
                    finally:ui.finish()
                if stage==4:
                    from core.stage_navigation import review_destination
                    with st.container(key='wbs_youtube_review_destination',border=False):review_destination(context)
            with quill:
                from core.format_services import coach
                coach(context)
    footer(context,stage)

CSS="""
[class*=st-key-wbs_youtube_stage]{color:#000;min-width:0;}
.st-key-wbs_youtube_stage3 [data-testid=stFileUploader] > section{background:#E3DACA!important;}
.st-key-wbs_youtube_working_panel{background:#E3DACA!important;border:1px solid #A79D8C!important;border-radius:10px;padding:12px!important;}
body [class*=st-key-wbs_youtube_stage] .canvas{background:#71685D!important;color:#fff!important;border-color:#8A8175!important;}
body [class*=st-key-wbs_youtube_stage] .canvas *{color:#fff!important;}
body .st-key-wbs_youtube_content.st-key-wbs_youtube_content.st-key-wbs_youtube_content .wbs-youtube-title{display:inline-block;background:#71685D!important;color:#fff!important;-webkit-text-fill-color:#fff!important;font-weight:700;padding:10px 14px;border-radius:5px;margin-bottom:12px;}
body [class*=st-key-wbs_youtube_stage] :is(h2,h3,h4):not(.wbs-quill-v18-marker *){background:#1B3658!important;color:white!important;padding:10px 12px;border-radius:5px;}
body [class*=st-key-wbs_youtube_stage] :is(h2,h3,h4) *{color:white!important;}
body [class*=st-key-wbs_youtube_stage] :is(input,textarea,[data-baseweb=select] > div,[data-testid=stExpander] summary,button):not([data-testid=stColumn]:has(.wbs-quill-v18-marker) *){background:#71685D!important;color:#fff!important;-webkit-text-fill-color:#fff!important;}
body [class*=st-key-wbs_youtube_stage] :is(button,[data-baseweb=select],[data-testid=stExpander] summary):not([data-testid=stColumn]:has(.wbs-quill-v18-marker) *) *{color:#fff!important;}
body:has([class*=st-key-wbs_youtube_stage]) [role=listbox]{background:#71685D!important;color:#fff!important;}
body:has([class*=st-key-wbs_youtube_stage]) [role=option]{background:#71685D!important;color:#fff!important;}
body:has([class*=st-key-wbs_youtube_stage]) [role=option] *{color:#fff!important;}
[class*=st-key-wbs_youtube_stage] .wbs-yt-essential-note{background:#D9EAF7!important;color:#000!important;-webkit-text-fill-color:#000!important;padding:8px 12px;line-height:1.4;height:auto;white-space:normal;}
[class*=st-key-wbs_youtube_stage] .wbs-yt-warning{background:#F2E8A3!important;color:#000!important;-webkit-text-fill-color:#000!important;padding:8px 12px;line-height:1.4;height:auto;white-space:normal;}
[class*=st-key-wbs_youtube_stage] [data-testid=stDataEditor] canvas,[class*=st-key-wbs_youtube_stage] [data-testid=stDataFrame] canvas{filter:sepia(.35) brightness(.9);}
[class*=st-key-wbs_youtube_stage] [data-testid=stDataEditor],[class*=st-key-wbs_youtube_stage] [data-testid=stDataFrame]{border:1px solid #A79D8C;border-radius:6px;overflow:hidden;}
body [class*=st-key-wbs_youtube_stage] [data-testid=stCheckbox] [data-baseweb=checkbox] > span:first-child{background:#fff!important;border:2px solid #000!important;border-radius:2px;}
body [class*=st-key-wbs_youtube_stage] [data-testid=stCheckbox] [data-baseweb=checkbox]:has(input:checked) > span:first-child{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 20'%3E%3Cpath d='M4 10l4 4 8-9' fill='none' stroke='black' stroke-width='3'/%3E%3C/svg%3E")!important;background-size:contain!important;}
[class*=st-key-wbs_youtube_stage] .wbs-format-publication-page{background:#fff!important;color:#000!important;box-shadow:0 2px 7px #0002;}
.st-key-wbs_youtube_navigation{background:#F0EBE3!important;border:1px solid #A79D8C!important;border-radius:12px;padding:12px 18px!important;margin-top:16px;}
.st-key-wbs_youtube_nav_row{display:flex!important;flex-direction:row!important;flex-wrap:nowrap!important;align-items:center!important;gap:16px!important;}
.st-key-wbs_youtube_nav_row > [class*=_save]{width:172px!important;flex:0 0 172px!important;margin-left:calc(50% - 86px)!important;}
.st-key-wbs_youtube_nav_row > [class*=_continue]{width:min(320px,calc(50% - 102px))!important;flex:0 1 320px!important;min-width:0!important;}
.st-key-wbs_youtube_final_row{display:flex!important;justify-content:center!important;align-items:center!important;}
.st-key-wbs_youtube_final_row > [class*=_save]{width:172px!important;flex:0 0 172px!important;}
.st-key-wbs_youtube_navigation button{height:40px!important;background:#71685D!important;color:white!important;font-weight:700;}
.st-key-wbs_youtube_navigation button *{color:white!important;}
.st-key-wbs_youtube_navigation [class*=_save] button{background:#C84242!important;border-color:#C84242!important;width:100%!important;}
.st-key-wbs_youtube_navigation [class*=_continue] button{width:100%!important;}
"""
