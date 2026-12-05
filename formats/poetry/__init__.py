from templates.template_poetry import TEMPLATE
from format_quill.quill_poetry import QUILL_INSTRUCTIONS
FORMAT_ID='poetry'
def get_template():return TEMPLATE
def get_quill_instructions():return QUILL_INSTRUCTIONS
def run_workflow(name,namespace):
    from .workspace import run
    return run(name,namespace)
def completed_scenes(snapshot):
    from .state import values
    from .scenes import completed_blocks
    values(snapshot)
    return completed_blocks(snapshot.get('scene_blocks') or {})
def validate_snapshot(snapshot,for_export=False):
    from .state import validate
    return validate(snapshot,for_export)
