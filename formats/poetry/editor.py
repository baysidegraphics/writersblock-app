"""Single brown scene textarea with an explicit retained click location."""
from functools import lru_cache
from pathlib import Path
from hashlib import sha256
def renderer():
    import streamlit as st
    return st.components.v2.component('wbs_poetry_scene_editor',html='<label>Poem Text<textarea aria-label="Poem Text" spellcheck="true"></textarea></label><div class="location" aria-live="polite"></div>',css='label{\ndisplay:block;font:700 14px sans-serif;color:#000}textarea{display:block;box-sizing:border-box;width:100%;height:400px;resize:vertical;background:#71685D;color:white;-webkit-text-fill-color:white;border:1px solid #555;border-radius:6px;padding:12px;font:16px/1.4 monospace;tab-size:4;white-space:pre-wrap}.location{font:13px/1.35 sans-serif;color:#000;background:#D9EAF7;padding:6px 10px}',js=(Path(__file__).parents[2]/'components/novel_scene_editor/editor.js').read_text(encoding='utf-8'),isolate_styles=False)
def render(st,source,key):
    def changed():
        value=st.session_state.get(key+'_point_editor')
        doc=value.get('document') if isinstance(value,dict) else getattr(value,'document',None)
        if not isinstance(doc,dict) or not isinstance(doc.get('text'),str):return
        text=doc['text'];offset=doc.get('offset')
        st.session_state[key]=text
        if doc.get('selected') and isinstance(offset,int) and 0<=offset<=len(text):
            st.session_state[key+'_insertion_point']={'offset':offset,'source_hash':sha256(text.encode()).hexdigest()}
        else:st.session_state.pop(key+'_insertion_point',None)
    renderer()(key=key+'_point_editor',data={'source':source},default={'document':{'text':source,'selected':False}},on_document_change=changed)
    return st.session_state.get(key,source)
