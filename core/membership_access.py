"""Approved membership rules at server entry points; no licensing mutations.

Editions originate in the existing verified account/license record. Legacy paid
accounts with unresolved editions retain existing manual access pending review.
"""
from threading import RLock
from core.membership_policy import MEMBERSHIPS

_locks_guard=RLock()
_locks={}


def saving_lock(owner):
    with _locks_guard:
        return _locks.setdefault(str(owner),RLock())


def membership_active(state):
    return state.get('_wbs_personal_api_launch') is True

def edition(state):
    if not membership_active(state):return None
    auth=state.get('_wbs_auth_controller')
    owner=str(getattr(auth,'owner_id','') or '')
    if not owner:return None
    if state.get('demo_mode'):return 'trial'
    record=state.get('_wbs_launch_membership') or {}
    if record.get('owner')==owner and record.get('edition') in ('developer','studio'):
        return record['edition']
    return None


def stage_number(name,export=False):
    if name=='Isolation Guardrail':return 6 if export else 4
    return {'Intake':1,'Sandbox':2,'Plot Architect':3,'Drafting':3,
            'Drafting Engine':3,'Rewrite Engine':3,'Revision Engine':3,
            'Publisher Assessment':5,'concept_development':1,'plot_architecture':2,
            'scene_scripting':3,'drafting':3,'script_polish':3,'script_rewrite':3,
            'editorial_review':4,'publisher_assessment':5,'final_manuscript':6}.get(name)


def stage_allowed(state,stage):
    tier=edition(state)
    if tier is None:return True  # Existing verified legacy rights remain intact.
    return (stage in MEMBERSHIPS[tier].stages
            and (tier!='trial' or state.get('active_format_id')=='short_story'))


def require_action(tier,fmt,action):
    if tier not in MEMBERSHIPS:raise PermissionError('A verified membership edition is required.')
    if tier=='trial' and (fmt!='short_story' or action not in {'concept','plot_options','outline','draft_unit','quill'}):
        raise PermissionError('Trial includes Short Story concept, plot, drafting and Quill in Stages 1–3. Upgrade for this AI action.')
    if tier=='developer' and action=='publisher_assessment':
        raise PermissionError('Publisher Assessment requires Studio Edition.')


def trial_saving(state):
    return edition(state)=='trial' and state.get('active_format_id')=='short_story'


def customer_guidance(state):
    if not membership_active(state):return ''
    tier=edition(state)
    if tier is None:return 'Membership edition requires owner review. Do not infer an edition or invent benefits. A personal Gemini API key is required for AI use.'
    member=MEMBERSHIPS[tier]
    import json
    public={'membership':member.name,'eligible_stages':list(member.stages),
        'saved_project_limit':member.project_limit,'additional_revision_limit':member.revision_limit}
    funding=('Trial includes 25, Developer 150 and Studio 300 one-time Writer Credits. No personal API key is required while included credits suffice. All tiers require a personal key only when included credits cannot cover an AI action; Google bills personal use separately. Trial personal-key use stays within its seven-day expiry and existing Trial permissions; after seven days an upgrade is required. ' if state.get('_wbs_credits_enabled') else 'All memberships require a personal Google Gemini API key before any AI use; Google usage charges and quotas apply separately. ')
    return (funding+
        'Manual work and eligible saving/reopening do not require an API key. '
        'Trial: Short Story only, Stages 1–3, save/reopen one project; no additional revisions, importing, AI rewrites, assessments, printing or exports. Preserve saved work for paid continuation. '
        'Developer: all 11 formats, Stages 1–4, five active projects and five retained revisions; eligible working-draft output. '
        'Studio: all 11 formats and six stages, no membership project/revision cap; final output retains existing approval requirements. '
        'Quill uses available project context and is not a substitute for the dedicated full-source assessment controls. '
        'Existing word-count limits remain unchanged. '+json.dumps(public,ensure_ascii=False))


def persistence_quota(boundary,table,operation,payload):
    """Apply approved quotas at the owned server persistence boundary.

    Queries use the existing Auth-scoped client, never the ledger credential.
    The owned query holds saving_lock across this check and its actual insert.
    Existing excess records are preserved. No cleanup or history deletion.
    """
    state=boundary._checkpoint_state
    if not state:return
    tier=edition(state)
    if tier is None or operation!='insert':return
    if table not in {'writersblock_projects','writersblock_project_drafts','writersblock_manuscript_versions'}:return
    member=MEMBERSHIPS[tier]
    if table=='writersblock_projects' and member.project_limit is not None:
        rows=boundary._client.table(table).select('id,project_status').eq('user_id',boundary._checked_owner()).execute().data or []
        active=rows if tier=='trial' else [r for r in rows if str(r.get('project_status') or '').lower() not in {'archived','deleted'}]
        if len(active)+len(payload or [])>member.project_limit:
            raise PermissionError(f'{member.name} permits {member.project_limit} active saved project(s). Open existing work or upgrade; no existing project was changed.')
    if table in {'writersblock_project_drafts','writersblock_manuscript_versions'}:
        planned={}
        for item in payload or []:
            if table=='writersblock_project_drafts' and item.get('draft_type')!='project_session':continue
            project=str(item.get('project_id') or '')
            planned[project]=planned.get(project,0)+1
            rows=boundary._client.table('writersblock_project_drafts').select('id').eq('user_id',boundary._checked_owner()).eq('project_id',project).eq('draft_type','project_session').execute().data or []
            if tier=='trial':
                if table=='writersblock_manuscript_versions' or len(rows)+planned[project]>1:
                    raise PermissionError('Trial updates its one existing project checkpoint; additional saved revisions and exports require paid access.')
            elif member.revision_limit is not None and len(rows)+planned[project]>member.revision_limit:
                raise PermissionError(f'{member.name} permits {member.revision_limit} retained project revisions. Existing revisions were preserved; open a current checkpoint or upgrade.')


def trial_checkpoint(context,*,save_as_new_version=False):
    """Save/reopen one Short Story; update V-1 using existing compare-and-swap."""
    import json
    state=context['st'].session_state
    if not trial_saving(state):raise PermissionError('The Trial checkpoint is unavailable.')
    if save_as_new_version:raise PermissionError('Additional revisions are not included in Trial.')
    if not stage_allowed(state,stage_number(state.get('project_stage'),state.get('export_view'))):
        raise PermissionError('Trial saving is available in Stages 1–3 only.')
    owner=context['_wbs_auth'].require_owner()
    with saving_lock(owner):
        from core.extended_concept import _can_save_source
        if not _can_save_source(state):raise ValueError('The existing starting-story requirements and 1,000-word premise limit must be satisfied before saving.')
        if state.get('version_source_mode') in {'Replacement Draft / Manuscript','Existing Draft / Manuscript'}:
            raise PermissionError('Manuscript importing requires a paid edition. Your existing saved project is preserved.')
        snapshot=context['get_project_session_snapshot']()
        missing=context['wbs_validate_setup_for_save'](snapshot)
        if missing:raise ValueError('Review the required Concept Development fields before saving: '+', '.join(missing[:12]))
        project=context['get_active_project_id']()
        client=context['supabase']
        projects=client.table('writersblock_projects').select('id,project_title,project_status').eq('user_id',owner).execute().data or []
        if not project:
            if projects:raise PermissionError('Trial includes one saved project. Select Load Saved Project to continue it.')
            title=context['get_project_title']().strip()
            if not title:raise ValueError('Enter a project title before saving.')
            created=context['save_project_to_supabase'](title[:80],state.get('format_type','story'))
            project=context['get_active_project_id']()
            if not project:raise ValueError('The project creation was not confirmed. Your text remains in the editor.')
            created_rows=getattr(created,'data',None) or []
            if len(created_rows)!=1 or str(created_rows[0].get('id'))!=str(project):
                raise ValueError('The new project identity was not confirmed. Reload before saving again.')
            title=str(created_rows[0].get('project_title') or '')
            if not title:raise ValueError('The new project title was not confirmed.')
            state['project_title']=title
        else:
            owned=[r for r in projects if str(r['id'])==str(project)]
            if len(owned)!=1:raise PermissionError('The existing saved project could not be verified.')
            title=str(owned[0].get('project_title') or '')
            if title!=context['get_project_title']():raise ValueError('Reload the saved project before changing its checkpoint.')
        snapshot.update(current_project_id=project,project_title=title,project_version_name='Original')
        rows=client.table('writersblock_project_drafts').select('*').eq('user_id',owner).eq('project_id',project).eq('draft_type','project_session').order('created_at',desc=True).execute().data or []
        if rows:
            row=rows[0]
            if str(state.get('_wbs_active_saved_session_row_id') or '')!=str(row['id']):
                raise ValueError('Load your saved project before updating it. No earlier work was overwritten.')
            from core.save_conflicts import expected_checkpoint
            expected=expected_checkpoint(state,project,row['id'])
            existing=json.loads(row.get('draft_content') or '{}')
            if (existing.get('active_format_id')!='short_story'
                or str(existing.get('current_project_id') or project)!=str(project)):
                raise ValueError('Saved project format or identity differs. No record was overwritten.')
            snapshot['project_version_name']=existing.get('project_version_name') or 'Original'
            snapshot={**existing,**snapshot}  # Preserve unknown legacy/reference metadata.
            result=client.save_project_checkpoint(project,row['id'],expected,json.dumps(snapshot,ensure_ascii=False))
        else:
            result=client.table('writersblock_project_drafts').insert({'project_id':project,'user_id':owner,
                'draft_title':'Saved Project Session — Original','draft_type':'project_session',
                'draft_content':json.dumps(snapshot,ensure_ascii=False),'version_number':1}).execute()
        if not getattr(result,'data',None):raise ValueError('The database did not confirm the project save.')
        row=result.data[0]
        from core.save_conflicts import remember_checkpoint
        from core.saved_scene_state import remember_saved_snapshot
        remember_checkpoint(state,project,row)
        remember_saved_snapshot(state,snapshot,project,row['id'],owner)
        context['set_loaded_concept_version_baseline'](snapshot)
        state.update(project_version_name=snapshot['project_version_name'],_wbs_last_saved_work_signature=context['wbs_save_state_signature'](snapshot),
            _wbs_last_saved_project_id=str(project),_wbs_saved_session_to_select=str(row['id']),
            _wbs_active_saved_session_row_id=str(row['id']),_wbs_loaded_saved_session_id=str(row['id']),
            wbs_locked_format_id='short_story',_wbs_locked_project_id=str(project),
            _wbs_loaded_project_id=str(project),_wbs_loaded_project_title=title)
        return result
