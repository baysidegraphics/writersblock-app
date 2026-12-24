"""Client-side panel presentation and embedded public resources only.

No account, project, membership, persistence, payment or AI state is changed.
"""
import json
import hashlib
from functools import lru_cache
from pathlib import Path

_component=None
_runtime=None
_source_revision=None
ROOT=Path(__file__).resolve().parent

@lru_cache(maxsize=1)
def public_documents():
    return json.loads((ROOT/'workspace_resources.json').read_text(encoding='utf-8'))

def install(st):
    global _component,_runtime,_source_revision
    import streamlit
    from streamlit.runtime import get_instance
    runtime=get_instance()
    source=(ROOT/'workspace_display.js').read_text(encoding='utf-8')
    revision=hashlib.sha256(source.encode('utf-8')).hexdigest()[:16]
    if _component is None or _runtime is not runtime or _source_revision != revision:
        _component=streamlit.components.v2.component('wbs_workspace_display_'+revision,
            js=source)
        _runtime=runtime
        _source_revision=revision
    _component(key='wbs_workspace_display',height=0,data=public_documents())
