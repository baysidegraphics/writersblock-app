"""Saved page/image associations; exclusive to author-paginated Picture Books."""
import base64,hashlib,html,re
from copy import deepcopy
from collections import Counter
from io import BytesIO

PLACEMENTS=('Above Text','Below Text','Left of Text','Right of Text','Centered','Text Wrap')
KEY='children_publication_layout'


def fingerprint(text):return hashlib.sha256(text.encode('utf-8')).hexdigest()


def data(state):
    if state.get('active_format_id')!='childrens_picture_book':raise ValueError('Page Image Placement belongs only to Children’s Picture Book.')
    from core.children_publication import settings
    return settings(state)


def assignment(state,n,text):
    item=(data(state).get('page_images') or {}).get(str(n))
    if item and item.get('page_hash')!=fingerprint(text):
        raise ValueError('This page boundary changed. Save Page Turn Locations before choosing an illustration.')
    return deepcopy(item)


def choose(state,n,text,asset=None,placement=None,size=None,custom_percent=None):
    from core.image_library import assets
    raw=data(state);item=assignment(state,n,text) or {'page_hash':fingerprint(text)}
    if asset is not None:
        if asset not in assets(state):raise ValueError('Select an image from this project’s library.')
        item['asset']=asset
    if placement is not None:
        if placement not in PLACEMENTS:raise ValueError('Unknown page image position.')
        item['placement']=placement
    if size is not None:
        from core.inline_images import SIZES
        if size not in ('Fit Page','Custom Size',*SIZES):raise ValueError('Unknown image size.')
        item['size']=size
    if custom_percent is not None:
        if isinstance(custom_percent,bool) or not isinstance(custom_percent,(int,float)) or not 10<=custom_percent<=100:
            raise ValueError('Custom Size must be between 10% and 100% of usable page width.')
        item['custom_percent']=float(custom_percent)
    if item.get('size')=='Custom Size':item.setdefault('custom_percent',40.0)
    if item.get('asset'):
        image_dimensions(state,assets(state)[item['asset']],item.get('placement','Above Text'),item.get('size','Fit Page'),item.get('custom_percent',40))
    raw.setdefault('page_images',{})[str(n)]=item;raw['project_id']=state.get('current_project_id');state[KEY]=raw


def remove(state,n):
    raw=data(state);raw.setdefault('page_images',{})[str(n)]={'page_hash':raw['page_images'][str(n)]['page_hash'],'text_only':True}
    state[KEY]=raw


def import_legacy(state):
    """Offer a single existing insertion as an unsaved page-layout proposal."""
    from .page_turns import pages,author_source
    from core.inline_images import locate
    parts=pages(author_source(state));raw=data(state);items=(state.get('publication_layout') or {}).get('insertions') or {}
    for n,text in enumerate(parts,1):
        if str(n) in (raw.get('page_images') or {}):continue
        existing=[(ident,x) for ident,x in items.items() if str(x.get('unit'))==str(n)]
        if len(existing)!=1:continue
        ident,item=existing[0]
        try:locate(item,text)
        except ValueError:continue
        raw.setdefault('page_images',{})[str(n)]={'page_hash':fingerprint(text),'asset':item['asset'],
            'placement':{'Left':'Left of Text','Right':'Right of Text','Center':'Centered'}[item['align']], 'legacy_proposal':True,'size':item['size']}
    state[KEY]=raw


def reconcile(state,old_source,new_source):
    """Exact unique page content can move; ambiguous/edited illustrations are quarantined."""
    from .page_turns import pages
    old=pages(old_source);new=pages(new_source);old_counts=Counter(old);new_counts=Counter(new)
    mapping={str(i):str(new.index(text)+1) for i,text in enumerate(old,1) if old_counts[text]==new_counts[text]==1}
    # Unchanged pagination retains duplicate and blank page identity safely.
    if old==new:mapping={str(i):str(i) for i in range(1,len(old)+1)}
    raw=data(state);kept={};orphans=raw.setdefault('unassigned_page_images',[])
    for n,item in (raw.get('page_images') or {}).items():
        target=mapping.get(str(n))
        if target and item.get('page_hash')==fingerprint(new[int(target)-1]):kept[target]=deepcopy(item)
        else:orphans.append({'former_page':str(n),**deepcopy(item)})
    raw['page_images']=kept
    # Existing illustration slots and inline anchors must not follow stale numbers.
    positions={}
    for key,item in (raw.get('positions') or {}).items():
        if not key.startswith('picture-page-'):positions[key]=item;continue
        target=mapping.get(key[len('picture-page-'):])
        if target:positions['picture-page-'+target]=item
        else:raw.setdefault('unassigned_illustration_positions',[]).append({'former_anchor':key,'metadata':item})
    raw['positions']=positions;state[KEY]=raw
    publication=deepcopy(state.get('publication_layout') or {});insertions={}
    for ident,item in (publication.get('insertions') or {}).items():
        target=mapping.get(str(item.get('unit')))
        if target:insertions[ident]={**item,'unit':target}
        else:publication.setdefault('unassigned_insertions',{})[ident]=item
    if publication:publication['insertions']=insertions;state['publication_layout']=publication
    return len(orphans)


def ready(state):
    from .page_turns import active,author_source,working_key
    from core.saved_scene_state import saved_snapshot_for_session
    saved=saved_snapshot_for_session(state)
    return bool(active(saved) and author_source(saved)==author_source(state) and state.get(working_key(state),author_source(state))==author_source(saved))


def save(context):
    state=context['st'].session_state
    if not ready(state):raise ValueError('Save Page Turn Locations before saving page layouts.')
    from .page_turns import author_source,pages
    from core.image_library import assets,persist
    parts=pages(author_source(state));library=assets(state)
    for n,item in (data(state).get('page_images') or {}).items():
        if not str(n).isdigit() or not 1<=int(n)<=len(parts):raise ValueError('Unknown saved page association.')
        if item.get('page_hash')!=fingerprint(parts[int(n)-1]):raise ValueError('A page association is stale.')
        if item.get('asset') and item['asset'] not in library:raise ValueError('A selected project image is missing.')
        if item.get('asset') and item.get('placement') not in PLACEMENTS:raise ValueError('Choose a placement for each selected page image.')
        if item.get('asset'):image_dimensions(state,library[item['asset']],item['placement'],item.get('size','Fit Page'),item.get('custom_percent',40))
    publication=deepcopy(state.get('publication_layout') or {})
    assigned=set((data(state).get('page_images') or {}))
    publication['insertions']={ident:item for ident,item in (publication.get('insertions') or {}).items() if str(item.get('unit')) not in assigned}
    before=deepcopy(state.get('publication_layout'));state['publication_layout']=publication
    try:return persist(context,('publication_layout',KEY))
    except Exception:
        state['publication_layout']=before
        raise


def clean(state):
    from core.saved_scene_state import saved_snapshot_for_session
    return ready(state) and data(state).get('page_images',{})==data(saved_snapshot_for_session(state)).get('page_images',{})


def split_text(text):
    boundaries=[m.end() for m in re.finditer(r'\n\n|(?<=[.!?])\s+',text)]
    at=min(boundaries,key=lambda n:abs(n-len(text)/2)) if boundaries else len(text)
    return text[:at],text[at:]


def image_dimensions(state,asset,placement,size='Fit Page',custom_percent=40):
    from core.children_publication import spec
    s=spec(state);usable=s['width']-2*s['margin']
    from core.inline_images import SIZES
    if size=='Custom Size' and (isinstance(custom_percent,bool) or not isinstance(custom_percent,(int,float)) or not 10<=custom_percent<=100):raise ValueError('Custom Size must be between 10% and 100%.')
    width=usable*custom_percent/100 if size=='Custom Size' else usable*SIZES[size] if size in SIZES else usable*(.42 if placement in ('Left of Text','Right of Text','Text Wrap') else .92)
    height=width*asset['height']/asset['width'];maximum=(s['height']-2*s['margin'])*.45
    if size=='Fit Page' and height>maximum:width*=maximum/height;height=maximum
    return width,height


def overflow_estimate(state,text,item=None):
    """Physical font-metric fallback; the browser also measures actual rendered overflow."""
    import math
    from PIL import ImageFont
    from core.children_publication import spec
    from core.image_library import assets
    s=spec(state);item=item or {};font=None;scale=10
    for name in ('C:/Windows/Fonts/georgia.ttf','DejaVuSerif.ttf'):
        try:font=ImageFont.truetype(name,round(s['font_size']*scale));break
        except OSError:continue
    def length(value):return font.getlength(value)/scale if font else len(value)*s['font_size']*.55
    line_height=s['font_size']*1.3
    usable=(s['width']-2*s['margin'])*72
    available=(s['height']-2*s['margin'])*72-2*line_height-2*.12*72
    asset=assets(state).get(item.get('asset'));placement=item.get('placement','Above Text');iw=ih=0
    if asset:iw,ih=image_dimensions(state,asset,placement,item.get('size','Fit Page'),item.get('custom_percent',40));iw*=72;ih*=72
    side=asset and placement in ('Left of Text','Right of Text')
    width=usable
    band_top=max(0,(available-ih)/2);band_bottom=band_top+ih
    def lines(value,wrap=False):
        count=0
        for hard_line in value.split('\n'):
            current=0;count+=1
            for token in re.findall(r'\s+|\S+',hard_line):
                y=(count-1)*line_height
                in_band=side and y+line_height>band_top and y<band_bottom
                if in_band and usable-iw-usable*.025<s['font_size']*2:
                    count=max(count,math.ceil(band_bottom/line_height)+1);y=(count-1)*line_height;in_band=False
                limit=max(s['font_size'],usable-iw-usable*.025) if in_band else max(s['font_size'],usable-iw-.12*72) if wrap and y<ih+.12*72 else width
                for char in token:
                    advance=length(char)
                    if current+advance>limit and current>0:count+=1;current=0
                    current+=advance
        return count*line_height
    if asset and placement=='Centered':
        first,last=split_text(text);needed=lines(first)+lines(last)+ih+.24*72
    elif asset and placement in ('Above Text','Below Text'):needed=lines(text)+ih+.24*72
    elif asset and placement=='Text Wrap':
        needed=ih+.12*72+lines(text) if iw>=usable-.1 else max(lines(text,True),ih)
    else:needed=max(lines(text),ih+.24*72 if asset else 0)
    return needed>available


def preview(st,state,n,text,*,payload_only=False):
    from core.children_publication import spec
    from core.image_library import assets
    s=spec(state);item=assignment(state,n,text) or {};asset=assets(state).get(item.get('asset'));placement=item.get('placement','Above Text')
    story='<div class="wbs-page-story" style="white-space:pre-wrap;overflow-wrap:anywhere;min-width:20%">'+html.escape(text)+'</div>'
    image='';iw=ih=0
    if asset:
        iw,ih=image_dimensions(state,asset,placement,item.get('size','Fit Page'),item.get('custom_percent',40))
        image='<img alt="'+html.escape(asset['name'],quote=True)+'" src="data:image/png;base64,'+asset['png']+'" style="display:block;max-width:100%;width:'+str(iw/s['width']*100)+'cqw;height:'+str(ih/s['width']*100)+'cqw;object-fit:contain;margin:1.4cqw auto">'
    if not image:body=story
    elif placement=='Above Text':body=image+story
    elif placement=='Below Text':body=story+image
    elif placement in ('Left of Text','Right of Text'):
        pair=('<div class="wbs-side-illustration" style="width:'+str(iw/(s['width']-2*s['margin'])*100)+'%;flex-shrink:0">'+image+'</div>',story)
        body='<div class="wbs-side-row" style="display:flex;gap:4%;align-items:center">'+''.join(pair if placement=='Left of Text' else reversed(pair))+'</div>'
    elif placement=='Text Wrap':
        gutter='0' if iw>=s['width']-2*s['margin']-.001 else '1.4cqw'
        body=image.replace('display:block;','float:right;').replace('margin:1.4cqw auto','margin:0 0 1.4cqw '+gutter)+story
    else:
        before,after=split_text(text);body='<div style="white-space:pre-wrap">'+html.escape(before)+'</div>'+image+'<div style="white-space:pre-wrap">'+html.escape(after)+'</div>'
    from components.picture_page_preview import render
    payload={'page':n,'text':text,'assignment':item,'dimensions':[s['width'],s['height'],s['margin'],s['font_size']]}
    signature=hashlib.sha256(repr(payload).encode()).hexdigest()[:20]
    if payload_only:return dict(body=body,width=s['width'],height=s['height'],margin=s['margin'],fontSize=s['font_size'],page=n,knownOverflow=overflow_estimate(state,text,item),geometry={'placement':placement,'imageWidth':iw,'imageHeight':ih})
    return render(st,body=body,width=s['width'],height=s['height'],margin=s['margin'],font_size=s['font_size'],
                  review=getattr(st,'stage',None)==4,page=n,key='wbs_picture_physical_preview_'+str(state.get('current_project_id'))+'_'+signature,
                  estimated_overflow=overflow_estimate(state,text,item),
                  geometry={'placement':placement,'imageWidth':iw,'imageHeight':ih,'size':item.get('size','Fit Page'),'customPercent':item.get('custom_percent',40)})


def export_page(doc,state,n,text):
    """Native Word content and wrapping; original image resolution is retained."""
    from core.children_publication import spec
    from core.image_library import resolve
    from docx.shared import Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from PIL import Image
    s=spec(state);item=assignment(state,n,text)
    if not item.get('asset'):
        doc.add_heading('Page '+str(n),1)
        for paragraph in text.split('\n\n'):doc.add_paragraph(paragraph)
        return
    placement=item['placement'];blob=resolve(state,item['asset'],original=False)
    from core.image_library import assets
    usable=s['width']-2*s['margin']
    width,height=image_dimensions(state,assets(state)[item['asset']],placement,item.get('size','Fit Page'),item.get('custom_percent',40))
    doc.add_heading('Page '+str(n),1)
    def prose(parent,value):
        for paragraph in value.split('\n\n'):parent.add_paragraph(paragraph)
    def picture(parent):
        p=parent.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(BytesIO(blob),width=Inches(width),height=Inches(height));return p
    if placement in ('Left of Text','Right of Text'):
        from core.children_arrangements import word_frame
        left=placement=='Left of Text';top=s['margin']+.5
        image_x=s['margin'] if left else s['margin']+usable-width
        text_x=s['margin']+width+usable*.04 if left else s['margin']
        art=picture(doc);word_frame(art,[image_x,top,width,height])
        first=len(doc.paragraphs);prose(doc,text)
        for paragraph in doc.paragraphs[first:]:word_frame(paragraph,[text_x,top,max(.5,usable-width-usable*.04),s['height']-top-s['margin']])
    elif placement=='Text Wrap':
        p=doc.add_paragraph();run=p.add_run();run.add_picture(BytesIO(blob),width=Inches(width),height=Inches(height))
        from docx.oxml import OxmlElement
        from docx.oxml.ns import qn
        inline=run._r.xpath('.//wp:inline')[0];anchor=OxmlElement('wp:anchor')
        for k,v in {'distT':'0','distB':'91440','distL':'0' if width>=usable-.001 else '91440','distR':'0','simplePos':'0','relativeHeight':'0','behindDoc':'0','locked':'0','layoutInCell':'1','allowOverlap':'0'}.items():anchor.set(k,v)
        simple=OxmlElement('wp:simplePos');simple.set('x','0');simple.set('y','0');anchor.append(simple)
        for axis,relative,value in [('H','column','right'),('V','paragraph','0')]:
            pos=OxmlElement('wp:position'+axis);pos.set('relativeFrom',relative)
            val=OxmlElement('wp:align' if axis=='H' else 'wp:posOffset');val.text=value;pos.append(val);anchor.append(pos)
        anchor.append(deepcopy(inline.find(qn('wp:extent'))))
        wrap=OxmlElement('wp:wrapSquare');wrap.set('wrapText','left');anchor.append(wrap)
        for name in ('docPr','cNvGraphicFramePr'):anchor.append(deepcopy(inline.find(qn('wp:'+name))))
        anchor.append(deepcopy(inline.find(qn('a:graphic'))));inline.getparent().replace(inline,anchor);p.add_run(text)
    elif placement=='Centered':
        before,after=split_text(text);prose(doc,before);picture(doc);prose(doc,after)
    elif placement=='Below Text':prose(doc,text);picture(doc)
    else:picture(doc);prose(doc,text)
