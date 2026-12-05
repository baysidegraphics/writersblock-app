"""Recovered original Audiobook production tool; approved saved manuscript only.

Source: original app.py Audiobook Theatre Production Layout branch. Provider,
ownership and persistence use existing context services; no startup or credentials.
"""
def render(context):
    st=context['st'];state=st.session_state
    if state.get('active_format_id')!='audiobook':
        raise ValueError('Audiobook production is isolated to its writing format')
    if state.get('demo_mode') or not context['wbs_editorial_ready_for_assessment']():
        st.warning('Approve the exact saved audiobook manuscript before opening production tools.');return
    from core.saved_scene_state import saved_snapshot_for_session
    saved=saved_snapshot_for_session(state)
    if not saved or state.get('current_draft_output')!=saved.get('current_draft_output'):
        st.warning('Save and approve the current audiobook manuscript before production conversion.');return
    state.setdefault('audiobook_production_preview_id',0)
    get_text_signature=context['get_text_signature']
    get_active_project_id=context['get_active_project_id']
    get_project_title_for_display=context['get_project_title_for_display']
    build_audiobook_production_docx_bytes=context['build_audiobook_production_docx_bytes']
    count_words=context['count_words']
    safe_download_stem=context['safe_download_stem']
    save_project_draft_to_supabase=context['save_project_draft_to_supabase']
    save_current_project_session_to_supabase=context['save_current_project_session_to_supabase']
    get_audiobook_production_instruction=context['get_audiobook_production_instruction']
    ai_output_is_usable=context['ai_output_is_usable']
    require_product_access=context['require_product_access']
    full_version_only_notice=context['full_version_only_notice']
    from .stage_layout import heading_group
    heading_group(st,'🎙️ Audiobook Theatre Production Layout','The Audio Book project type automatically outputs an Audiobook Theatre Production Script. There is no alternate output-format selector.',class_name='wbs-audio-production-heading')
    selected_cue_level = st.selectbox('Production Cue Level:', ['Clean Voices Only', 'Voices + Minimal SFX', 'Full Audiobook Theatre Cues'], index=['Clean Voices Only', 'Voices + Minimal SFX', 'Full Audiobook Theatre Cues'].index(st.session_state.get('audiobook_production_cue_level', 'Voices + Minimal SFX') if st.session_state.get('audiobook_production_cue_level', 'Voices + Minimal SFX') in ['Clean Voices Only', 'Voices + Minimal SFX', 'Full Audiobook Theatre Cues'] else 'Voices + Minimal SFX'), key='audiobook_production_cue_level_select')
    current_production_source_signature = get_text_signature(st.session_state.current_draft_output)
    saved_production_signature = st.session_state.get('audiobook_production_source_signature', '')
    production_script_is_current = bool(st.session_state.get('audiobook_production_script', '').strip() and saved_production_signature and (saved_production_signature == current_production_source_signature))
    if st.session_state.get('audiobook_production_script', '').strip() and (not production_script_is_current):
        st.warning('The manuscript has changed since this production script was generated. Generate it again before downloading or recording.')
    production_button_label = 'Refresh Production Script 🎙️' if st.session_state.get('audiobook_production_script', '').strip() else 'Generate Production Script 🎙️'
    if st.button(production_button_label, key='generate_audiobook_production_script', type='primary', use_container_width=True):
        require_product_access('safety')
        if not st.session_state.current_draft_output.strip():
            st.error('No current manuscript is available for production conversion.')
            st.stop()
        with st.spinner('Converting the manuscript into an Audiobook Theatre production layout...'):
            try:
                production_output = st.session_state.backend.run_rewrite_engine(source_text=st.session_state.current_draft_output, rewrite_mode='Direct Script Change / Obey My Instructions Exactly', scene_choice='Full Manuscript', custom_instruction=get_audiobook_production_instruction(selected_cue_level), target_length='Keep Current Length', custom_target_word_count=None, tone_style=st.session_state.tone_style, author_style=st.session_state.author_style)
            except Exception as e:
                st.error(f'Production layout conversion failed: {e}')
                st.stop()
        if not ai_output_is_usable(production_output):
            st.error('The production layout conversion did not return usable text. The manuscript was not changed and no production script was saved.')
            st.stop()
        st.session_state.audiobook_production_script = str(production_output).strip()
        st.session_state.audiobook_production_source_signature = current_production_source_signature
        st.session_state.audiobook_production_cue_level = selected_cue_level
        st.session_state.audiobook_production_preview_id += 1
        project_id = get_active_project_id()
        if project_id:
            save_project_draft_to_supabase(project_id=project_id, draft_title='Audiobook Theatre Production Script', draft_type='audiobook_production_script', draft_content=st.session_state.audiobook_production_script)
        save_current_project_session_to_supabase()
        st.rerun()
    if production_script_is_current:
        edited_production_script = st.text_area('Review / Edit Production Script:', value=st.session_state.audiobook_production_script, height=500, key=f'audiobook_production_script_editor_{st.session_state.audiobook_production_preview_id}')
        st.session_state.audiobook_production_script = edited_production_script
        st.caption(f'Production Script Words: {count_words(st.session_state.audiobook_production_script):,}')
        if st.button('Save Production Script Edits 💾', key='save_audiobook_production_edits', use_container_width=True):
            project_id = get_active_project_id()
            if project_id:
                save_project_draft_to_supabase(project_id=project_id, draft_title='Audiobook Theatre Production Script - Edited', draft_type='audiobook_production_script', draft_content=st.session_state.audiobook_production_script)
            save_current_project_session_to_supabase()
            st.success('Production script edits saved.')
        project_stem = safe_download_stem(get_project_title_for_display(), 'audiobook')
        production_docx_bytes = build_audiobook_production_docx_bytes(get_project_title_for_display(), st.session_state.audiobook_production_script)
        if st.session_state.get('demo_mode'):
            if st.button('Download Audiobook Theatre Production Script (.docx) 🔒', key='trial_audiobook_printout_notice', type='primary', use_container_width=True):
                full_version_only_notice('Manuscript Printout')
        else:
            st.download_button(label='Download Final Audiobook Theatre Production Script (.docx)', data=production_docx_bytes, file_name=f'{project_stem}_audiobook_theatre_production_script.docx', mime='application/vnd.openxmlformats-officedocument.wordprocessingml.document', type='primary', use_container_width=True)
