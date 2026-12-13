from core.trial_access import work_restricted
"""Project-owned original images embedded in existing persisted project snapshots.

No bucket, schema, temporary files, network image URLs, or format layout rules.
The existing owner-scoped project_session JSON is the permanent backing store.
"""
import base64
import hashlib
import json
import warnings
from copy import deepcopy
from io import BytesIO

KEY='publication_layout'
MAX_BYTES=32*1024*1024


def data(state):
    raw=state.get(KEY) or {}
    if not isinstance(raw,dict):raise ValueError('The saved image record is invalid; it has not been replaced.')
    if raw.get('project_id') not in (None,'',state.get('current_project_id')):
        raise ValueError('These images belong to a different project.')
    return deepcopy(raw) if raw else {'format_id':state['active_format_id'],'project_id':state.get('current_project_id'),'positions':{}}


def assets(state):return data(state).get('assets') or {}


def upload(state,content,name):
    """Keep original publication bytes and a full-resolution lossless display copy."""
    from PIL import Image,ImageOps
    if not isinstance(content,bytes) or not content or len(content)>8*1024*1024:
        raise ValueError('Choose a JPG, PNG or WebP image smaller than 8 MB.')
    with warnings.catch_warnings():
        warnings.simplefilter('error',Image.DecompressionBombWarning)
        try:
            im=Image.open(BytesIO(content));kind=im.format
            if kind not in {'JPEG','PNG','WEBP'}:raise ValueError('Only JPG, PNG and WebP are supported.')
            if im.width*im.height>20_000_000:raise ValueError('Choose an image smaller than 20 megapixels.')
            im.load();im=ImageOps.exif_transpose(im).convert('RGBA')
            out=BytesIO();im.save(out,format='PNG');png=out.getvalue()
        except (OSError,Image.DecompressionBombError,Image.DecompressionBombWarning) as exc:
            raise ValueError('The image could not be decoded.') from exc
    if len(png)>10*1024*1024:raise ValueError('The decoded image exceeds the project image limit.')
    ident=hashlib.sha256(png).hexdigest();raw=data(state);items=raw.setdefault('assets',{})
    item={'png':base64.b64encode(png).decode('ascii'),'original':base64.b64encode(content).decode('ascii'),
          'original_sha256':hashlib.sha256(content).hexdigest(),'media_type':{'JPEG':'image/jpeg','PNG':'image/png','WEBP':'image/webp'}[kind],
          'width':im.width,'height':im.height,'name':str(name).replace('\\','/').rsplit('/',1)[-1][:120],
          'project_id':state.get('current_project_id')}
    if ident in items:
        # Upgrade a legacy lossless asset without replacing its identity or file.
        for key,value in item.items():items[ident].setdefault(key,value)
        state[KEY]=raw
        return ident
    if len(json.dumps(items).encode())+len(json.dumps(item).encode())>MAX_BYTES:
        raise ValueError('Project image storage limit reached (32 MB).')
    items[ident]=item;raw['project_id']=state.get('current_project_id');state[KEY]=raw
    return ident


def resolve(state,ident,original=True):
    item=assets(state).get(ident)
    if not item:raise ValueError('The selected project image is unavailable.')
    return base64.b64decode(item.get('original') if original and item.get('original') else item['png'],validate=True)


def _scope(context):
    state=context['st'].session_state
    if work_restricted(state) or state.get('_reference_story_preview'):
        raise ValueError('Permanent image changes are unavailable in this preview.')
    project=state.get('current_project_id');revision=state.get('_wbs_active_saved_session_row_id');owner=context['get_current_user_id']()
    if not project or not revision or not owner:raise ValueError('Load a saved project before saving images.')
    return state,project,revision,owner


def hydrate(context):
    """Project library is the union of owner-scoped saved revisions, including old branches."""
    state=context['st'].session_state
    if state.get('_reference_story_preview'):return
    project=state.get('current_project_id');owner=context['get_current_user_id']()
    if not project or not owner:return
    rows=context['supabase'].table('writersblock_project_drafts').select('draft_content,project_id,user_id').eq('project_id',project).eq('user_id',owner).eq('draft_type','project_session').execute().data or []
    raw=data(state);items=raw.setdefault('assets',{})
    for row in rows:
        if str(row.get('project_id'))!=str(project) or str(row.get('user_id',owner))!=str(owner):continue
        try:snapshot=json.loads(row.get('draft_content') or '{}');other=data({**snapshot,'current_project_id':project})
        except (ValueError,TypeError,KeyError):continue
        for ident,item in (other.get('assets') or {}).items():
            if item.get('project_id') in (None,'',project) and ident not in items:items[ident]=deepcopy(item)
    state[KEY]=raw


def persist(context,keys=(KEY,)):
    """Update only explicitly requested metadata in the identified saved revision.

    Does not save editor buffers, create versions, or change manuscript approvals.
    """
    if not set(keys)<={KEY,'children_publication_layout'}:raise ValueError('Unsupported image metadata save.')
    state,project,revision,owner=_scope(context)
    table=context['supabase'].table('writersblock_project_drafts')
    rows=table.select('id,project_id,user_id,draft_type,draft_content,version_number').eq('id',revision).eq('project_id',project).eq('user_id',owner).eq('draft_type','project_session').limit(1).execute().data or []
    if len(rows)!=1:raise ValueError('The saved project revision could not be verified.')
    row=rows[0];saved=json.loads(row['draft_content'])
    if saved.get('active_format_id')!=state.get('active_format_id') or str(saved.get('current_project_id') or project)!=str(project):
        raise ValueError('The saved project identity does not match.')
    if 'children_publication_layout' in keys:
        from formats.childrens_picture_book.page_turns import author_source
        if author_source(saved)!=author_source(state):raise ValueError('The saved story changed. Reload it before saving page layouts.')
    for key in keys:
        if keys==(KEY,) and key==KEY:
            previous=deepcopy(saved.get(KEY) or {});previous.update(assets={**(previous.get('assets') or {}),**deepcopy(assets(state))},project_id=project)
            previous.setdefault('format_id',state['active_format_id']);saved[key]=previous
        else:saved[key]=deepcopy(state.get(key))
    encoded=json.dumps(saved,ensure_ascii=False)
    result=context['supabase'].table('writersblock_project_drafts').update({'draft_content':encoded}).eq('id',revision).eq('project_id',project).eq('user_id',owner).eq('draft_type','project_session').eq('version_number',row['version_number']).execute().data or []
    if len(result)!=1 or json.loads(result[0].get('draft_content') or '{}')!=saved:
        raise ValueError('The image metadata save was not confirmed. Working changes are retained.')
    from core.saved_scene_state import remember_saved_snapshot
    remember_saved_snapshot(state,saved,project,revision,owner)
    signature=context.get('wbs_save_state_signature');snapshot=context.get('get_project_session_snapshot')
    if callable(signature) and callable(snapshot) and signature(snapshot())==signature(saved):
        state['_wbs_last_saved_work_signature']=signature(saved)
    return True


def picker(context,key='library',selected=None,on_select=None):
    """One or two thumbnail rows per library page; exclusive selection per caller."""
    st=context['st'];items=assets(st.session_state);ids=list(items)
    if not ids:st.info('No project images yet. Upload your own JPG, PNG or WebP.');return
    if st.session_state.get(key+'_baseline')!=selected:
        for ident in ids:st.session_state[key+'_choice_'+ident]=ident==selected
        st.session_state[key+'_baseline']=selected
    if st.session_state.get(key+'_error'):st.error(st.session_state.pop(key+'_error'))
    batch=8;offset=0
    if len(ids)>batch:
        page=st.selectbox('Image library page',list(range(1,(len(ids)+batch-1)//batch+1)),key=key+'_batch');offset=(page-1)*batch
    for start in range(offset,min(offset+batch,len(ids)),4):
        for col,ident in zip(st.columns(4),ids[start:min(start+4,offset+batch)]):
            with col:
                st.image(BytesIO(base64.b64decode(items[ident]['png'])),width='stretch')
                checkbox_key=key+'_choice_'+ident
                if checkbox_key not in st.session_state:st.session_state[checkbox_key]=ident==selected
                def select_image(chosen_id):
                    if not on_select:return
                    try:on_select(chosen_id)
                    except ValueError as exc:
                        st.session_state[key+'_error']=str(exc);chosen_id=selected
                    for other in ids:st.session_state[key+'_choice_'+other]=other==chosen_id
                st.checkbox(items[ident]['name'],key=checkbox_key,disabled=ident==selected or on_select is None,on_change=select_image,args=(ident,))


def uploader(context,key='project_library_upload'):
    st=context['st'];file=st.file_uploader('Upload New Image',type=['jpg','jpeg','png','webp'],key=key)
    if st.button('Upload And Save Image',key=key+'_save',type='primary',disabled=file is None):
        before=deepcopy(st.session_state.get(KEY))
        try:
            hydrate(context);upload(st.session_state,file.getvalue(),file.name);persist(context)
        except (ValueError,RuntimeError) as exc:
            st.session_state[KEY]=before;st.error(str(exc))
        else:st.success('Original image saved to this project’s permanent library.');st.rerun()


def navigation(context):
    st=context['st'];state=st.session_state
    parent=context.get('_wbs_reference_status_group')
    if parent is None:parent=st.sidebar
    parent.markdown('<style>.st-key-wbs_project_image_library_navigation summary,.st-key-wbs_project_image_library_navigation summary *,.st-key-wbs_project_image_library_navigation button,.st-key-wbs_project_image_library_navigation button * {background:#71685D!important;color:white!important;-webkit-text-fill-color:white!important;}</style>',unsafe_allow_html=True)
    with parent.container(key='wbs_project_image_library_navigation'):
        with st.expander('Project Image Library',expanded=False):
            if st.button('Open Image Library',key='wbs_open_image_library'):
                if context.get('_wbs_image_library_navigate'):context['_wbs_image_library_navigate'](True)
                else:state['_wbs_image_library_view']=True;st.rerun()
    return bool(state.get('_wbs_image_library_view'))


def render(context):
    st=context['st']
    from core.shared_presentation import render as presentation
    from core.format_presentation import render_style
    presentation(st);render_style(st)
    with st.container(key='wbs_format_visual_surface'):
        st.markdown('<span class="wbs-image-library-page"></span>',unsafe_allow_html=True)
        st.markdown('<style>body:has(.wbs-image-library-page) .st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface.st-key-wbs_format_visual_surface :is(button,button *,[data-baseweb="select"] *) {color:white!important;-webkit-text-fill-color:white!important;} body:has(.wbs-image-library-page) [role="listbox"],body:has(.wbs-image-library-page) [role="listbox"] * {background:#71685D!important;color:white!important;-webkit-text-fill-color:white!important;} body:has(.wbs-image-library-page) [data-testid="stAlert"],body:has(.wbs-image-library-page) [data-testid="stAlert"] * {color:black!important;-webkit-text-fill-color:black!important;}</style>',unsafe_allow_html=True)
        st.subheader('Project Image Library')
        st.caption('Images belong to this project and are saved in its existing permanent project records. Original publication files are retained. No manuscript text is saved by this page.')
        try:hydrate(context)
        except (ValueError,RuntimeError) as exc:st.warning(str(exc))
        uploader(context)
        selection_key='_wbs_library_selected_'+str(st.session_state.get('current_project_id'))
        picker(context,'library_'+str(st.session_state.get('current_project_id')),st.session_state.get(selection_key),lambda ident:st.session_state.__setitem__(selection_key,ident))
        if st.button('Return to Writing',key='wbs_close_image_library'):
            if context.get('_wbs_image_library_navigate'):context['_wbs_image_library_navigate'](False)
            else:st.session_state['_wbs_image_library_view']=False;st.rerun()
        from core.format_services import coach
        coach(context)
