"""Presentation-only starting storyline preview. No generation, saving or state writes."""

def starting_storyline_text(state):
    mode = str(state.get('version_source_mode') or state.get('starting_source_mode') or 'Custom Plot Line')
    if mode == 'Saved Manuscript':
        return str(state.get('saved_version_source_text') or '')
    if mode in {'Replacement Draft / Manuscript', 'Existing Draft / Manuscript'}:
        return str(state.get('imported_source_text') or '')
    return str(state.get('story_seed') or '')


def render_starting_storyline_preview(st):
    # Compatibility hook: source-specific controls own their text. Rendering an
    # additional read-only copy made saved/imported/custom sources appear twice.
    return


def prepare_concept_source(context, fmt, custom_option):
    """Resolve this rerun's selection before constructing the premise widget."""
    state=context['st'].session_state
    choices=['-- Use Current Saved Manuscript / Storyline --',custom_option,
             '-- Quill-Assisted Starting Point --',
             '-- Upload / Replace with Different Draft / Manuscript --']
    modes=['Saved Manuscript','Custom Plot Line','Quill Assisted','Replacement Draft / Manuscript']
    selected=state.get('starting_source_'+fmt)
    mode=modes[choices.index(selected)] if selected in choices else str(
        state.get('version_source_mode') or state.get('starting_source_mode') or 'Custom Plot Line')
    previous=state.get('_wbs_concept_presented_source_'+fmt)
    if previous and previous!=mode and mode in {'Custom Plot Line','Story Idea'}:
        state[context['get_active_format_widget_key']('concept_story_premise')]=str(state.get('story_seed') or '')
    state['_wbs_concept_presented_source_'+fmt]=mode
    state['version_source_mode']=mode;state['starting_source_mode']=mode
    return mode


CONCEPT_SECTION_STYLE = """<style>
/* Only Concept center-section headings; retain format-owned arrangements and sidebars. */
div[data-testid="stColumn"]:has(.wbs-concept-form-anchor):not(:has(.wbs-quill-v18-marker))
:is(.st-key-wbs_center_project_basics,.st-key-wbs_center_relationship,
.st-key-wbs_center_development,.st-key-wbs_center_starting_point)
[data-testid="stMarkdownContainer"] h3 {
    background: #1B3658 !important;
    color: #ffffff !important;
    border-radius: 5px !important;
    padding: .55rem .7rem !important;
    margin: 0 0 .6rem 0 !important;
}
</style>"""


def render_concept_section_style(st):
    from core.project_basics import PROJECT_BASICS_STYLE
    st.markdown(CONCEPT_SECTION_STYLE+PROJECT_BASICS_STYLE+DEVELOPMENT_COMPACT_STYLE,unsafe_allow_html=True)


# Existing native success-note green is the approved informational-note standard.
SAVED_SOURCE_NOTE = 'The loaded manuscript remains the story source. Any Concept Development changes above will be used to transform it into the new version.'


def render_saved_source_note(st):
    """One source explanation, using the existing approved green background."""
    st.success(SAVED_SOURCE_NOTE)


DEVELOPMENT_COMPACT_STYLE = """<style>
.st-key-wbs_center_development {
    height:auto !important;
    min-height:0 !important;
    padding:.6rem .85rem !important;
    margin-bottom:0 !important;
}
div[data-testid="stColumn"]:has(.wbs-concept-form-anchor):not(:has(.wbs-quill-v18-marker))
.st-key-wbs_center_development [data-testid="stVerticalBlock"],
.st-key-wbs_center_development [data-testid="stVerticalBlock"] {
    gap:.5rem !important;
}
</style>"""


def source_option_label(value, saved_option, concept_option):
    """Display labels only; retain persisted source values and widget keys."""
    if value == saved_option:
        return '— Use A Current Saved Project/Revision —'
    if value == concept_option:
        return '— Use Your Concept Development Above —'
    return value
