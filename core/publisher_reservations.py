"""Owner-scoped, fenced assessment recovery using existing draft-row primitives.

No leases expire by elapsed time. A dispatched request of unknown outcome is
never retried; an immutable validated response can be resumed without generation.
"""
from contextlib import contextmanager
from datetime import datetime, timezone
import json
from uuid import UUID, uuid4, uuid5

NAMESPACE = UUID('ba9d79e4-a380-4b42-a8f2-e086ddf440db')
TABLE = 'writersblock_project_drafts'
LOCK = 'publisher_assessment_reservation'
ATTEMPT = 'publisher_assessment_attempt'
RESPONSE = 'publisher_assessment_response'


class ReservationConflict(ValueError):
    pass


def encoded(value): return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
def timestamp(): return datetime.now(timezone.utc).isoformat()
def lock_id(project_id, user_id): return str(uuid5(NAMESPACE, json.dumps([str(user_id), str(project_id)])))


def fingerprint(identity):
    from core.publisher_metadata import digest
    return digest(identity)


def stable_id(kind, identity): return str(uuid5(NAMESPACE, kind + ':' + fingerprint(identity)))


def _query(client, project_id, user_id, kind, ident):
    if not project_id or not user_id: raise ValueError('Assessment owner and project are required.')
    return client.table(TABLE).select('*').eq('id', ident).eq('project_id', str(project_id)).eq('user_id', str(user_id)).eq('draft_type', kind)


def _read(client, project_id, user_id, kind, ident):
    rows = _query(client, project_id, user_id, kind, ident).execute().data or []
    if len(rows) > 1: raise ReservationConflict('Reservation identity is not unique.')
    return rows[0] if rows else None


def _insert(client, project_id, user_id, kind, ident, content):
    try:
        result = client.table(TABLE).insert(dict(id=ident, project_id=str(project_id), user_id=str(user_id),
            draft_type=kind, version_number=1, draft_title='Publisher assessment ' + kind.rsplit('_', 1)[-1],
            draft_content=encoded(content))).execute()
    except Exception as exc:
        if str(getattr(exc, 'code', '')) == '23505' or 'unique constraint' in str(exc).lower():
            raise ReservationConflict('An assessment reservation, request journal or response already exists. Inspect/recover it; no automatic paid retry is allowed.') from exc
        raise RuntimeError('Assessment coordination write failed. Inspect request state before retrying.') from exc
    if not getattr(result, 'data', None): raise RuntimeError('Assessment coordination write was not confirmed.')
    return result.data[0]


def _cas(client, row, content):
    # Compare only small control records. Complete manuscript/report JSON is never
    # put in a PostgREST equality URL; response checkpoints are immutable INSERTs.
    result = (client.table(TABLE).update({'draft_content': encoded(content)})
        .eq('id', row['id']).eq('project_id', row['project_id']).eq('user_id', row['user_id'])
        .eq('draft_type', row['draft_type']).eq('draft_content', row['draft_content']).execute())
    if not getattr(result, 'data', None): raise ReservationConflict('Assessment control state changed concurrently; the stale worker is fenced.')
    return result.data[0]


def _delete(client, row):
    result = (client.table(TABLE).delete().eq('id', row['id']).eq('project_id', row['project_id'])
        .eq('user_id', row['user_id']).eq('draft_type', row['draft_type'])
        .eq('draft_content', row['draft_content']).execute())
    if not getattr(result, 'data', None): raise ReservationConflict('Reservation release lost its compare-and-swap check.')


class Lease:
    def __init__(self, client, project_id, user_id, row):
        self.client=client; self.project_id=str(project_id); self.user_id=str(user_id)
        self.row=row; self.token=json.loads(row['draft_content'])['token']; self.attempt=None; self.response_id=None

    def assert_held(self):
        live=_read(self.client,self.project_id,self.user_id,LOCK,self.row['id'])
        if not live or live['draft_content'] != self.row['draft_content']:
            raise ReservationConflict('Assessment worker lost its reservation. No further provider dispatch or report insertion is permitted.')

    def attach(self, identity):
        self.assert_held()
        ident=stable_id('attempt',identity); self.response_id=stable_id('response',identity)
        control=json.loads(self.row['draft_content']);control['attempt_id']=ident;control['response_id']=self.response_id
        self.row=_cas(self.client,self.row,control)
        old=_read(self.client,self.project_id,self.user_id,ATTEMPT,ident)
        response=_read(self.client,self.project_id,self.user_id,RESPONSE,self.response_id)
        if response:
            body=json.loads(response['draft_content'])
            if body.get('identity') != identity: raise ReservationConflict('Response identity does not match.')
            return body['document']
        prepared=dict(kind='publisher-assessment-attempt-v1',identity=identity,token=self.token,
            status='prepared',created_at=timestamp(),response_id=self.response_id)
        if old:
            state=json.loads(old['draft_content'])
            if state.get('identity') != identity: raise ReservationConflict('Request journal identity mismatch.')
            if state.get('status') != 'abandoned':
                raise ReservationConflict('This exact assessment already has a dispatched or interrupted request. It cannot be reissued. Recover its validated response or investigate the uncertain provider outcome.')
            self.attempt=_cas(self.client,old,prepared)
        else: self.attempt=_insert(self.client,self.project_id,self.user_id,ATTEMPT,ident,prepared)
        return None

    def dispatch(self, capacity):
        self.assert_held()
        if not self.attempt: raise ReservationConflict('A durable request journal is required before provider dispatch.')
        observed=self.attempt
        state=json.loads(observed['draft_content'])
        if state['status'] != 'prepared' or state['token'] != self.token:
            raise ReservationConflict('Assessment request is not eligible for dispatch.')
        state.update(status='dispatched',dispatched_at=timestamp(),context=capacity)
        self.attempt=_cas(self.client,observed,state)

    def begin_persist(self, artifact_id):
        self.assert_held()
        state=json.loads(self.row['draft_content'])
        state.update(phase='persisting',artifact_id=artifact_id,persist_started_at=timestamp())
        self.row=_cas(self.client,self.row,state)

    def checkpoint(self, document):
        # A fenced worker may checkpoint its one already-issued response, but may
        # never insert a final report. Recovery can safely resume that response.
        state=json.loads(self.attempt['draft_content'])
        live=_read(self.client,self.project_id,self.user_id,ATTEMPT,self.attempt['id'])
        current=json.loads(live['draft_content']) if live else {}
        if current.get('token') != self.token or current.get('status') not in ('dispatched','uncertain'):
            raise ReservationConflict('The response no longer belongs to this dispatched attempt.')
        _insert(self.client,self.project_id,self.user_id,RESPONSE,self.response_id,
            dict(kind='publisher-assessment-response-v1',identity=state['identity'],document=document,recorded_at=timestamp()))
        if current['status']=='dispatched':
            current.update(status='validated',validated_at=timestamp())
            try:self.attempt=_cas(self.client,live,current)
            except ReservationConflict:pass  # Immutable response remains available to recovery.

    def close(self):
        if self.attempt:
            live=_read(self.client,self.project_id,self.user_id,ATTEMPT,self.attempt['id'])
            if live:
                state=json.loads(live['draft_content'])
                if state.get('token')==self.token and state.get('status') in ('prepared','dispatched'):
                    state.update(status='abandoned' if state['status']=='prepared' else 'uncertain',closed_at=timestamp())
                    try:_cas(self.client,live,state)
                    except ReservationConflict:pass
        current=_read(self.client,self.project_id,self.user_id,LOCK,self.row['id'])
        if current and current['draft_content']==self.row['draft_content']:
            state=json.loads(current['draft_content'])
            if state.get('phase')=='persisting' and not _read(self.client,self.project_id,self.user_id,'publisher_assessment',state['artifact_id']):
                raise ReservationConflict('Artifact insertion outcome is uncertain. Reservation retained until the stable artifact ID can be reconciled; no request or insert is repeated.')
            _delete(self.client,current)


@contextmanager
def reservation(client, project_id, user_id):
    row=_insert(client,project_id,user_id,LOCK,lock_id(project_id,user_id),
        dict(kind='publisher-assessment-reservation-v2',token=str(uuid4()),created_at=timestamp()))
    lease=Lease(client,project_id,user_id,row)
    try:yield lease
    finally:
        try:lease.close()
        except Exception as exc:raise RuntimeError('Assessment coordination cleanup failed. Use owner-scoped reservation inspection/recovery; do not delete control rows or retry blindly.') from exc


def inspect_reservation(client, *, project_id, user_id):
    row=_read(client,project_id,user_id,LOCK,lock_id(project_id,user_id))
    if not row:return None
    return json.loads(row['draft_content'])


def recover_interrupted(client, *, project_id, user_id, expected_token):
    """Explicit owner action. Fences active/stale workers; never calls an AI provider.

    Predispatch work may safely be tried again. Dispatched unknown outcomes remain
    protected by their durable request journal. A validated response is resumable.
    """
    row=_read(client,project_id,user_id,LOCK,lock_id(project_id,user_id))
    if not row:raise ReservationConflict('No current reservation to recover.')
    state=json.loads(row['draft_content'])
    if not expected_token or state.get('token') != expected_token:
        raise ReservationConflict('Reservation changed or recovery token is invalid.')
    if state.get('kind') != 'publisher-assessment-reservation-v2':
        raise ReservationConflict('Legacy reservation has no durable dispatch evidence. Its provider outcome cannot be proven. Automatic release/retry is blocked; reconcile the original worker/provider records first.')
    if state.get('phase')=='persisting':
        artifact=_read(client,project_id,user_id,'publisher_assessment',state.get('artifact_id'))
        if not artifact:
            raise ReservationConflict('An artifact INSERT may still be in flight. Recovery is blocked until its stable artifact ID is visible; elapsed time is not proof that a database request stopped.')
        fenced=_cas(client,row,{**state,'token':str(uuid4()),'recovery_started_at':timestamp()})
        _delete(client,fenced)
        return dict(outcome='artifact_already_committed',artifact_id=artifact['id'],next_action='Open the saved report. No provider request or report INSERT was repeated.')
    recovery={**state,'token':str(uuid4()),'recovery_started_at':timestamp()}
    fenced=_cas(client,row,recovery)
    outcome='safe_before_dispatch'
    try:
        attempt_id=state.get('attempt_id');response_id=state.get('response_id')
        attempt=_read(client,project_id,user_id,ATTEMPT,attempt_id) if attempt_id else None
        if attempt:
            while True:
                body=json.loads(attempt['draft_content']);status=body.get('status')
                if status not in ('prepared','dispatched'):break
                replacement={**body,'status':'abandoned' if status=='prepared' else 'uncertain','recovered_at':timestamp()}
                try:_cas(client,attempt,replacement);status=replacement['status'];break
                except ReservationConflict:
                    attempt=_read(client,project_id,user_id,ATTEMPT,attempt_id)
                    if not attempt:raise ReservationConflict('Request journal disappeared during recovery.')
            if status in ('dispatched','uncertain'):outcome='provider_outcome_uncertain_no_retry'
            elif status=='validated':outcome='validated_response_available'
        response=_read(client,project_id,user_id,RESPONSE,response_id) if response_id else None
        if response:outcome='validated_response_available'
        return dict(outcome=outcome,response_id=response_id,
            next_action='Resume the stored response through Stage 5, without a new provider request.' if response else
            ('The project reservation is released, but this exact dispatched assessment remains blocked from reissue.' if outcome=='provider_outcome_uncertain_no_retry' else 'A new explicit assessment request is safe; the old worker is fenced before dispatch.'))
    finally:_delete(client,fenced)
