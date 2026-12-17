"""Read-only adapter of the saved Stage 3 plan to preview, Word frames and PDF.
Uses existing author pagination, native page sizes, image library and Word framing.
"""
from copy import deepcopy
from io import BytesIO
from html import escape
import base64
from . import planning
from .page_turns import pages,author_source


def book(snapshot):
    from core.children_publication import spec,SIZES
    plan=planning.saved_plan(snapshot);planning.validate(plan)
    s=spec(snapshot);s.update(zip(('width','height'),SIZES[plan['size']]))
    parts=pages(author_source(snapshot))
    if len(parts)>plan['page_count']:raise ValueError('Saved story pages exceed the saved Stage 3 allocation. Return to Stage 3; the complete manuscript has been retained.')
    w,h,m=s['width'],s['height'],s['margin'];cw,ch=w-2*m,h-2*m;gap=.2
    from .page_images import assignment,image_dimensions
    from core.image_library import assets
    library=assets(snapshot);records=[]
    for n in range(1,plan['page_count']+1):
        text=parts[n-1] if n<=len(parts) else '';layout=plan['layouts'].get(str(n),0)
        art=None;tb=[m,m,cw,ch]
        if layout in (1,2) or layout==6 and n%2:
            left=layout!=2;art=[m if left else m+cw*.54,m,cw*.46,ch]
            tb=[m+cw*.51 if left else m,m,cw*.49,ch]
        elif layout in (4,5,6):
            above=layout!=5;ih=ch*.52
            art=[m,m if above else h-m-ih,cw,ih]
            tb=[m,m+ih+gap if above else m,cw,ch-ih-gap]
        elif layout==3:
            art=[0,0,w,h];tb=[m,h*.66,cw,h*.28]
        item=assignment(snapshot,n,text) if n<=len(parts) else None
        item=item or {};asset=library.get(item.get('asset'))
        # Stored native image associations and Small/Medium/Large proportions are
        # retained within their designated illustration slot.
        image=None;ib=None
        if asset:
            if art is None:
                iw,ih=image_dimensions(snapshot,asset,item.get('placement','Above Text'),item.get('size','Medium'),item.get('custom_percent',40))
                art=[m,m,cw,min(ch*.52,ih)];tb=[m,m+art[3]+gap,cw,ch-art[3]-gap]
            iw,ih=image_dimensions(snapshot,asset,item.get('placement','Above Text'),item.get('size','Medium'),item.get('custom_percent',40))
            scale=min(1,art[2]/iw,art[3]/ih);iw*=scale;ih*=scale
            ib=[art[0]+(art[2]-iw)/2,art[1]+(art[3]-ih)/2,iw,ih]
            image=base64.b64decode(asset['png'])
        records.append(dict(number=n,text=text,layout=layout,art=art,text_box=tb,image_box=ib,image=image,
            description=str(plan.get('descriptions',{}).get(str(n),'') or ''),spread=('spread-'+str(n if n%2==0 else n-1)+'-'+str(n+1 if n%2==0 else n)) if layout==3 else None))
    return dict(width=w,height=h,margin=m,font_size=s['font_size'],size=plan['size'],pages=records)


def preview(st,model,project):
    from components.picture_page_preview import render
    import hashlib
    w,h=model['width'],model['height']
    def style(box):return ';'.join(k+':'+str(v/d*100)+'%' for k,v,d in zip(('left','top','width','height'),box,(w,h,w,h)))
    for record in model['pages']:
        body=''
        if record['art']:
            box=record['art']
            if record['image']:
                body+='<img alt="Saved illustration" src="data:image/png;base64,'+base64.b64encode(record['image']).decode()+'" style="position:absolute;object-fit:contain;'+style(record['image_box'])+'">'
            else:
                label='ILLUSTRATION POSITION'+(' — '+record['spread'] if record['spread'] else '')
                body+='<div class="wbs-final-illustration" style="position:absolute;box-sizing:border-box;background:#DCE5EB;border:1px solid #8A9EAD;display:flex;align-items:center;justify-content:center;text-align:center;padding:2%;'+style(box)+'"><span>'+escape(label)+('<br>'+escape(record['description']) if record['description'] else '')+'</span></div>'
        body+='<div class="wbs-final-story" style="position:absolute;box-sizing:border-box;background:#FFFFFF;white-space:pre-wrap;overflow:auto;'+style(record['text_box'])+'">'+escape(record['text'].strip())+'</div>'
        digest=hashlib.sha256(body.encode()).hexdigest()[:16]
        render(st,body=body,width=w,height=h,margin=0,font_size=model['font_size'],page=record['number'],
            key='picture_final_'+str(project)+'_'+str(record['number'])+'_'+digest,fixed_layout=True)


def export_docx(model,title):
    from docx import Document
    from docx.shared import Inches,Pt
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from core.children_arrangements import word_frame
    from core.print_export import bytes_for
    doc=Document();section=doc.sections[0]
    section.page_width=Inches(model['width']);section.page_height=Inches(model['height'])
    section.top_margin=section.bottom_margin=section.left_margin=section.right_margin=Inches(model['margin'])
    doc.core_properties.title=str(title);doc.core_properties.subject='Saved Picture Book Stage 3 layout'
    normal=doc.styles['Normal'];normal.font.name='Georgia';normal.font.size=Pt(model['font_size'])
    normal.paragraph_format.space_after=Pt(0);normal.paragraph_format.line_spacing=1.2
    footer=section.footer.paragraphs[0];footer.alignment=1
    footer.style=doc.styles['Normal']
    footer.paragraph_format.space_after=Pt(0)
    footer_run=footer.add_run();footer_run.font.size=Pt(10)
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
    for index,record in enumerate(model['pages']):
        if index:doc.add_page_break()
        # A flowing page anchor retains every allocated page, including blanks.
        anchor=doc.add_paragraph();anchor.paragraph_format.space_after=Pt(0)
        anchor.paragraph_format.line_spacing=Pt(1);anchor.add_run().font.size=Pt(1)
        if record['art']:
            p=doc.add_paragraph();box=record['image_box'] if record['image'] else record['art']
            word_frame(p,box)
            if record['image']:p.add_run().add_picture(BytesIO(record['image']),width=Inches(box[2]),height=Inches(box[3]))
            else:
                # Native positioned VML placeholder; identical box to preview/PDF.
                from lxml import etree
                v='urn:schemas-microsoft-com:vml';pict=etree.SubElement(p.add_run()._r,qn('w:pict'))
                rect=etree.SubElement(pict,'{'+v+'}rect',nsmap={'v':v})
                x,y,bw,bh=box;rect.set('id','picture_slot_'+str(record['number']))
                rect.set('style',f'position:absolute;margin-left:{x*72:g}pt;margin-top:{y*72:g}pt;width:{bw*72:g}pt;height:{bh*72:g}pt;mso-position-horizontal-relative:page;mso-position-vertical-relative:page;z-index:-251658240')
                rect.set('fillcolor','#DCE5EB');rect.set('strokecolor','#8A9EAD')
                textbox=etree.SubElement(rect,'{'+v+'}textbox');textbox.set('inset','8pt,8pt,8pt,8pt')
                content=etree.SubElement(textbox,qn('w:txbxContent'));para=etree.SubElement(content,qn('w:p'));run=etree.SubElement(para,qn('w:r'));node=etree.SubElement(run,qn('w:t'))
                node.text='ILLUSTRATION POSITION'+(' — '+record['spread'] if record['spread'] else '')+'\n'+record['description']
        text=doc.add_paragraph(record['text'].strip());word_frame(text,record['text_box'])
        # Exact saved paragraph breaks remain editable in Word, no raster story.
        for shade in list(text._p.get_or_add_pPr().findall(qn('w:shd'))):text._p.get_or_add_pPr().remove(shade)
        shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'FFFFFF');text._p.get_or_add_pPr().append(shade)
    return bytes_for(doc)


def export_pdf(model,title):
    import importlib.util,os,subprocess,json
    if importlib.util.find_spec('reportlab') is not None:
        from .final_pdf import export_pdf as render
        return render(model,title)
    worker=os.environ.get('WBS_TEST_PDF_WORKER')
    if not worker:raise RuntimeError('PDF export requires the existing reportlab dependency.')
    from pathlib import Path
    payload=deepcopy(model)
    for page in payload['pages']:
        if page['image']:page['image']=base64.b64encode(page['image']).decode()
    result=subprocess.run([worker,'-X','utf8',str(Path(__file__).with_name('final_pdf.py'))],input=json.dumps(dict(model=payload,title=title)).encode('utf-8'),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=45,check=False)
    if result.returncode or not result.stdout.startswith(b'%PDF'):raise ValueError(result.stderr.decode('utf-8',errors='replace')[-500:] or 'PDF rendering failed.')
    return result.stdout
