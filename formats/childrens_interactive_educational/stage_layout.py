"""Children’s Interactive Educational Books presentation; learning, safety and export services retained."""
from html import escape
from importlib import import_module
import re

STAGES={'concept_development':1,'plot_architecture':2,'scene_scripting':3,'editorial_review':4,'publisher_assessment':5,'final_manuscript':6}


def heading_group(st,title,note):
    st.markdown('<div class="wbs-edu-heading-group"><div class="wbs-edu-heading">'+escape(title)+'</div><div class="wbs-edu-note">'+escape(note)+'</div></div>',unsafe_allow_html=True)


def project_title(context,wide=False):
    st=context['st'];revision=context.get('_wbs_display_revision')
    label='V-'+str(revision) if revision is not None else 'Revision unverified'
    caption='Children’s Interactive Books — Project Title/Revision' if context['_edu_stage'] in (2,3) else 'Current Project Title/Version' if context['_edu_stage']==4 else 'Project Title/Revision'
    st.markdown('<p class="wbs-edu-project-label">'+caption+'</p><div class="wbs-edu-project-title'+(' wbs-edu-project-wide' if wide else '')+'">'+escape(str(st.session_state.get('project_title') or 'Untitled Project'))+' — '+escape(label)+'</div>',unsafe_allow_html=True)


class PageUI:
    def __init__(self,ui,stage,context):self.ui=ui;self.stage=stage;self.context=context
    def __getattr__(self,name):return getattr(self.ui,name)
    @property
    def session_state(self):return self.ui.session_state
    def header(self,body,*a,**kw):
        if re.match(r'^\W*(?:(?:Step|Stage)\s+)?[1-6][.:\s]',str(body),re.I):return
        return self.ui.header(body,*a,**kw)
    def expander(self,label,*a,**kw):
        if self.stage==5 and str(label).startswith('Publisher Readiness — Standard Manuscript'):
            label='Publisher Readiness — Children’s Interactive Books (Optional)'
        return self.ui.expander(label,*a,**kw)
    def subheader(self,body,*a,**kw):
        if self.stage==2 and str(body)=='Printed Choose-Your-Path Prompts':
            return heading_group(self.ui,str(body),'Choice targets are unit numbers or END. Readers follow printed directions; these are not clickable links.')
        if self.stage==5 and str(body)=='📋 Optional Publisher Submission Checklist':return
        return self.ui.subheader(body,*a,**kw)
    def caption(self,body,*a,**kw):
        text=str(body)
        if self.stage==5 and text.startswith('Recommended for submission'):
            return heading_group(self.ui,'📋 Optional Publisher Submission Checklist',text)
        if self.stage==6 and 'Preview uses export typography' in text:return
        if self.stage==4 and ('Preview uses export typography' in text):
            return self.ui.markdown('<p class="wbs-edu-centered">'+escape(text)+'</p>',unsafe_allow_html=True)
        if self.stage==2 and text.startswith('Choice targets are unit numbers'):return
        if text.startswith('Selected Page Size:'):
            return self.ui.caption(text)
        if text.startswith('Story-Adaptive uses saved storyline'):
            return self.ui.caption(text)
        return self.ui.caption(body,*a,**kw)
    def markdown(self,value,*a,**kw):
        report=self.session_state.get('project_integrity_report')
        if self.stage==4 and report and str(value)==str(report):
            from core.integrity_review import status
            result=status(report)
            (self.ui.success if result=='PASS' else self.ui.warning)('**Project Integrity Review: '+result+'**')
            return self.ui.markdown(self.context['render_project_integrity_report_html'](report),unsafe_allow_html=True)
        return self.ui.markdown(value,*a,**kw)
    def button(self,label,*a,**kw):
        if self.stage==4 and kw.get('key')=='edu_accept':
            from core.save_continue import clean
            blocked=not clean(self.context,'editorial_review')
            kw['disabled']=bool(kw.get('disabled') or blocked)
            return bool(self.ui.button(label,*a,**kw) and not blocked)
        if str(label)=='Continue to Next Stage →' and self.stage==4:label='Continue to Publisher & Market Readiness'
        return self.ui.button(label,*a,**kw)


def assessment_footer(context):
    from core.save_continue import continuation_ready,continue_stage
    st=context['st'];columns=st.columns([1.5,.65,1.7])
    with columns[1]:clicked=st.button('SAVE',key='wbs_edu_assessment_save',type='primary',use_container_width=True,disabled=bool(st.session_state.get('demo_mode')))
    if clicked:
        callback=context.get('_wbs_edu_assessment_save')
        if callback is None:st.warning('Load the verified publisher assessment page before saving.')
        elif callback():st.rerun()
    with columns[2]:go=st.button('Continue To Final Manuscript',key='wbs_edu_assessment_continue',use_container_width=True,disabled=not(continuation_ready(context,'publisher_assessment')))
    if go:continue_stage(context,'publisher_assessment')


def workflow_name(name,state):
    return 'final_manuscript' if name=='editorial_review' and state.get('export_view') else name


def run(name,namespace,*,visual_renderer=None):
    name=workflow_name(name,namespace['st'].session_state);stage=STAGES.get(name)
    from core.workflow_runtime import execute_format_workflow,format_context,get_workflow
    if not stage or namespace['st'].session_state.get('show_saved_version_manager'):
        return execute_format_workflow('childrens_interactive_educational',name,namespace)
    ui=namespace['st'];ui.markdown('<style>'+STYLE.replace('<style>','').replace('</style>','').replace('\n',' ')+'</style>',unsafe_allow_html=True)
    ui.markdown('<span class="wbs-education-master wbs-education-master-'+str(stage)+'" style="display:none"></span>',unsafe_allow_html=True)
    if stage==1:return execute_format_workflow('childrens_interactive_educational',name,namespace)
    if visual_renderer is not None and not ui.session_state.get('_reference_story_preview'):
        raise PermissionError('A fictional layout renderer is available only in the read-only reference viewer')
    from core.shared_presentation import render as shared_style
    from core.format_presentation import render_style
    shared_style(ui);render_style(ui)
    context=format_context('childrens_interactive_educational',namespace)
    from core.save_continue import prepare,render as footer,ScreenComplete
    toolbar=prepare(context,name);context['_edu_stage']=stage;context['_wbs_rendered_workflow']=name
    context['st']=PageUI(context['st'],stage,context)
    from core.structure_ui import project_header
    from formats.short_story.stage_banner import render as banner
    from quill.modular_context import prepare as quill_context
    stopped=False
    with ui.container(key='wbs_format_visual_surface',border=False):
        project_header(context);quill_context(context['st'].session_state,context.get('_wbs_display_revision'))
        banner(context['st'],stage)
        project_title(context,wide=stage in (3,4))
        try:(visual_renderer or get_workflow('childrens_interactive_educational',name))(context)
        except ScreenComplete:stopped=True
    if stage!=6 and toolbar:
        with ui.container(key='wbs_format_visual_toolbar',border=False):
            if stage==5:
                with ui.container(key='wbs_save_continue_footer',gap='small'):assessment_footer(context)
            else:footer(context,toolbar)
    if stopped:ui.stop()


from .master_style import STYLE
