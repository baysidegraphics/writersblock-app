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
    from core.publisher_evaluation_service import prepare_structured_assessment
    from core.publisher_metadata import assessment_metadata
    from .review import ready
    st=context['st'];state=st.session_state
    if not state.get('_poetry_paid_consent') or state.get('demo_mode'):
        raise ValueError('Confirm paid-API consent before generating an assessment.')
    document=prepare_structured_assessment(context['supabase'],state.get('backend'),**identity(context),
        format_name='Poetry',title=state.get('project_title'),expected_source=state.get('current_draft_output'),
        approval_check=lambda: approved_saved(state,FMT) and ready(state),expected_metadata=assessment_metadata(state,FMT))
    document['poetry_signature']=exact_signature(state)
    state[pending_key(context)]=document;return document


def save_pending(context):
    from core.publisher_evaluation_service import save_structured_assessment
    from core.publisher_metadata import assessment_metadata
    from .review import ready
    st=context['st'];state=st.session_state;document=state.get(pending_key(context))
    if not document:return True
    try:
        save_structured_assessment(context['supabase'],document,**identity(context),
            expected_source=state.get('current_draft_output'),
            approval_check=lambda: approved_saved(state,FMT) and ready(state),expected_metadata=assessment_metadata(state,FMT))
        state.pop(pending_key(context),None);return True
    except (ValueError,RuntimeError,PermissionError) as exc:st.error(str(exc));return False


class ReportUI:
    def __init__(self,st):self.st=st
    def __getattr__(self,n):return getattr(self.st,n)
    def caption(self,text,*a,**kw):return self.st.markdown('<div class="wbs-poetry-assessment-note">'+escape(str(text))+'</div>',unsafe_allow_html=True)

def render(context):
    st=context['st'];s=st.session_state
    assessment_space=st.container(key='wbs_poetry_assessment_section',border=False)
    with st.container(key='wbs_poetry_checklist_section',border=False):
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
        from core.publisher_metadata import assessment_metadata
        from core.publisher_evaluation_service import current_methodology_history
        metadata=assessment_metadata(s,FMT)
        current_history=current_methodology_history(context['supabase'],source=source,metadata=metadata,**identity(context))
        history=[(r,d) for r,d in report_history(context['supabase'],source=source,metadata=metadata,**identity(context)) if d.get('poetry_signature') in (None,exact_signature(s))]
        with assessment_space:
            from core.publisher_controls import run_controls
            from .review import ready
            requested=run_controls(st,source=source,approved=bool(approved_saved(s,FMT) and ready(s)),current_history=current_history,
                consent_key='_poetry_paid_consent',button_key='poetry_generate_assessment')
            render_history(ReportUI(st),history,title=s.get('project_title'),revision_id=s.get('_wbs_active_saved_session_row_id'),format_id=FMT)
            if not history:st.info('No saved Publisher Assessment for this revision. Run an assessment after editorial approval and API consent.')
        if requested:generate(context)
        pending=s.get(pending_key(context))
        if pending:
            with st.container(key='wbs_poetry_pending_assessment_section',border=False):
                show_report(ReportUI(st),report_document=pending,title=s.get('project_title'))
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
