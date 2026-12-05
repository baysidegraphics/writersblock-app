"""Screenplay blueprint/element records in existing format JSON; stable scene IDs."""
from copy import deepcopy
from core.structure_ui import widget_key
from core.manuscript_structure import unit_plan,canonical_plan,values,blocks,KEY
from .scenes import ordered_text
FIELDS=('interior','location','time','characters','action','purpose','key_dialogue','outcome','pages','act','sequence')

def put(s,raw):s['format_template_values']={**(s.get('format_template_values') or {}),'screenplay':raw}
def key(s,name):return widget_key(s,'screenplay_'+name)
def plan_key(s):return widget_key(s,'working_plan')
def buffers_key(s):return widget_key(s,'text_buffers')
def selected_key(s):return key(s,'selected_scene')
def text_key(s,n):return widget_key(s,'text_'+str(n))
def get_card(s,n):
    raw=values(s);card=deepcopy((raw.get('scene_blueprints') or {}).get(str(n)) or {})
    return {**dict(interior='INT.',location='',time='DAY',characters='',action='',purpose='',key_dialogue='',outcome='',pages=1.0,act='',sequence=''),**card}
def heading(card):return str(card.get('interior') or 'INT.')+' '+str(card.get('location') or 'UNTITLED LOCATION')+' - '+str(card.get('time') or 'DAY')
def set_card(s,n,card):
    raw=values(s);cards=deepcopy(raw.get('scene_blueprints') or {});cards[str(n)]=deepcopy(card);raw['scene_blueprints']=cards;put(s,raw)
def capture(s):
    buf=deepcopy(s.get(buffers_key(s)) or {})
    for row in s.get(plan_key(s)) or []:
        n=row['unit_id'];k=text_key(s,n)
        if k in s:buf[n]=str(s[k])
        card=get_card(s,n);changed=False
        for name in FIELDS:
            k=key(s,'card_'+str(n)+'_'+name)
            if k in s and card[name]!=s[k]:card[name]=s[k];changed=True
        if changed:set_card(s,n,card)
    s[buffers_key(s)]=buf

def store_plan(s,rows):
    rows=deepcopy(rows)
    for position,row in enumerate(rows,1):row['group_number']=1;row['group_title']='';row['unit_number']=position
    plan=canonical_plan(s,rows);s[plan_key(s)]=plan
    raw=values(s);old=raw.get(KEY) or {};raw[KEY]={**old,'format_id':'screenplay','version':1,'units':plan}
    if raw[KEY]!=old:raw.pop('structure_editorial_approval',None)
    put(s,raw)
    if blocks(s):s['current_draft_output']=ordered_text(s,blocks(s),plan)
    return plan

def initialize(s):
    if plan_key(s) not in s:
        rows=unit_plan(s)
        if not rows:
            rows=[dict(unit_id=1,group_number=1,group_title='',unit_number=1,title='Scene 1',detail='')]
            source=str(s.get('current_draft_output') or '')
            if source and not blocks(s):s['scene_blocks']={1:source}
        s[plan_key(s)]=rows
        raw=values(s);cards=deepcopy(raw.get('scene_blueprints') or {});legacy=deepcopy(raw.get(KEY))
        groups={r['group_number'] for r in rows}
        if legacy and 'legacy_screenplay_organization' not in raw:raw['legacy_screenplay_organization']=legacy
        if 'use_acts_sequences' not in raw:raw['use_acts_sequences']=len(groups)>1 or any(r.get('group_title') for r in rows)
        for r in rows:
            if str(r['unit_id']) not in cards:
                card=get_card(s,r['unit_id']);card['purpose']=r.get('detail') or ''
                import re
                source=blocks(s).get(r['unit_id'],'').split('\n',1)[0].strip()
                match=re.match(r'^(INT\./EXT\.|I/E\.|INT\.|EXT\.)\s+(.+?)(?:\s+[-–—]\s+(.+))?$',source,re.I)
                if match:card.update(interior=match[1].upper(),location=match[2],time=match[3] or '')
                if raw['use_acts_sequences']:card['act']=r.get('group_title') or 'Act '+str(r['group_number'])
                cards[str(r['unit_id'])]=card
        raw['scene_blueprints']=cards;put(s,raw)
    capture(s)
    return canonical_plan(s,s[plan_key(s)])

def add(s):
    capture(s);rows=deepcopy(s[plan_key(s)]);n=max([r['unit_id'] for r in rows]+list(blocks(s))+list(map(int,(values(s).get('removed_scenes') or {}).keys()))+[0])+1
    rows.append(dict(unit_id=n,group_number=1,group_title='',unit_number=len(rows)+1,title='Scene '+str(len(rows)+1),detail=''))
    store_plan(s,rows);s[selected_key(s)]=n

def move(s,n,delta):
    capture(s);rows=deepcopy(s[plan_key(s)]);i=next(i for i,r in enumerate(rows) if r['unit_id']==n);j=i+delta
    if 0<=j<len(rows):rows[i],rows[j]=rows[j],rows[i];store_plan(s,rows)

def remove(s,n):
    capture(s);rows=deepcopy(s[plan_key(s)]);i=next(i for i,r in enumerate(rows) if r['unit_id']==n)
    if len(rows)==1:return
    raw=values(s);archive=deepcopy(raw.get('removed_scenes') or {})
    archive[str(n)]={'organization':rows[i],'blueprint':get_card(s,n),'text':str((s.get(buffers_key(s)) or {}).get(n,blocks(s).get(n,''))),'elements':deepcopy((raw.get('scene_elements') or {}).get(str(n)) or [])}
    raw['removed_scenes']=archive
    for name in ('scene_blueprints','scene_elements'):
        mapping=deepcopy(raw.get(name) or {});mapping.pop(str(n),None);raw[name]=mapping
    put(s,raw)
    writing=blocks(s);writing.pop(n,None);s['scene_blocks']=writing
    buf=deepcopy(s.get(buffers_key(s)) or {});buf.pop(n,None);s[buffers_key(s)]=buf
    s.pop(text_key(s,n),None)
    rows.pop(i);store_plan(s,rows);s['current_draft_output']=ordered_text(s,writing,rows)
    s[selected_key(s)]=rows[min(i,len(rows)-1)]['unit_id']
    for k in ('project_integrity_report','project_integrity_status','project_integrity_source_signature'):s.pop(k,None)

def elements(s,n,text):
    from .formatting import parse,compose
    saved=(values(s).get('scene_elements') or {}).get(str(n))
    return deepcopy(saved) if saved and compose(saved)==text else parse(text)
def set_elements(s,n,rows):
    from .formatting import validate,compose
    validate(rows);raw=values(s);mapping=deepcopy(raw.get('scene_elements') or {});mapping[str(n)]=deepcopy(rows);raw['scene_elements']=mapping;put(s,raw)
    text=compose(rows);s[text_key(s,n)]=text;buf=deepcopy(s.get(buffers_key(s)) or {});buf[n]=text;s[buffers_key(s)]=buf
