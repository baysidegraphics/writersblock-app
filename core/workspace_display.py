"""Client-side panel presentation and embedded public resources only.

No account, project, membership, persistence, payment or AI state is changed.
"""
import json
from functools import lru_cache
from pathlib import Path

_component=None
_runtime=None
ROOT=Path(__file__).resolve().parent

@lru_cache(maxsize=1)
def public_documents():
    return json.loads((ROOT/'workspace_resources.json').read_text(encoding='utf-8'))

def install(st):
    global _component,_runtime
    import streamlit
    from streamlit.runtime import get_instance
    runtime=get_instance()
    if _component is None or _runtime is not runtime:
        _component=streamlit.components.v2.component('wbs_workspace_display',
            js=(ROOT/'workspace_display.js').read_text(encoding='utf-8'))
        _runtime=runtime
    _component(key='wbs_workspace_display',height=0,data=public_documents())
