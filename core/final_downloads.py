"""Shared final download presentation. Call only after each format's own gates."""
def render(st,docx,text,stem,*,docx_key='publication_docx',txt_key='publication_txt'):
    from core.membership_access import stage_allowed
    if not stage_allowed(st.session_state,6):
        st.warning('Final manuscript export requires Studio Edition and the existing editorial approvals.');return
    with st.container(key='wbs_final_downloads79',horizontal=True,horizontal_alignment='center',gap='small'):
        st.download_button('Download DOCX',data=docx,file_name=stem+'.docx',mime='application/vnd.openxmlformats-officedocument.wordprocessingml.document',key=docx_key,type='primary')
        st.download_button('Download TXT',data=text,file_name=stem+'.txt',mime='text/plain',key=txt_key,type='primary')

def optional_pdf(st,docx,stem,key,*,preserve_paragraph_layout=False):
    from core.membership_access import stage_allowed
    if not stage_allowed(st.session_state,6):return
    from core.image_pdf import available,download
    if available():
        with st.expander('Additional export — PDF',expanded=False):
            download(st,docx,stem,key,preserve_paragraph_layout=preserve_paragraph_layout,show_dependency_note=False)
