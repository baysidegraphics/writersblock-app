from core.format_services import coach
from core.saved_scene_state import saved_snapshot_for_session
from .state import is_approved
from .validation import validate
from .exports import build_docx,build_text
from . import TEMPLATE

def render(context):
    st=context['st'];st.header('6. Life-Writing — Printable Final Output')
    from core.image_placement import controls,settings
    from core.publication_layout import anchors,render_preview
    with st.expander('Manuscript layout settings',expanded=False):
        controls(context,anchors(st.session_state))
    saved=saved_snapshot_for_session(st.session_state)
    from core.stage_navigation import saved_project_review
    if saved_project_review(st.session_state) and not is_approved(st.session_state):
        render_preview(st,st.session_state)
    if not is_approved(st.session_state):
        st.warning('Final output requires editorial acceptance of the exact saved revision.');return
    errors=validate(saved,for_export=True)
    if errors:
        for error in errors:st.warning(error)
        return
    if st.session_state.get('demo_mode'):
        st.info('Printable downloads require the full edition.');return
    count=context.get('count_words',lambda text:len(str(text).split()))(saved.get('current_draft_output') or '')
    st.markdown('<p class="wbs-bio-working-count">Saved Manuscript Word Count: '+str(count)+'</p>',unsafe_allow_html=True)
    with st.container(key='wbs_bio_final_manuscript',border=True):
        render_preview(st,saved)
    if settings(st.session_state)!=settings(saved):
        st.warning('Save the adjusted image layout before downloading.');return
    from core.final_downloads import render as downloads,optional_pdf
    blob=build_docx(saved)
    downloads(st,blob,build_text(saved).encode('utf-8'),'biography_memoir',docx_key='biography_memoir_docx',txt_key='biography_memoir_txt')
    optional_pdf(st,blob,'biography_memoir','biography_image')
    st.caption("Includes the timeline, source register, approved interview references and fact-checking appendix. Private interview notes and permission records are excluded.")
    coach(context)
