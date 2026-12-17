"""Recovered native 16-spread layout controls; source 8d936da editorial_review.py.
The same six templates and save/export callbacks remain authoritative.
"""

def render(context):
    DEFAULT_PICTURE_BOOK_PAGE_SIZE = context['DEFAULT_PICTURE_BOOK_PAGE_SIZE']
    PICTURE_BOOK_LAYOUT_TEMPLATES = context['PICTURE_BOOK_LAYOUT_TEMPLATES']
    PICTURE_BOOK_PAGE_SIZES = context['PICTURE_BOOK_PAGE_SIZES']
    build_picture_book_cue_script = context['build_picture_book_cue_script']
    build_picture_book_layout_docx_bytes = context['build_picture_book_layout_docx_bytes']
    build_picture_book_spreads_locally = context['build_picture_book_spreads_locally']
    full_version_only_notice = context['full_version_only_notice']
    get_picture_book_page_size_spec = context['get_picture_book_page_size_spec']
    get_project_title_for_display = context['get_project_title_for_display']
    get_text_signature = context['get_text_signature']
    normalize_picture_book_spreads = context['normalize_picture_book_spreads']
    picture_book_cues_docx_bytes = context['picture_book_cues_docx_bytes']
    render_picture_book_template_preview = context['render_picture_book_template_preview']
    require_product_access = context['require_product_access']
    safe_download_stem = context['safe_download_stem']
    save_current_project_session_to_supabase = context['save_current_project_session_to_supabase']
    save_picture_book_layout_to_supabase = context['save_picture_book_layout_to_supabase']
    st = context['st']
    st.markdown('---')
    st.subheader("🖼️ Children's Picture Book Layout Draft")
    st.markdown('**Illustration & Page Turn Markers**')
    include_picture_book_cues = st.checkbox('Include [ILLUSTRATION] and [PAGE TURN] planning markers', value=True, key='wbs_picture_book_export_cues')
    prepared_picture_book_script = build_picture_book_cue_script(st.session_state.current_draft_output, include_picture_book_cues)
    st.caption('Markers are planning suggestions, not a finished page design. Turn them off for a clean text-only manuscript. Neither choice changes saved versions.')
    if not st.session_state.get('demo_mode'):
        st.download_button('Download Picture Book Manuscript (.docx)', data=picture_book_cues_docx_bytes(get_project_title_for_display(), prepared_picture_book_script), file_name=f"{safe_download_stem(get_project_title_for_display(), 'picture_book')}_manuscript.docx", mime='application/vnd.openxmlformats-officedocument.wordprocessingml.document', key='wbs_picture_book_cues_download', use_container_width=True)
    st.caption('The project type selected in Concept Development automatically controls this output. Create the 32-page / 16-spread layout draft, edit story text, and add illustration direction. Layout creation is local and does not call Gemini.')
    page_size_options = list(PICTURE_BOOK_PAGE_SIZES.keys())
    saved_page_size = str(st.session_state.get('picture_book_page_size') or DEFAULT_PICTURE_BOOK_PAGE_SIZE)
    if saved_page_size not in page_size_options:
        saved_page_size = DEFAULT_PICTURE_BOOK_PAGE_SIZE
    selected_picture_book_page_size = st.selectbox('Picture Book Page Size:', page_size_options, index=page_size_options.index(saved_page_size), key='picture_book_page_size', help='8.5 x 8.5 uses square pages. 10 x 8 uses wider landscape pages. The selected size controls the on-screen spread proportions and layout-draft export.')
    selected_size_spec = get_picture_book_page_size_spec(selected_picture_book_page_size)
    st.caption(f"""Each page: {selected_size_spec['page_width']:g}" × {selected_size_spec['page_height']:g}". Two-page spread: {selected_size_spec['page_width'] * 2:g}" × {selected_size_spec['page_height']:g}".""")
    current_picture_book_signature = get_text_signature(st.session_state.current_draft_output)
    saved_picture_book_signature = st.session_state.get('picture_book_layout_source_signature', '')
    layout_is_current = bool(st.session_state.get('picture_book_layout_spreads') and saved_picture_book_signature and (saved_picture_book_signature == current_picture_book_signature))
    if st.session_state.get('picture_book_layout_spreads') and (not layout_is_current):
        st.warning('The manuscript has changed since this layout draft was built. Build the layout again before finalizing it.')
    generate_layout_label = 'Rebuild 32-Page Layout — No AI Charge' if st.session_state.get('picture_book_layout_spreads') else 'Build 32-Page Layout — No AI Charge'
    if st.button(generate_layout_label, key='generate_picture_book_layout_local', type='primary', use_container_width=True):
        require_product_access('safety')
        if not st.session_state.current_draft_output.strip():
            st.error('No completed manuscript is available for layout conversion.')
            st.stop()
        normalized_layout = build_picture_book_spreads_locally(st.session_state.current_draft_output)
        st.session_state.picture_book_layout_spreads = normalized_layout
        st.session_state.picture_book_layout_source_signature = current_picture_book_signature
        st.session_state.picture_book_layout_preview_id += 1
        if not st.session_state.get('demo_mode'):
            save_picture_book_layout_to_supabase(normalized_layout, selected_picture_book_page_size)
            save_current_project_session_to_supabase()
        st.rerun()
    if layout_is_current:
        st.info('32-page planning structure: 16 editable spreads. Each spread can use a different standard layout template.')
        edited_spreads = []
        for spread in normalize_picture_book_spreads(st.session_state.picture_book_layout_spreads):
            spread_number = spread['spread_number']
            with st.expander(f"Spread {spread_number} — Pages {spread['pages']}", expanded=spread_number == 1):
                template = st.selectbox('Text / Image Position Template:', PICTURE_BOOK_LAYOUT_TEMPLATES, index=PICTURE_BOOK_LAYOUT_TEMPLATES.index(spread['template']) if spread['template'] in PICTURE_BOOK_LAYOUT_TEMPLATES else 0, key=f'picture_book_template_{st.session_state.picture_book_layout_preview_id}_{spread_number}')
                render_picture_book_template_preview(template, selected_picture_book_page_size)
                story_text = st.text_area('Story Text for This Spread:', value=spread.get('story_text', ''), height=130, key=f'picture_book_text_{st.session_state.picture_book_layout_preview_id}_{spread_number}')
                illustration_direction = st.text_area('Illustration Direction:', value=spread.get('illustration_direction', ''), height=110, key=f'picture_book_illustration_{st.session_state.picture_book_layout_preview_id}_{spread_number}')
                edited_spreads.append({'spread_number': spread_number, 'pages': spread['pages'], 'template': template, 'story_text': story_text.strip(), 'illustration_direction': illustration_direction.strip()})
        st.session_state.picture_book_layout_spreads = edited_spreads
        if st.button('Save Picture Book Layout Draft 💾', key='save_picture_book_layout_edits', use_container_width=True):
            if st.session_state.get('demo_mode'):
                full_version_only_notice('Saved Projects')
            else:
                result = save_picture_book_layout_to_supabase(edited_spreads, selected_picture_book_page_size)
                if result:
                    st.session_state.picture_book_layout_preview_id += 1
                    save_current_project_session_to_supabase()
                    st.success("Children's Picture Book layout draft saved.")
                    st.rerun()
        picture_book_docx_bytes = build_picture_book_layout_docx_bytes(get_project_title_for_display(), edited_spreads, selected_picture_book_page_size)
        picture_book_stem = safe_download_stem(get_project_title_for_display(), 'children_picture_book')
        if st.session_state.get('demo_mode'):
            if st.button('Download Picture Book Layout Draft (.docx) 🔒', key='trial_picture_book_layout_download_notice', type='primary', use_container_width=True):
                full_version_only_notice('Manuscript Printout')
        else:
            st.download_button(label='Download Picture Book Layout Draft (.docx)', data=picture_book_docx_bytes, file_name=f'{picture_book_stem}_layout_draft.docx', mime='application/vnd.openxmlformats-officedocument.wordprocessingml.document', type='primary', use_container_width=True)
