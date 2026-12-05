"""Isolated stage_play format identity, using the existing WBS template and Quill."""
from templates.template_stage_play import TEMPLATE
from format_quill.quill_stage_play import QUILL_INSTRUCTIONS
FORMAT_ID = "stage_play"
def get_template():
    return TEMPLATE
def get_quill_instructions():
    return QUILL_INSTRUCTIONS


def run_workflow(name,namespace):
    if name=='concept_development':
        from .concept_workspace import run
        return run(namespace)
    if name in {'plot_architecture','scene_scripting'}:
        from .workspace import run
        return run(name,namespace)
    if name=='final_manuscript' or (name=='editorial_review' and namespace['st'].session_state.get('export_view')):
        from .final_workspace import run
        return run(namespace)
    if name=='editorial_review':
        from .review_workspace import run
        return run(namespace)
    if name=='publisher_assessment':
        from .publisher_workspace import run
        return run(namespace)
    from core.workflow_runtime import execute_format_workflow
    return execute_format_workflow(FORMAT_ID,name,namespace)


def completed_scenes(snapshot):
    from .scenes import completed_blocks
    if snapshot.get("active_format_id") != FORMAT_ID:
        raise ValueError("Cross-format scene access refused")
    return completed_blocks(snapshot.get("scene_blocks") or {})
