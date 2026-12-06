"""Exact lines and stanza spacing. Screen/print/DOCX/PDF read the same poem records."""
from io import BytesIO
import html
from .state import poems,values,validate

def checked(state,require_approval=True):
    errors=validate(state,True)
    if errors:raise ValueError('; '.join(errors))
    if require_approval:
        from core.format_services import approved_saved
        from .review import ready
        if not approved_saved(state,'poetry') or not ready(state):raise ValueError('Approve this exact saved poetry revision before export.')
    return poems(state)

def build_text(state,require_approval=True):
    from .state import compose
    return compose(checked(state,require_approval))

def preview(st,state):
    raw=values(state);font=raw.get('font','Courier New');size=int(raw.get('font_size',12))
    for p in poems(state):
        try:body=poem_html(state,p)
        except ValueError as exc:
            st.warning(str(exc));body=html.escape(p.get('text') or '')
        title='<h4>'+html.escape(p.get('title') or '')+'</h4>' if p.get('title') else ''
        st.html('<article class="wbs-poetry-page" style="background:white;color:black;border:1px solid #aaa;padding:40px;margin:12px auto;max-width:760px;overflow:auto">'+title+'<div class="wbs-poetry-lines" style="background:white;white-space:pre;tab-size:4;margin:0;font-family:'+html.escape(font)+';font-size:'+str(size)+'pt;line-height:1.25;text-align:'+p.get('alignment','Left').lower()+';color:black">'+body+'</div></article>')

def build_docx(state,require_approval=True):
    rows=checked(state,require_approval)
    from docx import Document
    from docx.shared import Pt,Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    raw=values(state);doc=Document();normal=doc.styles['Normal'];normal.font.name=raw.get('font','Courier New');normal.font.size=Pt(int(raw.get('font_size',12)))
    normal.paragraph_format.space_before=Pt(0);normal.paragraph_format.space_after=Pt(0);normal.paragraph_format.line_spacing=1.25
    for sec in doc.sections:sec.left_margin=sec.right_margin=Inches(.8)
    for i,p in enumerate(rows):
        if i:doc.add_page_break()
        if p.get('title'):doc.add_paragraph(p['title'],'Heading 1')
        paragraph=doc.add_paragraph();paragraph.alignment={'Left':WD_ALIGN_PARAGRAPH.LEFT,'Center':WD_ALIGN_PARAGRAPH.CENTER,'Right':WD_ALIGN_PARAGRAPH.RIGHT}[p.get('alignment','Left')]
        from core.inline_images import entries,_drawing,block_image
        text=p['text'];last=0
        for offset,ident,item in entries(state,p['id'],text):
            paragraph.add_run(text[last:offset]);last=offset
            drawing=_drawing(doc,item,state)
            if block_image(state,item):
                paragraph._p.addnext(drawing._p)
                next_p=doc.add_paragraph();next_p.alignment=paragraph.alignment;drawing._p.addnext(next_p._p);paragraph=next_p
            else:
                from copy import deepcopy
                paragraph._p.append(deepcopy(drawing._p.xpath('./w:r')[0]))
        paragraph.add_run(text[last:])
    out=BytesIO();doc.save(out);return out.getvalue()

def build_pdf(state,require_approval=True):
    rows=checked(state,require_approval)
    import importlib.util
    if importlib.util.find_spec('reportlab') is None:
        # Reuse the existing isolated PDF worker; no network or dependency install.
        import os,subprocess,sys,json
        from pathlib import Path
        configured=os.environ.get('WBS_TEST_PDF_WORKER')
        worker=Path(configured) if configured else Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe'
        if not worker.is_file():raise ImportError('PDF rendering requires the existing reportlab dependency; DOCX and TXT remain available.')
        root=str(Path(__file__).resolve().parents[2])
        code="import sys,json;sys.path.insert(0,sys.argv[1]);from formats.poetry.exports import build_pdf;sys.stdout.buffer.write(build_pdf(json.load(sys.stdin),False))"
        packet={k:state.get(k) for k in ('active_format_id','project_title','current_draft_output','format_template_values','publication_layout','current_project_id')}
        result=subprocess.run([str(worker),'-X','utf8','-c',code,root],input=json.dumps(packet,ensure_ascii=False).encode('utf-8'),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=45,check=False)
        if result.returncode or not result.stdout.startswith(b'%PDF'):raise ValueError('PDF rendering failed or an authored line exceeds the printable width. No text was resized or removed; DOCX remains available.')
        return result.stdout
    from reportlab.pdfgen import canvas
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from pathlib import Path
    raw=values(state);font=raw.get('font','Courier New');size=int(raw.get('font_size',12))
    fonts={'Courier New':('cour.ttf','Courier'),'Times New Roman':('times.ttf','Times-Roman'),'Arial':('arial.ttf','Helvetica')}
    filename,fallback=fonts.get(font,fonts['Courier New']);path=Path('C:/Windows/Fonts')/filename
    if path.exists():
        registered='WBS-Poetry-'+filename
        if registered not in pdfmetrics.getRegisteredFontNames():pdfmetrics.registerFont(TTFont(registered,str(path)))
        font=registered
    else:font=fallback
    # Fail visibly instead of silently shrinking, wrapping or clipping an authored line.
    for p in rows:
        if any(pdfmetrics.stringWidth(line.replace('\t','    '),font,size)>496.8 for line in p['text'].replace('\r\n','\n').replace('\r','\n').split('\n')):raise ValueError('A poetry line exceeds the printable width. Adjust the author formatting before PDF export; no line was wrapped or reduced.')
    out=BytesIO();pdf=canvas.Canvas(out,pagesize=(612,792));pdf.setTitle(str(state.get('project_title') or 'Poetry'))
    ascent=pdfmetrics.getAscent(font,size);descent=pdfmetrics.getDescent(font,size)
    leading=size*1.25;image_gap=max(6,size*.25)
    for i,p in enumerate(rows):
        if i:pdf.showPage()
        y=734;pdf.setFont(font,size)
        if p.get('title'):pdf.drawString(57.6,y,p['title']);y-=size*2
        from core.inline_images import entries,dimensions,block_image
        from core.image_library import assets
        import base64
        from reportlab.lib.utils import ImageReader
        inserted=entries(state,p['id'],p['text']);cursor=0;floats=[]
        for line in p['text'].replace('\r\n','\n').replace('\r','\n').split('\n'):
            if y<57.6:pdf.showPage();pdf.setFont(font,size);y=734
            line_end=cursor+len(line)+1
            for offset,ident,item in [r for r in inserted if cursor<=r[0]<line_end or (r[0]==len(p['text']) and line_end>len(p['text']))]:
                w,h=dimensions(state,item);w*=72;h*=72
                if y-h<57.6:pdf.showPage();pdf.setFont(font,size);y=734;floats=[]
                x=57.6 if item['align']=='Left' else 554.4-w if item['align']=='Right' else 306-w/2
                pdf.drawImage(ImageReader(BytesIO(base64.b64decode(assets(state)[item['asset']]['png']))),x,y-h,width=w,height=h,mask='auto')
                image_bottom=y-h;credit_count=0
                occupied_bottom=image_bottom
                for label,value in [('',item.get('caption')),('Source: ',item.get('source_reference'))]:
                    if value:
                        credit_count+=1
                        baseline=image_bottom-image_gap-ascent-(credit_count-1)*leading
                        pdf.drawString(x,baseline,label+str(value))
                        occupied_bottom=baseline+descent
                if block_image(state,item):y=occupied_bottom-image_gap-ascent
                else:floats.append((item['align'],w,occupied_bottom-image_gap))
            cursor=line_end
            line=line.replace('\t','    ')
            active=[f for f in floats if y+ascent>f[2]]
            left=57.6+sum(f[1]+8 for f in active if f[0]=='Left');right=554.4-sum(f[1]+8 for f in active if f[0]=='Right')
            if pdfmetrics.stringWidth(line,font,size)>right-left:raise ValueError('An image leaves insufficient width for this exact poetry line. Choose a smaller image or another placement; no text was wrapped or resized.')
            if active:pdf.drawString(left,y,line)
            elif p.get('alignment')=='Center':pdf.drawCentredString(306,y,line)
            elif p.get('alignment')=='Right':pdf.drawRightString(554.4,y,line)
            else:pdf.drawString(57.6,y,line)
            y-=size*1.25
    pdf.save();return out.getvalue()


def poem_html(state,poem):
    from core.inline_images import entries,image_html
    text=poem.get('text') or '';parts=[];last=0
    for offset,ident,item in entries(state,poem['id'],text):
        parts.append(html.escape(text[last:offset]));last=offset
        parts.append(image_html(state,item,6.9))
        for label,value in [('',item.get('caption')),('Source: ',item.get('source_reference'))]:
            if value:parts.append('<span class="wbs-poetry-image-credit" style="display:block;white-space:pre-wrap">'+html.escape(label+str(value))+'</span>')
    return ''.join(parts)+html.escape(text[last:])
