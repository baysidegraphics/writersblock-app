"""Dedicated Picture Book Stage 3 page placement, backed by saved page turns."""
import html
from . import page_images
from .page_turns import author_source,pages


def route(context,destination):
    callback=context.get('_wbs_picture_image_navigate')
    if callback:return callback(destination)
    state=context['st'].session_state
    state['_wbs_picture_image_view']=destination=='images';context['st'].rerun()


def thumbnail(placement):
    boxes={
        'Above Text':[(20,8,80,25)],'Below Text':[(20,62,80,25)],
        'Left of Text':[(7,25,44,40)],'Right of Text':[(69,25,44,40)],
        'Centered':[(25,34,70,28)],'Text Wrap':[(67,20,46,35)]}
    image=''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="#62b5e5" stroke="#1B3658"/>' for x,y,w,h in boxes[placement])
    lines=''.join(f'<path d="M10 {y} H110" stroke="#a2a9ad" stroke-width="3"/>' for y in (15,25,37,49,61,73,85))
    return '<svg xmlns="http://www.w3.org/2000/svg" width="120" height="96" viewBox="0 0 120 96"><rect width="120" height="96" fill="#F0EBE3"/>'+lines+image+'</svg>'


def gallery(context,key,selected,on_select,start_index=0,slot_count=4,columns=2):
    from core.image_library import assets
    from io import BytesIO
    import base64
    st=context['st'];state=st.session_state;items=assets(state);ids=list(items)
    if state.get(key+'_baseline')!=selected:
        for ident in ids:state[key+'_choice_'+ident]=ident==selected
        state[key+'_baseline']=selected
    if state.get(key+'_error'):st.error(state.pop(key+'_error'))
    offset=start_index
    for start in range(0,slot_count,columns):
        for column,index in zip(st.columns(columns),range(start,min(start+columns,slot_count))):
            with column:
                card_key='wbs_picture_thumb_card_'+key+'_'+str(offset+index)
                with st.container(key=card_key,border=False,gap='small'):
                    if offset+index>=len(ids):
                        st.markdown('<div class="wbs-picture-empty-image" aria-label="Empty image thumbnail" style="aspect-ratio:1.6;background:#F8F5EF;width:100%;min-height:80px"></div>',unsafe_allow_html=True)
                        st.checkbox('Image '+str(offset+index+1)+' — empty',value=False,disabled=True,key='wbs_picture_empty_checkbox_'+key+'_'+str(offset+index))
                        continue
                    ident=ids[offset+index]
                    if ident==selected:st.markdown('<span class="wbs-picture-selected-thumb" style="display:none"></span>',unsafe_allow_html=True)
                    checkbox_key=key+'_choice_'+ident
                    if checkbox_key not in state:state[checkbox_key]=ident==selected
                    def select_image(chosen):
                        try:on_select(chosen)
                        except ValueError as exc:state[key+'_error']=str(exc);chosen=selected
                        for other in ids:state[key+'_choice_'+other]=other==chosen
                    st.image(BytesIO(base64.b64decode(items[ident]['png'])),width='stretch')
                    st.checkbox(items[ident]['name'],key=checkbox_key,disabled=ident==selected,on_change=select_image,args=(ident,))


def upload_control(context,key):
    from copy import deepcopy
    from core.image_library import hydrate,upload,persist,KEY
    st=context['st'];state=st.session_state
    def received():
        file=state.get(key)
        if file is None:return
        before=deepcopy(state.get(KEY))
        try:
            hydrate(context);upload(state,file.getvalue(),file.name);persist(context)
        except (ValueError,RuntimeError) as exc:
            state[KEY]=before;state[key+'_message']=('error',str(exc))
        else:state[key+'_message']=('success','Image saved to this project’s Image Library.')
    st.file_uploader('Upload Image',type=['jpg','jpeg','png','webp'],key=key,on_change=received,label_visibility='collapsed')
    if state.get(key+'_message'):
        kind,message=state.pop(key+'_message');getattr(st,kind)(message)


def render(context):
    st=context['st'];state=st.session_state
    st.markdown('<span class="wbs-picture-placement-page"></span>',unsafe_allow_html=True)
    st.markdown('<style>'+STYLE.replace('\n',' ')+'</style>',unsafe_allow_html=True)
    from .stage_layout import heading_group
    if not page_images.ready(state) and not state.get('_reference_story_preview'):
        st.warning('Save Page Turn Locations before opening image placement.')
        if st.button('Return to Story Editor',key='wbs_picture_images_back'):route(context,'editor')
        return
    from core.saved_scene_state import saved_snapshot_for_session
    saved=saved_snapshot_for_session(state);parts=pages(author_source(saved))
    scope=str(state.get('current_project_id'))+'_'+str(state.get('_wbs_active_saved_session_row_id'))
    from core.children_publication import spec
    s=spec(saved)
    from .page_budget import maximum,estimates
    plan=estimates(saved);limit=maximum(saved)
    st.markdown('<div class="wbs-placement-title"><b>Page Image Placement</b><span>Assign, position and size illustrations for each page of your picture book.</span></div>',unsafe_allow_html=True)
    st.markdown('<div class="wbs-picture-plan-summary">Book Size: '+str(s['width'])+' × '+str(s['height'])+' &nbsp; | &nbsp; Total Pages: '+str(plan['total_pages'])+' &nbsp; | &nbsp; Target Words: '+str(plan['target_words'])+' &nbsp; | &nbsp; Max Words Per Page: '+str(limit or 'Not set')+' &nbsp; | &nbsp; Story Pages: '+str(len(parts))+' &nbsp; | &nbsp; Illustrations Planned: '+str(plan['illustrations'])+'</div>',unsafe_allow_html=True)
    with st.container(key='wbs_picture_completed_preview',border=True,gap='small'):
        st.subheader('Completed Page Preview')
        controls,canvas=st.columns([.22,.78],gap='medium')
        with controls:
            selected=st.selectbox('Select Page',list(range(1,len(parts)+1)),format_func=lambda n:'Page '+str(n),key='picture_image_page_'+scope)
            text=parts[selected-1];words=len(text.split())
            over=bool(limit and words>limit)
            st.markdown('<div class="wbs-page-count '+('over' if over else '')+'">Page Word Count<br><strong>'+str(words)+' / '+str(limit or '—')+'</strong></div>',unsafe_allow_html=True)
            if over:st.warning('Above the selected maximum. Saving remains available.')
            view=st.radio('Preview View',['Single Page','Two-Page Spread'],index=1,key='picture_preview_view_'+scope)
            if st.button('Return to Story Editor',key='wbs_picture_images_back',use_container_width=True):route(context,'editor')
        with canvas:
            if view=='Single Page':page_images.preview(st,state,selected,text)
            else:
                first=selected if selected%2 else selected-1
                from components.picture_page_preview import spread
                facing=[page_images.preview(st,state,n,parts[n-1],payload_only=True) for n in (first,first+1) if n<=len(parts)]
                if len(facing)==1:
                    facing.append(dict(body='',width=s['width'],height=s['height'],margin=s['margin'],fontSize=s['font_size'],page=first+1,knownOverflow=False,geometry={}))
                spread(st,facing,key='wbs_picture_facing_'+scope+'_'+str(first))
    from core.image_library import hydrate
    try:hydrate(context)
    except (ValueError,RuntimeError) as exc:st.warning(str(exc))
    page_images.import_legacy(state)
    item=page_images.assignment(state,selected,text) or {}
    from core.image_library import assets
    planned=plan['illustrations']
    assigned=sum(bool((page_images.assignment(state,n,part) or {}).get('asset')) for n,part in enumerate(parts,1))
    remaining=max(0,len(parts)-assigned)
    gallery_key='picture_page_image_'+scope+'_'+str(selected)+'_'+page_images.fingerprint(text)[:12]
    slots=max(5,((len(assets(state))+4)//5)*5)
    with st.expander('Image Library',expanded=True,key='wbs_picture_continuous_library'):
        left,right=st.columns([.65,.35],gap='small')
        with left,st.container(key='wbs_picture_library_panel',border=True,gap='small'):
            st.markdown('<div class="wbs-library-heading"><b>Image Library</b><span>Illustrations Planned: '+str(planned)+' | Story Pages Identified: '+str(len(parts))+' | Pages Assigned: '+str(assigned)+' | Pages Remaining: '+str(remaining)+'</span></div>',unsafe_allow_html=True)
            upload_control(context,'picture_page_upload_'+scope)
            gallery(context,gallery_key,item.get('asset'),lambda ident:page_images.choose(state,selected,text,asset=ident),slot_count=min(15,max(10,slots)),columns=5)
            from core.image_library import assets
            st.caption(str(len(assets(state)))+' images in library')
            legacy=[x for x in (state.get('publication_layout') or {}).get('insertions',{}).values() if str(x.get('unit'))==str(selected)]
            if legacy:st.info('Existing manuscript images are retained until you save a page illustration. Save Page Layouts replaces the inline image placements on that page with the single image shown here; original files remain in the library.')
            if item.get('asset') and st.button('Remove Page Image',key='picture_remove_image_'+scope+'_'+str(selected)):
                page_images.remove(state,selected);st.rerun()
        with right,st.container(key='wbs_picture_position_panel',border=True,gap='small'):
            st.subheader('Image Placement & Size')
            st.markdown('**Image Position (select one):**')
            prefix='picture_placement_'+scope+'_'+str(selected)+'_'+page_images.fingerprint(text)[:12]+'_'
            if state.get(prefix+'baseline')!=item.get('placement'):
                for other in page_images.PLACEMENTS:state[prefix+other]=other==item.get('placement')
                state[prefix+'baseline']=item.get('placement')
            for start in range(0,len(page_images.PLACEMENTS),3):
                for col,placement in zip(st.columns(3),page_images.PLACEMENTS[start:start+3]):
                    with col:
                        selected_layout=item.get('placement')==placement
                        with st.container(key='wbs_picture_position_card_'+prefix+placement.replace(' ','_'),border=False,gap='small'):
                            if selected_layout:st.markdown('<span class="wbs-picture-selected-position" style="display:none"></span>',unsafe_allow_html=True)
                            checkbox_key=prefix+placement
                            if checkbox_key not in state:state[checkbox_key]=selected_layout
                            def select_layout(value):
                                page_images.choose(state,selected,text,placement=value)
                                for other in page_images.PLACEMENTS:state[prefix+other]=other==value
                            st.image(thumbnail(placement),width='stretch')
                            st.markdown('<div class="wbs-picture-position-name">'+html.escape(placement)+'</div>',unsafe_allow_html=True)
                            st.checkbox(placement,key=checkbox_key,disabled=selected_layout,on_change=select_layout,args=(placement,),label_visibility='collapsed')
            sizes=['Small','Medium','Large','Fit Page','Custom Size'];current_size=item.get('size','Fit Page')
            size_key='picture_image_size_'+scope+'_'+str(selected)+'_'+page_images.fingerprint(text)[:12]
            if size_key not in state or state.get(size_key+'_baseline')!=current_size:
                state[size_key]=current_size;state[size_key+'_baseline']=current_size
            size=st.radio('Image Size',sizes,index=None,key=size_key,horizontal=True,format_func=lambda v:{'Small':'Small 25%','Medium':'Medium 40%','Large':'Large 60%','Fit Page':'Fit Page','Custom Size':'Custom'}[v])
            if size!=current_size:
                try:page_images.choose(state,selected,text,size=size)
                except ValueError as exc:st.error(str(exc))
                else:st.rerun()
            if current_size=='Custom Size':
                custom_key=size_key+'_percent';current_percent=float(item.get('custom_percent',40))
                if custom_key not in state or state.get(custom_key+'_baseline')!=current_percent:
                    state[custom_key]=int(current_percent);state[custom_key+'_baseline']=current_percent
                percent=st.slider('Custom image width (% of usable page width)',min_value=10,max_value=100,step=1,key=custom_key)
                if percent!=current_percent:
                    page_images.choose(state,selected,text,custom_percent=percent);st.rerun()
            if (page_images.data(state).get('unassigned_page_images') or []):
                st.warning('Some earlier image assignments no longer match an unchanged page. Their images remain in the library; choose their new pages explicitly.')
        if slots>15:
            gallery(context,gallery_key,item.get('asset'),lambda ident:page_images.choose(state,selected,text,asset=ident),start_index=15,slot_count=slots-15,columns=5)


def footer(context):
    st=context['st'];state=st.session_state
    with st.container(key='wbs_picture_placement_base',border=True,gap='small'):
        with st.container(key='wbs_picture_placement_buttons',horizontal=True,horizontal_alignment='center',gap='medium'):
            if st.button('Save Page Layouts',key='wbs_save_picture_page_layouts',type='primary'):
                try:page_images.save(context)
                except (ValueError,RuntimeError) as exc:st.error(str(exc))
                else:st.success('Page image layouts saved to this revision. Manuscript and version number are unchanged.');st.rerun()
            from core.save_continue import clean,requirements,continue_stage
            enabled=page_images.clean(state) and clean(context,'scene_scripting') and requirements(context,'scene_scripting')
            if st.button('Continue to Next Stage',key='wbs_picture_images_continue',disabled=not enabled):
                if enabled:
                    state['_wbs_picture_image_view']=False
                    continue_stage(context,'scene_scripting')

STYLE="""
body:has(.wbs-picture-placement-page) .wbs-picture-project-title {font-size:1rem!important;line-height:1.25!important;padding:8px 12px!important;width:fit-content!important;max-width:100%!important;}
body:has(.wbs-picture-placement-page) .wbs-picture-select-page-label {background:#1B3658;color:#fff!important;-webkit-text-fill-color:#fff!important;font-weight:700;text-align:center;padding:10px 6px;border-radius:5px;}
body:has(.wbs-picture-placement-page) .wbs-picture-page-summary {background:#E3DACA;color:black!important;text-align:center;padding:10px 6px;font-weight:700;border-radius:5px;}
body:has(.wbs-picture-placement-page) :is(.st-key-wbs_picture_library_panel,.st-key-wbs_picture_position_panel) {background:#F5EFE5;padding:10px!important;border-radius:8px;}
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_completed_preview {background:#F8F4ED;padding:0 10px 12px!important;margin:10px 0 16px;}
body:has(.wbs-picture-placement-page) .wbs-picture-heading-group {margin:0 0 10px!important;}
body:has(.wbs-picture-placement-page) [class*="st-key-wbs_picture_thumb_card_"],
body:has(.wbs-picture-placement-page) [class*="st-key-wbs_picture_position_card_"] {background:#F8F5EF;border:1px solid #A79D8C!important;border-radius:7px;padding:8px!important;box-sizing:border-box;}
body:has(.wbs-picture-placement-page) [class*="st-key-wbs_picture_thumb_card_"]:has(.wbs-picture-selected-thumb),
body:has(.wbs-picture-placement-page) [class*="st-key-wbs_picture_position_card_"]:has(.wbs-picture-selected-position) {border:2px solid #087BFF!important;box-shadow:0 0 0 1px #087BFF;}
body:has(.wbs-picture-placement-page) [class*="st-key-wbs_picture_thumb_card_"] [data-testid="stImage"] img {height:120px!important;max-height:120px!important;width:100%!important;object-fit:contain!important;}
body:has(.wbs-picture-placement-page) .wbs-picture-empty-image {height:120px!important;aspect-ratio:auto!important;}
body:has(.wbs-picture-placement-page) .wbs-picture-position-name {color:black!important;font-weight:700;text-align:center;line-height:1.2;}
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_library_panel [data-testid="stFileUploaderDropzoneInstructions"] {display:none!important;}
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_library_panel [data-testid="stFileUploaderDropzone"] {padding:0!important;border:0!important;min-height:0!important;background:transparent!important;}
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_library_panel [data-testid="stFileUploaderDropzone"] button {background:#71685D!important;font-size:0!important;}
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_library_panel [data-testid="stFileUploaderDropzone"] button::after {content:'Upload Image';font-size:1rem;color:white;}
"""

STYLE += """
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_placement_base {background:#F0EBE3!important;border:1px solid #A79D8C!important;border-radius:12px;padding:12px 18px!important;margin-top:16px;}
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_placement_buttons {padding:0!important;gap:16px!important;justify-content:center!important;}
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_placement_buttons > [data-testid="stElementContainer"]:first-child {width:172px!important;flex:0 1 172px!important;}
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_placement_buttons > [data-testid="stElementContainer"]:nth-child(2) {width:465px!important;flex:0 1 465px!important;}
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_placement_buttons button,
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_placement_buttons button * {color:white!important;-webkit-text-fill-color:white!important;}
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_placement_buttons button {width:100%!important;}
"""

STYLE += """
body:has(.wbs-picture-placement-page) [class*="st-key-wbs_picture_thumb_card_"]:has(.wbs-picture-selected-thumb) [data-testid="stCheckbox"] label::after,
body:has(.wbs-picture-placement-page) [class*="st-key-wbs_picture_position_card_"]:has(.wbs-picture-selected-position) [data-testid="stCheckbox"] label::after {content:'✓';position:absolute;left:3px;top:50%;transform:translateY(-50%);font-size:14px;line-height:14px;font-weight:bold;color:#000!important;-webkit-text-fill-color:#000!important;z-index:10;pointer-events:none;}
"""

STYLE += """
body:has(.wbs-picture-placement-page) .wbs-picture-plan-summary {background:#D9EAF7;color:#000!important;-webkit-text-fill-color:#000!important;padding:10px 12px;border-radius:5px;font-size:14px;}
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_extended_library {background:#F5EFE5;padding:10px!important;border-radius:8px;margin-top:16px;}
"""

STYLE += """
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_continuous_library {background:#F5EFE5;border:1px solid #A79D8C!important;border-radius:8px;padding:10px!important;}
body:has(.wbs-picture-placement-page) [class*="st-key-wbs_picture_thumb_card_"] [data-testid="stImage"] img {height:86px!important;max-height:86px!important;}
body:has(.wbs-picture-placement-page) .wbs-picture-empty-image {height:86px!important;min-height:0!important;}
body:has(.wbs-picture-placement-page) [class*="st-key-wbs_picture_position_card_"] [data-testid="stImage"] img {max-height:85px!important;object-fit:contain!important;}
"""

STYLE += """
body:has(.wbs-picture-placement-page) .wbs-placement-title {display:flex;justify-content:space-between;align-items:center;gap:18px;margin-bottom:10px;}
body:has(.wbs-picture-placement-page) .wbs-placement-title b {font-size:25px;color:#000;}
body:has(.wbs-picture-placement-page) .wbs-placement-title span {font-size:15px;font-style:italic;color:#000;}
body:has(.wbs-picture-placement-page) .wbs-page-count {background:#dcefd2;color:#000!important;text-align:center;padding:12px 6px;border-radius:8px;margin:12px 0;font-weight:bold;}
body:has(.wbs-picture-placement-page) .wbs-page-count strong {font-size:24px;color:#000!important;}
body:has(.wbs-picture-placement-page) .wbs-page-count.over {background:#fff0c2;}
body:has(.wbs-picture-placement-page) .wbs-library-heading {display:flex;justify-content:space-between;align-items:center;gap:8px;background:#1B3658;color:white!important;padding:8px 10px;border-radius:5px;}
body:has(.wbs-picture-placement-page) .wbs-library-heading b {font-size:22px;color:white!important;}
body:has(.wbs-picture-placement-page) .wbs-library-heading span {font-size:11px;color:white!important;}
body:has(.wbs-picture-placement-page) [class*="st-key-wbs_picture_thumb_card_"] {padding:3px!important;}
body:has(.wbs-picture-placement-page) [class*="st-key-wbs_picture_thumb_card_"] [data-testid="stImage"] img {height:76px!important;max-height:76px!important;}
body:has(.wbs-picture-placement-page) [class*="st-key-wbs_picture_thumb_card_"] [data-testid="stCheckbox"] p {font-size:11px!important;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;}
body:has(.wbs-picture-placement-page) .wbs-picture-empty-image {height:76px!important;}
body:has(.wbs-picture-placement-page) [class*="st-key-wbs_picture_position_card_"] {padding:5px!important;}
body:has(.wbs-picture-placement-page) [class*="st-key-wbs_picture_position_card_"] [data-testid="stImage"] img {max-height:58px!important;}
body:has(.wbs-picture-placement-page) .wbs-picture-position-name {font-size:12px!important;}
"""

STYLE += """
body:has(.wbs-picture-placement-page) [data-testid="stElementContainer"]:has(> [data-testid="stMarkdown"] .wbs-short-story-stage-banner),
body:has(.wbs-picture-placement-page) .wbs-short-story-stage-banner,
body:has(.wbs-picture-placement-page) .wbs-picture-project-label {display:none!important;}
body:has(.wbs-picture-placement-page) .wbs-picture-project-title {margin:0!important;padding:4px 8px!important;font-size:12px!important;}
"""

STYLE += """
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_completed_preview {padding:0 8px 10px!important;margin:0 0 10px!important;}
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_position_panel [data-testid="stRadio"] [role="radiogroup"] {display:flex!important;flex-direction:row!important;flex-wrap:nowrap!important;gap:2px!important;}
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_position_panel [data-testid="stRadio"] label {display:flex!important;flex-direction:column!important;justify-content:flex-start!important;align-items:center!important;flex:1!important;min-width:0!important;width:auto!important;background:transparent!important;border:0!important;padding:3px 0!important;margin:0!important;}
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_position_panel [data-testid="stRadio"] label p {font-size:11px!important;line-height:1.2!important;text-align:center!important;white-space:normal!important;}
body:has(.wbs-picture-placement-page) .wbs-library-heading {flex-wrap:wrap!important;}
body:has(.wbs-picture-placement-page) .wbs-library-heading span {color:#fff!important;-webkit-text-fill-color:#fff!important;font-size:12px!important;}
body:has(.wbs-picture-placement-page) [class*="st-key-wbs_picture_position_card_"] {min-height:105px!important;display:flex!important;align-items:center!important;}
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_library_panel [data-testid="stCheckbox"] label {min-width:0!important;}
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_library_panel [data-testid="stCheckbox"] p {max-width:70px!important;}
"""

STYLE += """
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_completed_preview [data-testid="stRadio"] [role="radiogroup"] {display:flex!important;flex-direction:row!important;gap:5px!important;}
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_completed_preview [data-testid="stRadio"] label {background:transparent!important;border:0!important;padding:2px!important;min-width:0!important;}
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_completed_preview [data-testid="stRadio"] label p {font-size:11px!important;}
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_completed_preview h3 {margin:0!important;padding:5px 12px!important;}
body:has(.wbs-picture-placement-page) .st-key-wbs_picture_library_panel [data-testid="stCheckbox"] p {font-size:12px!important;font-weight:400!important;}
"""
