"""Clear only project-owned content on an explicit Start New Project action.

Never reads/writes records, restores fixtures, or touches account/backend state.
"""
from copy import deepcopy
from wbs_format_guard import PROJECT_RESTORE_DEFAULTS

PROJECT_PREFIXES=(
    'format_field_', '_wbs_stage2_', '_wbs_stage3_', '_wbs_stage4_',
    '_wbs_ss_', '_wbs_novel_', '_wbs_poetry_', '_wbs_theatre_',
    '_wbs_save_continue_', '_wbs_children_', '_wbs_picture_',
    'wbs_stage2_', 'wbs_stage3_', 'wbs_stage4_', 'wbs_stage6_',
    'custom_rewrite_', 'rewrite_custom_', 'wbs_pending_',
)
PROJECT_KEYS={
    'saved_quill_concept','saved_version_source_text','saved_version_source_name',
    'saved_version_source_word_count','publication_layout','children_publication_layout',
    '_wbs_saved_project_snapshot','_wbs_stage5_passport','publisher_review_state',
    '_wbs_stage3_saved_outline_baseline','_wbs_loaded_concept_version_baseline',
    '_reference_story_preview','_screenplay_navigator_preview',
    '_audiobook_stage_layout_preview','_blank_project_basics_layout_preview',
    '_wbs_viewer_concept_controls','_wbs_viewer_novel_scene_controls',
    '_staging_context','_staging_db','_staging_original',
}


def clear_author_content(state):
    for key,value in PROJECT_RESTORE_DEFAULTS.items():state[key]=deepcopy(value)
    for key in list(state):
        if str(key) in PROJECT_KEYS or str(key).startswith(PROJECT_PREFIXES):state.pop(key,None)
    state['saved_quill_concept']=''
    state['saved_version_source_text']='';state['saved_version_source_name']='';state['saved_version_source_word_count']=0
