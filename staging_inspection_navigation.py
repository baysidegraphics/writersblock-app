"""Owner-only screen inspection. Does not approve work or execute workflow actions."""

VIEWS = {
    '1. Concept Development': ('Intake', False),
    '2. Plot Architecture': ('Sandbox', False),
    '3. Scene Scripting': ('Plot Architect', False),
    '4. Editorial Review': ('Isolation Guardrail', False),
    '5. Optional Publisher Assessment': ('Publisher Assessment', False),
    '6. Final Manuscript': ('Isolation Guardrail', True),
    'Auxiliary: Drafting': ('Drafting Engine', False),
    'Auxiliary: Script Polish': ('Revision Engine', False),
    'Auxiliary: Script Rewrite': ('Rewrite Engine', False),
    'Auxiliary: Original Picture Book Rewrite': ('Rewrite Engine', False),
    'Retained tools: Scene Scripting': ('Plot Architect', False),
    'Retained tools: Editorial Review': ('Isolation Guardrail', False),
    'Retained tools: Final Output': ('Isolation Guardrail', True),
}


def safe_inspection_button(state, key):
    """Only the existing open/return legacy-editor buttons, bound to this revision."""
    if state is None:
        return False
    fmt = state.get('active_format_id')
    project = state.get('current_project_id')
    revision = state.get('_wbs_active_saved_session_row_id')
    if not all((fmt, project, revision)):
        return False
    prefix = 'format_field_structure_' + '_'.join(str(value) for value in (fmt, project, revision)) + '_'
    return key in {prefix + 'open_legacy', prefix + 'return_editor'}


def set_inspection_view(state, owner, label):
    owner.require_owner()
    if label not in VIEWS:
        raise ValueError('Unknown inspection view')
    if label == 'Auxiliary: Original Picture Book Rewrite' and state.get('active_format_id') != 'childrens_picture_book':
        raise ValueError('Legacy picture-book inspection requires the matching format')
    if label.startswith('Retained tools:') and state.get('active_format_id') in {'biography_memoir','childrens_interactive_educational'}:
        raise ValueError('This added format has no original retained-tool counterpart')
    stage, export = VIEWS[label]
    state['project_stage'] = stage
    state['export_view'] = export


def choose_inspection_view(ui, owner, workspace_key):
    owner.require_owner()
    state = ui.session_state
    current = (state.get('project_stage', 'Intake'), bool(state.get('export_view')))
    labels = [label for label in VIEWS if label != 'Auxiliary: Original Picture Book Rewrite'
              or state.get('active_format_id') == 'childrens_picture_book']
    if state.get('active_format_id') in {'biography_memoir','childrens_interactive_educational'}:
        labels = [label for label in labels if not label.startswith('Retained tools:')]
    default = next((i for i, label in enumerate(labels) if VIEWS[label] == current), 0)
    widget_key = '_r2_inspection_view_' + workspace_key
    # A normal sidebar navigation must not be overwritten by a stale inspection widget.
    if widget_key in state and VIEWS.get(state[widget_key]) != current:
        state[widget_key] = labels[default]
    def changed():
        set_inspection_view(state, owner, state[widget_key])
    chosen = ui.selectbox('Read-only screen inspection', labels, index=default,
                         key=widget_key, on_change=changed)
    # The original renderer still applies its own content and approval gates.
    # No completed-stage flags, source values, approval records or database calls.
    return chosen


def render_inspection_workflow(name, context, selected_view):
    """Expose the retained original picture-book controls without replacing its new editor."""
    from core.workflow_runtime import run_workflow, format_context
    fmt = context['st'].session_state.get('active_format_id')
    if selected_view and selected_view.startswith('Retained tools:'):
        if fmt in {'biography_memoir','childrens_interactive_educational'}:
            raise ValueError('No original tool renderer belongs to this added format')
        requested = {
            'Retained tools: Scene Scripting': 'scene_scripting',
            'Retained tools: Editorial Review': 'editorial_review',
            'Retained tools: Final Output': 'final_manuscript',
        }[selected_view]
        if name not in ({'editorial_review','final_manuscript'} if requested=='final_manuscript' else {requested}):
            raise ValueError('Mismatched retained-tool inspection route')
        if requested=='final_manuscript' and not context['wbs_editorial_ready_for_assessment']():
            context['st'].warning('Approve the exact saved editorial revision before inspecting its final output controls.')
            return
        from core.workflow_runtime import get_workflow
        return get_workflow(fmt, requested)(format_context(fmt, context))
    if selected_view == 'Auxiliary: Original Picture Book Rewrite':
        if fmt != 'childrens_picture_book' or name != 'script_rewrite':
            raise ValueError('Mismatched original picture-book inspection route')
        from formats.childrens_picture_book.script_rewrite import _legacy_render
        return _legacy_render(format_context(fmt, context))
    return run_workflow(name, context)
