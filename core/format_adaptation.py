"""Prepare a new-format revision without writing or altering its saved source."""
from copy import deepcopy
from uuid import uuid4
from template_registry import get_template,get_quill_instructions,get_format_display_name,selectable_formats
from wbs_format_guard import FORMAT_LEGACY


def begin_adaptation(context, destination):
    state=context['st'].session_state
    if state.get('demo_mode'):
        raise ValueError('Trial Access Blocked — additional format revisions require full registration.')
    original=state.get('active_format_id')
    if destination not in {fmt for fmt,_ in selectable_formats(original)}:
        raise ValueError('Choose an available writing format.')
    if destination==original:return
    source=str(state.get('saved_version_source_text') or state.get('current_draft_output') or '').strip()
    if not source:
        raise ValueError('Load a saved manuscript before creating a different-format adaptation.')
    project=state.get('current_project_id')
    baseline={key:deepcopy(state.get(key)) for key in ('_wbs_last_saved_project_id','_wbs_last_saved_work_signature','_wbs_loaded_concept_version_baseline','project_scope','series_key','series_name','series_book_number','series_continuity_mode','series_reference_ids','series_canon_notes','series_selection_signature')}
    title=context['get_project_title']()
    source_name=str(state.get('saved_version_source_name') or state.get('project_version_name') or 'Original')
    original_values=deepcopy((state.get('format_template_values') or {}).get(original) or {})
    context['wbs_clear_new_project_ui_state']()
    # Detach the old revision, not its parent story. The next explicit Save
    # inserts a revision; the old format and manuscript stay on the old row.
    for key in ('wbs_locked_format_id','_wbs_locked_project_id','_wbs_loaded_project_id',
                '_wbs_loaded_project_title','_wbs_loaded_saved_session_id',
                '_wbs_loaded_manuscript_version_id','_wbs_active_saved_session_row_id',
                '_wbs_last_saved_work_signature','_wbs_last_saved_project_id',
                '_wbs_unlocked_saved_stage','wbs_format_template_selector'):
        state.pop(key,None)
    values={key:original_values[key] for key in ('project_subtitle',) if key in original_values}
    state.update(current_project_id=project,project_title=title,project_version_name=get_format_display_name(destination)+' Adaptation',
        project_stage='Intake',active_format_id=destination,format_type=FORMAT_LEGACY[destination],
        active_format_template=get_template(destination),quill_format_instructions=get_quill_instructions(destination),
        quill_format_name=get_format_display_name(destination),format_template_values={destination:values},
        _wbs_draft_scope_id=uuid4().hex,project_title_input=title,
        saved_version_source_text=source,saved_version_source_name=source_name,
        saved_version_source_word_count=len(source.split()),starting_source_mode='Saved Manuscript',
        version_source_mode='Saved Manuscript',show_saved_version_manager=False,project_saved_notice=False)
    state.update(baseline)
    state.update(wbs_locked_format_id=destination,_wbs_locked_project_id=str(project),
        _wbs_loaded_project_id=str(project),_wbs_loaded_project_title=title)
