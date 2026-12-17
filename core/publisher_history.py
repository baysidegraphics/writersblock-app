"""Read-only Publisher history and presentation across old and current artifacts."""
import hashlib
import json
from io import BytesIO

from core.text import get_text_signature, safe_download_stem
from core.publisher_presentation import (
    parse_assessment_json, assessment_docx, show_report,
    render_publisher_submission_checklist,
)


def validate_current_document(doc, *, project_id, user_id, revision_id, format_id, source, metadata):
    from core.publisher_profiles import REPORT_SCHEMA, METHODOLOGY_VERSION, get_profile
    from core.publisher_metadata import source_hash, digest
    from core.publisher_scoring import validate_and_score, provider_report
    profile = get_profile(format_id)
    if (doc.get('schema_version') != REPORT_SCHEMA or doc.get('report_schema_version') != REPORT_SCHEMA
            or doc.get('project_id') != str(project_id) or doc.get('owner_id') != str(user_id)
            or doc.get('format_id') != format_id or doc.get('source_revision_id') != str(revision_id)
            or doc.get('manuscript_sha256') != source_hash(source)
            or doc.get('source_signature') != get_text_signature(source)
            or doc.get('metadata_sha256') != digest(metadata) or doc.get('assessment_metadata') != metadata
            or doc.get('profile_id') != profile['id'] or doc.get('profile_version') != profile['version']
            or doc.get('methodology_version') != METHODOLOGY_VERSION):
        raise ValueError('Assessment identity, source, metadata or methodology does not match.')
    calculated = validate_and_score(provider_report(doc['report']), format_id=format_id, source=source, metadata=metadata)
    if (calculated != doc['report'] or doc.get('readiness_index') != calculated['readiness_index']
            or doc.get('verdict') != calculated['verdict'] or doc.get('applied_criteria') != calculated['criteria']):
        raise ValueError('Stored assessment scores or calculations do not validate.')
    return doc


def verified_report(row, *, project_id, user_id, revision_id, format_id, source, metadata=None):
    """Return a display copy only after binding its owner, project, format and source."""
    if (str(row.get('project_id') or '') != str(project_id)
            or str(row.get('user_id') or '') != str(user_id)
            or row.get('draft_type') != 'publisher_assessment'):
        return None
    try:
        doc = json.loads(row.get('draft_content') or '{}')
    except (ValueError, TypeError):
        return None
    if not isinstance(doc, dict) or doc.get('format_id') != format_id:
        return None
    schema = doc.get('schema_version')
    if schema in {'publisher-readiness-v3', 'publisher-readiness-v4'}:
        try:
            if schema == 'publisher-readiness-v3':
                from core.publisher_legacy_v3.validation import validate_original_document
                validator = validate_original_document
            else:
                validator = validate_current_document
            validator(doc, project_id=project_id, user_id=user_id,
                revision_id=revision_id, format_id=format_id, source=source, metadata=doc['assessment_metadata'])
        except (ValueError, KeyError, TypeError):
            return None
        return {**doc, '_metadata_current': metadata is not None and doc['assessment_metadata'] == metadata}
    elif schema in {'publisher-readiness-v1', 'publisher-readiness-v2'}:
        if str(doc.get('project_id') or '') != str(project_id):
            return None
        if schema == 'publisher-readiness-v2':
            if str(doc.get('source_revision_id') or '') != str(revision_id):
                return None
        elif not doc.get('final_manuscript_id'):
            return None
        # Retain the original old-schema exact stripped-source digest contract.
        digest = hashlib.sha256(str(source).strip().encode('utf8')).hexdigest()
        if doc.get('manuscript_sha256') != digest:
            return None
    elif schema in (None, ''):
        if (str(doc.get('revision_id') or '') != str(revision_id)
                or doc.get('source_signature') != get_text_signature(source)):
            return None
    else:
        return None
    report = doc.get('report')
    if isinstance(report, dict):
        try:
            report = parse_assessment_json(json.dumps(report))
        except (TypeError, ValueError):
            return None
    elif not isinstance(report, str) or not report.strip():
        return None
    return {**doc, 'report': report}


def report_history(client, **identity):
    rows = (client.table('writersblock_project_drafts').select('*')
            .eq('project_id', str(identity['project_id']))
            .eq('user_id', str(identity['user_id']))
            .eq('draft_type', 'publisher_assessment').execute()).data or []
    verified = []
    for row in rows:
        document = verified_report(row, **identity)
        if document is not None:
            verified.append((row, document))
    return sorted(verified, key=lambda item: (
        str(item[0].get('created_at') or ''), str(item[0].get('id') or '')), reverse=True)


def report_docx(title, document):
    if isinstance(document['report'], dict):
        return assessment_docx(title, document)
    from docx import Document
    output = Document()
    output.add_heading('Publisher & Market Readiness Assessment', 0)
    output.add_paragraph(str(title))
    output.add_paragraph('AI editorial opinion, not a sales or publication forecast.')
    for paragraph in document['report'].split('\n'):
        output.add_paragraph(paragraph)
    buffer = BytesIO()
    output.save(buffer)
    return buffer.getvalue()


def render_history(st, history, *, title, revision_id, format_id):
    if not history:
        return
    selected = st.selectbox('Saved assessment reports', range(len(history)),
        format_func=lambda i: 'Assessment '+str(history[i][0].get('version_number') or '')
            +' — '+str(history[i][0].get('created_at') or ''),
        key=f'wbs_stage5_report_{format_id}_{revision_id}')
    document = history[selected][1]
    if document.get('schema_version') != 'publisher-readiness-v4':
        st.caption('Historical assessment — original methodology; scores have not been converted to the new WBS weighted profiles.')
    elif not document.get('_metadata_current', True):
        st.caption('Historical assessment — saved assessment settings differ from the current revision settings. Request a new assessment for the current metadata.')
    if isinstance(document['report'], dict):
        show_report(st, report_document=document, title=title)
    else:
        st.subheader('Publisher & Market Readiness Report')
        st.caption('Independent AI editorial opinion; not a sales guarantee.')
        st.markdown(document['report'])
        st.download_button('Download Publisher Assessment (.docx)',
            data=report_docx(title, document),
            file_name=safe_download_stem(title)+'_publisher_assessment.docx',
            mime='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            key=f'wbs_stage5_download_{format_id}_{revision_id}')
