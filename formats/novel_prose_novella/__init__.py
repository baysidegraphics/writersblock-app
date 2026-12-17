"""Isolated novel_prose_novella format identity, using the existing WBS template and Quill."""
from templates.template_novel_prose_novella import TEMPLATE
from format_quill.quill_novel_prose_novella import QUILL_INSTRUCTIONS
FORMAT_ID = "novel_prose_novella"
def get_template():
    return TEMPLATE
def get_quill_instructions():
    return QUILL_INSTRUCTIONS


def run_workflow(name, namespace):
    """Execute this format's own stage function with an isolated context."""
    from core.workflow_runtime import execute_format_workflow
    if name == 'scene_scripting':
        # Open the existing complete rewrite workspace by default. The original
        # Return to scenes editor button retains chapter/image editor access.
        from core.structure_ui import widget_key
        namespace['st'].session_state.setdefault(widget_key(namespace['st'].session_state, 'legacy_tools'), True)
    return execute_format_workflow(FORMAT_ID, name, namespace)


def completed_scenes(snapshot):
    from .scenes import completed_blocks
    if snapshot.get("active_format_id") != FORMAT_ID:
        raise ValueError("Cross-format scene access refused")
    return completed_blocks(snapshot.get("scene_blocks") or {})
