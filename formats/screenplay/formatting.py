"""Explicit screenplay elements, carried unchanged into the existing DOCX styles."""
import re
TYPES=('scene_heading','action','character','dialogue','parenthetical','transition')
STYLES={'scene_heading':'WBS Scene Heading','action':'WBS Action','character':'WBS Speaker','dialogue':'WBS Dialogue','parenthetical':'WBS Parenthetical','transition':'WBS Transition'}

def validate(rows):
    if not isinstance(rows,list) or not rows:raise ValueError('A screenplay scene must contain element records.')
    if any(not isinstance(r,dict) or r.get('type') not in TYPES or not isinstance(r.get('text'),str) for r in rows):raise ValueError('Invalid screenplay element record.')

def compose(rows):validate(rows);return '\n'.join(r['text'] for r in rows)

def parse(source):
    if not source:return [{'type':'scene_heading','text':''}]
    from core.publication_layout import role_lines
    names={v:k for k,v in STYLES.items()};out=[]
    for text,style in role_lines(source,'screenplay'):
        kind=names.get(style,'action')
        if re.match(r'^(?:CUT TO|FADE (?:IN|OUT)|DISSOLVE TO|SMASH CUT TO|MATCH CUT TO)[:.]?$',text.strip(),re.I):kind='transition'
        if re.match(r'^I/E\.',text.strip(),re.I):kind='scene_heading'
        out.append({'type':kind,'text':text})
    return out

def role_lines_for(snapshot,n,source):
    raw=((snapshot.get('format_template_values') or {}).get('screenplay') or {})
    rows=(raw.get('scene_elements') or {}).get(str(n))
    try:valid=bool(rows and compose(rows)==source)
    except ValueError:valid=False
    rows=rows if valid else parse(source)
    return [(r['text'],STYLES[r['type']]) for r in rows]
