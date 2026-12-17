"""Audiobook-only six-stage presentation using the approved Short Story master.

All writing, structure, integrity, assessment and production actions delegate to
existing services. This module performs no action merely by opening a stage.
"""
from contextlib import nullcontext
from importlib import import_module
from html import escape
import re

STAGES={'concept_development':1,'plot_architecture':2,'scene_scripting':3,
        'editorial_review':4,'publisher_assessment':5,'final_manuscript':6}


def heading_group(st,title,note,*,class_name=''):
    if title in ('Complete Manuscript — Review & Correct','📋 Optional Publisher Submission Checklist'):note=''
    st.markdown('<div class="wbs-audio-heading-group '+escape(class_name)+'"><div class="wbs-audio-heading">'+escape(title)+'</div><div class="wbs-audio-note">'+escape(note)+'</div></div>',unsafe_allow_html=True)


def project_title(context,full_width=False):
    st=context['st'];state=st.session_state
    revision=context.get('_wbs_display_revision')
    if revision is None:revision=state.get('current_version_number')
    label=str(revision or 'Revision unverified')
    if revision is not None and not label.startswith('V-'):label='V-'+label
    caption='Audiobook / Project Title/Revision' if context['_audio_stage'] in (2,3) else 'Project Title/Revision'
    st.markdown('<p class="wbs-audio-project-label">'+caption+'</p><div class="wbs-audio-project-title'+(' wbs-audio-project-wide' if full_width else '')+'">'+escape(str(state.get('project_title') or 'Untitled Project'))+' — '+escape(label)+'</div>',unsafe_allow_html=True)


class PageUI:
    """Presentation adapter only: underlying action/disabled contracts remain intact."""
    def __init__(self,ui,stage):self.ui=ui;self.stage=stage;self.group=None;self.phase=None
    def __getattr__(self,name):return getattr(self.ui,name)
    @property
    def session_state(self):return self.ui.session_state
    def finish(self):
        if self.group is not None:self.group.__exit__(None,None,None);self.group=None
    def section(self,name):
        if self.phase==name:return
        self.finish();self.phase=name;self.group=self.ui.container(key='wbs_audiobook_'+name,border=False);self.group.__enter__()
    def selectbox(self,label,*a,**kw):
        if self.stage==5 and label=='Saved assessment reports':self.section('assessment_section')
        return self.ui.selectbox(label,*a,**kw)
    def info(self,body,*a,**kw):
        if self.stage==5:
            return self.ui.markdown('<p class="wbs-audio-essential-note">'+escape(str(body))+'</p>',unsafe_allow_html=True)
        return self.ui.info(body,*a,**kw)
    def header(self,body,*a,**kw):
        if re.match(r'^\W*(?:(?:Step|Stage)\s+)?[1-6][.:\s]',str(body),re.I):return
        return self.ui.header(body,*a,**kw)
    def subheader(self,body,*a,**kw):
        if self.stage==5 and str(body)=='📋 Optional Publisher Submission Checklist':
            self.section('checklist_section');return
        return self.ui.subheader(body,*a,**kw)
    def caption(self,body,*a,**kw):
        text=str(body)
        if self.stage==6 and 'Preview uses export typography' in text:return
        if self.stage==5 and text.startswith('Recommended for submission'):
            return heading_group(self.ui,'📋 Optional Publisher Submission Checklist',text)
        if self.stage==4 and ('Preview uses export typography' in text or 'Structure checks use' in text):
            return self.ui.markdown('<p class="wbs-audio-centered">'+escape(text)+'</p>',unsafe_allow_html=True)
        return self.ui.caption(body,*a,**kw)
    def button(self,label,*a,**kw):
        if self.stage==3 and str(kw.get('key') or '').endswith('_open_legacy'):return False
        if str(label)=='Continue to Next Stage →' and self.stage==4:label='Continue to Publisher & Market Readiness'
        return self.ui.button(label,*a,**kw)


def stage3(context):
    st=context['st'];state=st.session_state
    from core.structure_ui import widget_key
    accepted=state.pop(widget_key(state,'accepted_rewrite'),None)
    if accepted:
        number,text=accepted
        buffers=dict(state.get(widget_key(state,'text_buffers')) or {})
        buffers[int(number)]=text
        state[widget_key(state,'text_buffers')]=buffers
        state[widget_key(state,'text_'+str(number))]=text
    st.subheader('Narration Scripting — Chapters & Narration Sections')
    # Keep the complete native organization editor available, including stable
    # IDs, chapter grouping, cue fields, manual editing and approved-plan saves.
    with st.expander('Narration organization and manual text editing',expanded=False):
        from core.structure_ui import _editor
        _editor(context)
    if not st.session_state.get('plot_outline'):
        st.info('Prepare the narration outline from the selected path before using the rewrite controls. This action uses the existing writing engine.')
        if not st.button('Prepare Narration Outline',key='wbs_audiobook_prepare_outline',use_container_width=True):return
    native={**context,'render_project_title_banner':lambda *a,**kw:None}
    return import_module('formats.audiobook.scene_scripting').render(native)


def stage5(context):
    from core.publisher_assessment import render_stage5
    st=context['st'];state=st.session_state
    from core.stage_navigation import publisher_review_access
    if not publisher_review_access(context):
        from core.publisher_controls import warning
        warning(st,'Load a saved project revision before reviewing Publisher Assessment history.');return
    render_stage5(st,supabase=context['supabase'],backend=state.get('backend'),
        project_id=context['get_active_project_id'](),user_id=context['get_current_user_id'](),
        title=context['get_project_title'](),revision_id=state.get('_wbs_active_saved_session_row_id'),
        format_id='audiobook',format_name='Audiobook',approval_check=context['wbs_editorial_ready_for_assessment'],
        show_banner=False,show_revision_caption=False,
        on_save_ready=lambda callback:context.__setitem__('_audio_assessment_save',callback))


def stage6(context):
    st=context['st'];state=st.session_state
    from core.publication_layout import render_preview,build_docx,anchors
    from core.image_placement import controls,settings,allowed
    from core.publication_choices import controls as publication_controls
    with st.expander('Manuscript layout settings',expanded=False):
        publication_controls(context)
        if allowed(state):controls(context,anchors(state))
    from core.word_count import working_content
    working=working_content(context,'final_manuscript')
    st.markdown('<p class="wbs-audio-centered wbs-audio-working-count">Working Manuscript Word Count: '+str(working.words)+' · includes unsaved edits</p>',unsafe_allow_html=True)
    from core.saved_scene_state import saved_snapshot_for_session
    saved=saved_snapshot_for_session(state)
    if not str(saved.get('current_draft_output') or '').strip():
        st.warning('Load the exact saved manuscript before opening Final Manuscript.');return
    render_preview(st,saved)
    if not context['wbs_editorial_ready_for_assessment']():
        st.warning('Approve the exact saved manuscript and Integrity Report in Stage 4 before downloading.');return
    if state.get('demo_mode'):st.info('Downloads require the full Writer Edition.');return
    if allowed(state) and settings(state)!=settings(saved):
        st.warning('Save the adjusted image layout before downloading.');return
    from core.text import safe_download_stem
    stem=safe_download_stem(state.get('project_title') or 'manuscript')
    text=saved.get('current_draft_output') or ''
    from core.manuscript_structure import configured,export_text
    if configured(saved):text=export_text(saved)
    from core.final_downloads import render as downloads,optional_pdf
    blob=build_docx(saved)
    downloads(st,blob,text,stem)
    optional_pdf(st,blob,stem,'publication_image')
    # Optional Theatre generation/editing is hidden. Existing approved saved
    # production scripts remain downloadable, with their narration/cues intact.
    production=str(saved.get('audiobook_production_script') or '')
    signature=str(saved.get('audiobook_production_source_signature') or '')
    if production.strip() and signature==context['get_text_signature'](saved.get('current_draft_output') or ''):
        payload=context['build_audiobook_production_docx_bytes'](str(saved.get('project_title') or 'manuscript'),production)
        with st.container(key='wbs_audiobook_saved_production_download',horizontal=True,horizontal_alignment='center'):
            st.download_button('Download Saved Audiobook Production Script (.docx)',data=payload,file_name=stem+'_audiobook_theatre_production_script.docx',mime='application/vnd.openxmlformats-officedocument.wordprocessingml.document',key='audiobook_saved_production_docx')


def assessment_footer(context):
    from core.save_continue import continuation_ready,continue_stage
    st=context['st'];cols=st.columns([1.5,.65,1.7])
    with cols[1]:clicked=st.button('SAVE',key='wbs_audiobook_assessment_save',type='primary',use_container_width=True,disabled=bool(st.session_state.get('demo_mode')))
    if clicked:
        save=context.get('_audio_assessment_save')
        if save is None:st.warning('Load the verified publisher assessment before saving.')
        elif save():st.rerun()
    with cols[2]:go=st.button('Continue To Final Manuscript',key='wbs_audiobook_assessment_continue',use_container_width=True,disabled=not continuation_ready(context,'publisher_assessment'))
    if go:continue_stage(context,'publisher_assessment')


def workflow_name(name,state):
    return 'final_manuscript' if name=='editorial_review' and state.get('export_view') else name


def run(name,namespace):
    name=workflow_name(name,namespace['st'].session_state)
    from core.workflow_runtime import execute_format_workflow,format_context
    stage=STAGES.get(name)
    if not stage or namespace['st'].session_state.get('show_saved_version_manager'):
        return execute_format_workflow('audiobook',name,namespace)
    ui=namespace['st'];ui.markdown(STYLE,unsafe_allow_html=True)
    ui.markdown('<span class="wbs-audiobook-master wbs-audiobook-master-'+str(stage)+'" style="display:none"></span>',unsafe_allow_html=True)
    # Concept and Plot retain their complete existing form renderers.
    if stage in (1,2):
        try:return execute_format_workflow('audiobook',name,namespace)
        finally:
            from core.format_services import coach
            coach(format_context('audiobook',namespace))
    from core.shared_presentation import render as shared_style
    from core.format_presentation import render_style
    shared_style(ui);render_style(ui)
    context=format_context('audiobook',namespace)
    from core.save_continue import prepare,render as footer,ScreenComplete
    toolbar=prepare(context,name)
    context['st']=PageUI(context['st'],stage);context['_audio_stage']=stage
    context['_wbs_rendered_workflow']=name
    from core.structure_ui import project_header
    from quill.modular_context import prepare as prepare_quill
    from formats.short_story.stage_banner import render as banner
    stopped=False
    with ui.container(key='wbs_format_visual_surface',border=False):
        with ui.container(key='wbs_audiobook_stage_surface',border=False):
            # Read identity exactly as the standard runtime does. Its duplicate
            # line is hidden by this format's stylesheet.
            project_header(context);prepare_quill(context['st'].session_state,context.get('_wbs_display_revision'))
            main=ui.container(key='wbs_audiobook_main',border=False)
            with main:
                banner(context['st'],stage)
                if stage!=4:project_title(context,full_width=stage==3)
                try:
                    if stage==3:stage3(context)
                    elif stage==4:
                        from .editorial_layout import render
                        render(context)
                    elif stage==5:stage5(context)
                    else:stage6(context)
                except ScreenComplete:stopped=True
                finally:context['st'].finish()
            from core.format_services import coach
            coach(context)
    if toolbar:
        with main:
            with ui.container(key='wbs_format_visual_toolbar',border=False):
                if stage==5:
                    with ui.container(key='wbs_save_continue_footer',gap='small'):assessment_footer(context)
                else:footer(context,toolbar)
    if stopped:ui.stop()


STYLE="""<style>
/* Every selector is activated by the Audiobook-owned stage marker. */
body:has(.wbs-audiobook-master) .wbs-stage-project-identity,
body:has(.wbs-audiobook-master) [data-testid="stElementContainer"]:has(.wbs-stage-project-identity) {display:none!important;}
body:has(.wbs-audiobook-master) .st-key-wbs_format_visual_surface {background:#F0EBE3!important;color:#000!important;border-radius:14px;padding:18px!important;}
body:has(.wbs-audiobook-master) .st-key-wbs_format_visual_surface :is(p,label,span,small,em,strong):not(.wbs-format-publication-page *):not([data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {color:#000!important;}
body:has(.wbs-audiobook-master) .st-key-wbs_format_visual_surface :is(h2,h3,h4,h5):not([data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {
 background:#1B3658!important;color:#FFF!important;-webkit-text-fill-color:#FFF!important;font-weight:700!important;border-radius:5px;padding:10px 12px!important;font-size:1.4rem!important;line-height:1.3!important;
}
body:has(.wbs-audiobook-master) .st-key-wbs_format_visual_surface :is(h2,h3,h4,h5) * {color:#FFF!important;-webkit-text-fill-color:#FFF!important;}
body:has(.wbs-audiobook-master) .st-key-wbs_format_visual_surface :is(input:not([type="checkbox"]):not([type="radio"]),textarea,[data-baseweb="select"] > div):not([data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {background:#71685D!important;color:#FFF!important;-webkit-text-fill-color:#FFF!important;opacity:1!important;}
body:has(.wbs-audiobook-master) .st-key-wbs_format_visual_surface [data-testid="stCaptionContainer"] {color:#000!important;}
body:has(.wbs-audiobook-master) .st-key-wbs_format_visual_surface [data-testid="stCaptionContainer"] * {color:#000!important;-webkit-text-fill-color:#000!important;}
body:has(.wbs-audiobook-master) .st-key-wbs_audiobook_starting_point {background:#E3DACA!important;border:1px solid #A79D8C!important;border-radius:12px!important;padding:14px 16px!important;margin-top:16px!important;}
body:has(.wbs-audiobook-master) .st-key-wbs_format_visual_surface [data-testid="stRadio"] label :is(p,span):not([data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {font-weight:700!important;}
body:has(.wbs-audiobook-master) .wbs-audio-project-label {font-weight:700;margin:1rem 0;}
body:has(.wbs-audiobook-master) .wbs-audio-project-title {display:inline-block;background:#71685D;color:#FFF!important;-webkit-text-fill-color:#FFF!important;border-radius:6px;padding:10px 14px;margin-bottom:1rem;max-width:100%;box-sizing:border-box;}
body:has(.wbs-audiobook-master) .wbs-audio-project-wide {display:block;width:100%;}
body:has(.wbs-audiobook-master) .wbs-audio-heading-group {display:flex;flex-direction:column;gap:0;margin:1rem 0;overflow:hidden;border-radius:5px;}
body:has(.wbs-audiobook-master) .wbs-audio-heading {background:#1B3658;color:#FFF!important;-webkit-text-fill-color:#FFF!important;font-size:1.4rem;font-weight:700;padding:12px;line-height:1.3;}
body:has(.wbs-audiobook-master) .wbs-audio-note {background:#D9EAF7;color:#000!important;-webkit-text-fill-color:#000!important;padding:9px 12px;line-height:1.35;}
body:has(.wbs-audiobook-master) .wbs-audio-centered {text-align:center!important;color:#000!important;-webkit-text-fill-color:#000!important;font-size:.875rem;margin:.75rem 0;}
body:has(.wbs-audiobook-master) .wbs-title-caption {color:#000!important;font-weight:700!important;}
body:has(.wbs-audiobook-master) .wbs-title-value {background:#71685D!important;color:#FFF!important;-webkit-text-fill-color:#FFF!important;}
body:has(.wbs-audiobook-master) .st-key-wbs_save_continue_footer {background:#F0EBE3!important;padding:8px 18px!important;border-radius:12px;}
body:has(.wbs-audiobook-master) .st-key-wbs_save_continue_footer [data-testid="stElementContainer"]:has([data-testid="stCaptionContainer"]) {display:none!important;}
body:has(.wbs-audiobook-master) .st-key-wbs_save_continue_footer [data-testid="stHorizontalBlock"] {justify-content:center!important;gap:16px!important;}
body:has(.wbs-audiobook-master) .st-key-wbs_save_continue_footer [data-testid="stColumn"]:first-child {display:none!important;}
body:has(.wbs-audiobook-master) .st-key-wbs_save_continue_footer [data-testid="stColumn"]:nth-child(2) {flex:0 1 172px!important;width:172px!important;min-width:0!important;}
body:has(.wbs-audiobook-master) .st-key-wbs_save_continue_footer [data-testid="stColumn"]:nth-child(3) {flex:0 1 465px!important;width:465px!important;min-width:0!important;}
body:has(.wbs-audiobook-master) .st-key-wbs_save_continue_footer button {width:100%!important;background:#71685D!important;color:#FFF!important;}
body:has(.wbs-audiobook-master) .st-key-wbs_save_continue_footer button[kind="primary"] {background:#C84242!important;border-color:#C84242!important;}
body:has(.wbs-audiobook-master) .st-key-wbs_save_continue_footer button * {color:#FFF!important;-webkit-text-fill-color:#FFF!important;}
body:has(.wbs-audiobook-master-4) .wbs-format-publication-page {width:100%!important;max-width:100%!important;padding:48px 5%!important;box-sizing:border-box;}
body:has(.wbs-audiobook-master-4) .wbs-format-publication-page p {font-size:18px!important;line-height:1.7!important;}
body:has(.wbs-audiobook-master) .wbs-format-publication-page,body:has(.wbs-audiobook-master) .wbs-format-publication-page * {background-color:#FFF;color:#000!important;-webkit-text-fill-color:#000!important;}
body:has(.wbs-audiobook-master) .st-key-wbs_audiobook_final_downloads {display:flex!important;flex-direction:row!important;justify-content:center!important;align-items:center!important;width:100%!important;gap:16px!important;flex-wrap:wrap;}
body:has(.wbs-audiobook-master) .st-key-wbs_audiobook_final_downloads > [data-testid="stElementContainer"] {width:fit-content!important;flex:0 0 auto!important;}
body:has(.wbs-audiobook-master) .st-key-wbs_format_visual_surface [data-testid="stCheckbox"] label {position:relative!important;opacity:1!important;}
body:has(.wbs-audiobook-master) .st-key-wbs_format_visual_surface [data-testid="stCheckbox"] input[type="checkbox"] {appearance:none!important;position:absolute!important;left:0!important;top:50%!important;transform:translateY(-50%)!important;width:18px!important;height:18px!important;opacity:1!important;border:2px solid #000!important;border-radius:0!important;background:#FFF!important;z-index:5!important;clip:auto!important;clip-path:none!important;}
body:has(.wbs-audiobook-master) .st-key-wbs_format_visual_surface [data-testid="stCheckbox"] input:checked {background:#FFF url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M3 8l3 3 7-7' fill='none' stroke='black' stroke-width='2'/%3E%3C/svg%3E") center/14px no-repeat!important;}
</style>"""

STYLE += """<style>
body:has(.wbs-audiobook-master-1) .st-key-wbs_format_visual_surface :is(h2,h3,h4):not([data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {font-size:1.15rem!important;}
body:has(.wbs-audiobook-master-2) .st-key-wbs_format_visual_surface [class*="wbs_format_plot_card_"] h3 {font-size:1.15rem!important;}
body:has(.wbs-audiobook-master-3) .st-key-wbs_format_visual_surface [data-testid="stElementContainer"]:has(hr) {display:none!important;}
body:has(.wbs-audiobook-master-4) .st-key-wbs_format_visual_surface .wbs-audio-heading-group,
body:has(.wbs-audiobook-master-5) .st-key-wbs_format_visual_surface .wbs-audio-heading-group {margin-top:1rem!important;margin-bottom:1rem!important;}
body:has(.wbs-audiobook-master-4) .st-key-wbs_format_visual_surface .wbs-integrity-report,
body:has(.wbs-audiobook-master-4) .st-key-wbs_format_visual_surface .wbs-integrity-report * {background:transparent!important;color:#000!important;-webkit-text-fill-color:#000!important;}
body:has(.wbs-audiobook-master-6) .wbs-format-publication-page {margin-left:auto!important;margin-right:auto!important;}
</style>"""

STYLE += """<style>
body:has(.wbs-audiobook-master) :is(.st-key-wbs_audiobook_rewrite_options,.st-key-wbs_audiobook_direct_instructions) {border:1px solid #A79D8C!important;border-radius:8px!important;padding:12px!important;background:#F0EBE3!important;}
body:has(.wbs-audiobook-master-4) .st-key-wbs_format_visual_surface [data-testid="stMarkdownContainer"] > div:has(> .wbs-format-publication-page) {width:100%!important;max-width:100%!important;margin-inline:auto!important;}
body:has(.wbs-audiobook-master-6) .st-key-wbs_format_visual_surface [data-testid="stMarkdownContainer"] > div:has(> .wbs-format-publication-page) {margin-left:auto!important;margin-right:auto!important;}
</style>"""

STYLE += """<style>
/* Explicit foregrounds override broad native/read-only form text rules. */
body:has(.wbs-audiobook-master) .st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface :is(button,summary,[data-baseweb="select"] > div):not([data-testid="stColumn"]:has(.wbs-quill-v18-marker) *),
body:has(.wbs-audiobook-master) .st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface :is(button,summary,[data-baseweb="select"] > div) *:not([data-testid="stColumn"]:has(.wbs-quill-v18-marker) *),
body:has(.wbs-audiobook-master) .st-key-wbs_format_visual_toolbar.st-key-wbs_format_visual_toolbar.st-key-wbs_format_visual_toolbar :is(button,button *) {
 color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;opacity:1!important;
}
body:has(.wbs-audiobook-master) .st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface summary svg {color:#FFFFFF!important;fill:#FFFFFF!important;}
body:has(.wbs-audiobook-master-6) .st-key-wbs_format_visual_surface .wbs-audio-working-count {font-weight:700!important;}
body:has(.wbs-audiobook-master-3) .st-key-wbs_format_visual_surface .wbs-audio-heading-group {margin-block:0 .5rem!important;}
</style>"""

STYLE += """<style>
body:has(.wbs-audiobook-master-6) .st-key-wbs_format_visual_surface .wbs-audio-production-heading {margin:0 0 .5rem!important;}
body:has(.wbs-audiobook-master-6) .st-key-wbs_format_visual_surface [data-testid="stExpander"]:has(.wbs-audio-production-heading) [data-testid="stExpanderDetails"] {padding-top:8px!important;}
</style>"""
