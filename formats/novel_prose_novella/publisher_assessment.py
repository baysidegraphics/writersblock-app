"""Novel Stage 5 retains the shared assessment engine and artifact format."""
def render(context):
    from formats.novel_prose_novella.publisher_workspace import render as workspace
    workspace(context)
