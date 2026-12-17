"""Author-controlled page breaks. No separate page-turn column or checkbox."""
from core.structure_ui import widget_key
from .page_turns import author_source,working_key,pages,save,render_pages,TOKEN,rewrite_page

HELP='''### Using Page Turns

To start a new page, type **[Page Turn]** directly into your story wherever you want the page to end and the next page to begin.

**Example:**

Mittens heard scratching behind the door. What could it be?

**[Page Turn]**

A tiny puppy jumped out!

WBS automatically begins a new page after the marker. You may insert, move or remove page turns whenever you edit your story.
'''


def editor(context):
    st=context['st'];state=st.session_state
    st.header("3. Children's Picture Book — Story Editor")
    st.markdown(HELP)
    from .page_budget import estimates,maximum
    limit=maximum(state)
    if limit:
        plan=estimates(state)
        st.caption('Page plan: '+str(plan['total_pages'])+' total pages · '+str(plan['story_pages'])+' estimated story pages · '+str(plan['target_words'])+' target words · maximum '+str(limit)+' words per page · about '+str(plan['illustrations'])+' illustrations.')
    from .page_turns import paragraph_turns
    baseline=author_source(state);key=working_key(state)
    state[key]=paragraph_turns(state.get(key,baseline))
    from components.page_turn_editor import render
    from core.text import get_text_signature
    source=render(st,state.get(key,baseline),widget_key(state,'inline_editor_'+get_text_signature(baseline)[:16]+'_'+str(state.get(widget_key(state,'editor_replacement'),0))),key,paragraph_turns=True)
    state[key]=source
    st.caption(str(len(pages(source)))+' pages · Page numbering updates as you edit. Saved writing changes only when you save.')
    if st.button('Save Page Turn Locations',key=widget_key(state,'save_page_story'),type='primary'):
        try:save(context,source)
        except (ValueError,RuntimeError) as exc:st.error(str(exc))
        else:st.success('Page-turn locations and page sequence saved without regenerating the story.');st.rerun()
    from .page_images import ready
    with st.expander('Page Image Placement',expanded=False):
        st.caption('Save Page Turn Locations first. Each image and layout is associated with its saved page text.')
        permitted=ready(state) or bool(state.get('_reference_story_preview'))
        if st.button('Open Page Image Placement',key='wbs_picture_images_open',disabled=not permitted):
            if permitted:
                from .image_placement_ui import route
                route(context,'images')


def final(context):
    """Final presentation/export only; exact approved snapshot, no edit widgets."""
    st=context['st'];state=st.session_state
    from core.saved_scene_state import saved_snapshot_for_session
    saved=saved_snapshot_for_session(state)
    from . import final_layout
    try:model=final_layout.book(saved)
    except (ValueError,KeyError) as exc:st.warning(str(exc));return
    st.markdown('<p class="wbs-picture-final-dimensions">'+str(model['size'])+' · '+str(len(model['pages']))+' pages</p>',unsafe_allow_html=True)
    final_layout.preview(st,model,saved.get('current_project_id'))
    if not context['wbs_editorial_ready_for_assessment']():
        st.warning('Approve the exact saved story and pagination in Editorial Review before downloading.');return
    if state.get('demo_mode'):
        st.info('Downloads require the full Writer Edition.');return
    from core.text import safe_download_stem
    title=saved.get('project_title') or '';stem=safe_download_stem(title)
    try:
        docx=final_layout.export_docx(model,title)
    except Exception as exc:
        st.warning('Export could not be completed: '+str(exc));return
    from core.final_downloads import render as downloads
    downloads(st,docx,author_source(saved),stem,docx_key='page_turn_docx',txt_key='page_turn_txt')
    from core.image_pdf import available
    if available():
        with st.expander('Additional export — PDF',expanded=False):
            try:pdf=final_layout.export_pdf(model,title)
            except Exception as exc:st.warning('PDF export could not be completed: '+str(exc))
            else:st.download_button('Download PDF',data=pdf,file_name=stem+'.pdf',mime='application/pdf',key='page_turn_pdf',type='primary')
