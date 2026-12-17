"""Original identity and arithmetic validation, without history mutation."""
from core.text import get_text_signature

def validate_original_document(doc, *, project_id, user_id, revision_id, format_id, source, metadata):
    from core.publisher_legacy_v3.publisher_profiles import REPORT_SCHEMA, METHODOLOGY_VERSION, get_profile
    from core.publisher_legacy_v3.publisher_metadata import source_hash, digest
    from core.publisher_legacy_v3.publisher_scoring import validate_and_score, provider_report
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

