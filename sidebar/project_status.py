"""Compact read-only project status. Never saves, approves or changes identity."""
from html import escape


def active_revision(namespace):
    state=namespace['st'].session_state
    project=str(state.get('current_project_id') or '')
    manuscript=str(state.get('_wbs_loaded_manuscript_version_id') or '')
    revision=manuscript or str(state.get('_wbs_active_saved_session_row_id') or state.get('_wbs_loaded_saved_session_id') or '')
    kind='manuscript_version' if manuscript else 'project_session'
    if not project or not revision:return None
    from core.navigation_display import read
    for item in read(namespace,'saved_list',namespace['get_saved_projects_versions_dropdown_items']):
        row=item.get('row') or {}
        if (item.get('type')==kind and str(row.get('id') or '')==revision
                and str(row.get('project_id') or '')==project):
            # Match the writer-facing V-number shown in the shared saved list.
            import re
            tag=re.search(r' — (V-\d+[A-Z]*)(?: —|$)',str(item.get('label') or ''))
            if tag:
                value=tag.group(1)[2:]
                return int(value) if value.isdigit() else value
            number=row.get('version_number')
            if type(number) is int and number>0:return number
    return None


def planned_scenes(snapshot):
    from core.project_state import active_format_id,saved_format_state
    fmt=active_format_id(snapshot);values=saved_format_state(snapshot)
    if fmt=='short_story':return 4
    structure=values.get('manuscript_structure') or {}
    if structure.get('format_id')==fmt and structure.get('units'):
        return len(structure['units'])
    for key in ('chapters','units'):
        if isinstance(values.get(key),list) and values[key]:return len(values[key])
    # Each format owns its parser; don't infer scene prose from arbitrary text.
    from importlib import import_module
    planned=import_module('formats.'+fmt+'.scenes').outline_parts(snapshot.get('plot_outline') or '')
    if planned:return len(planned)
    if fmt not in {'novel_prose_novella','biography_memoir','childrens_interactive_educational'}:return 4
    target=(values.get('structure_preferences') or {}).get('unit_target')
    return target if type(target) is int and target>0 else None


def pending_editor_changes(namespace):
    """Only active project/revision-scoped editor buffers affect persistence."""
    state=namespace['st'].session_state;fmt=state['active_format_id']
    from core.manuscript_structure import pending_edits
    from core.saved_scene_state import session_owner
    if pending_edits(dict(state)):return True
    from core.project_state import completed_scene_blocks
    writing=completed_scene_blocks(state)
    project=str(state.get('current_project_id') or '')
    revision=str(state.get('_wbs_active_saved_session_row_id') or '')
    if fmt=='short_story' and tuple(state.get('_wbs_ss_editor_identity') or ())==(revision,project,session_owner(state)):
        for n,text in (state.get('_wbs_ss_edit_buffers') or {}).items():
            if str(text)!=str(writing.get(int(n),'')):return True
        key=state.get('_wbs_ss_editor_widget_key');selected=state.get('_wbs_ss_selected')
        if key and key in state and str(state[key])!=str(writing.get(selected,'')):return True
    stage=state.get('project_stage')
    if stage=='Publisher Assessment':
        prefix='_wbs_publisher_review_'+project+'_'
        visible={str(k):v for k,v in state.items() if str(k).startswith(prefix) and isinstance(v,(str,bool))}
        if visible and visible!=(state.get('publisher_review_state') or {}):return True
    if stage=='Intake' and state.get('version_source_mode')=='Saved Manuscript':
        source=str(state.get('saved_version_source_text') or '').strip()
        key='wbs_saved_source_edit_'+fmt+'_'+namespace['get_text_signature'](source)[:12]
        if key in state and str(state[key])!=source:return True
    if stage in {'Drafting','Drafting Engine'}:
        selected=state.get('wbs_scene_edit_choice')
        if selected:
            n=None if selected=='Full Manuscript' else int(selected.rsplit(' ',1)[-1])
            source=str(state.get('current_draft_output') or '') if n is None else str(writing.get(n,''))
            key='wbs_scene_edit_'+str(n)+'_'+namespace['get_text_signature'](source)[:12]
            if key in state and str(state[key])!=source:return True
    if stage=='Rewrite Engine':
        choice=state.get('rewrite_scene_choice')
        if choice:
            key='editable_rewrite_source_'+choice.replace(' ','_')+'_'+str(state.get('manuscript_version'))
            source=str(state.get('current_draft_output') or '')
            if choice!='Full Manuscript':source=namespace['get_scene_beat_text'](source,int(choice.replace('Scene Beat ','')))
            if key in state and str(state[key])!=source:return True
    if stage=='Isolation Guardrail' and not state.get('export_view'):
        source=str(state.get('current_draft_output') or '').strip()
        tag=project+'_'+revision+'_'+namespace['get_text_signature'](source)[:18]
        for n,text in writing.items():
            key='wbs_stage4_edit_scene_'+str(n)+'_'+tag
            if key in state and str(state[key])!=str(text):return True
    return False


def project_status(namespace):
    state=namespace['st'].session_state
    from sidebar.summary import from_snapshot
    from core.word_count import read_saved_content
    row=None;verified=False;word_text='0';source='No saved revision'
    try:
        from core.navigation_display import read
        row,snapshot,content=read(namespace,'saved_status',lambda:read_saved_content(namespace))
        if row is not None:
            number=active_revision(namespace) or row['version_number'];word_text=f'{content.words:,}';source=content.source;verified=True
        else:
            number=None;snapshot={'active_format_id':state['active_format_id'],'scene_blocks':{}}
    except Exception:
        number=None;snapshot={'active_format_id':state['active_format_id'],'scene_blocks':{}}
        word_text='Unavailable';source='Exact saved revision could not be verified'
    summary=from_snapshot(snapshot)
    namespace['_wbs_saved_count_source']=source
    try:
        signature=namespace['wbs_save_state_signature']
        if row is not None and row.get('_wbs_content_record_type')=='manuscript_version':
            clean=(signature(dict(state))==state.get('_wbs_last_saved_work_signature')
                   and str(state.get('current_draft_output') or '')==content.text
                   and not pending_editor_changes(namespace))
        else:
            clean=(signature(dict(state))==signature(snapshot) and not pending_editor_changes(namespace))
    except (ValueError,TypeError,KeyError):clean=False
    saved=bool(verified and number and clean and str(snapshot.get('current_project_id') or state.get('current_project_id'))==str(state.get('current_project_id')))
    title=namespace['get_project_title_for_display']()
    if not state.get('current_project_id'):
        title=str(state.get('project_title_input') or title or '').strip()
    total=planned_scenes(snapshot)
    model = {'Project Title':str(title or 'Untitled Project'),
            'Writing Format':namespace['get_wbs_format_display_name'](state['active_format_id']),
            'Current Revision':'V-'+str(number) if number else ('Unverified' if state.get('current_project_id') else 'Unsaved'),
            'Saved Word Count':word_text,
            'Completed Scenes':str(summary.scene_count)+' of '+(str(total) if total is not None else '—'),
            'indicator':'Saved' if saved else 'Unsaved'}
    from core.membership_access import edition
    from core.membership_policy import MEMBERSHIPS
    tier=edition(state)
    if tier:model['Membership']=MEMBERSHIPS[tier].name
    elif state.get('_wbs_personal_api_launch'):model['Membership']='Edition requires owner review'
    if state.get('_wbs_credits_enabled'):
        from core.funded_api import status_fields,low_credit_notice
        if tier:model['Membership']={'trial':'Trial','developer':'Developer','studio':'Studio'}[tier]
        model.update(status_fields(state))
        notice=low_credit_notice(state)
        if notice:model['Writer Credit Notice']=notice
    return model


def refresh_project_status(namespace):
    model=project_status(namespace)
    parts=[]
    for key,value in model.items():
        if key=='indicator':continue
        displayed=escape(value)
        if key=='Writer Credit Notice':
            from core.personal_api import API_GUIDE
            displayed+=' <a style="white-space:nowrap" href="'+escape(API_GUIDE,quote=True)+'" target="_blank" rel="noopener noreferrer">Gemini API Key Setup ↗</a>'
        if key=='Saved Word Count':
            displayed='<span title="Exact saved revision: '+escape(namespace.get('_wbs_saved_count_source',''),quote=True)+'">'+displayed+'</span>'
        parts.append('<div style="margin:.2rem 0"><strong>'+escape(key)+':</strong> '+displayed+'</div>')
    rows=''.join(parts)
    content='<div><strong>Project Status</strong><span style="float:right;font-size:.75rem;opacity:.85">'+model['indicator']+'</span></div>'+rows
    for view in namespace.get('_wbs_project_status_views',[]):view.markdown(content,unsafe_allow_html=True)
    return model


def render_project_status(st,namespace):
    parent=namespace.get('_wbs_reference_status_group')
    if parent is None:parent=st.sidebar
    with parent.container(key='wbs_sidebar_project_status'):
        view=st.empty()
    namespace.setdefault('_wbs_project_status_views',[]).append(view)
    return refresh_project_status(namespace)
