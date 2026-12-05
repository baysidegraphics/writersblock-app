"""Theatre elements with exact source preservation and existing publication roles."""
import re
TYPES=('scene_heading','stage_direction','character','dialogue','parenthetical','entrance_exit','lighting','sound','prop','transition')
STYLES={'scene_heading':'WBS Scene Heading','stage_direction':'WBS Direction','character':'WBS Speaker','dialogue':'WBS Dialogue','parenthetical':'WBS Direction','entrance_exit':'WBS Direction','lighting':'WBS Cue','sound':'WBS Cue','prop':'WBS Cue','transition':'WBS Direction'}
def validate(rows):
    if not isinstance(rows,list) or not rows or any(not isinstance(r,dict) or r.get('type') not in TYPES or not isinstance(r.get('text'),str) for r in rows):raise ValueError('Invalid theatre element record.')
def compose(rows):validate(rows);return '\n'.join(r['text'] for r in rows)
def parse(source):
    out=[];prior=''
    for line in str(source).split('\n'):
        t=line.strip();kind='dialogue'
        if not t:kind='stage_direction'
        elif re.match(r'^(ACT|SCENE)\s+\w+',t,re.I):kind='scene_heading'
        elif re.match(r'^\[?(LIGHT|LIGHTING|LX)\b',t,re.I):kind='lighting'
        elif re.match(r'^\[?(SOUND|SFX|MUSIC)\b',t,re.I):kind='sound'
        elif re.match(r'^\[?PROP[S]?\b',t,re.I):kind='prop'
        elif re.match(r'^\[?(ENTER|EXIT|EXEUNT)\b',t,re.I):kind='entrance_exit'
        elif t.startswith('('):kind='parenthetical'
        elif t.startswith('['):kind='stage_direction'
        elif t.isupper() and len(t.split())<=6 and not re.search(r'[.!?]$',t):kind='character'
        out.append({'type':kind,'text':line});prior=kind
    return out or [{'type':'stage_direction','text':''}]
def role_lines_for(snapshot,n,source):
    raw=(snapshot.get('format_template_values') or {}).get('stage_play') or {};rows=(raw.get('scene_elements') or {}).get(str(n))
    try:valid=bool(rows and compose(rows)==source)
    except ValueError:valid=False
    rows=rows if valid else parse(source)
    return [(r['text'],STYLES[r['type']]) for r in rows]
