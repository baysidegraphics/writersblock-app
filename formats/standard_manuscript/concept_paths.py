"""Standard Manuscript-owned existing first-path generation, invoked by Concept Continue."""

def continue_from_concept(context):
    if context['st'].session_state.get('active_format_id') != 'standard_manuscript':
        raise ValueError('Standard Manuscript generation used for another format')
    DEFAULT_PICTURE_BOOK_PAGE_SIZE = context['DEFAULT_PICTURE_BOOK_PAGE_SIZE']
    WBS_MODEL_IMPORT_ERROR = context['WBS_MODEL_IMPORT_ERROR']
    count_words = context['count_words']
    create_bridge_adapter = context['create_bridge_adapter']
    get_active_format_development_context = context['get_active_format_development_context']
    get_active_project_id = context['get_active_project_id']
    get_full_project_continuity_context = context['get_full_project_continuity_context']
    get_project_title = context['get_project_title']
    get_project_title_for_display = context['get_project_title_for_display']
    get_scripting_format_context = context['get_scripting_format_context']
    get_series_aware_story_seed = context['get_series_aware_story_seed']
    mark_demo_action_used = context['mark_demo_action_used']
    refresh_quill_template_context = context['refresh_quill_template_context']
    require_demo_action_available = context['require_demo_action_available']
    require_product_access = context['require_product_access']
    sandbox_output_is_usable = context['sandbox_output_is_usable']
    save_current_project_session_to_supabase = context['save_current_project_session_to_supabase']
    save_project_to_supabase = context['save_project_to_supabase']
    save_series_metadata_for_project = context['save_series_metadata_for_project']
    st = context['st']
    time = context['time']
    wbs_can_generate_first_paths_for_saved_concept = context['wbs_can_generate_first_paths_for_saved_concept']
    wbs_get_saved_concept_setup_audit = context['wbs_get_saved_concept_setup_audit']
    wbs_has_saved_master = context['wbs_has_saved_master']
    wbs_request_stage_change = context['wbs_request_stage_change']
    wbs_work_has_changed = context['wbs_work_has_changed']
    concept_ui = context['get_active_concept_ui']()
    _wbs_is_loaded_project = bool(get_active_project_id())
    _wbs_has_saved_paths = _wbs_is_loaded_project and isinstance(st.session_state.get('sandbox_slates'), dict) and sandbox_output_is_usable(st.session_state.get('sandbox_slates'))
    if _wbs_has_saved_paths:
        if wbs_has_saved_master() is not True or wbs_work_has_changed() is not False:
            st.error("These scripting paths or concept changes are not yet saved. Use 'Save Project Changes As A New Version' above, then continue to Scripting. No AI regeneration is required.")
            return False
        wbs_request_stage_change('Sandbox')
        return True
    _wbs_create_saved_first_paths = False
    if _wbs_is_loaded_project:
        _wbs_create_saved_first_paths, _wbs_first_paths_error = wbs_can_generate_first_paths_for_saved_concept()
        if not _wbs_create_saved_first_paths:
            st.error(_wbs_first_paths_error)
            return False
        _audit = wbs_get_saved_concept_setup_audit()
        if not _audit.get('ok'):
            st.error((_audit.get('message') or 'Cannot verify saved setup.') + ' No AI generation was started.')
            return False
        if _audit.get('missing'):
            st.error('This saved revision is missing Development Setup selections: ' + ', '.join((label for _, label in _audit['missing'][:12])) + '. The displayed template defaults are NOT proven to be your original instructions. No AI generation was started. Review the saved Setup audit.')
            return False
    require_product_access('sandbox')
    require_demo_action_available('sandbox')
    selected_source_mode = str(st.session_state.get('version_source_mode') or st.session_state.get('starting_source_mode') or 'Custom Plot Line')
    if selected_source_mode == 'Saved Manuscript':
        selected_source_text = str(st.session_state.get('saved_version_source_text') or '').strip()
        if not selected_source_text:
            st.error('No current saved manuscript is available. Load a saved version or choose another starting source.')
            return False
        st.session_state.story_seed = selected_source_text
    elif selected_source_mode in {'Replacement Draft / Manuscript', 'Existing Draft / Manuscript'}:
        selected_source_text = str(st.session_state.get('imported_source_text') or '').strip()
        if not selected_source_text:
            st.error('Please upload a DOCX or TXT replacement draft before developing this version.')
            return False
        st.session_state.story_seed = selected_source_text
    elif selected_source_mode in {'Custom Plot Line', 'Quill Assisted'}:
        selected_source_text = str(st.session_state.get('story_seed') or '').strip()
        if not selected_source_text:
            st.error('Please enter or generate a starting point before continuing.')
            return False
    st.session_state.plot_outline = None
    st.session_state.current_draft_output = ''
    st.session_state.rewritten_manuscript = ''
    st.session_state.manuscript_text = ''
    st.session_state.current_processing_beat = 0
    st.session_state.total_beats = 0
    st.session_state.manuscript_version = 0
    st.session_state.picture_book_layout_spreads = []
    st.session_state.picture_book_layout_source_signature = ''
    st.session_state.picture_book_layout_preview_id = 0
    st.session_state.picture_book_page_size = DEFAULT_PICTURE_BOOK_PAGE_SIZE
    if not get_project_title():
        st.error('Please name this project before continuing.')
        return False
    if not st.session_state.get('wbs_project_original_concept'):
        st.session_state.wbs_project_original_concept = str(st.session_state.story_seed or '').strip()
    if not st.session_state.story_seed.strip():
        source_noun = str(concept_ui.get('source_noun') or 'project premise')
        st.error(f'Please enter a {source_noun} or upload an existing source before continuing.')
        return False
    if st.session_state.get('version_source_mode') in {'Custom Plot Line', 'Quill Assisted'} and count_words(st.session_state.story_seed) > 1000:
        st.error('Please reduce the Concept Development entry to 1,000 words or fewer before continuing.')
        return False
    with st.spinner(str(concept_ui.get('spinner') or 'Developing project paths...')):
        time.sleep(1)
        if create_bridge_adapter is None:
            st.error(f'WritersBlock Model is unavailable. {WBS_MODEL_IMPORT_ERROR}')
            return False
        try:
            _wbs_bridge_adapter = create_bridge_adapter(backend=st.session_state.backend)
            _wbs_bridge_result = _wbs_bridge_adapter.execute('Generate sandbox paths', st.session_state, prepared_context={'series_aware_story_seed': get_series_aware_story_seed(), 'scripting_format_context': get_scripting_format_context(), 'format_development_context': get_full_project_continuity_context() + '\n\nSTAGE 2 — THREE SOURCE FIELDS GOVERN THE PLOT (ALL WRITING FORMATS):\n' + 'MANDATORY AUTHOR MATERIAL, verbatim as entered (do not summarize or omit):\n' + 'STORY PREMISE / ORIGINAL SOURCE:\n' + str(st.session_state.get('story_seed') or '') + '\n\nCENTRAL CONFLICT AND SUBPLOT / OTHER STAGE 1 DEVELOPMENT FIELDS:\n' + get_active_format_development_context() + '\n\nNON-NEGOTIABLE GENERATION RULES:\n' + "Treat the author's Story Premise, Central Conflict and Subplot as ONE binding story specification. " + 'Each of the three generated Plot Architecture options (A/B/C) must include ALL explicit substantive ' + 'events and plot facts from ALL THREE fields; inclusion is the default, never condensation by deletion. ' + "Follow the author's actual story sequence and causality from origin through development, climax, aftermath, " + 'and FINAL outcome. Never stop at an earlier dramatic event when the premise continues beyond it. ' + 'A reveal may be moved for suspense only if the original event itself is still depicted or clearly accounted for. ' + 'Keep named characters, their relationships, setting, periods, identity changes, technical discoveries, ' + 'antagonists, supporting characters, subplot beats, consequences and resolutions. ' + 'Do NOT write a loosely inspired interpretation, a replacement story, a generic theme discussion, ' + 'or a different ending. Enhance and connect the supplied material with meaningful additional ' + 'developments, subplots, rising action and twists that DO NOT contradict it. ' + 'Plot A/B/C differ in pacing, scene emphasis, order of revelation and dramatic construction ONLY; ' + "the writer's events and outcome remain the same in every option. " + 'For EACH option, describe explicitly the opening/origin, central conflict, subplot development, ' + 'major turning points, climax, aftermath, and author-specified final outcome IN STORY TERMS. ' + 'Before responding, audit each option against EVERY significant source event and detail, ' + 'especially the FIRST and LAST paragraphs and every stated subplot. Expand missing items before returning. ' + "When the original has no specified outcome, propose one without presenting it as the author's fact. " + 'Do not print these internal instructions; output only the three writer-facing plot options.\n', 'quill_format_instructions': st.session_state.get('quill_format_instructions', ''), 'quill_template_context': refresh_quill_template_context()}, action_payload={'tone_style': st.session_state.tone_style, 'author_style': st.session_state.author_style})
        except Exception as exc:
            st.error('Standard Manuscript path generation could not be completed: ' + str(exc))
            return False
        if not _wbs_bridge_result.success:
            st.error('WritersBlock Model Bridge could not generate the sandbox paths. ' + (_wbs_bridge_result.error or 'Unknown bridge error.'))
            return False
        st.session_state.sandbox_slates = _wbs_bridge_result.output
        st.session_state['_wbs_agent_bridge_last_operation'] = _wbs_bridge_result.backend_operation or ''
        st.session_state['_wbs_agent_bridge_last_success'] = True
        if not sandbox_output_is_usable(st.session_state.sandbox_slates):
            st.error('Quill did not return three usable paths. Nothing was saved.')
            return False
        mark_demo_action_used('sandbox')
        if _wbs_create_saved_first_paths:
            first_paths_save = save_current_project_session_to_supabase(version_name='First Scripting Paths', save_as_new_version=False)
            if not first_paths_save or getattr(first_paths_save, 'unchanged', False):
                st.error("Generated paths remain in this session but were NOT saved. Use 'Save Project Changes As A New Version' above to retry the save without another AI generation.")
                return False
            st.session_state.project_saved_notice = True
            wbs_request_stage_change('Sandbox')
            return True
        if get_active_project_id():
            st.error('Existing project detected. No new project was created or saved.')
            return False
        new_project_result = save_project_to_supabase(project_title=get_project_title_for_display()[:80], project_type=st.session_state.format_type)
        if not new_project_result or not get_active_project_id():
            st.error('New project creation could not be confirmed. Scripting was not opened.')
            return False
        if st.session_state.get('project_scope') == 'Book in a Series':
            save_series_metadata_for_project(st.session_state.get('current_project_id'))
        paths_checkpoint = save_current_project_session_to_supabase(version_name='First Scripting Paths', save_as_new_version=False)
        if not paths_checkpoint:
            st.error('Generated paths were not saved. Stage 2 was not opened. Retry saving without regenerating.')
            return False
        st.session_state.project_saved_notice = True
        wbs_request_stage_change('Sandbox')
    return True
