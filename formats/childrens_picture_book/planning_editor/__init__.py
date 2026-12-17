"""Stage 3 extension of the native page-turn textarea/ink component."""
from pathlib import Path
from functools import lru_cache

@lru_cache(maxsize=1)
def renderer():
    import streamlit as st
    root=Path(__file__).parent
    return st.components.v2.component('wbs_picture_planning_page_turn_editor',html='<div class="wbs-p47-editor wbs-page-editor"><pre aria-hidden="true" class="wbs-page-ink"></pre><textarea aria-label="Complete story with editable page turns" spellcheck="true"></textarea></div><div class="wbs-selected-page-words"></div><div class="wbs-page-word-summary" aria-live="polite"></div><div class="wbs-page-limit-warning" role="alert" aria-live="polite"></div><div class="wbs-page-navigation"><select class="wbs-page-count" aria-label="Select Page" tabindex="-1"></select></div>',css=(root/'editor.css').read_text(encoding='utf-8'),js=(root/'editor.js').read_text(encoding='utf-8'),isolate_styles=False)

def render(st,source,key,working,allocation):
    from ..page_turns import paragraph_turns
    source=paragraph_turns(source)
    def changed():
        value=st.session_state.get(key)
        text=value.get('text') if isinstance(value,dict) else getattr(value,'text',None)
        if isinstance(text,str):st.session_state[working]=paragraph_turns(text)
    from ..page_budget import maximum
    result=renderer()(key=key,data={'source':source,'maxWordsPerPage':maximum(st.session_state),'allocation':allocation},default={'text':source},on_text_change=changed)
    text=getattr(result,'text',None)
    return paragraph_turns(text if isinstance(text,str) else st.session_state.get(working,source))
