"""Theatre Stage 5: existing assessment artifacts, explicit review then SAVE."""
from html import escape
import hashlib,json
from core.text import get_text_signature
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
    return '_theatre_publisher_pending_'+hashlib.sha256(json.dumps([i,source],sort_keys=True).encode()).hexdigest()
def generate(context,source):
    from core.publisher_assessment import read_saved_revision
    from core.publisher_evaluation import generate_assessment
    i=identity(context);client=context['supabase'];state=context['st'].session_state
    if state.get('demo_mode') or not state.get('wbs_stage5_consent_'+FMT+'_'+str(i['revision_id'])):raise PermissionError('Paid-API consent is required before generating an assessment.')
    row,_,saved=read_saved_revision(client,**i)
    from core.publisher_history import report_history
    if report_history(client,source=source,**i):raise ValueError('An assessment already exists for this saved source. Open the saved report instead.')
    if saved!=source or not context['wbs_editorial_ready_for_assessment']():raise ValueError('Reload the approved saved manuscript before assessment.')
    report=generate_assessment(state.get('backend'),title=context['get_project_title'](),format_name='Stage Play / Theatre Script',format_id=FMT,manuscript=source)
    current,_,checked=read_saved_revision(client,**i)
    if checked!=source or current.get('version_number')!=row.get('version_number') or not context['wbs_editorial_ready_for_assessment']():raise ValueError('The approved revision changed during generation. Nothing was saved.')
    document=dict(schema_version='publisher-readiness-v2',project_id=str(i['project_id']),format_id=FMT,format_name='Stage Play / Theatre Script',source_revision_id=str(i['revision_id']),source_revision_number=row.get('version_number'),manuscript_sha256=hashlib.sha256(source.strip().encode()).hexdigest(),source_signature=get_text_signature(source),title=context['get_project_title'](),model=str(getattr(state.get('backend'),'model_name','') or ''),report=report)
    state[scope(context,source)]=document
    return document

def save_pending(context,source):
    st=context['st'];state=st.session_state;i=identity(context)
    from core.publisher_assessment import read_saved_revision
    from core.publisher_history import report_history
    from core.publisher_evaluation_service import next_assessment_number
    from core.publisher_presentation import parse_assessment_json
    _,_,saved=read_saved_revision(context['supabase'],**i)
    if saved!=source or state.get('current_draft_output')!=source or not context['wbs_editorial_ready_for_assessment']():raise ValueError('The approved saved manuscript changed. Regenerate the assessment for this revision.')
    pending=state.get(scope(context,source));history=report_history(context['supabase'],source=source,**i)
    if history:
        if not pending or any(doc==pending for _,doc in history):
            state.pop(scope(context,source),None);return True
        raise ValueError('An assessment was saved while this proposal was open. Reload the saved report.')
    if not pending:raise ValueError('Generate and review the assessment before SAVE, or use Skip Optional Assessment.')
    if pending['source_signature']!=get_text_signature(source):raise ValueError('The generated assessment is outdated.')
    parse_assessment_json(json.dumps(pending['report']))
    if not any(doc==pending for _,doc in history):
        result=context['supabase'].table('writersblock_project_drafts').insert(dict(project_id=str(i['project_id']),user_id=str(i['user_id']),draft_type='publisher_assessment',version_number=next_assessment_number(context['supabase'],i['project_id'],i['user_id']),draft_title='Publisher Assessment — Stage Play / Theatre Script',draft_content=json.dumps(pending,ensure_ascii=False))).execute()
        if not getattr(result,'data',None):raise RuntimeError('The assessment save was not confirmed.')
    state.pop(scope(context,source),None)
    st.success('Publisher assessment saved for this revision.');return True

def content(context):
    st=context['st'];state=st.session_state
    if not context['wbs_editorial_ready_for_assessment']():
        st.warning('Complete and save Stage 4 Editorial Review and Integrity before opening Stage 5.');return None
    try:
        from core.publisher_assessment import read_saved_revision
        from core.publisher_history import report_history,render_history
        from core.publisher_evaluation import planned_api_calls
        from core.publisher_presentation import render_publisher_submission_checklist,show_report
        _,_,source=read_saved_revision(context['supabase'],**identity(context))
        if source!=state.get('current_draft_output'):raise ValueError('The open manuscript differs from its saved revision. Save or reload before assessment.')
        state['_wbs_stage5_passport']=(str(identity(context)['project_id']),str(identity(context)['revision_id']),get_text_signature(source))
        history=report_history(context['supabase'],source=source,**identity(context))
        render_history(Notes(st),history,title=context['get_project_title'](),revision_id=identity(context)['revision_id'],format_id=FMT)
        with st.container(key='wbs_theatre_cost_group',gap=None):
            render_publisher_submission_checklist(Notes(st),project_id=identity(context)['project_id'],format_id=FMT,format_name='Stage Play / Theatre Script')
            st.html('<div class="wbs-theatre-cost-warning" role="note">A new assessment uses approximately '+str(planned_api_calls(source))+' AI request(s) and incurs provider token usage. Reopening a saved report makes no AI requests.</div>')
        consent=st.checkbox('I understand this is an optional paid-API assessment and not a sales guarantee.',key='wbs_stage5_consent_'+FMT+'_'+str(identity(context)['revision_id']))
        if st.button('Generate Publisher Assessment',key='wbs_publisher_assess_'+FMT+'_'+str(identity(context)['revision_id']),disabled=not consent or bool(state.get('demo_mode')) or bool(history),use_container_width=True):
            generate(context,source)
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
