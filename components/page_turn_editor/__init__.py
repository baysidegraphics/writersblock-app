"""Native textarea editing with an integrated syntax-colour layer, no CDN."""
from pathlib import Path
from functools import lru_cache


@lru_cache(maxsize=1)
def _renderer():
    import streamlit as st
    root=Path(__file__).parent
    return st.components.v2.component('wbs_author_page_turn_editor',
        html='<div class="wbs-page-editor"><pre aria-hidden="true" class="wbs-page-ink"></pre><textarea aria-label="Story editor with inline page turns" spellcheck="true"></textarea></div><div class="wbs-selected-page-words" aria-live="polite"></div><div class="wbs-page-word-summary"></div><div class="wbs-page-limit-warning" role="alert" aria-live="polite"></div><div class="wbs-page-navigation"><select class="wbs-page-count" aria-label="Select Page"></select></div>',
        css=(root/'editor.css').read_text(encoding='utf8'),js=(root/'editor.js').read_text(encoding='utf8'),isolate_styles=False)


def render(st,source,key,working_key,paragraph_turns=False):
    def changed():
        value=st.session_state.get(key)
        text=getattr(value,'text',None)
        if isinstance(value,dict):text=value.get('text')
        if isinstance(text,str):st.session_state[working_key]=text
    current=st.session_state.get(working_key,source)
    from formats.childrens_picture_book.page_budget import maximum
    result=_renderer()(key=key,data={'source':current,'maxWordsPerPage':maximum(st.session_state),'paragraphTurns':paragraph_turns},
        default={'text':current},on_text_change=changed)
    text=getattr(result,'text',None)
    return text if isinstance(text,str) else st.session_state.get(working_key,source)
