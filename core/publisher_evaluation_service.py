"""Profile-aware assessment artifacts inside the existing owner-scoped boundary."""
from contextlib import contextmanager
import json
from core.publisher_assessment import read_saved_revision
from core.publisher_evaluation import generate_assessment
from core.publisher_profiles import get_profile, METHODOLOGY_VERSION, REPORT_SCHEMA
from core.publisher_metadata import assessment_metadata, digest, source_hash
from core.text import get_text_signature

from core.publisher_reservations import ReservationConflict as AssessmentConflict


def next_assessment_number(client, project_id, user_id):
    # Call only while holding the atomic per-project reservation.
    rows = (client.table('writersblock_project_drafts').select('version_number')
            .eq('project_id', str(project_id)).eq('user_id', str(user_id))
            .eq('draft_type', 'publisher_assessment')
            .order('version_number', desc=True).limit(1).execute()).data or []
    return max((int(row.get('version_number') or 0) for row in rows), default=0) + 1


@contextmanager
def assessment_reservation(client, project_id, user_id):
    from core.publisher_reservations import reservation
    with reservation(client, project_id, user_id) as lease:
        yield lease


def current_methodology_history(client, *, project_id, user_id, revision_id, format_id, source, metadata):
    from core.publisher_history import report_history
    profile = get_profile(format_id)
    return [(row, doc) for row, doc in report_history(client, project_id=project_id, user_id=user_id,
            revision_id=revision_id, format_id=format_id, source=source, metadata=metadata)
            if doc.get('schema_version') == REPORT_SCHEMA
            and doc.get('profile_id') == profile['id'] and doc.get('profile_version') == profile['version']
            and doc.get('methodology_version') == METHODOLOGY_VERSION
            and doc.get('metadata_sha256') == digest(metadata)
            and doc['report'].get('status') == 'complete']


def _read(client, identity, expected_source, approval_check, expected_metadata=None):
    row, snapshot, source = read_saved_revision(client, **identity)
    if source != expected_source: raise ValueError('The exact saved manuscript changed. Reload before assessment.')
    if not callable(approval_check) or not approval_check():
        raise PermissionError('Current editorial approval is required for this saved revision.')
    metadata = assessment_metadata(snapshot, identity['format_id'])
    if expected_metadata is not None and metadata != expected_metadata:
        raise ValueError('Assessment-relevant saved or working metadata changed. Save/reload and reassess.')
    return row, snapshot, source, metadata


def verify_existing_assessment(client, *, expected_source, approval_check, expected_metadata, **identity):
    _, _, source, metadata = _read(client, identity, expected_source, approval_check, expected_metadata)
    return bool(current_methodology_history(client, source=source, metadata=metadata, **identity))


def _prepare(client, backend, *, project_id, user_id, revision_id, format_id, format_name,
             title, expected_source, approval_check, expected_metadata=None, lease=None):
    profile = get_profile(format_id)
    identity = dict(project_id=project_id, user_id=user_id, revision_id=revision_id, format_id=format_id)
    row, _, source, metadata = _read(client, identity, expected_source, approval_check, expected_metadata)
    if current_methodology_history(client, source=source, metadata=metadata, **identity):
        raise AssessmentConflict('An assessment under the current profile already exists for this exact saved source and metadata. Open it instead.')
    next_assessment_number(client, project_id, user_id)
    if lease is None: raise AssessmentConflict('A fenced assessment reservation is required.')
    request_identity = dict(project_id=str(project_id), owner_id=str(user_id), revision_id=str(revision_id),
        format_id=format_id, manuscript_sha256=source_hash(source), metadata_sha256=digest(metadata),
        profile_id=profile['id'], profile_version=profile['version'], methodology_version=METHODOLOGY_VERSION)
    cached = lease.attach(request_identity)
    if cached is not None:
        from core.publisher_history import validate_current_document
        validate_current_document(cached, source=source, metadata=metadata, **identity)
        _read(client, identity, source, approval_check, metadata)
        lease.assert_held()
        return cached
    context = {}
    def dispatch(capacity):
        latest, _, _, _ = _read(client, identity, source, approval_check, metadata)
        if latest.get('version_number') != row.get('version_number'):
            raise ValueError('The saved revision changed during context preflight. No assessment-generation request was made.')
        lease.dispatch(capacity)
    report = generate_assessment(backend, title=title, format_name=profile['name'], format_id=format_id,
        manuscript=source, metadata=metadata, before_dispatch=dispatch, capacity_observer=context.update)
    document = dict(schema_version=REPORT_SCHEMA, project_id=str(project_id), owner_id=str(user_id),
        format_id=format_id, format_name=profile['name'], source_revision_id=str(revision_id),
        source_revision_number=row.get('version_number'), manuscript_sha256=source_hash(source),
        source_signature=get_text_signature(source), metadata_sha256=digest(metadata),
        assessment_metadata=metadata, profile_id=profile['id'], profile_version=profile['version'],
        methodology_version=METHODOLOGY_VERSION, report_schema_version=REPORT_SCHEMA,
        title=title, model=context.get('resolved_model', str(getattr(backend, 'model_name', '') or '')),
        context_verification=context, applied_criteria=report['criteria'],
        readiness_index=report['readiness_index'], verdict=report['verdict'], report=report)
    lease.checkpoint(document)
    current, _, _, _ = _read(client, identity, source, approval_check, metadata)
    if current.get('version_number') != row.get('version_number'):
        raise ValueError('The saved revision changed during assessment. Its durable response was not applied.')
    lease.assert_held()
    return document


def prepare_structured_assessment(client, backend, **kwargs):
    with assessment_reservation(client, kwargs['project_id'], kwargs['user_id']) as lease:
        return _prepare(client, backend, lease=lease, **kwargs)


def _persist(client, document, *, project_id, user_id, revision_id, format_id, expected_source,
             approval_check, expected_metadata=None, lease=None):
    from core.publisher_history import validate_current_document
    identity = dict(project_id=project_id, user_id=user_id, revision_id=revision_id, format_id=format_id)
    row, _, source, metadata = _read(client, identity, expected_source, approval_check, expected_metadata)
    validate_current_document(document, source=source, metadata=metadata, **identity)
    if row.get('version_number') != document['source_revision_number']:
        raise ValueError('Assessment belongs to a different saved revision number.')
    if current_methodology_history(client, source=source, metadata=metadata, **identity):
        raise AssessmentConflict('A current-methodology assessment has already been saved. Nothing was overwritten.')
    number = next_assessment_number(client, project_id, user_id)
    # Final source/metadata/approval check immediately before the separate artifact write.
    _read(client, identity, source, approval_check, metadata)
    if lease is None: raise AssessmentConflict('A fenced assessment reservation is required before report insertion.')
    lease.assert_held()
    from core.publisher_reservations import stable_id
    artifact_identity = {k:document[k] for k in ('project_id','owner_id','format_id','source_revision_id','manuscript_sha256','metadata_sha256','profile_id','profile_version','methodology_version')}
    artifact_id=stable_id('artifact',artifact_identity)
    lease.begin_persist(artifact_id)
    result = client.table('writersblock_project_drafts').insert(dict(id=artifact_id,
        project_id=str(project_id), user_id=str(user_id), draft_type='publisher_assessment',
        version_number=number, draft_title='Publisher Assessment — ' + document['format_name'],
        draft_content=json.dumps(document, ensure_ascii=False, allow_nan=False))).execute()
    if not getattr(result, 'data', None): raise RuntimeError('The database did not confirm the separate assessment artifact.')
    return document


def save_structured_assessment(client, document, **kwargs):
    get_profile(kwargs['format_id'])
    with assessment_reservation(client, kwargs['project_id'], kwargs['user_id']) as lease:
        return _persist(client, document, lease=lease, **kwargs)


def create_structured_assessment(client, backend, **kwargs):
    get_profile(kwargs['format_id'])
    with assessment_reservation(client, kwargs['project_id'], kwargs['user_id']) as lease:
        document = _prepare(client, backend, lease=lease, **kwargs)
        allowed = ('project_id', 'user_id', 'revision_id', 'format_id', 'expected_source', 'approval_check', 'expected_metadata')
        return _persist(client, document, lease=lease, **{k: v for k, v in kwargs.items() if k in allowed})
