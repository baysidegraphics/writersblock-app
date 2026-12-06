"""Page-specific Series Assignment presentation; original owned assignment API retained."""

def render(context):
    st = context['st']
    get_active_project_id = context['get_active_project_id']
    get_current_user_id = context['get_current_user_id']
    get_project_title_from_project_id = context['get_project_title_from_project_id']
    get_project_title = context['get_project_title']
    get_series_metadata_by_project = context['get_series_metadata_by_project']
    get_loaded_project_series_versions = context['get_loaded_project_series_versions']
    get_existing_series_names = context['get_existing_series_names']
    hashlib = context['hashlib']
    assign_saved_project_to_series = context['assign_saved_project_to_series']
    """Explicit series/reference selection, scoped to the loaded project ID."""
    project_id = str(get_active_project_id() or "")
    if not project_id or not get_current_user_id() or st.session_state.get("demo_mode"):
        return
    confirmed_title = get_project_title_from_project_id(project_id)
    if not confirmed_title or confirmed_title != get_project_title():
        st.caption("Load the saved project before changing its series.")
        return
    membership = get_series_metadata_by_project().get(project_id) or {}
    current_series = str(membership.get("series_name") or "")
    current_source = f"{membership.get('series_source_type') or ''}:{membership.get('series_source_id') or ''}"
    versions = get_loaded_project_series_versions(project_id)
    if not versions:
        st.caption("No saved versions of this project are available for a series reference.")
        return
    ui_prefix = f"wbs_series_save_{project_id}"
    with st.expander("Save Project Series", expanded=False):
        st.caption("Only the open project's saved versions are eligible. Your manuscript and version history are not changed.")
        loaded_id = str(st.session_state.get("_wbs_loaded_saved_session_id") or st.session_state.get("_wbs_active_saved_session_row_id") or "")
        loaded_manuscript_id = str(st.session_state.get("_wbs_loaded_manuscript_version_id") or "")
        loaded_key = (f"manuscript_version:{loaded_manuscript_id}" if loaded_manuscript_id else f"project_session:{loaded_id}")
        default_key = loaded_key if loaded_key in [v['key'] for v in versions] else current_source
        default_index = next((i for i,v in enumerate(versions) if v['key']==default_key),0)
        picked = versions[default_index]
        labels = [f"{v['label']} — {v['words']:,} words" for v in versions]
        series_col, name_col = st.columns([2,3],gap='medium')
        with series_col:
            mode=st.selectbox('Select Series:',['Create New Series','Select Current Series'],key=f"{ui_prefix}_mode")
        with name_col:
            if mode=='Create New Series':
                destination=st.text_input('New Series Name:',key=f"{ui_prefix}_new",max_chars=80).strip()
            else:
                selected_idx=st.selectbox('Current Series:',list(range(len(versions))),format_func=lambda i:labels[i],index=default_index,key=f"{ui_prefix}_current_version_{loaded_id or loaded_manuscript_id}")
                picked=versions[selected_idx]
                destination=current_series
        selection=destination
        if st.button("Save Project Series", key=f"{ui_prefix}_submit",
                     use_container_width=True, disabled=not destination):
            # Re-verify owner/project and selected revision. No foreign titles/IDs.
            if str(get_active_project_id() or "") != project_id or get_project_title_from_project_id(project_id) != confirmed_title:
                st.error("The open project changed; series assignment cancelled.")
            elif selection == "Standalone (Remove series link)" and not current_series:
                st.info("This project is already standalone.")
            else:
                try:
                    changed = assign_saved_project_to_series(project_id, destination, picked)
                except Exception as exc:
                    st.error(f"Series assignment was not saved: {exc}")
                else:
                    if not changed:
                        st.info("No change to the current series/version assignment.")
                    else:
                        st.session_state.project_scope = "Book in a Series" if destination else "Standalone Book"
                        st.session_state.series_name = destination
                        st.session_state.series_key = make_series_key(destination)
                        st.success("Series reference saved. Manuscripts and project versions were not modified.")
                        st.rerun()
