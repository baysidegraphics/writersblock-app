"""Current-project read-only preview inside the retained Saved Version Manager."""
import json
import base64
from pathlib import Path
from datetime import datetime
from copy import deepcopy
from core.text import count_words
from core.word_count import authoritative_content

NO_PROJECT='No project selected. Please load or create a story to view its saved versions.'
NO_VERSIONS='No saved versions are available for this story.'

def entries(context, manuscripts):
    state=context['st'].session_state
    project=str(state.get('current_project_id') or '')
    owner=str(context['get_current_user_id']() or '')
    if not project or not owner:return []
    rows=[('manuscript_version',row) for row in manuscripts or []]
    rows += [('project_session',row) for row in context['get_saved_project_sessions_for_dropdown']() or []]
    result=[];seen=set()
    for kind,row in rows:
        if str(row.get('project_id') or '')!=project or str(row.get('user_id') or '')!=owner:continue
        identity=(kind,str(row.get('id') or ''))
        if not identity[1] or identity in seen:continue
        seen.add(identity)
        if kind=='project_session':
            try:
                snapshot=json.loads(row.get('draft_content') or '{}')
                text=authoritative_content(snapshot).text
            except (ValueError,TypeError,KeyError):continue
        else:text=str(row.get('manuscript_content') or '')
        number=row.get('version_number')
        if type(number)!=int or number<1:continue
        date=str(row.get('created_at') or '')
        try:stamp=datetime.fromisoformat(date.replace('Z','+00:00')).timestamp()
        except ValueError:stamp=0
        result.append(dict(id=identity,revision=number,date=date or 'Date unavailable',text=text,words=count_words(text),stamp=stamp))
    return sorted(result,key=lambda x:(x['stamp'],x['revision'],x['id']),reverse=True)

def preview(context, manuscripts):
    st=context['st'];project=str(st.session_state.get('current_project_id') or '')
    with st.container(key='wbs_saved_version_preview',border=True):
        st.markdown('**Preview saved versions of this story**')
        if not project:
            st.info(NO_PROJECT);return
        items=entries(context,manuscripts)
        if not items:
            st.info(NO_VERSIONS);return
        lookup={str(item['id']):item for item in items}
        def label(key):
            item=lookup[key]
            return f"V-{item['revision']} — {item['date']} — {item['words']:,} words"+(' — Saved Project' if item['id'][0]=='project_session' else ' — Manuscript')
        selected=st.selectbox('Preview saved versions of this story',list(lookup),format_func=label,key='wbs_version_preview_selection_'+project,label_visibility='collapsed')
        item=lookup[selected]
        st.caption(f"Revision V-{item['revision']} | Saved {item['date']} | Saved Word Count: {item['words']:,}")
        st.text_area('Read-only saved writing',value=item['text'],height=420,disabled=True,key='wbs_version_preview_text_'+project+'_'+str(item['id']))
        confirmation=st.checkbox('Restore this version for further editing',key='wbs_manager_restore_confirm_'+project+'_'+str(item['id']))
        if not confirmation:
            st.warning('Please confirm by checking the box above before saving the restored version, or select Return to Current Version')
        if st.button('Save Restored Version',key='wbs_manager_restore_selected',disabled=not confirmation):
            if restore_selected(context,item['id'],confirmed=confirmation):st.rerun()


def render(context):
    st=context['st']
    if st.session_state.get('current_project_id'):remember_current(context)
    st.markdown(STYLE,unsafe_allow_html=True)
    with st.container(key='wbs_version_manager_panel',border=True):
        banner=Path(__file__).resolve().parents[1]/'assets'/'saved-version-manager.png'
        data=base64.b64encode(banner.read_bytes()).decode('ascii')
        st.markdown(f'<img alt="Saved Version Manager" src="data:image/png;base64,{data}" style="display:block;width:88%;max-width:960px;height:auto;margin:0 auto -1.5rem;background:transparent;">',unsafe_allow_html=True)
        preview(context,context['get_manuscript_versions_for_current_project']() if st.session_state.get('current_project_id') else [])
        _,center,_=st.columns([1,2,1])
        with center:
            if st.button('Return to Current Version',key='wbs_version_manager_return',use_container_width=True):
                if return_current(context):st.rerun()

STYLE='<style>.st-key-wbs_version_manager_panel{background:#F0EBE3!important;padding:18px;border-radius:14px;color:black;}.st-key-wbs_version_manager_panel :is(h2,p,span,label){color:black!important;}.st-key-wbs_version_manager_panel :is(input,textarea,[data-baseweb="select"] > div,button,summary){background:#71685D!important;color:white!important;}.st-key-wbs_version_manager_panel :is(button,summary,[data-baseweb="select"]) *{color:white!important;}.st-key-wbs_version_manager_panel h2{background:#1B3658!important;color:white!important;padding:12px;border-radius:5px;}</style>'


_RETURN='_wbs_version_manager_returnpoint'

def _writer_key(context,key):
    if key==_RETURN or key.startswith(('wbs_manager_','wbs_version_preview_','_wbs_version_manager_')):return False
    if key.startswith(('wbs_quill_','_wbs_quill_')):return False
    if key.startswith(('wbs_','_wbs_')) and isinstance(context['st'].session_state.get(key),bool) and key not in context.get('WBS_WRITER_CHANGE_KEYS',()):return False
    return (key in context.get('WBS_WRITER_CHANGE_KEYS',())
        or key.startswith(('_wbs_','wbs_','starting_source_','format_','current_','loaded_','project_','story_','saved_','imported_','chosen_','sandbox_','scene_','completed_','manuscript_','rewritten_','final_'))
        or key in ('show_saved_version_manager','export_view','version_source_mode','starting_source_mode'))

def capture_current(context):
    state=context['st'].session_state
    snapshot=context['get_project_session_snapshot']()
    keys=set(snapshot)|set(context.get('WBS_WRITER_CHANGE_KEYS',()))
    values={k:deepcopy(v) for k,v in state.items() if _writer_key(context,k) or (k in keys and k!=_RETURN)}
    return dict(owner=str(context['get_current_user_id']() or ''),project=str(state.get('current_project_id') or ''),values=values)

def remember_current(context):
    state=context['st'].session_state
    point=state.get(_RETURN)
    if not point or point.get('owner')!=str(context['get_current_user_id']() or '') or point.get('project')!=str(state.get('current_project_id') or ''):
        state[_RETURN]=capture_current(context)

def _restore_state(context,point):
    state=context['st'].session_state
    for key in list(state):
        if key!=_RETURN and _writer_key(context,key) and key not in point['values']:state.pop(key,None)
    for key,value in point['values'].items():state[key]=deepcopy(value)

def return_current(context):
    state=context['st'].session_state;point=state.get(_RETURN)
    if point:
        if point['owner']!=str(context['get_current_user_id']() or '') or point['project']!=str(state.get('current_project_id') or ''):
            context['st'].error('The active project or owner changed. Return was refused.');return False
        _restore_state(context,point)
    state.pop(_RETURN,None)
    state['show_saved_version_manager']=False
    return True

def restore_selected(context,identity,*,confirmed=False):
    st=context['st'];state=st.session_state
    if not confirmed:return False
    remember_current(context)
    before=capture_current(context);point=deepcopy(state[_RETURN])
    try:
        project=str(state.get('current_project_id') or '');owner=str(context['get_current_user_id']() or '')
        sessions=context['get_saved_project_sessions_for_dropdown']() or []
        manuscripts=context['get_manuscript_versions_for_current_project']() or []
        item=next((e for e in entries(context,manuscripts) if tuple(e['id'])==tuple(identity)),None)
        if not item:raise ValueError('The selected saved version is no longer available for this project and owner.')
        if identity[0]=='project_session':
            row=next((r for r in sessions if str(r.get('id'))==identity[1] and str(r.get('project_id'))==project and str(r.get('user_id'))==owner),None)
        else:
            selected=next((r for r in manuscripts if str(r.get('id'))==identity[1] and str(r.get('project_id'))==project and str(r.get('user_id'))==owner),None)
            row=context['get_latest_saved_project_session_for_project'](project,
                version_name=context['get_manuscript_branch_name'](selected),
                checkpoint_created_at=selected.get('created_at'),checkpoint_version=selected.get('version_number'),checkpoint_text=item['text'])
            if not row or json.loads(row.get('draft_content') or '{}').get('current_draft_output')!=item['text']:
                raise ValueError('The exact saved project context for this manuscript checkpoint is unavailable. Preview remains available; no working revision was created.')
        if not row:raise ValueError('Saved project context is unavailable.')
        valid,message=context['wbs_saved_project_identity_preflight'](row)
        if not valid:raise ValueError(message)
        if not context['load_saved_project_session_to_state'](row):raise ValueError('The saved version could not be loaded safely.')
        if authoritative_content(context['get_project_session_snapshot']()).text!=item['text']:
            raise ValueError('Loaded writing differs from the selected saved text. Restoration was cancelled.')
        from core.project_state import completed_scene_blocks
        snapshot=context['get_project_session_snapshot']()
        destination='Plot Architect' if completed_scene_blocks(snapshot) else ('Sandbox' if snapshot.get('chosen_option') and snapshot.get('sandbox_slates') else 'Intake')
        state['project_stage']=destination;state['export_view']=False
        result=context['save_current_project_session_to_supabase'](version_name=f"Restored from V-{item['revision']}",save_as_new_version=True)
        if not result or getattr(result,'unchanged',False) or str(state.get('_wbs_active_saved_session_row_id') or '')==str(row.get('id') or ''):
            raise ValueError('A separate working revision was not confirmed. Existing saved versions were not overwritten.')
        state[_RETURN]=point;state['show_saved_version_manager']=False
        return True
    except Exception as exc:
        _restore_state(context,before);state[_RETURN]=point
        st.error('Restore refused: '+str(exc));return False

STYLE += '<style>.st-key-wbs_version_manager_panel.st-key-wbs_version_manager_panel h2,.st-key-wbs_version_manager_panel.st-key-wbs_version_manager_panel h2 *{color:#FFFFFF!important;}.st-key-wbs_version_manager_panel [class*="st-key-wbs_manager_restore_confirm_"] label:has(input:not(:checked)) > span:first-of-type,.st-key-wbs_version_manager_panel [class*="st-key-wbs_manager_restore_confirm_"] [data-baseweb="checkbox"]:has(input:not(:checked)) > :nth-child(2){background:transparent!important;border:1px solid #000000!important;}</style>'

STYLE += '<style>.st-key-wbs_version_manager_panel.st-key-wbs_version_manager_panel h2{font-size:1.15rem!important;font-weight:700!important;line-height:1.3!important;padding:10px 12px!important;margin:0 0 .6rem!important;min-height:0!important;}.st-key-wbs_version_manager_panel.st-key-wbs_version_manager_panel h2 *{font-size:inherit!important;color:#FFFFFF!important;}</style>'

STYLE += '<style>body:has(.st-key-wbs_version_manager_panel) section[data-testid="stSidebar"] [class*="st-key-nav_"] button{background:#71685D!important;border-color:#71685D!important;color:#FFFFFF!important;}body:has(.st-key-wbs_version_manager_panel) section[data-testid="stSidebar"] .st-key-sidebar_saved_version_manager_shortcut button{background:var(--wbs-active,#008CFF)!important;border-color:var(--wbs-active,#008CFF)!important;color:#FFFFFF!important;}</style>'
