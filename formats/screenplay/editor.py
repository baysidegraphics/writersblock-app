"""One formatted Courier screenplay editor; six explicit element types."""
from pathlib import Path
from .formatting import validate

def renderer():
    import streamlit as st
    return st.components.v2.component('wbs_screenplay_elements',html='<div class="sp-toolbar"><label>Screenplay Element <select aria-label="Screenplay Element"><option value="scene_heading">Scene Heading</option><option value="action">Action</option><option value="character">Character</option><option value="dialogue">Dialogue</option><option value="parenthetical">Parenthetical</option><option value="transition">Transition</option></select></label></div><div class="screenplay-editor" role="textbox" aria-label="Screenplay Editor" aria-multiline="true" spellcheck="true"></div>',css=CSS,js=(Path(__file__).parent/'screenplay_editor.js').read_text(encoding='utf-8'),isolate_styles=True)

def render(st,rows,key,n,readonly=False):
    import streamlit as native
    def changed():
        if readonly:return
        value=native.session_state.get(key+'_canvas');document=value.get('document') if isinstance(value,dict) else getattr(value,'document',None)
        if not isinstance(document,dict):return
        edited=document.get('elements')
        try:validate(edited)
        except ValueError:return
        st.session_state[key+'_elements']=edited
        from .workspace_state import set_elements
        set_elements(st.session_state,n,edited)
    renderer()(key=key+'_canvas',data={'elements':rows,'readonly':readonly},default={'document':{'elements':rows}},on_document_change=changed)
    return st.session_state.get(key+'_elements',rows)

CSS="""
.sp-toolbar{font:700 14px sans-serif;color:#000;margin:0 0 8px}
.sp-toolbar select{margin-left:8px;background:#71685D;color:#fff;border:1px solid #8A8175;padding:8px;border-radius:5px;font:14px sans-serif}
.screenplay-editor{box-sizing:border-box;width:100%;min-height:600px;max-height:950px;overflow:auto;background:#71685D;color:white;padding:24px 18px;border:1px solid #8A8175;border-radius:6px;outline-offset:2px;font:12pt/1 'Courier New',Courier,monospace;white-space:pre-wrap;overflow-wrap:break-word}
.sp-element{box-sizing:border-box;min-height:1em;white-space:pre-wrap;font:inherit;margin:0;width:6in;max-width:none}
.sp-element[data-type=scene_heading]{margin-top:1em;margin-bottom:1em}
.sp-element[data-type=action]{margin-bottom:1em}
.sp-element[data-type=character]{margin-left:2.2in;margin-top:1em;width:3.8in;max-width:none}
.sp-element[data-type=dialogue]{margin-left:1in;margin-right:1.5in;width:3.5in;max-width:none}
.sp-element[data-type=parenthetical]{margin-left:1.6in;margin-right:1.4in;width:3in;max-width:none}
.sp-element[data-type=transition]{text-align:right;margin-top:1em;margin-bottom:1em}
"""

# Approved visual palette only; original editor elements and callbacks retained.
CSS += (Path(__file__).resolve().parents[2] / "themes" / "master_components.css").read_text(encoding="utf-8")
