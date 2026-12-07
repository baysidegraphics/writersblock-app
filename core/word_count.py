"""Word-count source selection over one persisted revision, never editor caches.

Use the existing Unicode word-boundary counter. A saved manuscript supersedes
planning/input text; plot outlines never supersede writing content.
Navigation, reports, imported alternatives and numerical cache fields do not
participate. No content is written, regenerated or combined by these helpers.
"""
from dataclasses import dataclass
import json
from core.text import count_words

@dataclass(frozen=True)
class Content:
    text: str
    source: str
    @property
    def words(self):return count_words(self.text)


def text_field(snapshot,key):
    value=snapshot.get(key)
    if value is None:return ''
    if not isinstance(value,str):raise ValueError('Saved text field is not textual: '+key)
    return value


def starting_content(snapshot):
    mode=str(snapshot.get('version_source_mode') or snapshot.get('starting_source_mode') or 'Custom Plot Line')
    if mode=='Saved Manuscript':return Content(text_field(snapshot,'saved_version_source_text'),'saved starting manuscript source')
    if mode in {'Replacement Draft / Manuscript','Existing Draft / Manuscript'}:
        return Content(text_field(snapshot,'imported_source_text'),'saved imported starting source')
    return Content(text_field(snapshot,'story_seed'),'saved storyline')


def authoritative_content(snapshot):
    """Choose one actual text artifact from this revision, without summing copies."""
    from core.project_state import active_format_id,completed_scene_blocks
    from importlib import import_module
    fmt=active_format_id(snapshot)
    manuscript=text_field(snapshot,'current_draft_output')
    blocks=completed_scene_blocks(snapshot)
    scenes=import_module('formats.'+fmt+'.scenes').manuscript(blocks)
    if fmt in {'podcast_script','screenplay','stage_play'}:
        ordered_text=import_module('formats.'+fmt+'.scenes').ordered_text
        scenes=ordered_text(snapshot,blocks)
    if blocks:
        if manuscript and manuscript!=scenes:
            # Legacy partial writing can retain a protected original input in
            # current_draft_output. That input is not newly written scene text.
            inputs={str(snapshot.get(k) or '') for k in ('saved_version_source_text','imported_source_text')}
            if manuscript not in inputs:
                raise ValueError('Saved manuscript and scene text disagree; an authoritative saved count cannot be verified.')
            return Content(scenes,'saved scenes (original input excluded)')
        return Content(manuscript or scenes,'saved manuscript')
    # Older unstructured drafts are genuine writing only with stored writing
    # evidence. A copied/imported source by itself is not a drafted manuscript.
    checkpoint=snapshot.get('current_manuscript_save_version') or snapshot.get('manuscript_version') or 0
    written_stage=str(snapshot.get('project_stage') or '') in {'Plot Architect','Drafting','Drafting Engine','Isolation Guardrail','Revision Engine','Rewrite Engine','Publisher Assessment'}
    inputs={str(snapshot.get(k) or '') for k in ('saved_version_source_text','imported_source_text')}
    if manuscript.strip() and ((type(checkpoint) is int and checkpoint>0) or (written_stage and manuscript not in inputs)):
        return Content(manuscript,'saved unstructured manuscript')
    return starting_content(snapshot)


def read_saved_content(namespace):
    """Read only the active, owned project-session row; never another version."""
    state=namespace['st'].session_state
    project=str(state.get('current_project_id') or '')
    revision=str(state.get('_wbs_active_saved_session_row_id') or state.get('_wbs_loaded_saved_session_id') or '')
    if not project or not revision:return None,None,None
    owner=str(namespace['get_current_user_id']() or '')
    if not owner:raise PermissionError('A verified project owner is required for the saved count.')
    rows=(namespace['supabase'].table('writersblock_project_drafts')
          .select('id,project_id,user_id,draft_type,version_number,draft_content')
          .eq('id',revision).eq('project_id',project).eq('user_id',owner)
          .eq('draft_type','project_session').limit(1).execute()).data or []
    if len(rows)!=1:raise ValueError('The exact saved revision is unavailable.')
    row=rows[0]
    if (str(row.get('id'))!=revision or str(row.get('project_id'))!=project
            or str(row.get('user_id'))!=owner or row.get('draft_type')!='project_session'):
        raise PermissionError('Saved word-count record identity differs from the active revision.')
    snapshot=json.loads(row.get('draft_content') or '{}')
    if not isinstance(snapshot,dict) or str(snapshot.get('current_project_id') or project)!=project:
        raise ValueError('Saved word-count content belongs to another project or format.')
    # Older sessions recorded the recognized format_type label, without the
    # newer active_format_id. Normalize that stored evidence, never UI defaults.
    from wbs_format_guard import resolve_saved_format
    snapshot = dict(snapshot, active_format_id=resolve_saved_format(snapshot))
    if snapshot['active_format_id'] != state.get('active_format_id'):
        raise ValueError('Saved word-count content belongs to another project or format.')
    checkpoint = str(state.get('_wbs_loaded_manuscript_version_id') or '')
    if checkpoint:
        versions=(namespace['supabase'].table('writersblock_manuscript_versions')
                  .select('id,project_id,user_id,version_number,manuscript_content')
                  .eq('id',checkpoint).eq('project_id',project).eq('user_id',owner)
                  .limit(1).execute()).data or []
        if len(versions)!=1:
            raise ValueError('The selected saved manuscript is unavailable.')
        version=versions[0]
        if (str(version.get('id'))!=checkpoint or str(version.get('project_id'))!=project
                or str(version.get('user_id'))!=owner):
            raise PermissionError('Saved manuscript identity differs from the active revision.')
        number=version.get('version_number')
        if type(number) is not int or number<1:
            raise ValueError('Saved manuscript revision number is invalid.')
        # A selected manuscript checkpoint is the exact count source, even
        # when its older concept/session snapshot predates the accepted rewrite.
        text=text_field(version,'manuscript_content')
        if not text.strip():raise ValueError('The selected saved manuscript is empty.')
        record=dict(version,_wbs_content_record_type='manuscript_version')
        return record,snapshot,Content(text,'selected saved manuscript checkpoint')
    number=row.get('version_number')
    if type(number) is not int or number<1:raise ValueError('Saved revision number is invalid.')
    return row,snapshot,authoritative_content(snapshot)


def working_content(context,stage):
    """Current stage text, including active pending buffers; never persistence."""
    from core.save_continue import candidate
    state=context['st'].session_state
    try:snapshot=candidate(context,stage)
    except ValueError:
        # Empty text is a legitimate working count of zero, even when saving it
        # is refused. Counting must not invoke or weaken save validation.
        from copy import deepcopy
        snapshot=deepcopy(context['get_project_session_snapshot']())
    if stage=='concept_development':
        fmt=snapshot['active_format_id']
        source=starting_content(snapshot)
        mode=str(state.get('version_source_mode') or state.get('starting_source_mode') or 'Custom Plot Line')
        if mode=='Saved Manuscript':
            old=str(state.get('saved_version_source_text') or '').strip()
            key='wbs_saved_source_edit_'+fmt+'_'+context['get_text_signature'](old)[:12]
            text=state[key] if key in state else source.text
        elif mode in {'Replacement Draft / Manuscript','Existing Draft / Manuscript'}:
            text=source.text
        else:
            get_key=context.get('get_active_format_widget_key')
            key=get_key('concept_story_premise') if get_key else None
            text=state[key] if key and key in state else source.text
        return Content(str(text or ''),'Working Storyline Word Count')
    if stage=='plot_architecture':return Content(authoritative_content(snapshot).text,'Working Storyline Word Count')
    from core.project_state import completed_scene_blocks,active_format_id
    from importlib import import_module
    blocks=dict(completed_scene_blocks(snapshot))
    edited={}
    if stage in {'scene_scripting','editorial_review'}:
        from core.structure_ui import widget_key
        prefix=widget_key(state,'')
        edited.update({int(n):str(t) for n,t in (state.get(prefix+'text_buffers') or {}).items()})
        fmt=active_format_id(snapshot)
        if fmt=='short_story':
            from core.saved_scene_state import session_owner
            identity=(str(state.get('_wbs_active_saved_session_row_id') or ''),str(state.get('current_project_id') or ''),session_owner(state))
            if tuple(state.get('_wbs_ss_editor_identity') or ())==identity:
                edited.update({int(n):str(t) for n,t in (state.get('_wbs_ss_edit_buffers') or {}).items()})
                key=state.get('_wbs_ss_editor_widget_key');number=state.get('_wbs_ss_selected')
                if key and key in state and number:edited[int(number)]=str(state[key])
        if stage=='editorial_review':
            source=str(state.get('current_draft_output') or '').strip()
            tag=str(state.get('current_project_id') or '')+'_'+str(state.get('_wbs_active_saved_session_row_id') or '')+'_'+context['get_text_signature'](source)[:18]
            for number in blocks:
                key='wbs_stage4_edit_scene_'+str(number)+'_'+tag
                if key in state:edited[number]=str(state[key])
    blocks.update(edited)
    if stage=='scene_scripting' or (stage=='editorial_review' and edited):
        text=import_module('formats.'+active_format_id(snapshot)+'.scenes').manuscript(blocks)
        return Content(text,'Working Scenes Word Count' if stage=='scene_scripting' else 'Working Manuscript Word Count')
    return Content(text_field(snapshot,'current_draft_output'),'Working Manuscript Word Count')
