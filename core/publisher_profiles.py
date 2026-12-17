"""Owner-authorized, independently versioned Stage 5 evaluation profiles."""
from copy import deepcopy
from pathlib import Path
import json

METHODOLOGY_VERSION = 'wbs-weighted-readiness-1.1.0'
REPORT_SCHEMA = 'publisher-readiness-v4'
SCORING_RUBRIC = ((90, 'Exceptional'), (80, 'Strong'), (70, 'Competent'),
                 (60, 'Requires improvement'), (40, 'Significant weaknesses'),
                 (0, 'Substantial deficiencies'))
_PROFILES = json.loads(Path(__file__).with_name('publisher_profiles.json').read_text(encoding='utf8'))
SOURCE_REGISTER = json.loads(Path(__file__).with_name('publisher_sources.json').read_text(encoding='utf8'))


def get_profile(format_id):
    from template_registry import FORMAT_REGISTRY
    if format_id not in FORMAT_REGISTRY or format_id not in _PROFILES:
        raise ValueError('No authorized publisher evaluation profile for registered format: ' + str(format_id))
    profile = deepcopy(_PROFILES[format_id])
    criteria = profile['criteria']
    if (sum(c['weight'] for c in criteria) != 100
            or len({c['id'] for c in criteria}) != len(criteria)
            or any(not 0 < c['weight'] <= 100 for c in criteria)):
        raise ValueError('Invalid publisher evaluation profile weights or criterion identifiers.')
    profile['source_register_version'] = SOURCE_REGISTER['version']
    profile['sources'] = [deepcopy(SOURCE_REGISTER['sources'][key]) for key in profile['source_ids']]
    known = set(profile['source_ids'])
    if any(not set(c['source_ids']) <= known or not c['assessment_guidance'] for c in criteria):
        raise ValueError('Invalid source mapping or missing editorial guidance.')
    requirements = profile['compliance_requirements']
    if (len({r['id'] for r in requirements}) != len(requirements)
            or any(not set(r['source_ids']) <= known for r in requirements)):
        raise ValueError('Invalid compliance requirement source mapping.')
    return profile
