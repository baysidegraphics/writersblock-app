"""
Central registry for all twelve WritersBlock format templates.

The application should store the selected `format_id` in project/session state.
That same value controls both the center-page template and Quill's format rules.
"""

from templates.template_short_story import TEMPLATE as SHORT_STORY_TEMPLATE
from templates.template_novel_prose_novella import TEMPLATE as NOVEL_PROSE_NOVELLA_TEMPLATE
from templates.template_screenplay import TEMPLATE as SCREENPLAY_TEMPLATE
from templates.template_stage_play import TEMPLATE as STAGE_PLAY_TEMPLATE
from templates.template_youtube_shorts import TEMPLATE as YOUTUBE_SHORTS_TEMPLATE
from templates.template_audiobook import TEMPLATE as AUDIOBOOK_TEMPLATE
from templates.template_childrens_picture_book import TEMPLATE as CHILDRENS_PICTURE_BOOK_TEMPLATE
from templates.template_full_novel_blueprint import TEMPLATE as FULL_NOVEL_BLUEPRINT_TEMPLATE
from templates.template_podcast_script import TEMPLATE as PODCAST_SCRIPT_TEMPLATE
from templates.template_standard_manuscript import TEMPLATE as STANDARD_MANUSCRIPT_TEMPLATE

from format_quill.quill_short_story import QUILL_INSTRUCTIONS as SHORT_STORY_QUILL
from format_quill.quill_novel_prose_novella import QUILL_INSTRUCTIONS as NOVEL_PROSE_NOVELLA_QUILL
from format_quill.quill_screenplay import QUILL_INSTRUCTIONS as SCREENPLAY_QUILL
from format_quill.quill_stage_play import QUILL_INSTRUCTIONS as STAGE_PLAY_QUILL
from format_quill.quill_youtube_shorts import QUILL_INSTRUCTIONS as YOUTUBE_SHORTS_QUILL
from format_quill.quill_audiobook import QUILL_INSTRUCTIONS as AUDIOBOOK_QUILL
from format_quill.quill_childrens_picture_book import QUILL_INSTRUCTIONS as CHILDRENS_PICTURE_BOOK_QUILL
from format_quill.quill_full_novel_blueprint import QUILL_INSTRUCTIONS as FULL_NOVEL_BLUEPRINT_QUILL
from format_quill.quill_podcast_script import QUILL_INSTRUCTIONS as PODCAST_SCRIPT_QUILL
from format_quill.quill_standard_manuscript import QUILL_INSTRUCTIONS as STANDARD_MANUSCRIPT_QUILL

from templates.template_biography_memoir import TEMPLATE as BIOGRAPHY_MEMOIR_TEMPLATE
from format_quill.quill_biography_memoir import QUILL_INSTRUCTIONS as BIOGRAPHY_MEMOIR_QUILL
from templates.template_childrens_interactive_educational import TEMPLATE as CHILDRENS_INTERACTIVE_EDUCATIONAL_TEMPLATE
from format_quill.quill_childrens_interactive_educational import QUILL_INSTRUCTIONS as CHILDRENS_INTERACTIVE_EDUCATIONAL_QUILL

from templates.template_poetry import TEMPLATE as POETRY_TEMPLATE
from format_quill.quill_poetry import QUILL_INSTRUCTIONS as POETRY_QUILL

FORMAT_REGISTRY = {
    'poetry': (POETRY_TEMPLATE, POETRY_QUILL),
    'short_story': (SHORT_STORY_TEMPLATE, SHORT_STORY_QUILL),
    'novel_prose_novella': (NOVEL_PROSE_NOVELLA_TEMPLATE, NOVEL_PROSE_NOVELLA_QUILL),
    'screenplay': (SCREENPLAY_TEMPLATE, SCREENPLAY_QUILL),
    'stage_play': (STAGE_PLAY_TEMPLATE, STAGE_PLAY_QUILL),
    'youtube_shorts': (YOUTUBE_SHORTS_TEMPLATE, YOUTUBE_SHORTS_QUILL),
    'audiobook': (AUDIOBOOK_TEMPLATE, AUDIOBOOK_QUILL),
    'childrens_picture_book': (CHILDRENS_PICTURE_BOOK_TEMPLATE, CHILDRENS_PICTURE_BOOK_QUILL),
    'full_novel_blueprint': (FULL_NOVEL_BLUEPRINT_TEMPLATE, FULL_NOVEL_BLUEPRINT_QUILL),
    'podcast_script': (PODCAST_SCRIPT_TEMPLATE, PODCAST_SCRIPT_QUILL),
    'standard_manuscript': (STANDARD_MANUSCRIPT_TEMPLATE, STANDARD_MANUSCRIPT_QUILL),
    'biography_memoir': (BIOGRAPHY_MEMOIR_TEMPLATE, BIOGRAPHY_MEMOIR_QUILL),
    'childrens_interactive_educational': (CHILDRENS_INTERACTIVE_EDUCATIONAL_TEMPLATE, CHILDRENS_INTERACTIVE_EDUCATIONAL_QUILL),
}

FORMAT_OPTIONS = [
    ('short_story', 'Short Story'),
    ('novel_prose_novella', 'Novel / Novella'),
    ('poetry', 'Poetry'),
    ('screenplay', 'Screenplay'),
    ('stage_play', 'Stage Play / Theatre Script'),
    ('youtube_shorts', 'YouTube Shorts'),
    ('audiobook', 'Audiobook'),
    ('childrens_picture_book', 'Children’s Picture Book'),
    ('podcast_script', 'Podcast Script'),
    ('biography_memoir', 'Biography / Autobiography / Memoir'),
    ('childrens_interactive_educational', "Children's Interactive Educational Books"),
]

def get_template(format_id: str):
    return FORMAT_REGISTRY[format_id][0]

def get_quill_instructions(format_id: str):
    return FORMAT_REGISTRY[format_id][1]

def get_format_display_name(format_id: str):
    return FORMAT_REGISTRY[format_id][0]["display_name"]


def selectable_formats(current=None):
    """New work uses visible options; hidden legacy projects keep their ID."""
    options=list(FORMAT_OPTIONS)
    if current in FORMAT_REGISTRY and current not in dict(options):
        options.append((current,get_format_display_name(current)+' (Legacy)'))
    return options
