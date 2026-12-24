"""Shared hosted-page badge presentation, independent of identity and layout."""
from pathlib import Path
import hashlib

_component=None
_runtime=None
_revision=None


def install(st):
    global _component,_runtime,_revision
    import streamlit
    from streamlit.runtime import get_instance
    runtime=get_instance()
    source=Path(__file__).with_suffix('.js').read_text(encoding='utf-8')
    revision=hashlib.sha256(source.encode()).hexdigest()[:16]
    if _component is None or _runtime is not runtime or _revision!=revision:
        _component=streamlit.components.v2.component('wbs_hosted_display_'+revision,js=source)
        _runtime,_revision=runtime,revision
    _component(key='wbs_hosted_display',height=0)
