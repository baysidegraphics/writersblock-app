"""Stage 4 complete-manuscript assessment and existing owned checkpoint storage.

No Stage 5 mutation, database migration, manuscript edits or automatic AI retry.
"""
from core.writer_credit_runtime import generate_content as credit_generate, action_scope
from datetime import datetime,timezone
import json
from core.editorial_scoring import (review_packet,digest,evaluate,prompt,serialize,archive,HISTORY)

def read_revision(context):
    state=context['st'].session_state
    project=str(context['get_active_project_id']() or '');owner=str(context['get_current_user_id']() or '')
    revision=str(state.get('_wbs_active_saved_session_row_id') or '')
    if not all((project,owner,revision)):raise ValueError('Load an identified saved revision before running an editorial report.')
    rows=context['supabase'].table('writersblock_project_drafts').select('*').eq('id',revision).eq(
       'project_id',project).eq('user_id',owner).eq('draft_type','project_session').limit(1).execute().data or []
    if len(rows)!=1:raise ValueError('The exact saved revision could not be verified.')
    row=rows[0];saved=json.loads(row['draft_content'])
    if saved.get('active_format_id')!=state['active_format_id'] or str(saved.get('current_project_id') or project)!=project:
        raise ValueError('Saved format or project identity does not match.')
    if digest(review_packet(saved))!=digest(review_packet(state)):
        raise ValueError('Save manuscript, structure and development changes in their original stages before running this report.')
    if not str(saved.get('current_draft_output') or '').strip():raise ValueError('The saved revision has no manuscript.')
    return row,saved,project,owner,revision

def persist(context,pending):
    state=context['st'].session_state
    row,saved,project,owner,revision=read_revision(context)
    scope=[owner,project,revision,state['active_format_id']]
    if pending['scope']!=scope or pending['input_signature']!=digest(review_packet(saved)):
        raise ValueError('This report belongs to a different saved manuscript or revision. It was not applied.')
    # Exact pre-generation content: another report or any concurrent save must
    # not be overwritten. Retain pending response for save-only recovery.
    if json.loads(pending['baseline'])!=saved:raise ValueError('The revision changed during assessment. Report retained in this session; reload and compare before another request.')
    history=archive(saved.get(HISTORY),saved.get('project_integrity_report'),saved.get('project_integrity_source_signature'),
                    saved.get('project_integrity_status'),revision)
    report=pending['report'];artifact=pending['artifact']
    from core.text import get_text_signature
    signature=get_text_signature(saved['current_draft_output'])
    history=archive(history,report,signature,artifact['status'],revision)
    saved.update({HISTORY:history,'project_integrity_report':report,'project_integrity_source_signature':signature,
                  'project_integrity_status':artifact['status']})
    client=context['supabase']
    if not callable(getattr(client,'save_project_checkpoint',None)):
        raise ValueError('The existing secure checkpoint save is unavailable. No unprotected report update was attempted.')
    result=client.save_project_checkpoint(project,revision,row['draft_content'],json.dumps(saved,ensure_ascii=False))
    if not getattr(result,'data',None):raise ValueError('The database did not confirm the editorial report save.')
    from core.saved_scene_state import remember_saved_snapshot
    from core.save_conflicts import remember_checkpoint
    remember_saved_snapshot(state,saved,project,revision,owner)
    remember_checkpoint(state,project,result.data[0])
    for name in (HISTORY,'project_integrity_report','project_integrity_source_signature','project_integrity_status'):state[name]=saved[name]
    state.pop('_wbs_editorial_pending_report',None)
    return report

def run(context):
    state=context['st'].session_state
    if state.get('_wbs_editorial_pending_report'):
        raise ValueError('An assessment response is awaiting save. Recover it without another AI request first.')
    row,saved,project,owner,revision=read_revision(context)
    if state.get('demo_mode'):raise ValueError('Running an editorial assessment requires the full edition.')
    backend=state.get('backend');packet=review_packet(saved);request=prompt(packet)
    # Shared read-only model capability utility; no publisher profile, weights,
    # reservations, reports or evaluation functions are called or changed.
    from core.publisher_context import preflight,NO_RETRY
    capacity=preflight(backend,request)
    try:
        response=credit_generate(backend.client.models, wbs_action='editorial_assessment',model=capacity['resolved_model'],contents=request,
            config={'response_mime_type':'application/json','temperature':0,
                    'max_output_tokens':capacity['output_budget'],'http_options':NO_RETRY})
        candidates=getattr(response,'candidates',None) or []
        reason=getattr(candidates[0],'finish_reason',None) if candidates else None
        if getattr(reason,'name',str(reason).split('.')[-1])!='STOP':
            raise ValueError('The provider did not complete the entire editorial report. No score was saved.')
        payload=json.loads(response.text)
        artifact=evaluate(payload,packet)
    except ValueError:
        state['project_integrity_status']='FAILED'
        raise
    except Exception as exc:
        state['project_integrity_status']='FAILED'
        raise ValueError('The editorial request failed or was interrupted. No automatic retry was made and no previous report was replaced.') from exc
    artifact.update(created_at=datetime.now(timezone.utc).isoformat(),revision_id=revision,
                    model=capacity['resolved_model'],capabilities=capacity)
    pending=dict(scope=[owner,project,revision,saved['active_format_id']],baseline=row['draft_content'],
                 input_signature=digest(packet),artifact=artifact,report=serialize(artifact))
    state['_wbs_editorial_pending_report']=pending
    return persist(context,pending)
