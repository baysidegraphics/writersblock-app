"""Poetry-only application of approved Short Story artwork, controls and palette."""
from html import escape

def title(context):
    revision=context.get('_wbs_display_revision');label='V-'+str(revision) if revision is not None else 'Revision unverified'
    context['st'].markdown('<div class="wbs-poetry-title">'+escape(str(context['st'].session_state.get('project_title') or 'Untitled Project'))+' — '+escape(label)+'</div>',unsafe_allow_html=True)
def install(st,stage=None):
    rules=CSS+(BROWN_TEXTBOXES if stage in (3,4,6) else '')
    st.markdown('<style>'+rules.replace('\n',' ')+'</style>',unsafe_allow_html=True)
CSS="""
.st-key-wbs_poetry_working_panel {background:#E3DACA!important;border-color:#A79D8C!important;border-radius:12px;padding:12px;}
.st-key-wbs_poetry_content.st-key-wbs_poetry_content .wbs-poetry-title {display:inline-block!important;width:fit-content!important;max-width:100%;background:#71685D!important;color:#fff!important;-webkit-text-fill-color:#fff!important;padding:10px 14px;border-radius:5px;font-weight:700;margin:0 0 16px;text-align:left;}
.st-key-wbs_poetry_content [data-testid="stTextInput"]:has(input[disabled]) input {font-weight:700!important;opacity:1!important;}
.st-key-wbs_poetry_content :is(h3,h4):not(.wbs-poetry-page *) {background:#1B3658!important;color:white!important;-webkit-text-fill-color:white!important;padding:10px 12px;border-radius:5px;}
.st-key-wbs_poetry_content :is(h3,h4):not(.wbs-poetry-page *) * {color:white!important;-webkit-text-fill-color:white!important;}
.st-key-wbs_poetry_content .wbs-poetry-page,.st-key-wbs_poetry_content .wbs-poetry-page * {color:black!important;-webkit-text-fill-color:black!important;}
.st-key-wbs_poetry_content.st-key-wbs_poetry_content .wbs-poetry-page h4 {color:black!important;-webkit-text-fill-color:black!important;background:transparent!important;padding:0!important;}
.st-key-wbs_poetry_content [data-baseweb="radio"] > div:first-child {width:18px!important;height:18px!important;min-width:18px!important;min-height:18px!important;border:2px solid #71685D!important;border-radius:50%!important;background:white!important;box-sizing:border-box!important;position:relative;}
.st-key-wbs_poetry_content [data-baseweb="radio"] > div:first-child > div {width:0!important;height:0!important;background:transparent!important;}
.st-key-wbs_poetry_content [data-baseweb="radio"]:has(input:checked) > div:first-child {border-color:#C84242!important;}
.st-key-wbs_poetry_content [data-baseweb="radio"]:has(input:checked) > div:first-child::after {content:'';position:absolute;inset:3px;border-radius:50%;background:#C84242;}
.st-key-wbs_poetry_content [data-testid="stCheckbox"] [data-baseweb="checkbox"] > span:first-child {background-color:white!important;border:2px solid black!important;border-radius:2px;}
.st-key-wbs_poetry_content [data-testid="stCheckbox"] [data-baseweb="checkbox"]:has(input:checked) > span:first-child {background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 20'%3E%3Cpath d='M4 10l4 4 8-9' fill='none' stroke='black' stroke-width='3'/%3E%3C/svg%3E")!important;background-size:contain!important;}
.st-key-wbs_poetry_content [data-testid="stCaptionContainer"],.st-key-wbs_poetry_content [data-testid="stCaptionContainer"] * {color:black!important;-webkit-text-fill-color:black!important;}
.st-key-wbs_poetry_content .wbs-poetry-note {display:block;background:#D9EAF7!important;color:black!important;-webkit-text-fill-color:black!important;padding:7px 12px;line-height:1.35;margin:0;border-radius:0 0 5px 5px;}
.st-key-wbs_poetry_content.st-key-wbs_poetry_content .wbs-poetry-heading {background:#1B3658!important;color:white!important;-webkit-text-fill-color:white!important;padding:10px 12px;font-weight:700;border-radius:5px 5px 0 0;}
.st-key-wbs_poetry_content .wbs-poetry-heading-group {display:flex;flex-direction:column;gap:0;}
.st-key-wbs_poetry_content .st-key-wbs_project_basics_type [role="radiogroup"] {display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;max-width:34rem;margin-inline:auto!important;gap:10px!important;}
.st-key-wbs_poetry_content .st-key-wbs_project_basics_type [role="radiogroup"] > label {height:44px!important;justify-content:center!important;width:100%!important;box-sizing:border-box!important;}
.st-key-wbs_poetry_navigation {background:#F0EBE3!important;border:1px solid #A79D8C!important;border-radius:12px;margin-top:16px;padding:12px 18px!important;}
.st-key-wbs_poetry_nav_row {display:flex!important;flex-direction:row!important;align-items:center!important;justify-content:flex-start!important;gap:16px!important;}
.st-key-wbs_poetry_nav_row > .st-key-poetry_save {flex:0 0 172px!important;width:172px!important;margin-left:calc(50% - 86px)!important;}
.st-key-wbs_poetry_nav_row > .st-key-poetry_continue {flex:0 1 320px!important;width:320px!important;}
.st-key-wbs_poetry_navigation button {height:40px!important;font-weight:700!important;color:#fff!important;-webkit-text-fill-color:#fff!important;background:#71685D!important;border-color:#71685D!important;}
.st-key-wbs_poetry_navigation .st-key-poetry_save button {background:#C84242!important;border-color:#C84242!important;width:100%!important;}
.st-key-wbs_poetry_navigation .st-key-poetry_continue button {width:100%!important;}

@media(max-width:900px){.st-key-wbs_poetry_nav_row {justify-content:center!important;flex-wrap:wrap!important;}.st-key-wbs_poetry_nav_row > .st-key-poetry_save {margin-left:0!important;}}
"""

CSS += """
.st-key-wbs_poetry_content [data-testid="stSelectbox"] [role="combobox"][aria-expanded="false"] svg:last-child {transform:rotate(0deg)!important;}
.st-key-wbs_poetry_content [data-testid="stSelectbox"] [role="combobox"][aria-expanded="true"] svg:last-child {transform:rotate(180deg)!important;}
body:has(.st-key-wbs_poetry_content [role="combobox"][aria-expanded="true"]) :is([role="listbox"],[role="option"]) {background:#71685D!important;color:#fff!important;}
body:has(.st-key-wbs_poetry_content [role="combobox"][aria-expanded="true"]) [role="listbox"] * {color:#fff!important;-webkit-text-fill-color:#fff!important;}
"""

CSS += """
body .st-key-wbs_poetry_content.st-key-wbs_poetry_content .st-key-wbs_center_project_basics [data-testid="stTextInput"]:has(input[disabled]) input {font-weight:700!important;color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;opacity:1!important;}
"""

CSS += """
.st-key-wbs_poetry_content {background:#F0EBE3!important;color:#000!important;}
.st-key-wbs_poetry_starting_point {background:#E3DACA!important;}
.st-key-wbs_poetry_content .wbs-novel-scene-note {background:#D9EAF7!important;color:#000!important;-webkit-text-fill-color:#000!important;padding:7px 10px;margin:0;}
.st-key-wbs_poetry_content .wbs-poetry-page {box-sizing:border-box;min-height:420px;}
.st-key-wbs_poetry_content .wbs-poetry-page pre {overflow:auto;}
.st-key-wbs_poetry_downloads {justify-content:center!important;}
"""

CSS += """
.st-key-wbs_poetry_content.st-key-wbs_poetry_content .wbs-poetry-page,
.st-key-wbs_poetry_content.st-key-wbs_poetry_content .wbs-poetry-page .wbs-poetry-lines {background:#FFFFFF!important;background-color:#FFFFFF!important;color:#000000!important;-webkit-text-fill-color:#000000!important;}
.st-key-wbs_poetry_content.st-key-wbs_poetry_content .wbs-poetry-lines {white-space:pre!important;tab-size:4;overflow:auto;border:0!important;box-shadow:none!important;}
"""

# Owner-directed screen colors for Poetry Stages 3, 4 and 6 only.
# Publication files keep their existing manuscript typography and paper colors.
BROWN_TEXTBOXES="""
body .st-key-wbs_poetry_content.st-key-wbs_poetry_content.st-key-wbs_poetry_content :is(
[data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea,
[data-baseweb="input"],[data-baseweb="base-input"],[data-baseweb="textarea"],
.wbs-poetry-page,.wbs-poetry-page .wbs-poetry-lines,
[data-testid="stText"],[data-testid="stCode"],[data-testid="stCode"] pre,[data-testid="stCode"] code) {
 background:#71685D!important;background-color:#71685D!important;color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;opacity:1!important;
}
body .st-key-wbs_poetry_content.st-key-wbs_poetry_content.st-key-wbs_poetry_content :is(.wbs-poetry-page,[data-testid="stCode"],[data-testid="stText"]) * {
 color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;background-color:transparent!important;
}
body .st-key-wbs_poetry_content.st-key-wbs_poetry_content.st-key-wbs_poetry_content .wbs-poetry-page .wbs-poetry-lines {
 background:#71685D!important;background-color:#71685D!important;white-space:pre!important;
}
"""

CSS += """
body .st-key-wbs_poetry_content.st-key-wbs_poetry_content .st-key-wbs_poetry_integrity_section :is(.wbs-poetry-integrity-findings,.wbs-poetry-integrity-guidance) {
 background:#E3DACA!important;color:#000000!important;-webkit-text-fill-color:#000000!important;white-space:pre-wrap;line-height:1.5;
}
body .st-key-wbs_poetry_content.st-key-wbs_poetry_content .st-key-wbs_poetry_integrity_section .wbs-poetry-integrity-notice {
 background:#D9EAF7!important;color:#000000!important;-webkit-text-fill-color:#000000!important;
}
"""
