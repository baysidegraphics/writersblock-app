"""One resumable trial workspace; existing paid versioning is not used here."""
import json
from core.trial_access import warning,resume_stage,validate_snapshot


def projects(context):
    owner=context['get_current_user_id']()
    return (context['supabase'].table('writersblock_projects').select('id,project_title')
            .eq('user_id',owner).limit(2).execute()).data or []


def open_project(context):
    st=context['st'];rows=projects(context)
    if not rows:
        st.caption('Your trial includes one saved project. Start a project and select SAVE to retain your work.')
        return
    if len(rows)!=1:
        warning(st,'The trial project needs account review; no project was changed')
        return
    project=rows[0]
    saved=(context['supabase'].table('writersblock_project_drafts').select('*')
           .eq('project_id',project['id']).eq('draft_type','project_session').limit(2).execute()).data or []
    st.caption(project['project_title'])
    if len(saved)!=1:
        st.caption('The project has no confirmed trial checkpoint yet. Return to your working project and select SAVE.')
        return
    if st.button('Open Saved Trial Project',key='open_trial_project',use_container_width=True):
        ok,message=context['wbs_saved_project_identity_preflight'](saved[0])
        if not ok:st.error(message);return
        if context['load_saved_project_session_to_state'](saved[0]):
            state=st.session_state;snapshot=json.loads(saved[0]['draft_content'])
            state['project_stage']=resume_stage(snapshot);state['export_view']=False
            state['_wbs_loaded_project_id']=str(project['id'])
            state['_wbs_loaded_project_title']=project['project_title']
            st.rerun()


def save(context,snapshot,project_id):
    st=context['st'];state=st.session_state
    validate_snapshot(snapshot)
    snapshot=dict(snapshot,current_project_id=project_id,project_title=context['get_project_title'](),trial_resume_stage=state.get('project_stage','Intake'),project_version_name='Original')
    result=context['supabase'].save_trial_checkpoint(project_id,
        state.get('_wbs_active_saved_session_row_id'),snapshot)
    if not result or not getattr(result,'data',None):
        raise ValueError('Trial checkpoint was not confirmed. Your working text is retained.')
    row=result.data[0]
    context['set_loaded_concept_version_baseline'](snapshot)
    state.update(project_version_name='Original',_wbs_last_saved_work_signature=context['wbs_save_state_signature'](snapshot),
        _wbs_last_saved_project_id=str(project_id),_wbs_active_saved_session_row_id=str(row['id']),
        _wbs_loaded_saved_session_id=str(row['id']),_wbs_loaded_project_id=str(project_id),
        _wbs_loaded_project_title=snapshot['project_title'],wbs_locked_format_id=snapshot['active_format_id'],
        _wbs_locked_project_id=str(project_id))
    return result


def valid_gemini_api_key(value):
    """Check key syntax without assuming Google's legacy AIza prefix.

    Current authorization keys and legacy keys are opaque tokens; authorization keys can contain dots.
    This is input validation only; Google remains the authentication authority.
    """
    import re
    return isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9_.-]{24,512}', value.strip()) is not None


def key_control(st):
    row=st.session_state.get('demo_user_row') or {}
    with st.form('trial_gemini_key_form'):
        key=st.text_input('Your Gemini API key',type='password',key='trial_gemini_key_input',
            help='Trial AI requests use your key only. It is held in this app session and is not saved with your story.')
        if st.form_submit_button('Use My Gemini Key'):
            if not valid_gemini_api_key(key):
                st.error('Enter a valid Gemini API key.');return
            st.session_state['_wbs_trial_gemini_key']=key.strip()
            st.session_state['_wbs_trial_key_owner']=str(row['id'])
            st.rerun()
    st.caption('Trial AI uses your own Gemini allowance. The commercial owner’s key is never used for trial requests.')
