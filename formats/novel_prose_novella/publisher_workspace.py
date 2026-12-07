"""Novel Stage 5: review generated assessments before explicit persistence."""
from core.stage_navigation import publisher_review_access
from copy import deepcopy
from html import escape
import hashlib,json
from core.text import get_text_signature
FMT='novel_prose_novella'
GUIDANCE="Recommended for submission-oriented projects. This review is optional, does not alter your manuscript, and is not a substitute for an editor or a publisher's guidelines."
class Notes:
    def __init__(self,ui):self.ui=ui
    def __getattr__(self,name):return getattr(self.ui,name)
    def subheader(self,body,*args,**kwargs):
        if str(body)=='📋 Optional Publisher Submission Checklist':return
        return self.ui.subheader(body,*args,**kwargs)
    def caption(self,body,*args,**kwargs):
        if str(body).startswith('Recommended for submission'):
            return self.ui.markdown('<div class="wbs-novel-publisher-heading-group"><div class="wbs-novel-publisher-heading">📋 Optional Publisher Submission Checklist</div><div class="wbs-novel-publisher-note">'+escape(GUIDANCE)+'</div></div>',unsafe_allow_html=True)
        # Report explanations remain readable black rather than floating grey.
        return self.ui.markdown(escape(str(body)))
def identity(context):
    state=context['st'].session_state
    return dict(project_id=context['get_active_project_id'](),user_id=context['get_current_user_id'](),revision_id=state.get('_wbs_active_saved_session_row_id'),format_id=FMT)
def scope(context,source):
    i=identity(context)
    return '_novel_publisher_pending_'+hashlib.sha256(json.dumps([i,source],sort_keys=True).encode()).hexdigest()
def generate(context,source):
    from core.publisher_assessment import read_saved_revision
    from core.publisher_evaluation import generate_assessment
    i=identity(context);client=context['supabase'];state=context['st'].session_state
    if state.get('demo_mode') or not state.get('wbs_stage5_consent_'+FMT+'_'+str(i['revision_id'])):raise PermissionError('Paid-API consent is required before generating an assessment.')
    row,_,saved=read_saved_revision(client,**i)
    if saved!=source or not context['wbs_editorial_ready_for_assessment']():raise ValueError('Reload the approved saved manuscript before assessment.')
    report=generate_assessment(state.get('backend'),title=context['get_project_title'](),format_name='Novel / Novella',format_id=FMT,manuscript=source)
    current,_,checked=read_saved_revision(client,**i)
    if checked!=source or current.get('version_number')!=row.get('version_number') or not context['wbs_editorial_ready_for_assessment']():raise ValueError('The approved revision changed during generation. Nothing was saved.')
    document=dict(schema_version='publisher-readiness-v2',project_id=str(i['project_id']),format_id=FMT,format_name='Novel / Novella',source_revision_id=str(i['revision_id']),source_revision_number=row.get('version_number'),manuscript_sha256=hashlib.sha256(source.strip().encode()).hexdigest(),source_signature=get_text_signature(source),title=context['get_project_title'](),model=str(getattr(state.get('backend'),'model_name','') or ''),report=report)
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
    if history and not pending:return True
    if not pending:raise ValueError('Generate and review the assessment before SAVE, or use Skip Optional Assessment.')
    if pending['source_signature']!=get_text_signature(source):raise ValueError('The generated assessment is outdated.')
    parse_assessment_json(json.dumps(pending['report']))
    if not any(doc==pending for _,doc in history):
        result=context['supabase'].table('writersblock_project_drafts').insert(dict(project_id=str(i['project_id']),user_id=str(i['user_id']),draft_type='publisher_assessment',version_number=next_assessment_number(context['supabase'],i['project_id'],i['user_id']),draft_title='Publisher Assessment — Novel / Novella',draft_content=json.dumps(pending,ensure_ascii=False))).execute()
        if not getattr(result,'data',None):raise RuntimeError('The assessment save was not confirmed.')
    state.pop(scope(context,source),None)
    st.success('Publisher assessment saved for this revision.');return True

def render(context):
    st=context['st'];state=st.session_state
    st.markdown('<div class="wbs-novel-publisher-marker"></div><style>'+CSS.replace('\n',' ')+'</style>',unsafe_allow_html=True)
    st.header('5. Publisher & Market Readiness')
    revision=context.get('_wbs_display_revision');label='V-'+str(revision) if revision is not None else 'Revision unverified'
    st.markdown('<div class="wbs-novel-publisher-title">'+escape(str(context['get_project_title']() or 'Untitled Project'))+' — '+escape(label)+'</div>',unsafe_allow_html=True)
    if not publisher_review_access(context):st.warning('Complete and save Stage 4 Editorial Review and Integrity before opening Stage 5.');return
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
        render_publisher_submission_checklist(Notes(st),project_id=identity(context)['project_id'],format_id=FMT,format_name='Novel / Novella')
        st.warning('A new assessment uses approximately '+str(planned_api_calls(source))+' AI request(s) and incurs provider token usage. Reopening a saved report makes no AI requests.')
        consent=st.checkbox('I understand this is an optional paid-API assessment and not a sales guarantee.',key='wbs_stage5_consent_'+FMT+'_'+str(identity(context)['revision_id']))
        if st.button('Generate Publisher Assessment',key='wbs_publisher_assess_'+FMT+'_'+str(identity(context)['revision_id']),disabled=not consent or bool(state.get('demo_mode')),use_container_width=True):
            generate(context,source)
        pending=state.get(scope(context,source))
        if pending:show_report(Notes(st),report_document=pending,title=context['get_project_title']())
        def save():
            try:return save_pending(context,source)
            except (ValueError,RuntimeError,PermissionError) as exc:st.warning(str(exc));return False
        context['_wbs_stage5_save_assessment']=save
        if st.button('Skip Optional Assessment — Final Manuscript',key='wbs_skip_optional_assessment',use_container_width=True):
            from core.stage_navigation import after_approval
            after_approval(context,5)
    except Exception as exc:st.warning(str(exc))
CSS="""
body:has(.wbs-novel-publisher-marker) .st-key-wbs_format_visual_surface [data-testid="stCheckbox"] [data-baseweb="checkbox"] > span:first-child {background-color:#fff!important;border:2px solid #000!important;border-radius:2px;}
body:has(.wbs-novel-publisher-marker) .st-key-wbs_format_visual_surface [data-testid="stCheckbox"] [data-baseweb="checkbox"]:has(input:checked) > span:first-child {background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 20'%3E%3Cpath d='M4 10l4 4 8-9' fill='none' stroke='black' stroke-width='3'/%3E%3C/svg%3E")!important;background-size:contain!important;}
body:has(.wbs-novel-publisher-marker) .st-key-wbs_format_visual_surface .wbs-novel-publisher-title {display:table;background:#71685D!important;color:white!important;-webkit-text-fill-color:white!important;padding:10px 14px;border-radius:6px;margin-bottom:16px;font-weight:700;text-align:left;}
body:has(.wbs-novel-publisher-marker) .st-key-wbs_format_visual_surface .wbs-novel-publisher-heading-group {display:flex;flex-direction:column;gap:0;border-radius:5px;overflow:hidden;}
body:has(.wbs-novel-publisher-marker) .st-key-wbs_format_visual_surface .wbs-novel-publisher-heading {background:#1B3658!important;color:#fff!important;-webkit-text-fill-color:#fff!important;font-size:1.5rem;font-weight:700;padding:10px 12px;}
body:has(.wbs-novel-publisher-marker) .st-key-wbs_format_visual_surface .wbs-novel-publisher-note {background:#D9EAF7!important;color:#000!important;-webkit-text-fill-color:#000!important;padding:9px 12px;line-height:1.35;}
body:has(.wbs-novel-publisher-marker) .st-key-wbs_format_visual_toolbar {margin-top:16px;border:1px solid #A79D8C!important;background:#F0EBE3!important;}
body:has(.wbs-novel-publisher-marker) .st-key-wbs_save_continue_footer {background:#F0EBE3!important;padding:12px 18px;border-radius:12px;}
"""
