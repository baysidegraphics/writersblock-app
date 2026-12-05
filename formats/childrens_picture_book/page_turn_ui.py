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
    baseline=author_source(state);key=working_key(state)
    if key not in state:state[key]=baseline
    from components.page_turn_editor import render
    from core.text import get_text_signature
    source=render(st,baseline,widget_key(state,'inline_editor_'+get_text_signature(baseline)[:16]+'_'+str(state.get(widget_key(state,'editor_replacement'),0))),key)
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
    st=context['st'];state=st.session_state
    st.header('6. Picture Book — Final Manuscript')
    from core.children_publication import controls,illustration_controls,settings
    with st.expander('Manuscript Layout Settings',expanded=False):
        controls(context,'final')
    illustration_controls(context,'picture-page',range(1,len(pages(author_source(state)))+1))
    from core.saved_scene_state import saved_snapshot_for_session
    saved=saved_snapshot_for_session(state)
    count=len(str(saved.get('current_draft_output') or '').split())
    st.markdown('<p class="wbs-picture-working-count">Saved Manuscript Word Count: '+str(count)+'</p>',unsafe_allow_html=True)
    render_pages(st,saved)
    if not context['wbs_editorial_ready_for_assessment']():
        st.warning('Approve the exact saved story and pagination in Editorial Review before downloading.');return
    if state.get('demo_mode'):
        st.info('Downloads require the full Writer Edition.');return
    from core.saved_scene_state import saved_snapshot_for_session
    saved=saved_snapshot_for_session(state)
    if settings(state)!=settings(saved) or __import__('core.inline_images',fromlist=['data']).data(state)!=__import__('core.inline_images',fromlist=['data']).data(saved):
        st.warning('Save the adjusted layout before downloading.');return
    from .page_images import assignment,overflow_estimate
    overflowing=[]
    for number,text in enumerate(pages(author_source(saved)),1):
        item=assignment(saved,number,text) or {}
        if item.get('size')=='Custom Size' and overflow_estimate(saved,text,item):overflowing.append(str(number))
    if overflowing:
        st.warning('Page Overflow — page(s) '+', '.join(overflowing)+'. Adjust image size, placement or Page Turn locations before exporting. Text and original images are unchanged.')
        return
    from .page_turns import export_docx,export_text
    from core.text import safe_download_stem
    title=state.get('project_title') or ''
    stem=safe_download_stem(title)
    from core.image_pdf import download
    from core.image_pdf import available
    if available():download(st,export_docx(saved),stem,'picture_image')
    with st.container(key='wbs_picture_final_downloads',horizontal=True,horizontal_alignment='center',gap='small'):
        st.download_button('Download Picture Book (.docx)',data=export_docx(saved),file_name=stem+'.docx',
            mime='application/vnd.openxmlformats-officedocument.wordprocessingml.document',key='page_turn_docx')
        st.download_button('Download Picture Book (.txt)',data=export_text(saved),file_name=stem+'.txt',mime='text/plain',key='page_turn_txt')
