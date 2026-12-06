"""Match an explicitly referenced manuscript checkpoint to its first saved context."""
import json

def bound_session(rows, *, project_id, checkpoint_version, checkpoint_text, branch_name):
    """Pure, read-only selection; unreferenced later snapshots are never eligible.

    A checkpoint and its project snapshot are sequential inserts. The explicit
    project-scoped checkpoint number and exact text are stronger evidence than
    requiring the context insert to precede its checkpoint. Select the first
    such context, so subsequent concept edits do not replace that context.
    """
    if type(checkpoint_version) is not int or checkpoint_version<1 or not isinstance(checkpoint_text,str) or not checkpoint_text.strip():
        return None
    candidates=[]
    for row in rows:
        if str(row.get('project_id') or '')!=str(project_id) or not row.get('created_at'):
            continue
        try:state=json.loads(row.get('draft_content') or '{}')
        except (ValueError,TypeError):continue
        if not isinstance(state,dict):continue
        if str(state.get('current_project_id') or project_id)!=str(project_id):continue
        number=state.get('current_manuscript_save_version')
        if type(number) is not int or number!=checkpoint_version:continue
        if state.get('current_draft_output')!=checkpoint_text:continue
        branch=str(state.get('project_version_name') or 'Original').strip().casefold()
        if branch!=str(branch_name or 'Original').strip().casefold():continue
        candidates.append(row)
    return min(candidates,key=lambda r:(str(r['created_at']),str(r.get('id') or ''))) if candidates else None


def restore_for_review(context, selected):
    """Restore verified saved context locally, without overwriting saved revisions."""
    st=context['st']
    # Retrieve from the existing owner-scoped query; do not trust caller rows.
    rows=context['get_manuscript_versions_for_current_project']()
    selected=next((r for r in rows if r.get('id')==selected.get('id')),None)
    if not selected or str(selected.get('project_id'))!=str(st.session_state.get('current_project_id')):
        st.error('Saved version ownership or project identity could not be verified. Nothing was restored.')
        return False
    branch=context['get_manuscript_branch_name'](selected)
    row=context['get_latest_saved_project_session_for_project'](
        selected['project_id'],version_name=branch,
        checkpoint_created_at=selected.get('created_at'),
        checkpoint_version=selected.get('version_number'),
        checkpoint_text=selected.get('manuscript_content'))
    try:snapshot=json.loads((row or {}).get('draft_content') or '{}')
    except (ValueError,TypeError):snapshot={}
    if snapshot.get('current_draft_output')!=selected.get('manuscript_content'):
        st.error('The exact saved project context for this checkpoint is unavailable. Preview and download remain available; nothing was restored.')
        return False
    valid,message=context['wbs_saved_project_identity_preflight'](row)
    if not valid:
        st.error(message)
        return False
    if not context['load_saved_project_session_to_state'](row):
        return False
    st.session_state['_wbs_loaded_manuscript_version_id']=str(selected['id'])
    st.session_state['_wbs_loaded_saved_session_id']=str(row['id'])
    st.session_state['manuscript_version']=selected.get('version_number')
    st.session_state['current_manuscript_save_version']=selected.get('version_number')
    st.session_state['rewritten_manuscript']=''
    st.session_state['show_saved_version_manager']=False
    return True
