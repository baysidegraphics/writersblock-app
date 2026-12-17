"""Unscored submission/production findings; never convert editorial scores into clearance."""
from copy import deepcopy


def evaluate_compliance(findings, *, profile, source, metadata, critical):
    from core.publisher_scoring import references, _text
    requirements = profile['compliance_requirements']
    if not isinstance(findings, list) or len(findings) != len(requirements):
        raise ValueError('Every separate submission and production requirement needs a finding.')
    expected = {r['id'] for r in requirements}
    ids = [f.get('requirement_id') if isinstance(f, dict) else None for f in findings]
    if any(not isinstance(i, str) for i in ids) or len(set(ids)) != len(ids) or set(ids) != expected:
        raise ValueError('Missing, duplicate or unknown compliance requirement.')
    by_id = {f['requirement_id']: f for f in findings}
    domains = {}
    for domain in ('submission_readiness', 'technical_production'):
        rows = []
        for requirement in requirements:
            if requirement['domain'] != domain:
                continue
            finding = deepcopy(by_id[requirement['id']])
            if set(finding) != {'requirement_id', 'status', 'explanation', 'references'}:
                raise ValueError('Invalid separate compliance finding.')
            # No external asset validator is connected. In particular, a saved
            # author assertion, a score or a provider claim cannot establish PASS.
            if finding['status'] not in {'unverified', 'deficient'}:
                raise ValueError('External compliance cannot be certified by a manuscript-only assessment.')
            _text(finding['explanation'], 'compliance explanation')
            finding['references'] = references(finding['references'], source, metadata,
                required=finding['status'] == 'deficient')
            rows.append({**finding, 'requirement': requirement['label'],
                'scope': requirement['scope'], 'source_ids': requirement['source_ids']})
        deficient = any(row['status'] == 'deficient' for row in rows)
        domains[domain] = dict(status='not_ready' if deficient or (critical and domain == 'submission_readiness') else 'unverified',
            score=None, findings=rows,
            limitation='Separate independent destination/asset verification is required; WBS editorial scores and author review do not certify compliance.')
    return domains
