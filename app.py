"""Temporary metadata-only investigation; no provider or database access."""
import streamlit as st
import unicodedata
import os
st.set_page_config(page_title="WritersBlock Studios — Maintenance", page_icon="📚")
st.title("WritersBlock Studios")
st.info("Scheduled maintenance is in progress. Writing and registration are temporarily unavailable.")
def norm(name):
    return ''.join(c for c in unicodedata.normalize('NFKC', str(name)).upper() if c.isascii() and c.isalnum())
def inspect_structure(mapping, wanted, depth=0):
    nested = False
    similar = False
    embedded = False
    for key in mapping:
        value = mapping[key]
        if depth > 0 and key == wanted:
            nested = True
        if key != wanted and norm(key) == norm(wanted):
            similar = True
        if isinstance(value, str) and key != wanted and wanted in value:
            embedded = True
        if hasattr(value, 'keys'):
            n, s, e = inspect_structure(value, wanted, depth + 1)
            nested = nested or n
            similar = similar or s
            embedded = embedded or e
    return nested, similar, embedded
try:
    for name in ('SUPABASE_URL', 'SUPABASE_KEY', 'GEMINI_API_KEY'):
        present = name in st.secrets
        value = st.secrets[name] if present else None
        nonempty = isinstance(value, str) and bool(value.strip())
        del value
        nested, similar, embedded = inspect_structure(st.secrets, name)
        environment = bool(os.environ.get(name, '').strip())
        st.text(f'{name}: ROOT={present}; NONEMPTY={nonempty}; NESTED={nested}; NAME_LOOKALIKE={similar}; EMBEDDED_IN_OTHER_STRING={embedded}; ENV_PRESENT={environment}')
except Exception:
    st.text('STRUCTURE_CHECK_UNAVAILABLE')
for alias in ('SUPABASE_ANON_KEY', 'SUPABASE_SERVICE_ROLE_KEY', 'SUPABASE_PUBLISHABLE_KEY'):
    try:
        present = alias in st.secrets
        value = st.secrets[alias] if present else None
        publishable = isinstance(value, str) and value.strip().startswith('sb_publishable_')
        del value
        st.text(f'{alias}: ROOT_PRESENT={present}; CONTAINS_PUBLISHABLE_KEY={publishable}')
    except Exception:
        st.text(f'{alias}: METADATA_UNAVAILABLE')
st.stop()

