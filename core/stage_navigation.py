"""Navigation only, after successful existing saves/approvals. No writing or AI."""

ACTIVE_NAV_STYLE='<style>[data-testid="stSidebar"] [class*="st-key-nav_"] button{background-color:#000000!important;border-color:#000000!important;color:white!important;opacity:1!important}[data-testid="stSidebar"] [class*="st-key-nav_"] button:disabled{color:#9ca3af!important}'+','.join('[data-testid="stSidebar"] .st-key-'+key+' button' for key in (
    'nav_intake_active','nav_sandbox_active','nav_plot_active','nav_guard_active',
    'nav_publisher_assessment_active','nav_export_active'))+'{background-color:#ff4b4b!important;border-color:#ff4b4b!important;color:white!important}</style>'

def after_approval(context, stage):
    if stage==4 and context['st'].session_state.get('active_format_id')=='short_story':
        return False  # Destination is chosen explicitly after the saved approval gates.
    if context.get('_wbs_universal_stage'):
        from core.save_continue import clean,continuation_ready
        if stage==5:
            if not continuation_ready(context,'publisher_assessment'):return False
        elif not clean(context,context['_wbs_universal_stage']):return False
    st=context['st'];state=st.session_state
    if stage==4:
        from core.integrity_review import ready
        if not ready(state,required=context['project_integrity_review_applies']()):return False
        if not context['wbs_editorial_ready_for_assessment']():return False
        identity='_wbs_next_after_review_'+str(state.get('current_project_id'))+'_'+str(state.get('_wbs_active_saved_session_row_id'))+'_'+str(state.get('active_format_id'))
        if state.get(identity)=='Skip optional assessment â€” Final Manuscript' or (state.get('active_format_id')=='novel_prose_novella' and state.get(identity)=='Skip optional assessment — Final Manuscript'):
            context['wbs_request_stage_change']('Isolation Guardrail',export_view=True)
        else:context['wbs_request_stage_change']('Publisher Assessment',export_view=False)
    else:
        target={1:'Sandbox',2:'Plot Architect',3:'Isolation Guardrail',5:'Isolation Guardrail'}[stage]
        context['wbs_request_stage_change'](target,export_view=stage==5)
    return True


def review_destination(context):
    if context['st'].session_state.get('active_format_id')=='short_story':return
    state=context['st'].session_state
    identity='_wbs_next_after_review_'+str(state.get('current_project_id'))+'_'+str(state.get('_wbs_active_saved_session_row_id'))+'_'+str(state.get('active_format_id'))
    novel=state.get('active_format_id')=='novel_prose_novella'
    if novel and state.get(identity)=='Skip optional assessment â€” Final Manuscript':state[identity]='Skip optional assessment — Final Manuscript'
    context['st'].radio('After Editorial Approval and Save' if novel else 'After editorial approval and save:',
        ['Optional Publisher Assessment','Skip optional assessment — Final Manuscript' if novel else 'Skip optional assessment â€” Final Manuscript'],key=identity)


def short_story_review_ready(context):
    """Exact saved manuscript, passing Integrity and existing editorial approvals."""
    state=context['st'].session_state
    if state.get('active_format_id')!='short_story':return False
    from core.integrity_review import ready,status
    from core.save_continue import clean
    try:
        if status(state.get('project_integrity_report'))!='PASS':return False
        return bool(ready(state,required=True) and clean(context,'editorial_review')
                    and context['wbs_editorial_ready_for_assessment']())
    except (ValueError,TypeError,KeyError):return False


def short_story_review_destinations(context, ui=None):
    if not short_story_review_ready(context):return
    ui=ui or context['st']
    columns=ui.columns(2)
    with columns[0]:
        assessment=ui.button('Continue to Publisher Assessment — Stage 5',key='wbs_ss_stage4_to_assessment',use_container_width=True)
    with columns[1]:
        final=ui.button('Skip Assessment — Continue to Final Manuscript — Stage 6',key='wbs_ss_stage4_to_final',use_container_width=True)
    if (assessment or final) and short_story_review_ready(context):
        context['wbs_request_stage_change']('Publisher Assessment' if assessment else 'Isolation Guardrail',export_view=False if assessment else True)


def saved_project_review(state):
    """Reopen late stages only for the exact owner-bound loaded saved script."""
    if state.get('demo_mode') or not state.get('_wbs_loaded_project_id'):
        return False
    from core.saved_scene_state import saved_snapshot_for_session,session_owner
    if not session_owner(state):return False
    saved = saved_snapshot_for_session(state)
    return bool(saved.get('current_project_id')
                and str(state.get('_wbs_loaded_project_id')) == str(state.get('current_project_id'))
                and str(saved.get('current_draft_output') or '').strip())

def publisher_review_access(context):
    return saved_project_review(context['st'].session_state) or context['wbs_editorial_ready_for_assessment']()
