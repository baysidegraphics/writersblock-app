"""Children’s Picture Book presentation; learning, safety and export services retained."""
from html import escape
from importlib import import_module
import re

STAGES={'concept_development':1,'plot_architecture':2,'scene_scripting':3,'editorial_review':4,'publisher_assessment':5,'final_manuscript':6}


def heading_group(st,title,note):
    st.markdown('<div class="wbs-picture-heading-group"><div class="wbs-picture-heading">'+escape(title)+'</div><div class="wbs-picture-note">'+escape(note)+'</div></div>',unsafe_allow_html=True)


def project_title(context,wide=False):
    st=context['st'];revision=context.get('_wbs_display_revision')
    label='V-'+str(revision) if revision is not None else 'Revision unverified'
    caption='Children’s Picture Book — Project Title/Revision' if context['_picture_stage'] in (2,3) else 'Current Project Title/Version' if context['_picture_stage']==4 else 'Project Title/Revision'
    st.markdown('<p class="wbs-picture-project-label">'+caption+'</p><div class="wbs-picture-project-title'+(' wbs-picture-project-wide' if wide else '')+'">'+escape(str(st.session_state.get('project_title') or 'Untitled Project'))+' — '+escape(label)+'</div>',unsafe_allow_html=True)


class PageUI:
    def __init__(self,ui,stage,context):self.ui=ui;self.stage=stage;self.context=context;self.group=None;self.phase=None
    def finish(self):
        if self.group is not None:self.group.__exit__(None,None,None);self.group=None
    def section(self,name):
        if self.phase==name:return
        self.finish();self.phase=name;self.group=self.ui.container(key='wbs_picture_'+name,border=False);self.group.__enter__()
    def selectbox(self,label,*a,**kw):
        if self.stage==5 and label=='Saved assessment reports':self.section('assessment_section')
        return self.ui.selectbox(label,*a,**kw)
    def info(self,body,*a,**kw):
        if self.stage==5:return self.ui.markdown('<p class="wbs-picture-essential-note">'+escape(str(body))+'</p>',unsafe_allow_html=True)
        return self.ui.info(body,*a,**kw)
    def __getattr__(self,name):return getattr(self.ui,name)
    @property
    def session_state(self):return self.ui.session_state
    def header(self,body,*a,**kw):
        if re.match(r'^\W*(?:(?:Step|Stage)\s+)?[1-6][.:\s]',str(body),re.I):return
        return self.ui.header(body,*a,**kw)
    def radio(self,label,options,*a,**kw):
        if str(label)=='After editorial approval and save:':kw['format_func']=lambda value: str(value).replace('â€”','—')
        return self.ui.radio(label,options,*a,**kw)
    def expander(self,label,*a,**kw):
        if self.stage==5 and str(label).startswith('Publisher Readiness — Standard Manuscript'):
            label='Publisher Readiness — Children’s Picture Book (Optional)'
        return self.ui.expander(label,*a,**kw)
    def subheader(self,body,*a,**kw):
        if self.stage==5 and str(body)=='📋 Optional Publisher Submission Checklist':self.section('checklist_section');return
        return self.ui.subheader(body,*a,**kw)
    def caption(self,body,*a,**kw):
        text=str(body)
        if self.stage==5 and text.startswith('Recommended for submission'):
            return heading_group(self.ui,'📋 Optional Publisher Submission Checklist','')
        if self.stage==6 and 'Preview uses export typography' in text:return
        if self.stage==4 and ('Preview uses export typography' in text):
            return self.ui.markdown('<p class="wbs-picture-centered">'+escape(text)+'</p>',unsafe_allow_html=True)
        if text.startswith('Author-controlled page boundaries'):
            if self.stage==4:return
            return heading_group(self.ui,'Picture Book Pagination',text)
        if text.startswith('Structure checks use every planned'):
            return heading_group(self.ui,'Editorial Review Guidance',text)
        if text.startswith('Selected Page Size:'):
            return heading_group(self.ui,'Selected Page Size',text)
        if text.startswith('Story-Adaptive uses saved storyline'):
            return heading_group(self.ui,'Illustration Arrangement Guidance',text)
        return self.ui.caption(body,*a,**kw)
    def markdown(self,value,*a,**kw):
        if self.stage in (3,4) and str(value).startswith('### Using Page Turns'):
            return heading_group(self.ui,'Using Page Turns','Type [Page Turn] directly into your story to begin the next page. Insert, move or remove markers while editing; saving remains an explicit action.')
        report=self.session_state.get('project_integrity_report')
        if self.stage==4 and report and str(value)==str(report):
            from core.integrity_review import status
            result=status(report)
            self.ui.markdown('<h3 class="wbs-picture-integrity-title" style="font-size:16px!important;font-weight:700!important;background:transparent!important;padding:0!important">Project Integrity Review: '+escape(result)+'</h3>',unsafe_allow_html=True)
            return self.ui.markdown(self.context['render_project_integrity_report_html'](report),unsafe_allow_html=True)
        return self.ui.markdown(value,*a,**kw)
    def button(self,label,*a,**kw):
        if self.stage==4 and str(label)=='Save Page Turn Locations':label='Save Manuscript Corrections'
        if str(label)=='Continue to Next Stage →' and self.stage==4:label='Continue to Publisher & Market Readiness'
        return self.ui.button(label,*a,**kw)


def assessment_footer(context):
    from core.save_continue import continuation_ready,continue_stage
    st=context['st'];columns=st.columns([1.5,.65,1.7])
    with columns[1]:clicked=st.button('SAVE',key='wbs_picture_assessment_save',type='primary',use_container_width=True,disabled=bool(st.session_state.get('demo_mode')))
    if clicked:
        callback=context.get('_wbs_picture_assessment_save')
        if callback is None:st.warning('Load the verified publisher assessment page before saving.')
        elif callback():st.rerun()
    with columns[2]:go=st.button('Continue To Final Manuscript',key='wbs_picture_assessment_continue',use_container_width=True,disabled=not(continuation_ready(context,'publisher_assessment')))
    if go:continue_stage(context,'publisher_assessment')


def workflow_name(name,state):
    return 'final_manuscript' if name=='editorial_review' and state.get('export_view') else name


def run(name,namespace,*,visual_renderer=None):
    name=workflow_name(name,namespace['st'].session_state);stage=STAGES.get(name)
    from core.workflow_runtime import execute_format_workflow,format_context,get_workflow
    if not stage or namespace['st'].session_state.get('show_saved_version_manager'):
        return execute_format_workflow('childrens_picture_book',name,namespace)
    ui=namespace['st'];ui.markdown('<style>'+STYLE.replace('<style>','').replace('</style>','').replace('\n',' ')+'</style>',unsafe_allow_html=True)
    ui.markdown('<span class="wbs-picture-master wbs-picture-master-'+str(stage)+'" style="display:none"></span>',unsafe_allow_html=True)
    if stage==1:return execute_format_workflow('childrens_picture_book',name,namespace)
    if visual_renderer is not None and not ui.session_state.get('_reference_story_preview'):
        raise PermissionError('A fictional layout renderer is available only in the read-only reference viewer')
    from core.shared_presentation import render as shared_style
    from core.format_presentation import render_style
    shared_style(ui);render_style(ui)
    context=format_context('childrens_picture_book',namespace)
    from core.save_continue import prepare,render as footer,ScreenComplete
    toolbar=prepare(context,name);context['_picture_stage']=stage;context['_wbs_rendered_workflow']=name
    context['st']=PageUI(context['st'],stage,context)
    from core.structure_ui import project_header
    from formats.short_story.stage_banner import render as banner
    from quill.modular_context import prepare as quill_context
    stopped=False
    with ui.container(key='wbs_format_visual_surface',border=False),ui.container(key='wbs_picture_main',border=False):
        project_header(context);quill_context(context['st'].session_state,context.get('_wbs_display_revision'))
        banner(context['st'],stage)
        if stage==4:context['render_project_title_banner']('step_5_script_lock')
        else:project_title(context,wide=stage==3)
        context['render_project_title_banner']=lambda *args,**kwargs:None
        try:
            if visual_renderer:visual_renderer(context)
            elif stage==3:
                from .planning_stage3 import render as planning_stage
                planning_stage(context)
                from core.format_services import coach
                coach(context)
            elif stage==4:
                from core.structure_ui import _review
                _review(context)
                from core.stage_navigation import review_destination
                review_destination(context)
            elif stage==6:
                from .page_turn_ui import final
                with ui.container(key='wbs_picture_final_section',border=False):final(context)
                from core.format_services import coach
                coach(context)
            else:get_workflow('childrens_picture_book',name)(context)
        except ScreenComplete:stopped=True
        finally:
            context['st'].finish()
            if stage in (2,5):
                from core.format_services import coach
                coach(context)
    if stage not in (3,6) and toolbar:
        with ui.container(key='wbs_format_visual_toolbar',border=False):
            if stage==5:
                with ui.container(key='wbs_save_continue_footer',gap='small'):assessment_footer(context)
            else:footer(context,toolbar)
    if stopped:ui.stop()


STYLE="""<style>
/* Children’s Picture Book only, including expanded control panels. */
body:has(.wbs-picture-master) .wbs-stage-project-identity,
body:has(.wbs-picture-master) [data-testid="stElementContainer"]:has(.wbs-stage-project-identity) {display:none!important;}
body:has(.wbs-picture-master) .st-key-wbs_format_visual_surface {background:#F0EBE3!important;color:#000!important;border-radius:14px;padding:18px!important;}
body:has(.wbs-picture-master) .st-key-wbs_format_visual_surface :is(h2,h3,h4,h5):not([data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {background:#1B3658!important;color:#FFF!important;-webkit-text-fill-color:#FFF!important;padding:10px 12px!important;border-radius:5px;font-size:1.4rem!important;font-weight:700!important;line-height:1.3!important;}
body:has(.wbs-picture-master) .st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface :is(button,summary,[data-baseweb="select"] > div):not([data-testid="stColumn"]:has(.wbs-quill-v18-marker) *),
body:has(.wbs-picture-master) .st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface :is(button,summary,[data-baseweb="select"] > div) *:not([data-testid="stColumn"]:has(.wbs-quill-v18-marker) *),
body:has(.wbs-picture-master) .st-key-wbs_format_visual_toolbar.st-key-wbs_format_visual_toolbar.st-key-wbs_format_visual_toolbar :is(button,button *) {color:#FFF!important;-webkit-text-fill-color:#FFF!important;opacity:1!important;}
body:has(.wbs-picture-master) .st-key-wbs_format_visual_surface :is(input:not([type="checkbox"]):not([type="radio"]),textarea):not([data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {background:#71685D!important;color:#FFF!important;-webkit-text-fill-color:#FFF!important;opacity:1!important;}
body:has(.wbs-picture-master) .st-key-wbs_format_visual_surface [data-testid="stCaptionContainer"],body:has(.wbs-picture-master) .st-key-wbs_format_visual_surface [data-testid="stCaptionContainer"] * {color:#000!important;-webkit-text-fill-color:#000!important;}
body:has(.wbs-picture-master) .st-key-wbs_format_visual_surface :is(h2,h3,h4,h5) * {color:#FFF!important;-webkit-text-fill-color:#FFF!important;}
body:has(.wbs-picture-master) [role="listbox"],body:has(.wbs-picture-master) [role="listbox"] [role="option"] {background:#71685D!important;color:#FFF!important;}
body:has(.wbs-picture-master) [role="listbox"] *,body:has(.wbs-picture-master) [data-baseweb="select"] [role="combobox"] {color:#FFF!important;-webkit-text-fill-color:#FFF!important;}
body:has(.wbs-picture-master) .st-key-wbs_format_visual_surface [data-testid="stDataFrame"] {--gdg-bg-cell:#71685D;--gdg-bg-cell-medium:#71685D;--gdg-bg-header:#1B3658;--gdg-text-dark:#FFFFFF;--gdg-text-medium:#FFFFFF;--gdg-text-header:#FFFFFF;--gdg-text-header-selected:#FFFFFF;border:1px solid #A79D8C;border-radius:6px;}
body:has(.wbs-picture-master) .wbs-picture-project-label {font-weight:700;margin:1rem 0;}
body:has(.wbs-picture-master) .wbs-picture-project-title {display:inline-block;background:#71685D;color:#FFF!important;-webkit-text-fill-color:#FFF!important;padding:10px 14px;border-radius:6px;margin-bottom:1rem;box-sizing:border-box;max-width:100%;}
body:has(.wbs-picture-master) .wbs-picture-project-wide {display:block;width:100%;}
body:has(.wbs-picture-master) .wbs-title-caption {font-weight:700!important;color:#000!important;}
body:has(.wbs-picture-master) .wbs-title-value {background:#71685D!important;color:#FFF!important;-webkit-text-fill-color:#FFF!important;}
body:has(.wbs-picture-master) .wbs-picture-heading-group {display:flex;flex-direction:column;gap:0;margin:1rem 0;overflow:hidden;border-radius:5px;}
body:has(.wbs-picture-master) .wbs-picture-heading {background:#1B3658;color:#FFF!important;-webkit-text-fill-color:#FFF!important;padding:12px;font-size:1.4rem;font-weight:700;line-height:1.3;}
body:has(.wbs-picture-master) .wbs-picture-note {background:#D9EAF7;color:#000!important;-webkit-text-fill-color:#000!important;padding:9px 12px;line-height:1.35;}
body:has(.wbs-picture-master) .wbs-picture-centered,body:has(.wbs-picture-master) .wbs-picture-working-count {color:#000!important;-webkit-text-fill-color:#000!important;text-align:center!important;margin:.75rem 0;}
body:has(.wbs-picture-master) .wbs-picture-working-count {font-weight:700!important;}
body:has(.wbs-picture-master) .st-key-wbs_save_continue_footer {background:#F0EBE3!important;padding:8px 18px!important;border-radius:12px;}
body:has(.wbs-picture-master) .st-key-wbs_save_continue_footer [data-testid="stElementContainer"]:has([data-testid="stCaptionContainer"]) {display:none!important;}
body:has(.wbs-picture-master) .st-key-wbs_save_continue_footer [data-testid="stHorizontalBlock"] {justify-content:center!important;gap:16px!important;}
body:has(.wbs-picture-master) .st-key-wbs_save_continue_footer [data-testid="stColumn"]:first-child {display:none!important;}
body:has(.wbs-picture-master) .st-key-wbs_save_continue_footer [data-testid="stColumn"]:nth-child(2) {flex:0 1 172px!important;width:172px!important;min-width:0!important;}
body:has(.wbs-picture-master) .st-key-wbs_save_continue_footer [data-testid="stColumn"]:nth-child(3) {flex:0 1 465px!important;width:465px!important;min-width:0!important;}
body:has(.wbs-picture-master) .st-key-wbs_save_continue_footer button {width:100%!important;background:#71685D!important;color:#FFF!important;}
body:has(.wbs-picture-master) .st-key-wbs_save_continue_footer button[kind="primary"] {background:#C84242!important;border-color:#C84242!important;}
body:has(.wbs-picture-master) .st-key-wbs_picture_final_downloads {display:flex!important;flex-direction:row!important;justify-content:center!important;align-items:center!important;width:100%!important;gap:16px!important;flex-wrap:wrap;}
body:has(.wbs-picture-master) .st-key-wbs_picture_final_downloads > [data-testid="stElementContainer"] {width:fit-content!important;flex:0 0 auto!important;}
body:has(.wbs-picture-master) .st-key-wbs_format_visual_surface [data-testid="stCheckbox"] label {position:relative!important;opacity:1!important;}
body:has(.wbs-picture-master) .st-key-wbs_format_visual_surface [data-testid="stCheckbox"] input[type="checkbox"] {appearance:none!important;position:absolute!important;left:0!important;top:50%!important;transform:translateY(-50%)!important;width:18px!important;height:18px!important;border:2px solid #000!important;border-radius:0!important;background:#FFF!important;opacity:1!important;z-index:5!important;clip:auto!important;clip-path:none!important;}
body:has(.wbs-picture-master) .st-key-wbs_format_visual_surface [data-testid="stCheckbox"] input:checked {background:#FFF url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M3 8l3 3 7-7' fill='none' stroke='black' stroke-width='2'/%3E%3C/svg%3E") center/14px no-repeat!important;}
body:has(.wbs-picture-master-4) .st-key-wbs_format_visual_surface [data-testid="stMarkdownContainer"] > div:has(> .wbs-format-publication-page) {width:100%!important;max-width:100%!important;margin-inline:auto!important;}
body:has(.wbs-picture-master-4) .wbs-format-publication-page {width:100%!important;padding:48px 5%!important;box-sizing:border-box;}
body:has(.wbs-picture-master-4) .wbs-format-publication-page p {font-size:18px!important;line-height:1.7!important;}
body:has(.wbs-picture-master) .wbs-format-publication-page,body:has(.wbs-picture-master) .wbs-format-publication-page * {color:#000!important;-webkit-text-fill-color:#000!important;}
body:has(.wbs-picture-master) .st-key-wbs_format_visual_surface [data-testid="stMarkdownContainer"] > div:has(> .wbs-format-publication-page) {margin-left:auto!important;margin-right:auto!important;}
body:has(.wbs-picture-master) .wbs-integrity-report,body:has(.wbs-picture-master) .wbs-integrity-report * {background:transparent!important;color:#000!important;-webkit-text-fill-color:#000!important;}
body:has(.wbs-picture-master-1) .st-key-wbs_format_visual_surface :is(h2,h3,h4) {font-size:1.15rem!important;}
</style>"""

STYLE += """<style>
/* The grid's own edit overlays also receive the Children’s Picture Book field colors. */
body:has(.wbs-picture-master) .st-key-wbs_format_visual_surface [data-testid="stDataFrame"] [style*="--gdg-bg-cell"] {--gdg-bg-cell:#71685D!important;--gdg-bg-cell-medium:#71685D!important;--gdg-text-dark:#FFFFFF!important;--gdg-text-medium:#FFFFFF!important;--gdg-bg-header:#1B3658!important;--gdg-text-header:#FFFFFF!important;}
body:has(.wbs-picture-master) [class*="gdg-"] :is(input,textarea,[role="option"]) {background:#71685D!important;color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;}
</style>"""

STYLE += """<style>
body:has(.wbs-picture-master-1) .st-key-wbs_center_starting_point [data-testid="stElementContainer"]:has(hr) {display:none!important;}
body:has(.wbs-picture-master-1) .st-key-wbs_center_starting_point {padding-top:14px!important;}
body:has(.wbs-picture-master-1) .st-key-wbs_center_starting_point h3 {margin-top:0!important;}
body:has(.wbs-picture-master) .st-key-wbs_format_visual_surface :is(input,textarea)::placeholder {color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;opacity:1!important;}
body:has(.wbs-picture-master) [role="listbox"] [role="option"]:hover,body:has(.wbs-picture-master) [role="listbox"] [role="option"][aria-selected="true"] {background:#1B3658!important;color:#FFFFFF!important;}
</style>"""

# Green confirmation/status boxes use black text, including nested Markdown.
STYLE += """<style>
body:has(.wbs-picture-master) [data-testid="stAlert"],
body:has(.wbs-picture-master) [data-testid="stAlert"] * {color:#000!important;-webkit-text-fill-color:#000!important;}
</style>"""

STYLE += """<style>
/* Center illustrated pages as a group beneath the manuscript count. */
body:has(.wbs-picture-master) [data-testid="stMarkdownContainer"] div:has(> .wbs-manuscript-page) {margin-left:auto!important;margin-right:auto!important;}
body:has(.wbs-picture-master) .wbs-manuscript-page,
body:has(.wbs-picture-master) .wbs-manuscript-page * {color:#000!important;-webkit-text-fill-color:#000!important;}
</style>"""

STYLE += """<style>
body:has(.wbs-picture-master) .wbs-completed-picture-page,
body:has(.wbs-picture-master) .wbs-completed-picture-page * {color:#000!important;-webkit-text-fill-color:#000!important;}
body:has(.wbs-picture-master) .st-key-wbs_picture_placement_buttons {padding:14px 0;}
body:has(.wbs-picture-master) .st-key-wbs_picture_placement_buttons button {background:#71685D!important;color:white!important;}
body:has(.wbs-picture-master) .st-key-wbs_picture_placement_buttons button[kind="primary"] {background:#C84242!important;}
</style>"""

STYLE += """<style>
body:has(.wbs-picture-master-4) .wbs-picture-project-title {width:fit-content!important;max-width:100%!important;font-size:1rem!important;padding:8px 12px!important;}
</style>"""
