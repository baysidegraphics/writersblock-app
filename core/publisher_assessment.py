"""Read-only publisher assessment service for the restored Stage 5 dependency.

Uses the existing revision-report engine. Stores assessment artifacts separately;
never changes a project session, manuscript, scene, approved plot or V-number.
"""
import json
from core.text import get_text_signature
from template_registry import FORMAT_REGISTRY


def read_saved_revision(client, project_id, user_id, revision_id, format_id):
    if not all((project_id, user_id, revision_id)) or format_id not in FORMAT_REGISTRY:
        raise ValueError('Load an identified saved revision before assessment.')
    rows = (client.table('writersblock_project_drafts').select('*')
            .eq('id', str(revision_id)).eq('project_id', str(project_id))
            .eq('user_id', str(user_id)).eq('draft_type', 'project_session')
            .limit(1).execute()).data or []
    if len(rows) != 1:
        raise ValueError('The exact saved revision could not be verified.')
    snapshot = json.loads(rows[0].get('draft_content') or '{}')
    if (not isinstance(snapshot, dict) or snapshot.get('active_format_id') != format_id
            or str(snapshot.get('current_project_id') or project_id) != str(project_id)):
        raise ValueError('Saved format or project identity does not match.')
    source = snapshot.get('current_draft_output') or ''
    if not isinstance(source, str) or not source.strip():
        raise ValueError('The saved revision has no manuscript to assess.')
    return rows[0], snapshot, source


def create_assessment(client, backend, *, project_id, user_id, revision_id,
                      format_id, format_name, expected_source, approval_check=None):
    """Retained entry point; the generic revision-pass assessment path is retired."""
    from core.publisher_evaluation_service import create_structured_assessment
    return create_structured_assessment(client, backend, project_id=project_id, user_id=user_id,
        revision_id=revision_id, format_id=format_id, format_name=format_name, title=format_name,
        expected_source=expected_source, approval_check=approval_check)


def render_stage5(st, *, supabase, backend, project_id, user_id, title,
                  revision_id, format_id, format_name, on_saved=None, approval_check=None,
                  show_banner=True, show_revision_caption=True, on_save_ready=None):
    if show_banner and format_id=='short_story':
        from formats.short_story.stage_banner import render as render_stage_banner
        render_stage_banner(st,5)
    elif show_banner:
        st.header('5. Publisher & Market Readiness')
    if show_revision_caption:st.caption(f'{format_name} · Optional assessment of the saved editorial revision')
    try:
        _, snapshot, source = read_saved_revision(supabase, project_id, user_id, revision_id, format_id)
        if source != str(st.session_state.get('current_draft_output') or ''):
            raise ValueError('The open manuscript differs from its saved revision. Save or reload before assessment.')
        # Visiting this verified revision unlocks the optional next stage. An
        # assessment report is not mandatory, and this proof expires on edits.
        passport = (str(project_id), str(revision_id), get_text_signature(source))
        if st.session_state.get('_wbs_stage5_passport') != passport:
            st.session_state['_wbs_stage5_passport'] = passport
            st.rerun()
        from core.publisher_history import report_history, render_history
        from core.publisher_evaluation import planned_api_calls
        from core.publisher_evaluation_service import create_structured_assessment, current_methodology_history
        from core.publisher_presentation import render_publisher_submission_checklist
        from core.publisher_metadata import assessment_metadata
        metadata = assessment_metadata(snapshot, format_id)
        if metadata != assessment_metadata(st.session_state, format_id):
            raise ValueError('The open assessment settings differ from the saved revision. Save or reload before assessment.')
        history = report_history(supabase, project_id=project_id, user_id=user_id,
            revision_id=revision_id, format_id=format_id, source=source, metadata=metadata)
        current_history = current_methodology_history(supabase, project_id=project_id, user_id=user_id, revision_id=revision_id, format_id=format_id, source=source, metadata=metadata)
        def approval_current():
            from core.integrity_review import ready
            try:return bool(callable(approval_check) and approval_check() and ready(st.session_state))
            except (ValueError,RuntimeError,PermissionError):return False
        approved=approval_current()
        from core.publisher_controls import run_controls
        requested=run_controls(st,source=source,approved=approved,current_history=current_history,
            consent_key=f'wbs_stage5_consent_{format_id}_{revision_id}',button_key=f'wbs_publisher_assess_{format_id}_{revision_id}')
        accepted=bool(st.session_state.get(f'wbs_stage5_consent_{format_id}_{revision_id}'))
        from contextlib import nullcontext
        with st.container(key='wbs_ss_assessment_section' if format_id=='short_story' else 'wbs_bio_assessment_section',border=False) if format_id in {'short_story','biography_memoir'} else nullcontext():
            render_history(st, history, title=title, revision_id=revision_id, format_id=format_id)
            if not history:st.info('No saved Publisher Assessment for this revision. Run an assessment after editorial approval and API consent.')
        with st.container(key='wbs_ss_checklist_section' if format_id=='short_story' else 'wbs_bio_checklist_section',border=False) if format_id in {'short_story','biography_memoir'} else nullcontext():
            render_publisher_submission_checklist(st, project_id=project_id,
                format_id=format_id, format_name=format_name)
        if on_save_ready is not None:
            def save_assessment():
                if not approval_current():
                    st.warning('Approve the current saved Stage 4 revision before running or saving a new Publisher Assessment.');return False
                if current_history:
                    from core.publisher_evaluation_service import verify_existing_assessment
                    try:
                        current = verify_existing_assessment(supabase, project_id=project_id, user_id=user_id,
                            revision_id=revision_id, format_id=format_id, expected_source=source,
                            approval_check=approval_current, expected_metadata=assessment_metadata(st.session_state, format_id))
                    except (ValueError, PermissionError, RuntimeError) as exc:
                        st.warning(str(exc));return False
                    if not current:
                        st.warning('The saved assessment is no longer current. Reload before saving.');return False
                    st.success('The publisher assessment is already saved for this revision.');return True
                if st.session_state.get('demo_mode') or not accepted:
                    st.warning('Check the assessment agreement before clicking SAVE.');return False
                try:
                    create_structured_assessment(supabase, backend, project_id=project_id,
                        user_id=user_id, revision_id=revision_id, format_id=format_id,
                        format_name=format_name, title=title, expected_source=source, approval_check=approval_current, expected_metadata=assessment_metadata(st.session_state, format_id))
                except Exception as exc:
                    st.warning(str(exc));return False
                st.success('Publisher assessment saved for this revision.');return True
            on_save_ready(save_assessment)
            if requested and approved and accepted and not current_history:
                if save_assessment():st.rerun()
            return
        if requested and approved and accepted and not current_history:
            artifact = create_structured_assessment(supabase, backend, project_id=project_id,
                user_id=user_id, revision_id=revision_id, format_id=format_id,
                format_name=format_name, title=title, expected_source=source, approval_check=approval_current, expected_metadata=metadata)
            st.success('Publisher assessment saved for this revision.')
            if on_saved:on_saved()
            st.rerun()
        if on_saved and st.button('Skip Optional Assessment — Final Manuscript',key='wbs_skip_optional_assessment',use_container_width=True):
            on_saved()
    except Exception as exc:
        from core.publisher_controls import warning
        warning(st,str(exc))
