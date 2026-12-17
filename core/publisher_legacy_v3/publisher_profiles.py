"""Owner-authorized, independently versioned Stage 5 evaluation profiles."""
from copy import deepcopy
from pathlib import Path
import json

METHODOLOGY_VERSION = 'wbs-weighted-readiness-1.0.0'
REPORT_SCHEMA = 'publisher-readiness-v3'
SCORING_RUBRIC = ((90, 'Exceptional'), (80, 'Strong'), (70, 'Competent'),
                 (60, 'Requires improvement'), (40, 'Significant weaknesses'),
                 (0, 'Substantial deficiencies'))
_PROFILES = json.loads(Path(__file__).with_name('publisher_profiles.json').read_text(encoding='utf8'))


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
    return profile
