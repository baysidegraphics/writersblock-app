"""Launch-only customer facts; reuses approved disclosure location."""
def trial_disclosure(st):
    with st.expander("What's Included / What's Not Included",expanded=False):
        st.markdown('**Included:** seven days of Short Story development in Stages 1–3, Quill help, manual editing, and saving/reopening one project. Your project is preserved for paid continuation.')
        st.markdown('**Not included:** other formats, extra projects or revisions, importing, AI rewrites, editorial/publisher assessments, printing or exports. All memberships require a personal Google Gemini API key before AI use. Google usage is separate from WBS membership pricing.')
