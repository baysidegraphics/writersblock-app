"""Poetry-only optional assessment; generation and explicit saving are separate."""
from core.stage_navigation import saved_project_review
import hashlib,json
from html import escape
from core.format_services import approved_saved
from .state import exact_signature
FMT='poetry'
def identity(context):
    s=context['st'].session_state
    return dict(project_id=s.get('current_project_id'),user_id=context['get_current_user_id'](),revision_id=s.get('_wbs_active_saved_session_row_id'),format_id=FMT)
def pending_key(context):
    return '_poetry_publisher_pending_'+hashlib.sha256(json.dumps([identity(context),exact_signature(context['st'].session_state)],sort_keys=True).encode()).hexdigest()
def generate(context):
    from core.publisher_assessment import read_saved_revision
    from core.publisher_evaluation import generate_assessment
    from core.text import get_text_signature
    st=context['st'];s=st.session_state;i=identity(context)
    if not s.get('_poetry_paid_consent') or s.get('demo_mode'):raise ValueError('Confirm paid-API consent before generating an assessment.')
    from .review import ready
    if not approved_saved(s,FMT) or not ready(s):raise ValueError('Approve the exact saved poems and formatting before assessment.')
    row,saved,source=read_saved_revision(context['supabase'],**i);signature=exact_signature(saved)
    if signature!=exact_signature(s):raise ValueError('Save the current poems and settings before assessment.')
    report=generate_assessment(s.get('backend'),title=s.get('project_title'),format_name='Poetry',format_id=FMT,manuscript=source)
    current,verified,checked=read_saved_revision(context['supabase'],**i)
    if signature!=exact_signature(verified) or current.get('version_number')!=row.get('version_number') or not approved_saved(s,FMT):raise ValueError('The approved saved poetry changed during assessment. Nothing was saved.')
    doc=dict(schema_version='publisher-readiness-v2',project_id=str(i['project_id']),format_id=FMT,format_name='Poetry',source_revision_id=str(i['revision_id']),source_revision_number=row.get('version_number'),manuscript_sha256=hashlib.sha256(source.strip().encode()).hexdigest(),source_signature=get_text_signature(source),poetry_signature=signature,title=s.get('project_title'),model=str(getattr(s.get('backend'),'model_name','') or ''),report=report)
    s[pending_key(context)]=doc;return doc

def save_pending(context):
    st=context['st'];s=st.session_state;doc=s.get(pending_key(context))
    if not doc:return True  # Optional: standard SAVE never calls the paid assessment engine.
    try:
        from core.publisher_assessment import read_saved_revision
        from core.publisher_history import report_history
        from core.publisher_evaluation_service import next_assessment_number
        from core.publisher_presentation import parse_assessment_json
        i=identity(context);_,saved,source=read_saved_revision(context['supabase'],**i)
        if not approved_saved(s,FMT) or exact_signature(saved)!=doc['poetry_signature'] or exact_signature(s)!=doc['poetry_signature']:raise ValueError('The generated assessment no longer matches the approved poems.')
        parse_assessment_json(json.dumps(doc['report']))
        history=report_history(context['supabase'],source=source,**i)
        if not any(d==doc for _,d in history):
            result=context['supabase'].table('writersblock_project_drafts').insert(dict(project_id=str(i['project_id']),user_id=str(i['user_id']),draft_type='publisher_assessment',version_number=next_assessment_number(context['supabase'],i['project_id'],i['user_id']),draft_title='Publisher Assessment — Poetry',draft_content=json.dumps(doc,ensure_ascii=False))).execute()
            if not getattr(result,'data',None):raise RuntimeError('Assessment save was not confirmed.')
        s.pop(pending_key(context),None);return True
    except (ValueError,RuntimeError,PermissionError) as exc:st.error(str(exc));return False

class ReportUI:
    def __init__(self,st):self.st=st
    def __getattr__(self,n):return getattr(self.st,n)
    def caption(self,text,*a,**kw):return self.st.markdown(escape(str(text)))

def render(context):
    st=context['st'];s=st.session_state
    st.markdown('<div class="wbs-poetry-heading-group"><div class="wbs-poetry-heading">Optional Poetry Publisher Assessment</div><div class="wbs-poetry-note">Check the publisher’s requirements for poem count, anonymity, simultaneous submissions, rights and cover letters. Keep an exact-format author master.</div></div>',unsafe_allow_html=True)
    from core.publisher_presentation import render_publisher_submission_checklist
    render_publisher_submission_checklist(ChecklistUI(st),project_id=s.get('current_project_id'),format_id=FMT,format_name='Poetry')
    if st.button('Skip Optional Assessment → Final Manuscript',key='poetry_skip_assessment',disabled=not approved_saved(s,FMT)):
        context['wbs_request_stage_change']('Isolation Guardrail',export_view=True)
    if not (saved_project_review(s) or approved_saved(s,FMT)):st.warning('Approve the saved poetry and formatting in Editorial Review before assessment.');return
    from core.publisher_assessment import read_saved_revision
    from core.publisher_history import report_history,render_history
    from core.publisher_evaluation import planned_api_calls
    from core.publisher_presentation import show_report
    try:
        _,_,source=read_saved_revision(context['supabase'],**identity(context))
        history=[(r,d) for r,d in report_history(context['supabase'],source=source,**identity(context)) if d.get('poetry_signature') in (None,exact_signature(s))]
        render_history(ReportUI(st),history,title=s.get('project_title'),revision_id=s.get('_wbs_active_saved_session_row_id'),format_id=FMT)
        st.warning('A new assessment uses approximately '+str(planned_api_calls(source))+' AI request(s) and incurs provider token usage. Reopening a saved report makes no AI requests.')
        consent=st.checkbox('I understand this is an optional paid-API assessment and not an acceptance guarantee.',key='_poetry_paid_consent')
        if st.button('Generate Publisher Assessment',key='poetry_generate_assessment',disabled=not consent or bool(s.get('demo_mode'))) and consent:
            generate(context)
        pending=s.get(pending_key(context))
        if pending:show_report(ReportUI(st),report_document=pending,title=s.get('project_title'))
    except (ValueError,RuntimeError,PermissionError) as exc:st.warning(str(exc))

class ChecklistUI(ReportUI):
    def subheader(self,text,*args,**kwargs):
        return self.st.subheader(text)
    def caption(self,text,*args,**kwargs):
        from .workflow_controls import note
        if str(text).startswith('Recommended for submission'):return note(self.st,text)
        return None
    def expander(self,text,*args,**kwargs):
        return self.st.expander('Publisher Readiness — Poetry (Optional)',*args,**kwargs)
    def checkbox(self,text,*args,**kwargs):
        labels={
          'Consistent headings, sections, and pagination':'Poem titles, sequence, collection sections and pagination',
          'Citations, references, and permissions where applicable':'Publication rights, image permissions, acknowledgements and prior publication',
          'Intended audience and editorial consistency':'Intended readership, poetic form and collection consistency',
          "Publisher's required file and house style":"Publisher’s line/stanza formatting, anonymity and submission requirements"}
        return self.st.checkbox(labels.get(text,text),*args,**kwargs)
