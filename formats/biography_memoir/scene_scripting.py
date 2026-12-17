from core.format_services import data,key,save_scene,coach,advance
from core.domain_validation import number
from . import FORMAT_ID
from .scenes import completed_blocks

def render(context):
    st=context['st'];st.header('3. Chapter Writing — Biography / Autobiography / Memoir')
    chapters=data(st.session_state,FORMAT_ID).get('chapters') or []
    numbers=sorted({number(row.get('chapter_number')) for row in chapters if number(row.get('chapter_number'))})
    if not numbers:st.info('Create the chapter organization before writing chapters.');return
    with st.expander('Choose an existing chapter',expanded=False):
        selected=st.selectbox('Chapter',numbers,key=key(context,FORMAT_ID,'chapter_selected'))
    blocks=completed_blocks(st.session_state.get('scene_blocks') or {})
    from .rewrite_controls import apply_pending,render as rewrite_controls
    editor_key=key(context,FORMAT_ID,'chapter_text_'+str(selected))
    apply_pending(context,selected,editor_key)
    source=st.session_state.get(editor_key,blocks.get(selected,st.session_state.get('current_draft_output','') if not blocks else ''))
    chapter=next((row for row in chapters if number(row.get('chapter_number'))==selected),{})
    left,right=st.columns([.6,.4],gap='large')
    with left,st.container(key='wbs_bio_editor',border=True):
        st.subheader('Chapter '+str(selected)+' — '+str(chapter.get('title') or 'Author Chapter Text'))
        text=st.text_area('Author Chapter Text',value=source,key=editor_key,height=460)
        st.markdown('<p class="wbs-bio-image-instruction">To allow for an image to be inserted within the script, type <span class="wbs-bio-image-marker">[Insert Image]</span> at the location required.</p>',unsafe_allow_html=True)
    with right,st.container(key='wbs_bio_edit_controls',border=True):
        rewrite_controls(context,selected,text)
        st.markdown('**Use source notes for factual assertions. Interview notes are not invented dialogue; quotations must retain the supplied wording.**')
        if st.button('Save Chapter To Current Revision',key='bio_scene_save'):
            try:
                if save_scene(context,FORMAT_ID,selected,text) and set(numbers)<=set(completed_blocks(st.session_state.get('scene_blocks') or {})):
                    advance(context,'Isolation Guardrail')
            except ValueError as exc:st.warning(str(exc))
        if st.button('Open Life-Writing Editorial Review',key='bio_to_review'):advance(context,'Isolation Guardrail')
    coach(context)
