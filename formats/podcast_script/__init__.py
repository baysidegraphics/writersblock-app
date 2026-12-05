"""Isolated podcast_script format identity, using the existing WBS template and Quill."""
from templates.template_podcast_script import TEMPLATE
from format_quill.quill_podcast_script import QUILL_INSTRUCTIONS
FORMAT_ID = "podcast_script"
def get_template():
    return TEMPLATE
def get_quill_instructions():
    return QUILL_INSTRUCTIONS


def run_workflow(name, namespace):
    """Execute this format's own stage function with an isolated context."""
    if name=='final_manuscript' or (name=='editorial_review' and namespace['st'].session_state.get('export_view')):
        from .final_workspace import run
        return run(namespace)
    if name=='publisher_assessment':
        from .publisher_workspace import run
        return run(namespace)
    if name=='editorial_review' and not namespace['st'].session_state.get('export_view'):
        from .review_workspace import run
        return run(namespace)
    if name=='scene_scripting':
        from .scene_workspace import run
        return run(namespace)
    from core.workflow_runtime import execute_format_workflow
    return execute_format_workflow(FORMAT_ID, name, namespace)


def completed_scenes(snapshot):
    from .scenes import completed_blocks
    if snapshot.get("active_format_id") != FORMAT_ID:
        raise ValueError("Cross-format scene access refused")
    return completed_blocks(snapshot.get("scene_blocks") or {})
