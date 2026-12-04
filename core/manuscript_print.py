"""Print-only HTML from the approved saved DOCX; screen controls are untouched."""
from io import BytesIO
from html import escape
import base64


def _property(paragraph,name,default=None):
    for fmt in [paragraph.paragraph_format]+[style.paragraph_format for style in _styles(paragraph.style)]:
        value=getattr(fmt,name)
        if value is not None:return value
    return default


def _styles(style):
    while style is not None:
        yield style
        style=style.base_style


def _font(paragraph,name,default=None):
    for style in _styles(paragraph.style):
        value=getattr(style.font,name)
        if value is not None:return value
    return default


def _drawing(drawing,doc):
    refs=drawing.xpath('.//a:blip/@r:embed');extent=drawing.xpath('.//wp:extent')
    if not refs or not extent:return ''
    part=doc.part.related_parts[refs[0]];width=int(extent[0].get('cx'))/914400;height=int(extent[0].get('cy'))/914400
    side=drawing.xpath('.//wp:positionH/wp:align/text()');side=side[0] if side else 'center'
    layout=('float:'+side+';margin:0 8pt 6pt 8pt;' if side in {'left','right'} else 'display:block;clear:both;margin:0 auto 6pt;')
    return '<img alt="Manuscript illustration" src="data:'+part.content_type+';base64,'+base64.b64encode(part.blob).decode()+'" style="'+layout+f'width:{width:g}in;height:{height:g}in;max-width:none;break-inside:avoid;">'


def _paragraph(p,doc,poetry=False,framed=False):
    size=_font(p,'size');size=size.pt if size else 12
    font=_font(p,'name','Times New Roman');alignment=int(_property(p,'alignment',0))
    css=['font-family:'+escape(font,quote=True),f'font-size:{size:g}pt','text-align:'+{1:'center',2:'right',3:'justify'}.get(alignment,'left'),
         'white-space:'+('pre' if poetry else 'pre-wrap'),'overflow-wrap:normal','display:flow-root']
    for attr,prop in [('margin-top','space_before'),('margin-bottom','space_after'),('margin-left','left_indent'),('margin-right','right_indent'),('text-indent','first_line_indent')]:
        value=_property(p,prop);css.append(attr+':'+(f'{value.pt:g}pt' if value is not None else '0'))
    line=_property(p,'line_spacing',1.0);css.append('line-height:'+(f'{line.pt:g}pt' if hasattr(line,'pt') else str(float(line))))
    if _font(p,'bold',False):css.append('font-weight:bold')
    if _font(p,'italic',False):css.append('font-style:italic')
    if _property(p,'keep_with_next',False):css.append('break-after:avoid')
    if _property(p,'keep_together',False):css.append('break-inside:avoid')
    if _property(p,'page_break_before',False) and not framed:css.append('break-before:page')
    pieces=[]
    for run in p.runs:
        drawings=run._r.xpath('.//w:drawing')
        if drawings:pieces.extend(_drawing(d,doc) for d in drawings)
        text=escape(run.text).replace('\n','<br>')
        if text:
            run_css=[]
            if run.bold is not None:run_css.append('font-weight:'+('bold' if run.bold else 'normal'))
            if run.italic is not None:run_css.append('font-style:'+('italic' if run.italic else 'normal'))
            if run.font.name:run_css.append('font-family:'+escape(run.font.name,quote=True))
            if run.font.size:run_css.append(f'font-size:{run.font.size.pt:g}pt')
            pieces.append('<span style="'+';'.join(run_css)+'">'+text+'</span>')
    if not pieces and p.text:pieces=[escape(p.text).replace('\n','<br>')]
    return '<div class="wbs-print-paragraph" style="'+';'.join(css)+'">'+(''.join(pieces) or '<br>')+'</div>'


def markup(payload,format_id):
    from docx import Document
    from docx.text.paragraph import Paragraph
    from docx.table import Table
    from docx.oxml.ns import qn
    doc=Document(BytesIO(payload));section=doc.sections[-1]
    width,height=section.page_width.inches,section.page_height.inches
    left,right,top,bottom=[v.inches for v in (section.left_margin,section.right_margin,section.top_margin,section.bottom_margin)]
    poetry=format_id=='poetry';framed=bool(doc.element.body.xpath('.//w:framePr'))
    groups=[[]]
    for node in doc.element.body:
        if node.tag==qn('w:p'):
            page_break=bool(node.xpath('.//w:br[@w:type="page"]'))
            section_break=bool(node.xpath('./w:pPr/w:sectPr'))
            if page_break and groups[-1]:groups.append([])
            # Page/section breaks are layout, not an extra empty author line.
            if (page_break or section_break) and not Paragraph(node,doc).text and not node.xpath('.//w:drawing'):
                if section_break and groups[-1]:groups.append([])
                continue
            groups[-1].append(node)
            if section_break:groups.append([])
        elif node.tag==qn('w:tbl'):groups[-1].append(node)
    groups=[g for g in groups if g]
    chunks=[]
    for nodes in groups:
        items=[];frames=[];frame_key=None
        def flush():
            nonlocal frames,frame_key
            if not frames:return
            if frame_key:
                x,y,w,h=[int(v or 0)/1440 for v in frame_key]
                items.append('<div class="wbs-print-frame" style="position:absolute;'+f'left:{x:g}in;top:{y:g}in;width:{w:g}in;min-height:{h:g}in;">'+''.join(frames)+'</div>')
            else:items.extend(frames)
            frames=[];frame_key=None
        for node in nodes:
            if node.tag==qn('w:tbl'):
                flush();table=Table(node,doc);rows=[]
                for row in table.rows:
                    cells=[]
                    for cell in row.cells:cells.append('<td>'+''.join(_paragraph(p,doc,poetry,framed) for p in cell.paragraphs)+'</td>')
                    rows.append('<tr>'+''.join(cells)+'</tr>')
                items.append('<table style="border-collapse:collapse;width:100%;break-inside:avoid">'+''.join(rows)+'</table>');continue
            p=Paragraph(node,doc);frame=node.find('./'+qn('w:pPr')+'/'+qn('w:framePr'))
            key=tuple(frame.get(qn('w:'+k)) for k in ('x','y','w','h')) if frame is not None else None
            if key!=frame_key:flush();frame_key=key
            frames.append(_paragraph(p,doc,poetry,bool(key)))
        flush()
        if framed:
            has_frames=any(n.xpath('./w:pPr/w:framePr') for n in nodes if n.tag==qn('w:p'))
            css=f'display:flow-root;position:relative;box-sizing:border-box;width:{width:g}in;min-height:calc({height:g}in - 0.5pt);'
            css+=f'padding:{top:g}in {right:g}in {bottom:g}in {left:g}in;'
        else:css='display:flow-root;'
        if framed:items.append('<div style="position:absolute;bottom:0.2in;left:0;width:100%;text-align:center;font:10pt serif">'+str(len(chunks)+1)+'</div>')
        chunks.append('<section class="wbs-print-section" style="'+css+'">'+''.join(items)+'</section>')
    numbered_footer=any(p._p.xpath('.//w:fldChar') for p in section.footer.paragraphs)
    numbered_header=any(p._p.xpath('.//w:fldChar') for p in section.header.paragraphs)
    margin='0' if framed else f'{top:g}in {right:g}in {bottom:g}in {left:g}in'
    numbering=(' @bottom-center {content:counter(page);font:10pt serif;}' if numbered_footer else ' @top-right {content:counter(page);font:10pt serif;}' if numbered_header else '')
    page=f'@page {{size:{width:g}in {height:g}in;margin:{margin};{numbering}}}'
    if format_id in {'screenplay','stage_play'}:page+='@page:first {counter-reset:page 0;@top-right {content:none;}@bottom-center {content:none;}}'
    if format_id=='screenplay':page+='@page:nth(2) {@top-right {content:none;}}'
    return page,''.join(chunks)


STYLE='''
.wbs-print-root {display:none!important;}
@media print {
 html,body {margin:0!important;padding:0!important;background:white!important;}
 body *:not(:has(.wbs-print-root)):not(.wbs-print-root):not(.wbs-print-root *) {display:none!important;}
 body *:has(.wbs-print-root) {display:contents!important;position:static!important;overflow:visible!important;height:auto!important;min-height:0!important;max-height:none!important;margin:0!important;padding:0!important;border:0!important;background:transparent!important;}
 .wbs-print-root {display:block!important;position:static!important;overflow:visible!important;color:black!important;background:white!important;font:12pt "Times New Roman";}
 .wbs-print-root,.wbs-print-root * {visibility:visible!important;opacity:1!important;filter:none!important;box-sizing:border-box;}
 .wbs-print-root .wbs-print-section + .wbs-print-section {break-before:page;}
 .wbs-print-root table td {vertical-align:top;border:1px solid #aaa;padding:4pt;}
}
'''


def install(context):
    state=context['st'].session_state
    from core.saved_scene_state import saved_snapshot_for_session
    saved=saved_snapshot_for_session(state)
    gate=context.get('wbs_editorial_ready_for_assessment')
    if not callable(gate) or not gate() or state.get('demo_mode'):
        page='@page {size:letter;margin:1in;}'
        body='<p>Current editorial approval is required before printing this manuscript.</p>'
    else:
        if state['active_format_id']=='poetry':
            from formats.poetry.exports import build_docx
            payload=build_docx(saved,False)
        else:
            from core.publication_layout import build_docx
            payload=build_docx(saved)
        page,body=markup(payload,state['active_format_id'])
    context['st'].html('<style>'+STYLE+'@media print {'+page+'}</style><div class="wbs-print-root" aria-hidden="true">'+body+'</div>')
