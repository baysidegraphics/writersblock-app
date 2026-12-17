"""Novel Stage 4 controls; existing integrity service and approval commit remain authoritative."""
from datetime import datetime,timezone
from core.structure_ui import widget_key

def report_status(state):
    from core.integrity_review import ready,status
    if state.get('_novel_integrity_running'):return 'Running'
    if state.get('project_integrity_status')=='FAILED':return 'FAIL'
    if not state.get('project_integrity_report'):return 'Not Run'
    if not ready(state):return 'Outdated'
    try:return 'PASS' if status(state['project_integrity_report'])=='PASS' else 'FAIL'
    except ValueError:return 'FAIL'

def panel(context):
    st=context['st'];state=st.session_state
    from core.manuscript_structure import pending_edits
    from core.saved_scene_state import saved_snapshot_for_session
    readonly=bool(state.get('_reference_story_preview'))
    try:saved=saved_snapshot_for_session(state)
    except (ValueError,KeyError):saved={}
    reason='Execution unavailable in the read-only viewer.' if readonly else 'Save the current manuscript changes before running the report.' if pending_edits(state) or state.get('current_draft_output')!=saved.get('current_draft_output') else ''
    line=st.empty()
    def show():
        values=(state.get('format_template_values') or {}).get('novel_prose_novella') or {}
        generated=values.get('integrity_generated_at') or 'Unknown — no generation time was recorded for this report'
        line.markdown('**Integrity Status: '+report_status(state)+'**'+(' · Generated: '+generated if state.get('project_integrity_report') else '')+(' · '+reason if reason else ''))
    show()
    if st.button('Run Project Integrity Report',key='run_project_integrity_final_review',disabled=bool(reason)):
        state['_novel_integrity_running']=True;show()
        try:
            from core.integrity_review import run
            run(context)
        except Exception as exc:st.error('Integrity review failed: '+str(exc))
        finally:state.pop('_novel_integrity_running',None)
        show()
    if report_status(state)=='PASS':st.markdown(context['render_project_integrity_report_html'](state['project_integrity_report']),unsafe_allow_html=True)

def save_approval(context):
    state=context['st'].session_state
    from core.manuscript_structure import commit,unit_plan,pending_edits
    if report_status(state)!='PASS':raise ValueError('Run and save a current passing Integrity Report before editorial approval.')
    if not all(state.get(widget_key(state,k)) for k in ('accept_title','accept_text','accept_integrity')):
        raise ValueError('Complete all three editorial confirmation checkboxes before SAVE.')
    if pending_edits(state):raise ValueError('Save scene edits in Stage 3, then rerun Integrity before approval.')
    return commit(context,unit_plan(state),accept=True)
