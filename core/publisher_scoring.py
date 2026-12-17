"""Strict evidence validation and deterministic WBS weighted readiness scoring."""
from copy import deepcopy
from decimal import Decimal, ROUND_HALF_UP, localcontext
from fractions import Fraction
import json
import math
from core.publisher_profiles import METHODOLOGY_VERSION, REPORT_SCHEMA, SCORING_RUBRIC, get_profile
from core.publisher_metadata import applicability, essential_evidence_gaps, required_unverified


def _text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('Assessment is missing ' + name + '.')
    return value.strip()


def _texts(value, name, *, required=False):
    if not isinstance(value, list) or (required and not value):
        raise ValueError('Assessment has an invalid ' + name + ' list.')
    return [_text(v, name) for v in value]


def references(items, source, metadata, *, required=False):
    if not isinstance(items, list) or (required and not items):
        raise ValueError('A manuscript-specific explanation requires verifiable references.')
    for ref in items:
        if not isinstance(ref, dict): raise ValueError('Invalid assessment reference.')
        if ref.get('kind') == 'manuscript':
            if set(ref) == {'kind', 'quote'}:
                quote=ref['quote']
                if not isinstance(quote,str) or not quote.strip():
                    raise ValueError('An assessment quotation is empty or invalid.')
                start=source.find(quote)
                if start < 0 or source.find(quote,start+1) >= 0:
                    raise ValueError('A quote-only manuscript citation is missing or ambiguous in the complete saved source.')
                ref.update(start=start,end=start+len(quote))
            if set(ref) != {'kind', 'start', 'end', 'quote'}: raise ValueError('Unknown manuscript reference fields.')
            start, end = ref.get('start'), ref.get('end')
            if (type(start) is not int or type(end) is not int or not 0 <= start < end <= len(source)
                    or not isinstance(ref.get('quote'), str) or not ref['quote'].strip()
                    or source[start:end] != ref['quote']):
                raise ValueError('An assessment manuscript citation does not match the exact saved source.')
        elif ref.get('kind') == 'metadata':
            if set(ref) != {'kind', 'path', 'value'}: raise ValueError('Unknown metadata reference fields.')
            path = ref.get('path')
            if not isinstance(path, list) or not path or not all(isinstance(p, (str, int)) and not isinstance(p, bool) for p in path):
                raise ValueError('Invalid assessment metadata reference path.')
            node = metadata
            try:
                for key in path: node = node[key]
            except (KeyError, IndexError, TypeError):
                raise ValueError('Assessment cites metadata that was not supplied.') from None
            from core.publisher_metadata import canonical
            if 'value' not in ref or canonical(node) != canonical(ref['value']):
                raise ValueError('Assessment metadata citation does not match the saved settings.')
        else: raise ValueError('Unknown assessment reference kind.')
    return deepcopy(items)


def verdict(index, critical=False):
    if index is None: return 'Incomplete assessment — essential evidence unavailable'
    if index >= 90: label = 'Exceptional editorial quality under WBS methodology'
    elif index >= 80: label = 'Strong editorial quality; minor refinements recommended'
    elif index >= 70: label = 'Promising manuscript; further development recommended'
    elif index >= 60: label = 'Additional editorial development required'
    else: label = 'Substantial revision recommended'
    if critical: label = 'Submission readiness withheld — unresolved critical deficiencies. Numerical classification: ' + label
    return label


def validate_and_score(raw, *, format_id, source, metadata):
    profile = get_profile(format_id)
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result: raise ValueError('Duplicate assessment JSON field: ' + key)
            result[key] = value
        return result
    if isinstance(raw, str):
        try: report = json.loads(raw, object_pairs_hook=unique_object)
        except (json.JSONDecodeError, RecursionError) as exc: raise ValueError('The AI returned invalid assessment JSON.') from exc
    else: report = deepcopy(raw)
    if not isinstance(report, dict): raise ValueError('Assessment must be a structured object.')
    allowed = {'criteria', 'overview', 'strengths', 'recommendations', 'limitations', 'critical_deficiencies',
               'audience_positioning', 'market_positioning', 'readiness_observations', 'submission_considerations',
               'compliance_findings'}
    if set(report) != allowed:
        raise ValueError('Missing or unknown assessment fields; the provider must not supply the final score or verdict.')
    rows = report['criteria']
    if not isinstance(rows, list): raise ValueError('Assessment criteria must be a list.')
    ids = [c.get('id') if isinstance(c, dict) else None for c in rows]
    expected = {c['id'] for c in profile['criteria']}
    if len(ids) != len(set(str(i) for i in ids)) or set(str(i) for i in ids) != expected:
        raise ValueError('Missing, duplicate or unknown evaluation criteria.')
    excluded = applicability(profile, metadata)
    unavailable = required_unverified(format_id, metadata)
    by_id = {c['id']: c for c in rows}
    final = []
    gaps = essential_evidence_gaps(format_id, metadata)
    incomplete = bool(gaps)
    denominator = sum(c['weight'] for c in profile['criteria'] if c['id'] not in excluded)
    if denominator <= 0: raise ValueError('No applicable evaluation criteria.')
    total = Fraction(0)
    with localcontext() as decimal_context:
        decimal_context.prec = 50
        for criterion in profile['criteria']:
            item = deepcopy(by_id[criterion['id']])
            required = {'id', 'status', 'score', 'explanation', 'references', 'weaknesses', 'improvements', 'limitations'}
            if set(item) != required: raise ValueError('Missing or unknown criterion fields.')
            _text(item['explanation'], 'criterion explanation')
            for key in ('weaknesses', 'improvements', 'limitations'): _texts(item[key], key)
            state, score = item['status'], item['score']
            if criterion['id'] in unavailable and state != 'unverified':
                raise ValueError('A criterion lacks required saved configuration and must remain unverified with no score.')
            if criterion['id'] in excluded:
                if state != 'not_applicable' or score is not None:
                    raise ValueError('An excluded optional criterion must have no score.')
                reason = excluded[criterion['id']]
                weight = Decimal(0); contribution = None
            else:
                if state not in ('assessed', 'unverified'):
                    raise ValueError('Required manuscript content cannot be classified as not applicable.')
                reason = ''
                weight = Decimal(criterion['weight']) * 100 / Decimal(denominator)
                if state == 'unverified':
                    if score is not None or not item['limitations']:
                        raise ValueError('Unavailable essential evidence requires a limitation and no score.')
                    incomplete = True; contribution = None
                else:
                    if type(score) not in (int, float) or not math.isfinite(score) or not 0 <= score <= 100:
                        raise ValueError('Criterion scores must be finite numbers from 0 to 100.')
                    contribution = Decimal(str(score)) * Decimal(criterion['weight']) / Decimal(denominator)
                    total += Fraction(str(score)) * criterion['weight'] / denominator
            item['references']=references(item['references'], source, metadata, required=state == 'assessed')
            final.append({**item, 'label': criterion['label'], 'original_weight': criterion['weight'],
                          'effective_weight': str(weight), 'weighted_contribution': str(contribution) if contribution is not None else None,
                          'effective_weight_fraction': [0, 1] if criterion['id'] in excluded else [criterion['weight'] * 100, denominator],
                          'weighted_contribution_fraction': ([Fraction(str(score)).numerator * criterion['weight'], Fraction(str(score)).denominator * denominator] if state == 'assessed' else None),
                          'applicability_reason': reason,
                          'rating': next((label for low, label in SCORING_RUBRIC if score is not None and score >= low), None)})
        index = None if incomplete else ((total.numerator * 20 + total.denominator) // (2 * total.denominator)) / 10
    for key in ('overview', 'audience_positioning', 'market_positioning', 'readiness_observations'):
        _text(report[key], key)
    _texts(report['limitations'], 'limitations', required=True)
    _texts(report['submission_considerations'], 'submission considerations', required=True)
    for key in ('strengths', 'critical_deficiencies'):
        if not isinstance(report[key], list): raise ValueError('Invalid ' + key + '.')
        for item in report[key]:
            if not isinstance(item, dict) or set(item) != {'text', 'references'}: raise ValueError('Invalid evidence-backed finding.')
            _text(item['text'], key); item['references']=references(item['references'], source, metadata, required=True)
    if not isinstance(report['recommendations'], list) or not report['recommendations']:
        raise ValueError('Prioritized recommendations are required.')
    for item in report['recommendations']:
        if (not isinstance(item, dict) or set(item) != {'priority', 'kind', 'text', 'references'}
                or type(item['priority']) is not int or item['priority'] < 1 or item['kind'] not in ('essential', 'optional')):
            raise ValueError('Invalid recommendation priority or correction type.')
        _text(item['text'], 'recommendation'); item['references']=references(item['references'], source, metadata, required=True)
    from core.publisher_compliance import evaluate_compliance
    critical = bool(report['critical_deficiencies'])
    dimensions = evaluate_compliance(report['compliance_findings'], profile=profile, source=source,
        metadata=metadata, critical=critical)
    dimensions['editorial_quality'] = dict(status='incomplete' if incomplete else 'complete',
        score=index, weighting_basis=profile['weighting_basis'])
    submission_deficient = dimensions['submission_readiness']['status'] == 'not_ready'
    return {**report, 'criteria': final, 'recommendations': sorted(report['recommendations'], key=lambda x: (x['kind'] != 'essential', x['priority'])),
            'schema_version': REPORT_SCHEMA, 'methodology_version': METHODOLOGY_VERSION,
            'profile_id': profile['id'], 'profile_version': profile['version'], 'format_id': format_id,
            'status': 'incomplete' if incomplete else 'complete', 'readiness_index': index,
            'essential_evidence_gaps': gaps,
            'verdict': verdict(index, critical or submission_deficient),
            'assessment_dimensions': dimensions,
            'standards_provenance': {'register_version': profile['source_register_version'],
                'sources': deepcopy(profile['sources']), 'weighting_basis': profile['weighting_basis']},
            'market_research_status': 'Independent market research has not been performed.',
            'disclaimer': 'WBS-authorized manuscript readiness methodology; not an independently validated industry standard or a probability of acceptance, sales or profit.'}


def provider_report(report):
    """Revalidate stored reports against their source without trusting calculated fields."""
    names = ('criteria', 'overview', 'strengths', 'recommendations', 'limitations', 'critical_deficiencies',
             'audience_positioning', 'market_positioning', 'readiness_observations', 'submission_considerations',
             'compliance_findings')
    result = {key: deepcopy(report[key]) for key in names}
    keys = ('id', 'status', 'score', 'explanation', 'references', 'weaknesses', 'improvements', 'limitations')
    result['criteria'] = [{k: item[k] for k in keys} for item in result['criteria']]
    return result
