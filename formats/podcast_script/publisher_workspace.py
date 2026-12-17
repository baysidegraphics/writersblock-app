"""Podcast Stage 5: existing assessment artifacts, explicit review then SAVE."""
from html import escape
import hashlib,json
from core.text import get_text_signature
from core.publisher_metadata import assessment_metadata
FMT='podcast_script'
class Notes:
    def __init__(self,ui):self.ui=ui
    def __getattr__(self,name):return getattr(self.ui,name)
    def info(self,body,*args,**kwargs):
        return self.ui.markdown('<p class="wbs-podcast-essential-note">'+escape(str(body))+'</p>',unsafe_allow_html=True)
    def markdown(self,body,*args,**kwargs):
        for before,after in [('Amazon Categories, Keywords & Positioning to Research','Distribution Categories, Keywords & Positioning to Research'),('Audiobook Readiness','Recording and Production Readiness')]:body=str(body).replace(before,after)
        return self.ui.markdown(body,*args,**kwargs)
    def caption(self,body,*args,**kwargs):
        if str(body).startswith(('Recommended for submission','Podcast Script · Optional assessment','Working Manuscript Word Count')):return None
        return self.ui.caption(body,*args,**kwargs)

def identity(context):
    state=context['st'].session_state
    return dict(project_id=context['get_active_project_id'](),user_id=context['get_current_user_id'](),revision_id=state.get('_wbs_active_saved_session_row_id'),format_id=FMT)
def scope(context,source):
    i=identity(context)
    return '_podcast_publisher_pending_'+hashlib.sha256(json.dumps([i,source,assessment_metadata(context['st'].session_state,FMT)],sort_keys=True).encode()).hexdigest()
def generate(context,source):
    from core.publisher_evaluation_service import prepare_structured_assessment
    from core.publisher_metadata import assessment_metadata
    state=context['st'].session_state;i=identity(context)
    if state.get('demo_mode') or not state.get('wbs_stage5_consent_'+FMT+'_'+str(i['revision_id'])):
        raise PermissionError('Paid-API consent is required before generating an assessment.')
    document=prepare_structured_assessment(context['supabase'],state.get('backend'),**i,
        format_name=FMT,title=context['get_project_title'](),expected_source=source,
        approval_check=context['wbs_editorial_ready_for_assessment'],
        expected_metadata=assessment_metadata(state,FMT))
    state[scope(context,source)]=document
    return document


def save_pending(context,source):
    from core.publisher_evaluation_service import save_structured_assessment,current_methodology_history,verify_existing_assessment
    from core.publisher_metadata import assessment_metadata
    state=context['st'].session_state;i=identity(context);metadata=assessment_metadata(state,FMT)
    pending=state.get(scope(context,source))
    if not pending:
        if verify_existing_assessment(context['supabase'],**i,expected_source=source,approval_check=context['wbs_editorial_ready_for_assessment'],expected_metadata=metadata):return True
        raise ValueError('Generate and review the assessment before SAVE, or use Skip Optional Assessment.')
    save_structured_assessment(context['supabase'],pending,**i,expected_source=source,
        approval_check=context['wbs_editorial_ready_for_assessment'],expected_metadata=metadata)
    state.pop(scope(context,source),None)
    context['st'].success('Publisher assessment saved for this revision.');return True


def content(context):
    st=context['st'];state=st.session_state
    from core.stage_navigation import publisher_review_access
    if not publisher_review_access(context):
        from core.publisher_controls import warning
        warning(st,'Load a saved project revision before reviewing Publisher Assessment history.');return None
    try:
        from core.publisher_assessment import read_saved_revision
        from core.publisher_history import report_history,render_history
        from core.publisher_evaluation import planned_api_calls
        from core.publisher_presentation import render_publisher_submission_checklist,show_report
        _,_,source=read_saved_revision(context['supabase'],**identity(context))
        if source!=state.get('current_draft_output'):raise ValueError('The open manuscript differs from its saved revision. Save or reload before assessment.')
        state['_wbs_stage5_passport']=(str(identity(context)['project_id']),str(identity(context)['revision_id']),get_text_signature(source))
        from core.publisher_metadata import assessment_metadata
        from core.publisher_evaluation_service import current_methodology_history
        metadata=assessment_metadata(state,FMT)
        history=report_history(context['supabase'],source=source,metadata=metadata,**identity(context))
        current_history=current_methodology_history(context['supabase'],source=source,metadata=metadata,**identity(context))
        with st.container(key='wbs_podcast_assessment_section',border=False):
            from core.publisher_controls import run_controls
            requested=run_controls(st,source=source,approved=bool(context['wbs_editorial_ready_for_assessment']()),current_history=current_history,
                consent_key='wbs_stage5_consent_'+FMT+'_'+str(identity(context)['revision_id']),button_key='wbs_publisher_assess_'+FMT+'_'+str(identity(context)['revision_id']))
            render_history(Notes(st),history,title=context['get_project_title'](),revision_id=identity(context)['revision_id'],format_id=FMT)
        with st.container(key='wbs_podcast_checklist_section',border=False):
            render_publisher_submission_checklist(Notes(st),project_id=identity(context)['project_id'],format_id=FMT,format_name='Podcast Script')
            if requested:generate(context,source)
        pending=state.get(scope(context,source))
        if pending:show_report(Notes(st),report_document=pending,title=context['get_project_title']())
        if st.button('Skip Optional Assessment — Final Manuscript',key='wbs_skip_optional_assessment',use_container_width=True):
            from core.stage_navigation import after_approval
            after_approval(context,5)
        return source
    except Exception as exc:st.warning(str(exc));return None


def run(namespace):
    from core.workflow_runtime import format_context
    context=format_context(FMT,namespace);st=context['st'];s=st.session_state
    if s.get('show_saved_version_manager'):
        from core.saved_version_manager import render
        return render(context)
    from core.shared_presentation import render as shared
    from core.format_presentation import render_style
    from core.structure_ui import project_header
    from .scene_workspace import CSS
    from .review_workspace import CHECKBOX_CSS
    shared(st);render_style(st)
    from .presentation import install
    install(st)
    project_header(context,show=False)
    from quill.modular_context import prepare
    prepare(s,context.get('_wbs_display_revision'))
    with st.container(key='wbs_format_visual_surface',border=False):
        main,quill=st.columns([2.65,1.15],gap='large')
        with main,st.container(key='wbs_podcast_stage5'):
            from .presentation import banner,title
            banner(st,5)
            title(context)
            with st.container(key='wbs_podcast_publisher_panel',border=False):source=content(context)
            from core.save_continue import clean,requirements,continue_stage
            with st.container(key='wbs_podcast_navigation',border=True):
                with st.container(key='wbs_podcast_nav_row',horizontal=True,gap='small'):
                    clicked=st.button('SAVE',type='primary',key='podcast_stage5_save')
                    go=st.button('Continue to Next Stage',key='podcast_stage5_continue',disabled=not(clean(context,'publisher_assessment') and requirements(context,'publisher_assessment')))
                if clicked:
                    try:
                        if source and save_pending(context,source):st.rerun()
                    except (ValueError,RuntimeError,PermissionError) as exc:st.warning(str(exc))
                if go:continue_stage(context,'publisher_assessment')
        with quill:
            from .presentation import coach
            coach(context)

EXTRA_CSS=''
