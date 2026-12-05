"""Temporary owner-authorized metadata-only maintenance diagnostic."""
import streamlit as st

st.set_page_config(page_title="WritersBlock Studios — Maintenance", page_icon="📚")
st.title("WritersBlock Studios")
st.info("Scheduled maintenance is in progress. Writing and registration are temporarily unavailable.")
st.subheader("Temporary configuration metadata")
for name in ("SUPABASE_URL", "SUPABASE_KEY", "GEMINI_API_KEY"):
    try:
        present = name in st.secrets
        value = st.secrets[name] if present else None
        nonempty = isinstance(value, str) and bool(value.strip())
        del value
        st.text(f"{name}: ROOT_PRESENT={present}; NONEMPTY_STRING={nonempty}")
    except Exception:
        st.text(f"{name}: ROOT_PRESENT=UNAVAILABLE; NONEMPTY_STRING=UNAVAILABLE")
st.stop()
