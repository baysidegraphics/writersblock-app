"""Novel Stage 3: one source editor, one organization buffer and explicit image anchors."""
from copy import deepcopy
from html import escape
from core.structure_ui import widget_key
POSITIONS=['Above Text','Below Text','Left of Text','Right of Text','Centered','Text Wrap — Left','Text Wrap — Right']
def alignment(position):
    return 'Left' if position in {'Left','Left of Text','Text Wrap — Left'} else 'Right' if position in {'Right','Right of Text','Text Wrap — Right'} else 'Center'
def image_position(item):
    return item.get('position') or {'Left':'Text Wrap — Left','Right':'Text Wrap — Right','Center':'Centered'}[item['align']]
def upload_selected(context,file):
    from core.image_library import upload,persist
    state=context['st'].session_state
    ident=upload(state,file.getvalue(),file.name)
    persist(context)
    return ident

def note(st,text):
    st.markdown('<div class="wbs-novel-scene-note">'+escape(text)+'</div>',unsafe_allow_html=True)

def insertion_point(state,key,text):
    from hashlib import sha256
    point=state.get(key+'_insertion_point') or {}
    if point.get('source_hash')!=sha256(text.encode()).hexdigest() or not isinstance(point.get('offset'),int) or not 0<=point['offset']<=len(text):
        raise ValueError('Click the desired insertion point in Scene Text before inserting the image.')
    return point['offset']

def insert(context,unit,editor_key,asset,size,align,ident=None):
    from core.inline_images import place,data
    state=context['st'].session_state
    original=str(state.get(editor_key) or '')
    text=original;offset=insertion_point(state,editor_key,text)
    position=align if align in POSITIONS else {'Left':'Text Wrap — Left','Right':'Text Wrap — Right','Center':'Centered'}[align]
    previous=deepcopy(data(state).get('insertions',{}).get(ident,{}) or {})
    image=place(state,unit,text,offset,asset,size,alignment(position),ident)
    raw=data(state);raw['insertions'][image]={**previous,**raw['insertions'][image]};raw['insertions'][image]['exact_anchor']=True;raw['insertions'][image]['position']=position;state['publication_layout']=raw
    state[editor_key]=text
    buffers=deepcopy(state.get(widget_key(state,'text_buffers')) or {});buffers[unit]=text
    state[widget_key(state,'text_buffers')]=buffers
    return image

def image_panel(context,unit,editor_key):
    st=context['st'];state=st.session_state
    from core.image_library import hydrate,assets,upload
    from core.inline_images import data,SIZES,place
    with st.expander('Insert Image — Upload and Placement',expanded=False):
        note(st,'Click the insertion point in Scene Text above. The selected location is shown beneath the editor. Choose an image, size and position, then click Insert Selected Image.')
        upload_key=editor_key+'_upload'
        def receive_upload():
            file=state.get(upload_key)
            if file:
                try:
                    ident=upload_selected(context,file);state[editor_key+'_library_asset']=ident
                except (ValueError,RuntimeError) as exc:state[editor_key+'_image_error']=str(exc)
        st.file_uploader('Upload Image',type=['jpg','jpeg','png','webp'],key=upload_key,on_change=receive_upload)
        try:hydrate(context)
        except (ValueError,RuntimeError) as exc:st.error(str(exc))
        library=assets(state)
        asset=st.selectbox('Select Existing Image',list(library),format_func=lambda n:library[n]['name'],key=editor_key+'_library_asset') if library else None
        size=st.selectbox('Image Size',list(SIZES),index=1,format_func=lambda n:n+' — '+str(int(SIZES[n]*100))+'%',key=editor_key+'_size')
        align=st.selectbox('Image Position',POSITIONS,index=4,key=editor_key+'_align')
        caption=st.text_input('Image Caption (optional)',key=editor_key+'_caption')
        reference=st.text_input('Image Source Reference (optional)',key=editor_key+'_reference')
        error_key=editor_key+'_image_error'
        def add_image():
            try:
                image=insert(context,unit,editor_key,asset,size,align)
                latest=data(state);latest['insertions'][image].update(caption=caption,source_reference=reference);state['publication_layout']=latest
            except (ValueError,RuntimeError) as exc:state[error_key]=str(exc)
        st.button('Insert Selected Image',key=editor_key+'_place',disabled=not asset,on_click=add_image)
        if state.get(error_key):st.error(state.pop(error_key))
        raw=data(state);items={i:x for i,x in raw.get('insertions',{}).items() if x['unit']==str(unit)}
        if items:
            ident=st.selectbox('Inserted Images',list(items),format_func=lambda i:raw['assets'][items[i]['asset']]['name'],key=editor_key+'_selected_image')
            item=items[ident]
            changed_size=st.selectbox('Selected Image Size',list(SIZES),index=list(SIZES).index(item['size']),format_func=lambda n:n+' — '+str(int(SIZES[n]*100))+'%',key=editor_key+'_changed_size_'+ident)
            changed_align=st.selectbox('Selected Image Position',POSITIONS,index=POSITIONS.index(image_position(item)),key=editor_key+'_changed_align_'+ident)
            changed_caption=st.text_input('Selected Image Caption (optional)',value=item.get('caption',''),key=editor_key+'_caption_'+ident)
            changed_reference=st.text_input('Selected Image Source Reference (optional)',value=item.get('source_reference',''),key=editor_key+'_reference_'+ident)
            def update_image():
                try:
                    current=str(state.get(editor_key) or '')
                    if state.get(editor_key+'_insertion_point'):insert(context,unit,editor_key,item['asset'],changed_size,changed_align,ident)
                    else:
                        from core.inline_images import locate
                        offset=locate(item,current);place(state,unit,current,offset,item['asset'],changed_size,alignment(changed_align),ident)
                        latest=data(state);latest['insertions'][ident]={**item,**latest['insertions'][ident]};latest['insertions'][ident]['exact_anchor']=item.get('exact_anchor',False);latest['insertions'][ident]['position']=changed_align;state['publication_layout']=latest
                    latest=data(state);latest['insertions'][ident].update(caption=changed_caption,source_reference=changed_reference);state['publication_layout']=latest
                except ValueError as exc:state[error_key]=str(exc)
            st.button('Update Selected Image',key=editor_key+'_update',on_click=update_image)
            def remove_image():
                latest=data(state);latest['insertions'].pop(ident,None);state['publication_layout']=latest
            st.button('Remove Selected Image',key=editor_key+'_remove',on_click=remove_image)

def render(context):
    st=context['st'];state=st.session_state
    st.markdown('<style>'+CSS.replace('\n',' ')+'</style>',unsafe_allow_html=True)
    st.header('3. Scene Scripting')
    _visual_revision=context.get('_wbs_display_revision')
    st.markdown('<p class="wbs-novel-project-label">Novel / Novella / Project Title/Revision</p><div class="wbs-novel-scene-title">'+escape(str(state.get('project_title') or 'Untitled Project'))+' — '+escape('V-'+str(_visual_revision) if _visual_revision is not None else 'Revision unverified')+'</div>',unsafe_allow_html=True)
    from core.manuscript_structure import unit_plan,canonical_plan,blocks,unit_heading,profile
    plan_key=widget_key(state,'working_plan')
    if plan_key not in state:state[plan_key]=unit_plan(state) or [dict(unit_id=1,group_number=1,group_title='',unit_number=1,title='Scene 1',detail='')]
    rows=deepcopy(state[plan_key])
    try:plan=canonical_plan(state,rows)
    except (ValueError,TypeError) as exc:st.error(str(exc));return
    groups=sorted({r['group_number'] for r in plan});titles={r['group_number']:r['group_title'] for r in plan}
    if not groups:return
    group=st.selectbox('Chapter',groups,format_func=lambda n:'Chapter '+str(n)+(' — '+titles[n] if titles[n] else ''),key=widget_key(state,'group_selected'))
    available={r['unit_id']:r for r in plan if r['group_number']==group}
    selected_key=widget_key(state,'unit_selected')
    if state.get(selected_key) not in available:state[selected_key]=next(iter(available))
    scene_profile=profile(state['active_format_id'])
    selected=st.selectbox('Scene',list(available),format_func=lambda n:unit_heading(scene_profile,available[n]),key=selected_key)
    buffer_key=widget_key(state,'text_buffers');buffers=deepcopy(state.get(buffer_key) or {});writing=blocks(state)
    editor_key=widget_key(state,'text_'+str(selected));source=buffers.get(selected,writing.get(selected,''))
    if editor_key not in state:state[editor_key]=source
    if state.get('_reference_story_preview'):
        text=st.text_area('Scene Text',height=400,key=editor_key)
    else:
        from components.novel_scene_editor import render as scene_editor
        text=scene_editor(st,str(state.get(editor_key) or source),editor_key)
    buffers[selected]=text;state[buffer_key]=buffers
    from core.word_count import working_content
    try:count=working_content(context,'scene_scripting').words
    except (ValueError,TypeError):
        from core.text import count_words
        count=count_words('\n\n'.join(str(buffers.get(n,writing.get(n,''))) for n in sorted(set(writing)|set(buffers))))
    st.markdown('**Working Storyline Word Count: '+format(count,',')+' — includes unsaved edits**')
    image_panel(context,selected,editor_key)
    if st.button('Open existing storyline / writing-engine tools',key=widget_key(state,'open_legacy')):
        state[widget_key(state,'legacy_tools')]=True;st.rerun()

CSS="""
[data-testid="stExpander"] details:has(.wbs-novel-scene-note) > div {padding-top:0!important;}
.wbs-novel-scene-note {position:relative;margin-left:-16px!important;width:calc(100% + 32px)!important;display:block;width:100%;box-sizing:border-box;background:#D9EAF7!important;color:#000!important;-webkit-text-fill-color:#000!important;padding:7px 10px;margin:0;border-radius:0 0 5px 5px;line-height:1.35;font-size:.85rem;}
"""


