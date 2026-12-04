"""Four approved universal corrections: help and Quill presentation only."""
CSS = '<style>\n/* Universal help styling: exclude dropdown menus and capability popovers. */\n[role="tooltip"], [data-testid="stTooltipContent"], [data-baseweb="tooltip"],\n[data-baseweb="popover"]:has([role="tooltip"]) {background:#D9EAF7!important;color:#000000!important;}\n[role="tooltip"] *,[data-testid="stTooltipContent"] *,[data-baseweb="tooltip"] * {background:transparent!important;color:#000000!important;-webkit-text-fill-color:#000000!important;}\n/* Header, identity, voice and question form remain above a separate scroll area. */\nbody div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) {\n top:var(--wbs-quill-aligned-top,6.5rem)!important;\n max-height:calc(100dvh - var(--wbs-quill-aligned-top,6.5rem) - 12px)!important;\n overflow-y:hidden!important;\n}\nbody div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) > [data-testid="stVerticalBlock"] {gap:.5rem!important;}\nbody .st-key-wbs_quill_response_scroll.st-key-wbs_quill_response_scroll {\n max-height:var(--wbs-quill-response-height,180px)!important;height:var(--wbs-quill-response-height,180px)!important;\n min-height:0!important;overflow-y:auto!important;overscroll-behavior:contain;scrollbar-gutter:stable;\n}\nbody .st-key-wbs_quill_response_scroll .wbs-quill-v11-chat {height:auto!important;min-height:0!important;max-height:none!important;overflow:visible!important;}\n@media(max-width:1100px){body div[data-testid="stColumn"]:has(.wbs-quill-v18-marker){max-height:none!important;overflow:visible!important;}}\n</style>'
ALIGNMENT = '<script>\n(() => {\n const d=window.parent.document, w=window.parent;\n if(w.__wbsQuillAlignmentCleanup)w.__wbsQuillAlignmentCleanup();\n let frame=0;\n function align(){\n  frame=0;\n  const summaries=Array.from(d.querySelectorAll(\'[data-testid="stSidebar"] details summary\'));\n  const saved=summaries.find(e=>e.textContent.trim()===\'Saved Projects / Versions\');\n  const marker=d.querySelector(\'.wbs-quill-v18-marker\');\n  if(!saved||!marker)return;\n  const top=Math.max(12,Math.round(saved.getBoundingClientRect().top));\n  const root=d.documentElement;\n  const value=top+\'px\';\n  if(root.style.getPropertyValue(\'--wbs-quill-aligned-top\')!==value)root.style.setProperty(\'--wbs-quill-aligned-top\',value);\n  const response=d.querySelector(\'.st-key-wbs_quill_response_scroll\');\n  if(response){\n   const available=Math.max(0,Math.floor(w.innerHeight-response.getBoundingClientRect().top-16));\n   const height=available+\'px\';\n   if(root.style.getPropertyValue(\'--wbs-quill-response-height\')!==height)root.style.setProperty(\'--wbs-quill-response-height\',height);\n  }\n }\n function schedule(){if(!frame)frame=w.requestAnimationFrame(align);}\n const observer=new MutationObserver(schedule);observer.observe(d.body,{childList:true,subtree:true});\n w.addEventListener(\'resize\',schedule);d.addEventListener(\'scroll\',schedule,true);\n const resize=new ResizeObserver(schedule);resize.observe(d.body);\n schedule();\n w.__wbsQuillAlignmentCleanup=()=>{observer.disconnect();resize.disconnect();w.removeEventListener(\'resize\',schedule);d.removeEventListener(\'scroll\',schedule,true);if(frame)w.cancelAnimationFrame(frame);};\n})();\n</script>'

def render(st,*,stage1=False):
    markup='<style>\n'+CSS.replace('<style>','').replace('</style>','')+'\n</style>'
    st.markdown(markup,unsafe_allow_html=True)
    st.iframe(ALIGNMENT,height=1,width=1,tab_index=-1)

# Manuscript HTML must override the app's broad light-text defaults on white paper.
CSS += '<style>[data-testid="stMainBlockContainer"] .wbs-format-publication-page,[data-testid="stMainBlockContainer"] .wbs-format-publication-page *{color:#000000!important;-webkit-text-fill-color:#000000!important;}</style>'

# Note/warning notices only. Help tooltips, errors and approval statuses retain their styles.
CSS += """<style>
body .stAlertContainer[data-testid="stAlertContainer"][data-testid="stAlertContainer"][data-testid="stAlertContainer"]:has(:is([data-testid="stAlertContentInfo"],[data-testid="stAlertContentWarning"])) {
 background:#F2E8A3!important;color:#000000!important;
 padding:.4rem .7rem!important;margin-block:0!important;
 height:auto!important;min-height:0!important;max-height:none!important;
 border:0!important;border-radius:8px!important;box-sizing:border-box;
}
body .stAlertContainer[data-testid="stAlertContainer"][data-testid="stAlertContainer"][data-testid="stAlertContainer"]:has(:is([data-testid="stAlertContentInfo"],[data-testid="stAlertContentWarning"])) * {
 color:#000000!important;-webkit-text-fill-color:#000000!important;
 line-height:1.35!important;min-height:0!important;
}
body [data-testid="stAlertContentInfo"],body [data-testid="stAlertContentWarning"] {
 height:auto!important;min-height:0!important;background:transparent!important;
}
body :is([data-testid="stAlertContentInfo"],[data-testid="stAlertContentWarning"]) :is(p,ul,ol) {margin-block:0!important;}
/* Full-width reference sidebar controls, also when disabled for inspection. */
body [data-testid="stSidebar"] [data-testid="stButton"],
body [data-testid="stSidebar"] [data-testid="stButton"] button {
 width:100%!important;max-width:100%!important;box-sizing:border-box!important;
}
body [data-testid="stSidebar"] [data-testid="stButton"] button {
 min-height:46px!important;opacity:1!important;color:#FFFFFF!important;
}
body [data-testid="stSidebar"] [class*="global_reset"] button {
 background:#21864D!important;border-color:#21864D!important;color:#FFFFFF!important;
}
body [data-testid="stSidebar"] [class*="nav_"][class*="_active"] button {
 background:#0B84FF!important;border-color:#0B84FF!important;color:#FFFFFF!important;
}
body [data-testid="stSidebar"] [data-testid="stButton"] button * {color:#FFFFFF!important;}
/* Paper previews are centered without changing their export dimensions. */
[data-testid="stMainBlockContainer"] div:has(> article.wbs-format-publication-page) {margin-inline:auto!important;}
</style>"""

CSS += """<style>
/* Field headings above writing inputs/dropdowns; leave Quill typography intact. */
[data-testid="stMainBlockContainer"] [data-testid="stWidgetLabel"]
 :is(p,span):not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {font-weight:700!important;}
</style>"""

CSS += """<style>
body [data-testid="stSidebar"] [class*="nav_"] button {
 justify-content:center!important;text-align:center!important;padding-inline:.95rem!important;
}
body [data-testid="stSidebar"] [class*="nav_"] button :is(p,span) {text-align:center!important;width:100%;}
</style>"""

CSS += """<style>
/* Use the full available middle workspace; do not rely on a direct-child DOM shape. */
@media(min-width:1101px){
 body [data-testid="stMainBlockContainer"] div[data-testid="stColumn"]:has(.wbs-concept-form-anchor):not(:has(.wbs-quill-v18-marker)) {
  flex:1 1 100%!important;width:100%!important;max-width:100%!important;min-width:0!important;
  margin-inline:auto!important;align-self:center!important;box-sizing:border-box!important;
 }
}
/* Titles above writing fields, never the writing itself or Quill labels. */
body [data-testid="stMainBlockContainer"] [data-testid="stWidgetLabel"][data-testid="stWidgetLabel"]
 :is(p,span):not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {font-weight:700!important;}
body [data-testid="stMainBlockContainer"]
 :is([data-testid="stTextInput"],[data-testid="stTextArea"],[data-testid="stSelectbox"],[data-testid="stNumberInput"])
 label:not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {font-weight:700!important;}
/* Starting choices keep their exact stored option values and callbacks. */
body .st-key-wbs_center_starting_point.st-key-wbs_center_starting_point [data-testid="stRadio"]
 :is(label,label p,label span) {font-weight:700!important;}
/* Notice backgrounds grow with wrapped text; never clip multi-line content. */
body .stAlertContainer[data-testid="stAlertContainer"][data-testid="stAlertContainer"][data-testid="stAlertContainer"]:has(:is([data-testid="stAlertContentInfo"],[data-testid="stAlertContentWarning"])) {
 height:auto!important;min-height:fit-content!important;max-height:none!important;
 overflow:visible!important;align-items:flex-start!important;background:#F2E8A3!important;color:#000000!important;
}
body :is([data-testid="stAlertContentInfo"],[data-testid="stAlertContentWarning"]) {
 min-width:0!important;width:100%!important;height:auto!important;max-height:none!important;
 overflow:visible!important;box-sizing:border-box!important;white-space:normal!important;overflow-wrap:anywhere!important;
}
body :is([data-testid="stAlertContentInfo"],[data-testid="stAlertContentWarning"]) [data-testid="stMarkdownContainer"] {
 height:auto!important;max-height:none!important;overflow:visible!important;white-space:normal!important;overflow-wrap:anywhere!important;
}
</style>"""

CSS += """<style>
/* The title is already in Project Basics; keep Stage 1's reference banner first. */
[data-testid="stMainBlockContainer"]:has(.wbs-concept-form-anchor) .wbs-stage-project-identity,
[data-testid="stMainBlockContainer"]:has(.wbs-concept-form-anchor) [data-testid="stElementContainer"]:has(.wbs-stage-project-identity) {display:none!important;}
/* Undo the legacy global white radio-card rule only for Quill's voice choices. */
body div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) [class*="wbs_quill_voice_gender_v32"] [role="radiogroup"] {
 display:flex!important;flex-flow:row nowrap!important;gap:.65rem!important;align-items:center!important;
}
body div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) [class*="wbs_quill_voice_gender_v32"] [role="radiogroup"] label {
 background:transparent!important;background-color:transparent!important;border:0!important;border-radius:0!important;
 padding:0!important;margin:0!important;width:auto!important;min-width:0!important;flex:0 0 auto!important;color:#F6F8FB!important;
}
body div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) [class*="wbs_quill_voice_gender_v32"] [role="radiogroup"] label :is(p,span) {
 color:#F6F8FB!important;-webkit-text-fill-color:#F6F8FB!important;opacity:1!important;
}
</style>"""

CSS += """<style>
/* Owner-requested Stage 1 caption and limit-counter colors. */
body [data-testid="stMainBlockContainer"][data-testid="stMainBlockContainer"]:has(.wbs-concept-form-anchor)
 [data-testid="stCaptionContainer"][data-testid="stCaptionContainer"] *:not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {
 color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;opacity:1!important;
}
/* Native disabled text must remain white in inspection, without enabling editing. */
body [data-testid="stMainBlockContainer"]:has(.wbs-concept-form-anchor)
 :is([data-testid="stTextInput"],[data-testid="stTextArea"],[data-testid="stNumberInput"],[data-testid="stSelectbox"])
 :is(input,textarea,[data-baseweb="select"] > div):not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {
 color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;opacity:1!important;
}
body [data-testid="stMainBlockContainer"]:has(.wbs-concept-form-anchor)
 [data-baseweb="select"] *:not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) {
 color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;opacity:1!important;
}
/* All existing starting-source groups, including groups outside named panels. */
body [class*="st-key-"][class*="starting_source"] [data-testid="stRadio"] :is(label,label p,label span) {font-weight:700!important;}
/* Restore full-size native radio marks; checked state is still the native input. */
body [data-testid="stMainBlockContainer"]:has(.wbs-concept-form-anchor)
 [data-testid="stRadio"] label[data-baseweb="radio"]:not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) > div:first-of-type {
 width:18px!important;height:18px!important;min-width:18px!important;flex:0 0 18px!important;
 border:2px solid #71685D!important;border-radius:50%!important;background:#FFFFFF!important;
 box-sizing:border-box!important;display:flex!important;align-items:center!important;justify-content:center!important;
}
body [data-testid="stMainBlockContainer"]:has(.wbs-concept-form-anchor)
 [data-testid="stRadio"] label[data-baseweb="radio"]:not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) > div:first-of-type > div {
 width:0!important;height:0!important;border-radius:50%!important;background:transparent!important;
}
body [data-testid="stMainBlockContainer"]:has(.wbs-concept-form-anchor)
 [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked):not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) > div:first-of-type {
 border-color:#FF4B4B!important;
}
body [data-testid="stMainBlockContainer"]:has(.wbs-concept-form-anchor)
 [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked):not(div[data-testid="stColumn"]:has(.wbs-quill-v18-marker) *) > div:first-of-type > div {
 width:8px!important;height:8px!important;background:#FF4B4B!important;
}
/* Normal block flow includes every wrapped line in the yellow notice background. */
body .stAlertContainer[data-testid="stAlertContainer"][data-testid="stAlertContainer"][data-testid="stAlertContainer"]:has(:is([data-testid="stAlertContentInfo"],[data-testid="stAlertContentWarning"])) {
 display:block!important;height:auto!important;min-height:0!important;max-height:none!important;
 overflow:visible!important;padding:.5rem .75rem!important;background:#F2E8A3!important;
}
body .stAlertContainer[data-testid="stAlertContainer"][data-testid="stAlertContainer"][data-testid="stAlertContainer"]:has(:is([data-testid="stAlertContentInfo"],[data-testid="stAlertContentWarning"])) > div {
 display:block!important;position:static!important;float:none!important;height:auto!important;max-height:none!important;width:100%!important;
}
body :is([data-testid="stAlertContentInfo"],[data-testid="stAlertContentWarning"]) {
 display:flow-root!important;position:static!important;height:auto!important;min-height:0!important;max-height:none!important;
}
</style>"""

CSS += """<style>
/* Use stylesheet declarations, not !important values in Markdown's inline React styles. */
body [data-testid="stMainBlockContainer"] .wbs-development-heading-group.wbs-development-heading-group {
 display:flex!important;flex-direction:column!important;gap:0!important;width:100%!important;
 margin:0!important;padding:0!important;border-radius:5px!important;overflow:hidden!important;
}
body [data-testid="stMainBlockContainer"] .wbs-development-heading-group .wbs-development-setup-title.wbs-development-setup-title {
 display:block!important;background:#1B3658!important;background-color:#1B3658!important;
 color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;font-weight:700!important;
 width:100%!important;box-sizing:border-box!important;margin:0!important;padding:.55rem .7rem!important;
 font-size:1.15rem!important;line-height:1.3!important;border-radius:5px 5px 0 0!important;
}
body [data-testid="stMainBlockContainer"] .wbs-development-heading-group .wbs-development-setup-note.wbs-development-setup-note {
 display:block!important;background:#D9EAF7!important;color:#000000!important;-webkit-text-fill-color:#000000!important;
 font-weight:400!important;width:100%!important;box-sizing:border-box!important;
 margin:0!important;padding:.45rem .7rem!important;border-radius:0 0 5px 5px!important;
 height:auto!important;line-height:1.35!important;
}
body [data-testid="stMainBlockContainer"] .wbs-storyline-word-count.wbs-storyline-word-count {
 background:#D9EAF7!important;color:#000000!important;-webkit-text-fill-color:#000000!important;font-weight:400!important;
}
</style>"""

CSS += """<style>
/* Cancel the Concept column's .65rem gap only for a count following its text field. */
body [data-testid="stMainBlockContainer"]:has(.wbs-concept-form-anchor)
 [data-testid="stElementContainer"]:has(.wbs-storyline-word-count) {
 margin-top:calc(-.65rem - 1px)!important;margin-bottom:0!important;padding-top:0!important;
}
body [data-testid="stMainBlockContainer"] .wbs-storyline-word-count.wbs-storyline-word-count {
 display:block!important;width:fit-content!important;max-width:100%!important;margin:0!important;
 border-radius:0 0 5px 5px!important;
}
/* Auto-height Stage 1 notices contain the normal Markdown block, including all lines. */
body [data-testid="stMainBlockContainer"] [class*="wbs_shared_notice_"][class*="wbs_shared_notice_"][class*="wbs_shared_notice_"][class*="wbs_shared_notice_"][class*="wbs_shared_notice_"] {
 background:#F2E8A3!important;color:#000000!important;padding:.5rem .75rem!important;
 border:0!important;border-radius:8px!important;height:auto!important;min-height:0!important;
 max-height:none!important;overflow:visible!important;box-sizing:border-box!important;
}
body [data-testid="stMainBlockContainer"] [class*="wbs_shared_notice_"]
 :is([data-testid="stVerticalBlock"],[data-testid="stMarkdownContainer"],p,ul,ol) {
 height:auto!important;min-height:0!important;max-height:none!important;overflow:visible!important;
 margin-block:0!important;line-height:1.4!important;color:#000000!important;-webkit-text-fill-color:#000000!important;
}
</style>"""

CSS += """<style>
/* Space after the joined title/note group, never between its two bars. */
body [data-testid="stMainBlockContainer"] .wbs-development-heading-group.wbs-development-heading-group {
 margin-bottom:.65rem!important;
}
</style>"""

CSS += """<style>
/* Keep the count attached above, but separate it from the next field below. */
body [data-testid="stMainBlockContainer"]:has(.wbs-concept-form-anchor)
 [data-testid="stElementContainer"]:has(.wbs-storyline-word-count) {
 margin-bottom:1rem!important;
}
</style>"""
