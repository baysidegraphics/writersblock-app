"""Launch-only customer facts; reuses approved disclosure location."""
def trial_disclosure(st):
    with st.expander("What's Included / What's Not Included",expanded=False):
        st.markdown('**Included:** seven days of Short Story development in Stages 1–3, Quill help, manual editing, and saving/reopening one project. Your project is preserved for paid continuation.')
        if st.secrets.get('WBS_WRITER_CREDITS_ENABLED',False) is True:
            st.markdown('**AI allowance:** 25 one-time Writer Credits. No personal Google API key is required while included credits cover the action. Manual writing and eligible saving remain available after credit exhaustion. You can use your personal Gemini key for eligible AI use during the remaining Trial period. After seven days, upgrade to Developer or Studio.')
        st.markdown('**Not included:** other formats, extra projects or revisions, importing, AI rewrites, editorial/publisher assessments, printing or exports.' + ('' if st.secrets.get('WBS_WRITER_CREDITS_ENABLED',False) is True else ' All memberships require a personal Google Gemini API key before AI use. Google usage is separate from WBS membership pricing.'))
