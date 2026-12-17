"""Theatre Stage 5: existing assessment artifacts, explicit review then SAVE."""
from html import escape
import hashlib,json
from core.text import get_text_signature
from core.publisher_metadata import assessment_metadata
FMT='stage_play'
class Notes:
    def __init__(self,ui):self.ui=ui
    def __getattr__(self,name):return getattr(self.ui,name)
    def caption(self,body,*args,**kwargs):
        if str(body).startswith(('Recommended for submission','Stage Play / Theatre Script · Optional assessment','Working Manuscript Word Count')):return None
        return self.ui.caption(body,*args,**kwargs)

def identity(context):
    state=context['st'].session_state
    return dict(project_id=context['get_active_project_id'](),user_id=context['get_current_user_id'](),revision_id=state.get('_wbs_active_saved_session_row_id'),format_id=FMT)
def scope(context,source):
    i=identity(context)
    return '_theatre_publisher_pending_'+hashlib.sha256(json.dumps([i,source,assessment_metadata(context['st'].session_state,FMT)],sort_keys=True).encode()).hexdigest()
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
        with st.container(key='wbs_stage_play_assessment_section',border=False):
            from core.publisher_controls import run_controls
            requested=run_controls(st,source=source,approved=bool(context['wbs_editorial_ready_for_assessment']()),current_history=current_history,
                consent_key='wbs_stage5_consent_'+FMT+'_'+str(identity(context)['revision_id']),button_key='wbs_publisher_assess_'+FMT+'_'+str(identity(context)['revision_id']))
            render_history(Notes(st),history,title=context['get_project_title'](),revision_id=identity(context)['revision_id'],format_id=FMT)
        with st.container(key='wbs_stage_play_checklist_section',border=False):
            with st.container(key='wbs_theatre_cost_group',gap=None):
                render_publisher_submission_checklist(Notes(st),project_id=identity(context)['project_id'],format_id=FMT,format_name='Stage Play / Theatre Script')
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
    from .workspace_style import CSS
    from .review_workspace import CHECKBOX_CSS
    shared(st);render_style(st)
    st.markdown('<style>'+CSS.replace('.st-key-wbs_stage_play_workspace','.st-key-wbs_theatre_stage5').replace('wbs_stage_play_navigation','wbs_theatre_navigation').replace('wbs_stage_play_nav_row','wbs_theatre_nav_row').replace('stage_play_save_3','theatre_stage5_save').replace('stage_play_continue_3','theatre_stage5_continue').replace('theatre_stage3_','theatre_stage5_').replace('\n',' ')+CHECKBOX_CSS.replace('wbs_theatre_stage4','wbs_theatre_stage5')+EXTRA_CSS+'</style>',unsafe_allow_html=True)
    project_header(context,show=False)
    from quill.modular_context import prepare
    prepare(s,context.get('_wbs_display_revision'))
    with st.container(key='wbs_format_visual_surface',border=False):
        main,quill=st.columns([2.65,1.15],gap='large')
        with main,st.container(key='wbs_theatre_stage5'):
            from formats.short_story.stage_banner import render as banner
            banner(st,5)
            revision=context.get('_wbs_display_revision');label='V-'+str(revision) if revision is not None else 'Unsaved'
            st.markdown('<div class="wbs-stage_play-title">'+escape(str(s.get('project_title') or 'Untitled Project'))+' | '+escape(label)+'</div>',unsafe_allow_html=True)
            with st.container(key='wbs_theatre_publisher_panel',border=True):source=content(context)
        with quill:
            from core.format_services import coach
            coach(context)
    from core.save_continue import clean,requirements,continue_stage
    with st.container(key='wbs_theatre_navigation',border=True):
        with st.container(key='wbs_theatre_nav_row',horizontal=True,gap='small'):
            clicked=st.button('SAVE',type='primary',key='theatre_stage5_save')
            go=st.button('Continue to Next Stage',key='theatre_stage5_continue',disabled=not(clean(context,'publisher_assessment') and requirements(context,'publisher_assessment')))
        if clicked:
            try:
                if source and save_pending(context,source):st.rerun()
            except (ValueError,RuntimeError,PermissionError) as exc:st.warning(str(exc))
        if go:continue_stage(context,'publisher_assessment')

EXTRA_CSS="""
.st-key-wbs_theatre_publisher_panel{background:#E3DACA!important;border-color:#A79D8C!important;border-radius:12px;padding:12px!important;}
.st-key-wbs_theatre_stage5 .wbs-theatre-cost-warning{background:#F2E8A3!important;color:#000!important;-webkit-text-fill-color:#000!important;padding:8px 12px;line-height:1.4;white-space:normal;height:auto;overflow:visible;box-sizing:border-box;width:100%;border-radius:0 0 5px 5px;}
.st-key-wbs_theatre_cost_group > [data-testid=stVerticalBlock]{gap:0!important;}
.st-key-wbs_theatre_cost_group [data-testid=stAlert]{margin-top:0!important;height:auto!important;max-height:none!important;overflow:visible!important;}
.st-key-wbs_theatre_cost_group [data-testid=stAlert] *{color:#000!important;white-space:normal!important;overflow:visible!important;}
.st-key-wbs_theatre_cost_group [data-testid=stExpander]{margin-bottom:0!important;}
"""
