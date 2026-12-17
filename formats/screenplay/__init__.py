"""Isolated screenplay format identity, using the existing WBS template and Quill."""
from templates.template_screenplay import TEMPLATE
from format_quill.quill_screenplay import QUILL_INSTRUCTIONS
FORMAT_ID = "screenplay"
def get_template():
    return TEMPLATE
def get_quill_instructions():
    return QUILL_INSTRUCTIONS


def run_workflow(name, namespace):
    """Execute this format's own stage function with an isolated context."""
    from .visual import VisualUI
    stage={'concept_development':1,'plot_architecture':2,'scene_scripting':3,'editorial_review':4,'publisher_assessment':5,'final_manuscript':6}.get(name,3)
    if name=='editorial_review' and namespace['st'].session_state.get('export_view'):stage=6
    visual=VisualUI(namespace['st'],stage,namespace['render_project_integrity_report_html'])
    namespace=dict(namespace);namespace['st']=visual
    try:
        if name in {'plot_architecture','scene_scripting'}:
            from .workspace import run
            return run(name,namespace)
        from core.workflow_runtime import execute_format_workflow
        return execute_format_workflow(FORMAT_ID, name, namespace)
    finally:visual.finish()


def completed_scenes(snapshot):
    from .scenes import completed_blocks
    if snapshot.get("active_format_id") != FORMAT_ID:
        raise ValueError("Cross-format scene access refused")
    return completed_blocks(snapshot.get("scene_blocks") or {})
