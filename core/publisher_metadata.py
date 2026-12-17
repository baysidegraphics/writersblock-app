"""Read-only projection of assessment-relevant, active-format saved metadata."""
from copy import deepcopy
import hashlib
import json
import re

_COMMON = ('project_title', 'project_type', 'tone_style', 'author_style', 'story_genre',
           'target_audience', 'target_length', 'target_word_count', 'word_count_target',
           'audience_age_group', 'series_mode', 'series_title', 'series_continuity',
           'dialogue_style', 'narration_style', 'novel_length', 'project_subtitle')
_STRUCTURE = ('manuscript_structure', 'structure_preferences', 'page_turn_source',
              'page_turn_legacy_structure', 'poems', 'characters', 'cast', 'chapters',
              'episodes', 'segments', 'acts', 'sequences', 'learning_units', 'units',
              'learning_objectives', 'answer_keys', 'source_notes', 'references',
              'sound_design', 'audio_enhancements', 'enhancements_enabled', 'picture_book_stage3_plan',
              'picture_book_page_size', 'picture_book_layout_spreads', 'activities', 'choices', 'questions',
              'vocabulary', 'fact_sources', 'adult_review_complete', 'science_accuracy_review_complete',
              'age_band', 'subject_area', 'output_mode', 'learning_goals', 'adult_role',
              'sources', 'timeline', 'interviews', 'fact_checks', 'life_writing_type', 'narrative_perspective',
              'subject_name', 'poetry_style', 'poetry_form', 'audiobook_type',
              'audiobook_has_characters', 'audiobook_has_dialogue', 'curriculum_jurisdiction',
              'submission_destination', 'submission_route', 'submission_requirements')


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode('utf8')).hexdigest()


def source_hash(source):
    return hashlib.sha256(source.encode('utf8')).hexdigest()


def assessment_metadata(snapshot, format_id):
    from core.publisher_profiles import get_profile
    from template_registry import get_template
    get_profile(format_id)
    if snapshot.get('active_format_id') != format_id:
        raise ValueError('Assessment metadata belongs to a different writing format.')
    template = get_template(format_id)
    keys = set(_COMMON) | set(_STRUCTURE)
    def fields(value):
        if isinstance(value, dict):
            if isinstance(value.get('key'), str): keys.add(value['key'])
            for item in value.values(): fields(item)
        elif isinstance(value, list):
            for item in value: fields(item)
    fields(template.get('concept_fields', []))
    if format_id in {'short_story', 'novel_prose_novella', 'screenplay', 'stage_play', 'audiobook', 'childrens_picture_book'}:
        keys.update(('main_character', 'central_conflict', 'story_premise', 'setting'))
    if format_id == 'poetry':
        keys.update(('theme', 'themes', 'imagery', 'rhythm', 'stanzas', 'architecture', 'collection_organization', 'selected_plan'))
    raw = (snapshot.get('format_template_values') or {}).get(format_id) or {}
    if not isinstance(raw, dict):
        raise ValueError('Saved format metadata is invalid.')
    result = {'format_id': format_id,
              'concept': {k: deepcopy(raw[k] if k in raw else snapshot[k]) for k in sorted(keys)
                          if k in raw or k in snapshot},
              'structure': {}}
    # These native records are passed intact; no defaults or working UI state are substituted.
    for key in ('scene_blocks', 'publication_layout', 'children_publication_layout'):
        if key in snapshot:
            result['structure'][key] = deepcopy(snapshot[key])
    # Embedded image data and unrelated asset/owner records are never assessment input.
    def strip_binary(value):
        if isinstance(value, dict):
            return {str(k): strip_binary(v) for k, v in value.items()
                    if str(k) not in {'base64', 'data_url', 'image_bytes', 'bytes', 'signed_url', 'project_id'}}
        if isinstance(value, list): return [strip_binary(v) for v in value]
        return value
    result = strip_binary(result)
    canonical(result)  # Reject non-JSON metadata; never silently stringify it.
    return result


def applicability(profile, metadata):
    """Only a demonstrably optional whole criterion may be excluded by the backend."""
    excluded = {}
    if profile['format_id'] == 'audiobook':
        concept = metadata.get('concept', {})
        settings = [concept[k] for k in ('sound_design', 'audio_enhancements', 'enhancements_enabled') if k in concept]
        def explicitly_off(value):
            if value is False: return True
            if not isinstance(value, str): return False
            value = ' '.join(value.casefold().strip().split()).rstrip('.')
            if value in {'none', 'no', 'disabled', 'no enhancements', 'none / narration only', 'narration only'}:
                return True
            return bool(re.fullmatch(r'(?:narration only[;, ]+)?(?:no|without) (?:audio enhancements|music (?:and|or) (?:sound effects|sfx)|(?:sound effects|sfx) (?:and|or) music)', value))
        if settings and all(explicitly_off(v) for v in settings):
            excluded['audio_enhancement_cue_effectiveness'] = 'Saved project settings intentionally exclude audio enhancements.'
        elif concept.get('source_mode') == 'Narration-Only Production' and not any(
                v not in (None, '') and not explicitly_off(v) for v in settings):
            excluded['audio_enhancement_cue_effectiveness'] = 'The native saved source type intentionally selects narration-only production without an enhancement plan.'
        # Use the existing native Genre and Character / Voice Notes controls too;
        # this correction does not depend on adding any new UI or writing controls.
        genre = str(concept.get('genre', concept.get('story_genre', ''))).casefold().strip()
        if (genre == 'nonfiction' and not str(concept.get('characters') or '').strip()
                and concept.get('source_mode') != 'Audiobook Theatre / Dramatized'
                and concept.get('narration_style') not in {'Multiple Character Voices', 'Dramatized Ensemble'}):
            for criterion in ('character_development', 'dialogue_and_character_voice'):
                excluded[criterion] = 'Saved native Nonfiction genre has no character-voice plan; optional dramatic character/dialogue criteria are excluded, with nonfiction clarity and engagement assessed under the listening criteria.'
        # Explicit project choices only; never infer omissions from a short sample.
        kind = str(concept.get('audiobook_type', '')).casefold().strip()
        if kind in {'instructional', 'reference', 'non-narrative nonfiction'}:
            for flag, criterion in [('audiobook_has_characters', 'character_development'),
                                    ('audiobook_has_dialogue', 'dialogue_and_character_voice')]:
                if concept.get(flag) is False:
                    excluded[criterion] = 'Explicit saved non-narrative audiobook configuration excludes this optional element.'
    return excluded


def essential_evidence_gaps(format_id, metadata):
    """Required configuration cannot be inferred from prose or silently defaulted."""
    c = metadata.get('concept', {})
    groups = {
        'poetry': [('poetry_style', 'poetry_form')],
        'podcast_script': [('episode_format',), ('target_duration',)],
        'biography_memoir': [('life_writing_type',)],
        'childrens_interactive_educational': [('age_band',), ('learning_goals', 'learning_objectives'), ('units', 'learning_units')],
        'childrens_picture_book': [('age_range', 'reading_age', 'target_age')]}
    gaps = ['Missing saved ' + '/'.join(group) for group in groups.get(format_id, [])
            if not any(c.get(k) not in (None, '', [], {}) for k in group)]
    # Picture-book dimensions, assigned layouts and final pagination are production
    # requirements. They cannot invalidate an author-only manuscript craft score.
    return gaps


def required_unverified(format_id, metadata):
    """Mark criteria whose required saved configuration is unavailable; never infer it."""
    c = metadata.get('concept', {})
    result = set()
    if format_id == 'childrens_picture_book':
        if not any(c.get(k) for k in ('age_range', 'reading_age', 'target_age')):
            result.update(('target_age_appropriateness', 'language_clarity_and_reading_level'))
    elif format_id == 'childrens_interactive_educational':
        if not c.get('age_band'): result.add('age_and_developmental_appropriateness')
        if not c.get('learning_goals') and not c.get('learning_objectives'): result.add('educational_objective_effectiveness')
    elif format_id == 'podcast_script':
        if not c.get('episode_format'): result.add('host_presentation_and_conversational_flow')
        if not c.get('target_duration'): result.add('listener_engagement_and_pacing')
    elif format_id == 'poetry' and not c.get('poetry_style') and not c.get('poetry_form'):
        result.add('form_and_structural_effectiveness')
    elif format_id == 'biography_memoir' and not c.get('life_writing_type'):
        result.add('narrative_voice_and_authenticity')
    return result
