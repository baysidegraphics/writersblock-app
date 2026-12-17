"""Biography/Autobiography/Memoir presentation; factual and privacy services retained."""
from html import escape
from importlib import import_module
import re

STAGES={'concept_development':1,'plot_architecture':2,'scene_scripting':3,'editorial_review':4,'publisher_assessment':5,'final_manuscript':6}


def heading_group(st,title,note):
    st.markdown('<div class="wbs-bio-heading-group"><div class="wbs-bio-heading">'+escape(title)+'</div></div>',unsafe_allow_html=True)
    if title=='Final Life-Writing Editorial Acceptance':st.caption(note)


def project_title(context,wide=False):
    st=context['st'];revision=context.get('_wbs_display_revision')
    label='V-'+str(revision) if revision is not None else 'Revision unverified'
    caption='Biography / Autobiography / Memoir — Project Title/Revision' if context['_bio_stage'] in (2,3) else 'Current Project Title/Version' if context['_bio_stage']==4 else 'Project Title/Revision'
    st.markdown('<p class="wbs-bio-project-label">'+caption+'</p><div class="wbs-bio-project-title'+(' wbs-bio-project-wide' if wide else '')+'">'+escape(str(st.session_state.get('project_title') or 'Untitled Project'))+' — '+escape(label)+'</div>',unsafe_allow_html=True)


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
            label='Publisher Readiness — Biography / Autobiography / Memoir (Optional)'
        return self.ui.expander(label,*a,**kw)
    def subheader(self,body,*a,**kw):
        if self.stage==2 and str(body)=='Author Chapter Plan':
            return heading_group(self.ui,'Author Chapter Plan','Organize the supplied life events chronologically or thematically. Approving this plan does not generate or replace manuscript text.')
        if self.stage==5 and str(body)=='📋 Optional Publisher Submission Checklist':return
        return self.ui.subheader(body,*a,**kw)
    def caption(self,body,*a,**kw):
        text=str(body)
        if self.stage==5 and text.startswith('Recommended for submission'):
            self.ui.subheader('📋 Optional Publisher Submission Checklist')
            return self.ui.caption(body,*a,**kw)
        if self.stage==6 and 'Preview uses export typography' in text:return
        if self.stage==4 and ('Preview uses export typography' in text):
            return self.ui.markdown('<p class="wbs-bio-centered">'+escape(text)+'</p>',unsafe_allow_html=True)
        if self.stage==4 and text.startswith('Local checks validate'):
            return self.ui.caption(body,*a,**kw)
        return self.ui.caption(body,*a,**kw)
    def markdown(self,value,*a,**kw):
        report=self.session_state.get('project_integrity_report')
        if self.stage==4 and report and str(value)==str(report):
            return self.ui.markdown(self.context['render_project_integrity_report_html'](report),unsafe_allow_html=True)
        return self.ui.markdown(value,*a,**kw)
    def button(self,label,*a,**kw):
        if self.stage==4 and kw.get('key')=='bio_accept':
            from core.save_continue import clean
            blocked=not clean(self.context,'editorial_review')
            kw['disabled']=bool(kw.get('disabled') or blocked)
            return bool(self.ui.button(label,*a,**kw) and not blocked)
        if str(label)=='Continue to Next Stage →' and self.stage==4:label='Continue to Publisher & Market Readiness'
        return self.ui.button(label,*a,**kw)


def manuscript_review(context):
    from .scenes import completed_blocks,manuscript
    from .state import get_data
    st=context['st'];state=st.session_state;writing=completed_blocks(state.get('scene_blocks') or {})
    heading_group(st,'Complete Manuscript — Review & Correct','Review all chapters in order. Save manuscript corrections before running Integrity and accepting this revision. Source references, recorded permissions and private research remain separate from manuscript text.')
    if not writing or manuscript(writing)!=str(state.get('current_draft_output') or ''):
        st.info('Use Chapter Writing to complete or map the saved manuscript before making chapter corrections here.');return
    chapters=get_data(state).get('chapters') or []
    titles={int(row['chapter_number']):str(row.get('title') or '') for row in chapters if str(row.get('chapter_number') or '').isdigit()}
    source=str(state['current_draft_output']).strip()
    tag=str(state.get('current_project_id') or '')+'_'+str(state.get('_wbs_active_saved_session_row_id') or '')+'_'+context['get_text_signature'](source)[:18]
    for n,text in sorted(writing.items()):
        st.subheader('Chapter '+str(n)+(' — '+titles[n] if titles.get(n) else ''))
        st.text_area('Chapter '+str(n)+' story text',value=text,key='wbs_stage4_edit_scene_'+str(n)+'_'+tag,height=max(200,min(500,140+len(text.split())//2)))
    if st.button('Save Manuscript Corrections',key='bio_manuscript_corrections',type='primary',use_container_width=True):
        from core.save_continue import save,MODES
        if save(context,'editorial_review',MODES[0]):st.rerun()
    st.markdown('<p class="wbs-bio-centered">'+str(len(source.split()))+' words · Saved chapters assembled in order · No AI regeneration</p>',unsafe_allow_html=True)


def assessment_footer(context):
    from core.save_continue import continuation_ready,continue_stage
    st=context['st'];columns=st.columns([1.5,.65,1.7])
    with columns[1]:clicked=st.button('SAVE',key='wbs_bio_assessment_save',type='primary',use_container_width=True,disabled=bool(st.session_state.get('demo_mode')))
    if clicked:
        callback=context.get('_wbs_bio_assessment_save')
        if callback is None:st.warning('Load the verified publisher assessment page before saving.')
        elif callback():st.rerun()
    with columns[2]:go=st.button('Continue To Final Manuscript',key='wbs_bio_assessment_continue',use_container_width=True,disabled=not(continuation_ready(context,'publisher_assessment')))
    if go:continue_stage(context,'publisher_assessment')


def workflow_name(name,state):
    return 'final_manuscript' if name=='editorial_review' and state.get('export_view') else name


def run(name,namespace,*,visual_renderer=None):
    name=workflow_name(name,namespace['st'].session_state);stage=STAGES.get(name)
    from core.workflow_runtime import execute_format_workflow,format_context,get_workflow
    if not stage or namespace['st'].session_state.get('show_saved_version_manager'):
        return execute_format_workflow('biography_memoir',name,namespace)
    ui=namespace['st']
    ui.markdown('<span class="wbs-biography-master wbs-biography-master-'+str(stage)+'" style="display:none"></span>',unsafe_allow_html=True)
    if stage==1:return execute_format_workflow('biography_memoir',name,namespace)
    if visual_renderer is not None and not ui.session_state.get('_reference_story_preview'):
        raise PermissionError('A fictional layout renderer is available only in the read-only reference viewer')
    from core.shared_presentation import render as shared_style
    shared_style(ui)
    context=format_context('biography_memoir',namespace)
    from core.save_continue import prepare,render as footer,ScreenComplete
    toolbar=prepare(context,name);context['_bio_stage']=stage;context['_wbs_rendered_workflow']=name
    context['st']=PageUI(context['st'],stage,context)
    from core.structure_ui import project_header
    from .presentation import banner
    from quill.modular_context import prepare as quill_context
    stopped=False
    with ui.container(key='wbs_format_visual_surface',border=False):
        project_header(context);quill_context(context['st'].session_state,context.get('_wbs_display_revision'))
        banner(context['st'],stage)
        if stage==4:
            from .presentation import rename
            rename(context)
        else:project_title(context,wide=stage==3)
        try:(visual_renderer or get_workflow('biography_memoir',name))(context)
        except ScreenComplete:stopped=True
    if stage!=6 and toolbar:
        with ui.container(key='wbs_format_visual_toolbar',border=False):
            if stage==5:
                with ui.container(key='wbs_save_continue_footer',gap='small'):assessment_footer(context)
            else:footer(context,toolbar)
    if stopped:ui.stop()

