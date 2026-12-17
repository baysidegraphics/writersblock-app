from core.format_services import coach

from core.saved_scene_state import saved_snapshot_for_session

from .state import is_approved

from .validation import validate

from .exports import build_docx,build_text

from . import TEMPLATE



def render(context):

    st=context['st'];st.header('6. Educational Activity Book — Printable Final Output')

    from core.children_publication import settings
    from .manuscript_view import final as preview
    saved=saved_snapshot_for_session(st.session_state)
    preview(st,saved)

    if not is_approved(st.session_state):

        st.warning('Final output requires editorial acceptance of the exact saved revision.');return

    errors=validate(saved,for_export=True)

    if errors:

        for error in errors:st.warning(error)

        return

    if st.session_state.get('demo_mode'):

        st.info('Printable downloads require the full edition.');return

    from .stage_layout import heading_group
    count=len(str(saved.get('current_draft_output') or '').split())
    st.markdown('<p class="wbs-edu-working-count">Saved Manuscript Word Count: '+str(count)+'</p>',unsafe_allow_html=True)
    # Complete saved book is already displayed above.
    if settings(st.session_state)!=settings(saved) or __import__('core.inline_images',fromlist=['data']).data(st.session_state)!=__import__('core.inline_images',fromlist=['data']).data(saved):
        st.warning('Save the adjusted layout before downloading.');return
    from core.final_downloads import render as downloads,optional_pdf
    blob=build_docx(saved)
    downloads(st,blob,build_text(saved).encode('utf-8'),'childrens_interactive_educational',docx_key='childrens_interactive_educational_docx',txt_key='childrens_interactive_educational_txt')
    optional_pdf(st,blob,'childrens_interactive_educational','education_image')
    st.caption("Digital interactive output is design-only. Clickable choices, learner tracking and a digital player are not implemented.")

    with st.expander('Digital Interface Blueprint — Design Only',expanded=False):
        from .digital_output import interface_blueprint

        import json

        st.download_button('Download Digital Interface Blueprint (.json) — Design Only',data=json.dumps(interface_blueprint(saved),ensure_ascii=False,indent=2).encode('utf-8'),file_name='educational_digital_design.json',mime='application/json',key='edu_design_blueprint')

    coach(context)

