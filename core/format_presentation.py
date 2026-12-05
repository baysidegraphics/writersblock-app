"""Shared visual treatment only; format fields and stage behavior stay format-owned."""
import re
from formats.short_story.stage_banner import render as render_banner

STAGE_NUMBERS = {
    'concept_development':1, 'plot_architecture':2, 'scene_scripting':3,
    'editorial_review':4, 'publisher_assessment':5, 'final_manuscript':6,
    'drafting':3, 'script_polish':4, 'script_rewrite':3,
}

class StageHeader:
    """Replace the stage heading without replacing the existing UI adapter."""
    def __init__(self, ui, workflow, final_view=False):
        self._ui=ui
        self._header=ui.header
        self._stage=6 if final_view else STAGE_NUMBERS.get(workflow)
        self._rendered=False

    def header(self, body, *args, **kwargs):
        match=re.match(r'^\W*(?:(?:Step|Stage)\s+)?([1-6])(?:[.:\s])',str(body),re.I)
        if match and int(match.group(1))==self._stage:
            if not self._rendered:
                self._rendered=True
                return render_banner(self._ui,self._stage)
            return None
        return self._header(body,*args,**kwargs)


def presentation(context, format_id, workflow):
    if format_id=='short_story':return
    from core.save_continue import WorkingUI
    ui=context['st']
    if not isinstance(ui,WorkingUI):return
    final_view=workflow=='editorial_review' and ui.session_state.get('export_view')
    ui.header=StageHeader(ui,workflow,final_view).header


def render_style(st,*,stage1=False):
    markup='<style>\n'+STYLE.replace('<style>','').replace('</style>','')+'\n</style>'
    st.markdown(markup,unsafe_allow_html=True)

STYLE = """<style>
/* Non-Short-Story workspaces only. No column widths or field arrangements. */
body:has(.st-key-wbs_format_visual_surface) {
 --wbs-idle:#71685D;--wbs-idle-border:#8A8175;--wbs-locked:#71685D;
}
.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface,
.st-key-wbs_format_visual_toolbar.st-key-wbs_format_visual_toolbar {
 background:#F0EBE3!important;color:#000!important;border-radius:14px;
 padding:18px;box-sizing:border-box;min-width:0;
}
.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface
 div[data-testid="stColumn"]:has(.wbs-concept-form-anchor):not(:has(.wbs-quill-v18-marker)) {
 background:#F0EBE3!important;
}
/* Exclude Quill's complete column and publication typography from form styling. */
:is(.st-key-wbs_format_visual_surface,.st-key-wbs_format_visual_toolbar)
 :is(p,span,label,li,h1,h2,h3,h4,div):not(:is(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker),.wbs-format-publication-page,.stAlert) *) {
 color:#000!important;
}
.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface
 :is([data-testid="stVerticalBlockBorderWrapper"],[data-testid="stExpander"],
 .st-key-wbs_center_project_basics,.st-key-wbs_center_relationship,
 .st-key-wbs_center_development,.st-key-wbs_center_starting_point):not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {
 background:#E3DACA!important;border-color:#A79D8C!important;border-radius:12px;
}
.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface
 :is(h2,h3):not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *):not(.wbs-format-publication-page *) {
 background:#1B3658!important;color:#FFF!important;border-radius:5px;
 padding:.55rem .7rem!important;line-height:1.3!important;margin-block:0 .6rem!important;
}
.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface
 :is(h2,h3) *:not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *):not(.wbs-format-publication-page *) {color:#FFF!important;}
.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface
 :is(input:not([type="checkbox"]):not([type="radio"]),textarea,[data-baseweb="select"] > div):not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {
 background:#71685D!important;color:#FFF!important;border:1px solid #8A8175!important;border-radius:6px!important;
}
.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface
 :is([data-baseweb="select"] > div,[data-testid="stButton"] button,[data-testid="stDownloadButton"] button,summary):not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *),
.st-key-wbs_format_visual_toolbar.st-key-wbs_format_visual_toolbar button {
 background:#71685D!important;color:#FFF!important;border-color:#8A8175!important;
}
:is(.st-key-wbs_format_visual_surface,.st-key-wbs_format_visual_toolbar)
 :is(button,summary,[data-baseweb="select"] > div) *:not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {color:#FFF!important;}
:is(.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface,.st-key-wbs_format_visual_toolbar.st-key-wbs_format_visual_toolbar)
 button[kind="primary"]:not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {
 background:#C84242!important;border-color:#C84242!important;color:#FFF!important;
}
.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface
 :is(h2,h3):not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *):not(.wbs-format-publication-page *) {font-size:1.2rem!important;}
/* Native captions remain readable on the approved light surfaces. */
:is(.st-key-wbs_format_visual_surface,.st-key-wbs_format_visual_toolbar)
 [data-testid="stCaptionContainer"] *:not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {color:#666157!important;}
/* Keep Quill's root a dark panel even inside the ivory workspace. */
.st-key-wbs_format_visual_surface div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) {background:transparent!important;}
</style>"""

# Center the native Concept workspace, preserving its own internal field columns.
STYLE += """<style>
.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface,
.st-key-wbs_format_visual_toolbar.st-key-wbs_format_visual_toolbar {
 width:100%!important;max-width:100%!important;margin-inline:auto!important;align-self:center!important;
}
.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface:has(.wbs-concept-form-anchor) {padding:0!important;}
.st-key-wbs_format_visual_surface .st-key-wbs_project_basics_alignment,
.st-key-wbs_format_visual_surface :is(.st-key-wbs_center_development,.st-key-wbs_center_starting_point) {
 margin-inline:auto!important;max-width:100%!important;
}
@media(min-width:1101px){
 .st-key-wbs_format_visual_surface [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] .wbs-concept-form-anchor) {
  width:100%!important;max-width:100%!important;margin-inline:auto!important;gap:0!important;
 }
 .st-key-wbs_format_visual_surface [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] .wbs-concept-form-anchor) > [data-testid="stColumn"]:has(.wbs-concept-form-anchor) {
  flex:1 1 0!important;width:100%!important;min-width:0!important;margin-inline:auto!important;
 }
 .st-key-wbs_format_visual_surface [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] .wbs-concept-form-anchor) > [data-testid="stColumn"]:not(:has(.wbs-concept-form-anchor)) {
  flex:0 0 0!important;width:0!important;min-width:0!important;
 }
}
</style>"""

# Navy titles always use white type. This surface is never applied to Short Story.
STYLE += """<style>
.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface
 :is(h2,h3,[style*="background:#1B3658"],[style*="background: #1B3658"],[style*="background:#1b3658"],[style*="background: #1b3658"]):not(.wbs-format-publication-page *):not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *),
.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface
 :is(h2,h3,[style*="background:#1B3658"],[style*="background: #1B3658"],[style*="background:#1b3658"],[style*="background: #1b3658"]) *:not(.wbs-format-publication-page *):not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {
 color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;opacity:1!important;
}
.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface [class*="st-key-wbs_format_plot_card_"] {
 background:#D9EAF7!important;border:1px solid #ADC4D5!important;border-radius:14px!important;
 padding:14px!important;box-sizing:border-box;height:100%;
}
.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface [class*="st-key-wbs_format_plot_card_"] strong {
 color:#000000!important;-webkit-text-fill-color:#000000!important;font-weight:700!important;
}
</style>"""

STYLE += """<style>
/* Match the reference's compact navy project/revision bar; captions stay black. */
.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface [class*="st-key-wbs_stage_title_"] {width:fit-content!important;max-width:100%!important;}
.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface [class*="st-key-wbs_stage_title_"] :is(input,[data-baseweb="input"],[data-baseweb="base-input"]) {
 background:#1B3658!important;color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;opacity:1!important;
}
.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface [class*="st-key-wbs_stage_title_"] input {field-sizing:content!important;width:auto!important;min-width:0!important;}
</style>"""
