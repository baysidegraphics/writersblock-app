"""Author-written image-location notes, never image production or asset storage."""
import re

PATTERN = re.compile(r'\[Insert Image(?::[^\]\r\n]*)?\]')
STYLE = 'WBS Biography Image Marker'
COLOUR = 'DC2626'


def locations(text):
    """Keep spelling, paragraph and inline/standalone placement across rewrites."""
    return [(match.group(), len(re.findall(r'\n[ \t]*\n', text[:match.start()])),
             not text[:match.start()].rsplit('\n',1)[-1].strip(),
             not text[match.end():].split('\n',1)[0].strip())
            for match in PATTERN.finditer(text)]


def add_paragraph(doc, text):
    """Preserve chapter text byte for byte; apply only character-level marker colour."""
    from docx.enum.style import WD_STYLE_TYPE
    from docx.shared import RGBColor
    if STYLE not in doc.styles:
        style = doc.styles.add_style(STYLE, WD_STYLE_TYPE.CHARACTER)
        style.font.color.rgb = RGBColor.from_string(COLOUR)
    paragraph = doc.add_paragraph()
    offset = 0
    for match in PATTERN.finditer(text):
        if match.start() > offset:
            paragraph.add_run(text[offset:match.start()])
        run = paragraph.add_run(match.group(), style=STYLE)
        run.font.color.rgb = RGBColor.from_string(COLOUR)
        offset = match.end()
    if offset < len(text):
        paragraph.add_run(text[offset:])
    return paragraph
