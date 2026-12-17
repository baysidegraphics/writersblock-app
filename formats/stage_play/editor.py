"""One formatted Courier stage_play editor; six explicit element types."""
from pathlib import Path
from .formatting import validate

def renderer():
    import streamlit as st
    return st.components.v2.component('wbs_stage_play_elements',html='<div class="sp-toolbar"><label>Theatre Script Element <select aria-label="Theatre Script Element"><option value="scene_heading">Scene Heading</option><option value="stage_direction">Stage Direction</option><option value="character">Character</option><option value="dialogue">Dialogue</option><option value="parenthetical">Parenthetical</option><option value="entrance_exit">Entrance / Exit</option><option value="lighting">Lighting Cue</option><option value="sound">Sound Cue</option><option value="prop">Prop Cue</option><option value="transition">Scene Transition</option></select></label></div><div class="stage_play-editor" role="textbox" aria-label="Theatre Script Editor" aria-multiline="true" spellcheck="true"></div>',css=CSS,js=(Path(__file__).parent/'theatre_editor.js').read_text(encoding='utf-8'),isolate_styles=True)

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
.stage_play-editor{box-sizing:border-box;width:100%;min-height:600px;max-height:950px;overflow:auto;background:#71685D;color:white;padding:24px 18px;border:1px solid #8A8175;border-radius:6px;outline-offset:2px;font:12pt/1 'Courier New',Courier,monospace;white-space:pre-wrap;overflow-wrap:break-word}
.sp-element{box-sizing:border-box;min-height:1em;white-space:pre-wrap;font:inherit;margin:0;width:6in;max-width:none}
.sp-element[data-type=scene_heading]{margin-top:1em;margin-bottom:1em}
.sp-element[data-type=stage_direction]{margin-bottom:1em}
.sp-element[data-type=character]{text-align:center;margin-top:1em;width:6in;max-width:none}
.sp-element[data-type=dialogue]{margin-left:.5in;margin-right:.5in;width:5in;max-width:none}
.sp-element[data-type=parenthetical]{margin-left:1in;margin-right:1in;width:4in;max-width:none}
.sp-element[data-type=transition]{text-align:right;margin-top:1em;margin-bottom:1em}
"""

CSS+="\n.sp-element:is([data-type=stage_direction],[data-type=entrance_exit],[data-type=lighting],[data-type=sound],[data-type=prop],[data-type=parenthetical]){font-style:italic;margin-left:1in;margin-right:1in;width:4in;}\n"

# Approved visual palette only; original editor elements and callbacks retained.
CSS += (Path(__file__).resolve().parents[2] / "themes" / "master_components.css").read_text(encoding="utf-8")
