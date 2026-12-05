"""Stage 1 placement only. Reuse the original organization/layout controls unchanged."""

def render_development_options(context):
    from core.structure_ui import preferences
    from core.publication_choices import controls
    preferences(context)
    controls(context)

def render_setup_note(st,text,*,title=None):
    """Join the existing navy title and regular-weight description with no gap."""
    from html import escape
    if not str(text or '').strip() and title is None:return
    heading=('<div class="wbs-development-setup-title" role="heading" aria-level="3" style="display:block;width:100%;margin:0;padding:.55rem .7rem;box-sizing:border-box;line-height:1.3;font-size:1.15rem;background:#1B3658;color:#FFFFFF;font-weight:700;">'+escape(str(title))+'</div>') if title is not None else ''
    note='<div class="wbs-development-setup-note" style="display:block;width:100%;background:#D9EAF7;color:#000000;padding:.45rem .7rem;border-radius:0 0 5px 5px;line-height:1.35;font-size:.85rem;font-weight:400;white-space:pre-wrap;overflow-wrap:anywhere;height:auto;box-sizing:border-box;margin:0;">'+escape(str(text or ''))+'</div>'
    st.markdown('<div class="wbs-development-heading-group" style="display:flex;flex-direction:column;gap:0;width:100%;margin:0;padding:0;border-radius:5px;overflow:hidden;">'+heading+note+'</div>',unsafe_allow_html=True)

def render_word_count(st,text):
    """Style the existing formatted count; never calculate or alter writing."""
    from html import escape
    st.markdown('<div class="wbs-storyline-word-count" style="display:block;width:fit-content;max-width:100%;background:#D9EAF7;color:#000000;padding:.25rem .5rem;border-radius:0 0 5px 5px;line-height:1.35;font-size:.85rem;font-weight:400;height:auto;box-sizing:border-box;margin:0;">'+escape(str(text))+'</div>',unsafe_allow_html=True)

def render_stage_notice(st,text,*,key,icon=None,width='stretch'):
    """Native Markdown in an auto-height yellow container, without alert clipping."""
    with st.container(key=key,border=False,gap='small',width=width):
        return st.markdown((str(icon)+' ' if icon else '')+str(text))


def readable_planning_notes(st):
    """Concept-only note contrast for the two reorganized writing formats."""
    st.markdown('<span class="wbs-readable-planning-notes" style="display:none"></span><style>'+PLANNING_NOTE_STYLE.replace('\n',' ')+'</style>',unsafe_allow_html=True)

PLANNING_NOTE_STYLE="""
body:has(.wbs-readable-planning-notes) :is(.st-key-wbs_format_visual_surface,.st-key-wbs_format_visual_toolbar) [data-testid="stCaptionContainer"]:not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {
 background:#D9EAF7!important;color:#000!important;-webkit-text-fill-color:#000!important;
 display:block;width:100%;box-sizing:border-box;padding:8px 12px!important;margin:0!important;
 border-radius:0 0 5px 5px;opacity:1!important;line-height:1.35!important;
}
body:has(.wbs-readable-planning-notes) :is(.st-key-wbs_format_visual_surface,.st-key-wbs_format_visual_toolbar) [data-testid="stCaptionContainer"] *:not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {
 color:#000!important;-webkit-text-fill-color:#000!important;opacity:1!important;
}
body:has(.wbs-readable-planning-notes) .st-key-wbs_format_visual_surface [data-testid="stWidgetLabel"] *:not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *),
body:has(.wbs-readable-planning-notes) .st-key-wbs_format_visual_surface [data-testid="stAlert"] *:not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {
 color:#000!important;-webkit-text-fill-color:#000!important;opacity:1!important;
}
"""


def planning_note(st,text):
    from html import escape
    st.markdown('<div class="wbs-planning-note" style="display:block;width:100%;box-sizing:border-box;background:#D9EAF7;color:#000000;-webkit-text-fill-color:#000000;padding:8px 12px;margin:0;border-radius:0 0 5px 5px;line-height:1.35;font-size:.85rem;opacity:1"><span style="color:#000000;-webkit-text-fill-color:#000000;opacity:1">'+escape(str(text))+'</span></div>',unsafe_allow_html=True)

PLANNING_NOTE_STYLE += """
body:has(.wbs-readable-planning-notes) [data-testid="stMainBlockContainer"][data-testid="stMainBlockContainer"] .st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface [data-testid="stCaptionContainer"][data-testid="stCaptionContainer"] *:not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *),
body:has(.wbs-readable-planning-notes) .st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface .wbs-planning-note,
body:has(.wbs-readable-planning-notes) .st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface .wbs-planning-note * {
 color:#000000!important;-webkit-text-fill-color:#000000!important;opacity:1!important;
}
"""

PLANNING_NOTE_STYLE += """
body:has(.wbs-readable-planning-notes) .st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface .wbs-planning-note {
 background:#D9EAF7!important;background-color:#D9EAF7!important;
 color:#000000!important;-webkit-text-fill-color:#000000!important;
 width:100%!important;box-sizing:border-box!important;padding:8px 12px!important;
}
"""
