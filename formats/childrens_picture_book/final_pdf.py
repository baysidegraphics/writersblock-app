"""Local renderer of the shared final saved page geometry; no services or AI."""
from io import BytesIO
from html import escape

def export_pdf(model,title):
    from reportlab.pdfgen import canvas
    from reportlab.platypus import Paragraph
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from pathlib import Path
    import os
    font='Times-Roman';font_path=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/georgia.ttf'
    if font_path.exists():
        if 'WbsPictureGeorgia' not in pdfmetrics.getRegisteredFontNames():pdfmetrics.registerFont(TTFont('WbsPictureGeorgia',str(font_path)))
        font='WbsPictureGeorgia'
    stream=BytesIO();w,h=model['width']*72,model['height']*72
    pdf=canvas.Canvas(stream,pagesize=(w,h));pdf.setTitle(str(title))
    style=ParagraphStyle('picture',fontName=font,fontSize=model['font_size'],leading=model['font_size']*1.2,spaceAfter=0)
    for record in model['pages']:
        if record['art']:
            box=record['image_box'] if record['image'] else record['art'];x,y,bw,bh=[v*72 for v in box]
            if record['image']:pdf.drawImage(ImageReader(BytesIO(record['image'])),x,h-y-bh,width=bw,height=bh,mask='auto')
            else:
                pdf.setFillColorRGB(220/255,229/255,235/255);pdf.setStrokeColorRGB(138/255,158/255,173/255);pdf.rect(x,h-y-bh,bw,bh,fill=1,stroke=1)
                label=Paragraph('ILLUSTRATION POSITION'+(' — '+record['spread'] if record['spread'] else '')+('<br/>'+escape(record['description']) if record['description'] else ''),ParagraphStyle('slot',fontName='Helvetica',fontSize=10,leading=13,alignment=1))
                _,lh=label.wrap(max(1,bw-16),bh);label.drawOn(pdf,x+8,h-y-bh+(bh-lh)/2)
        x,y,bw,bh=[v*72 for v in record['text_box']]
        if record['text'].strip():
            paragraph=Paragraph(escape(record['text'].strip()).replace('\n','<br/>'),style)
            _,th=paragraph.wrap(bw,bh)
            if th>bh+.5:raise ValueError('Page '+str(record['number'])+' text exceeds its saved layout. Return to Stage 3; no text has been cut or moved.')
            pdf.setFillColorRGB(1,1,1);pdf.rect(x,h-y-bh,bw,bh,fill=1,stroke=0)
            paragraph.drawOn(pdf,x,h-y-th)
        pdf.setFillColorRGB(0,0,0);pdf.setFont(font,10);pdf.drawCentredString(w/2,18,str(record['number']));pdf.showPage()
    pdf.save();return stream.getvalue()


if __name__=='__main__':
    import sys,json,base64
    value=json.loads(sys.stdin.buffer.read())
    for page in value['model']['pages']:
        if page['image']:page['image']=base64.b64decode(page['image'])
    sys.stdout.buffer.write(export_pdf(value['model'],value['title']))
