"""Separate assessment artifacts using existing owner-scoped persistence boundaries."""
import hashlib
import json

from core.publisher_assessment import read_saved_revision
from core.publisher_evaluation import generate_assessment
from core.publisher_history import report_history
from core.text import get_text_signature


def next_assessment_number(client, project_id, user_id):
    rows = (client.table('writersblock_project_drafts').select('version_number')
            .eq('project_id', str(project_id)).eq('user_id', str(user_id))
            .eq('draft_type', 'publisher_assessment')
            .order('version_number', desc=True).limit(1).execute()).data or []
    return max((int(row.get('version_number') or 0) for row in rows), default=0) + 1


def create_structured_assessment(client, backend, *, project_id, user_id, revision_id,
                                 format_id, format_name, title, expected_source, approval_check):
    row, snapshot, source = read_saved_revision(client, project_id, user_id, revision_id, format_id)
    if source != expected_source:
        raise ValueError('The saved manuscript changed. Reload before assessment.')
    if not callable(approval_check) or not approval_check():
        raise PermissionError('The existing editorial approval gate did not authorize assessment.')
    identity = dict(project_id=project_id, user_id=user_id, revision_id=revision_id,
                    format_id=format_id, source=source)
    if report_history(client, **identity):
        raise ValueError('An assessment already exists for this saved source. Open the saved report instead.')
    if backend is None:
        raise ValueError('The existing writing engine is unavailable.')
    next_assessment_number(client, project_id, user_id)  # Validate history before an API request.
    report = generate_assessment(backend, title=title, format_name=format_name,
                                 format_id=format_id, manuscript=source)
    current, _, current_source = read_saved_revision(client, project_id, user_id, revision_id, format_id)
    if current_source != source or current.get('version_number') != row.get('version_number'):
        raise ValueError('The saved revision changed during assessment. Nothing was saved.')
    if not approval_check():
        raise PermissionError('Editorial approval is no longer current. Nothing was saved.')
    # Do not repeat a provider request when a report appeared while the model ran.
    if report_history(client, **identity):
        raise ValueError('Another assessment was saved during this request. Nothing was overwritten.')
    assessment_number = next_assessment_number(client, project_id, user_id)
    document = dict(schema_version='publisher-readiness-v2', project_id=str(project_id),
        format_id=format_id, format_name=format_name, source_revision_id=str(revision_id),
        source_revision_number=row.get('version_number'),
        manuscript_sha256=hashlib.sha256(source.strip().encode('utf8')).hexdigest(),
        source_signature=get_text_signature(source), title=title,
        model=str(getattr(backend,'model_name','') or ''), report=report)
    result = client.table('writersblock_project_drafts').insert(dict(
        project_id=str(project_id), user_id=str(user_id), draft_type='publisher_assessment',
        version_number=assessment_number, draft_title='Publisher Assessment — '+format_name,
        draft_content=json.dumps(document,ensure_ascii=False))).execute()
    if not getattr(result,'data',None):
        raise RuntimeError('The database did not confirm the separate assessment artifact.')
    return document
