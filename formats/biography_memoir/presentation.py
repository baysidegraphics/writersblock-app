"""Biography presentation reuses approved Short Story artwork and typography."""
from pathlib import Path
import base64

def banner(st,stage):
    asset=Path(__file__).resolve().parents[2]/'assets/short_story'/f'stage-{stage}-shallow.svg'
    svg=asset.read_text(encoding='utf-8').replace('Short Story','Biography / Autobiography / Memoir').replace('font-size="18"','font-size="14"').replace('font-size="34"','font-size="28"')
    st.markdown('<img class="wbs-short-story-stage-banner wbs-bio-stage-banner" alt="Stage '+str(stage)+'" src="data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode()+'" style="display:block;width:100%;max-width:1100px;height:auto;margin:0 auto 1.25rem;">',unsafe_allow_html=True)

def rename(context):
    """Present the existing shared rename operation; no new revision implementation."""
    from .stage_layout import project_title
    from core.format_services import key
    st=context['st'];field=key(context,'biography_memoir','rename_title')
    current,entry,action=st.columns([1.25,1.25,.75],gap='small',vertical_alignment='bottom')
    with current:project_title(context)
    with entry:
        proposed=st.text_input('Optional - Rename Your Project and Save',key=field,max_chars=120,placeholder='Enter new project title',disabled=bool(st.session_state.get('demo_mode')))
    with action:
        if st.button('Save Title Change',type='primary',key='wbs_bio_save_title',use_container_width=True,disabled=bool(st.session_state.get('demo_mode'))):
            success,message=context['rename_current_project_everywhere'](proposed)
            if success:
                st.success(message);st.rerun()
            else:st.error(message)
