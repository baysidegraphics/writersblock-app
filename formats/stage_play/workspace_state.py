"""Theatre Script blueprint/element records in existing format JSON; stable scene IDs."""
from copy import deepcopy
from core.structure_ui import widget_key
from core.manuscript_structure import unit_plan,canonical_plan,values,blocks,KEY
from .scenes import ordered_text
FIELDS=('location','characters','action','purpose','entrances','key_dialogue','directions','technical','outcome')

def put(s,raw):s['format_template_values']={**(s.get('format_template_values') or {}),'stage_play':raw}
def key(s,name):return widget_key(s,'stage_play_'+name)
def plan_key(s):return widget_key(s,'working_plan')
def buffers_key(s):return widget_key(s,'text_buffers')
def selected_key(s):return key(s,'selected_scene')
def text_key(s,n):return widget_key(s,'text_'+str(n))
def get_card(s,n):
    raw=values(s);card=deepcopy((raw.get('scene_blueprints') or {}).get(str(n)) or {})
    return {**dict(location='',characters='',action='',purpose='',entrances='',key_dialogue='',directions='',technical='',outcome=''),**card}

def heading(card):return str(card.get('location') or 'Untitled Scene')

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
    groups=[];counts={}
    for row in rows:
        old=row['group_number']
        if old not in groups:groups.append(old)
        group=groups.index(old)+1;counts[group]=counts.get(group,0)+1
        row['group_number']=group;row['unit_number']=counts[group]
    plan=canonical_plan(s,rows);s[plan_key(s)]=plan
    raw=values(s);old=raw.get(KEY) or {};raw[KEY]={**old,'format_id':'stage_play','version':1,'units':plan}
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
        if legacy and 'legacy_theatre_organization' not in raw:raw['legacy_theatre_organization']=legacy
        for r in rows:
            if str(r['unit_id']) not in cards:
                card=get_card(s,r['unit_id']);card['purpose']=r.get('detail') or '';card['location']=r.get('title') or '';cards[str(r['unit_id'])]=card
        raw['scene_blueprints']=cards;put(s,raw)
    capture(s)
    return canonical_plan(s,s[plan_key(s)])

def add(s,new_act=False):
    capture(s);rows=deepcopy(s[plan_key(s)]);n=max([r['unit_id'] for r in rows]+list(blocks(s))+list(map(int,(values(s).get('removed_scenes') or {}).keys()))+[0])+1
    current=next((r for r in rows if r['unit_id']==s.get(selected_key(s))),rows[0]);group=max(r['group_number'] for r in rows)+1 if new_act else current['group_number']
    row=dict(unit_id=n,group_number=group,group_title='',unit_number=999,title='Scene',detail='')
    rows.append(row);rows.sort(key=lambda r:(r['group_number'],r['unit_number']))
    store_plan(s,rows);s[selected_key(s)]=n;s[key(s,'selected_act')]=group


def move_act(s,group,delta):
    capture(s);rows=deepcopy(s[plan_key(s)]);groups=sorted({r['group_number'] for r in rows});i=groups.index(group);j=i+delta
    if not 0<=j<len(groups):return
    other=groups[j]
    for r in rows:
        if r['group_number']==group:r['group_number']=other
        elif r['group_number']==other:r['group_number']=group
    rows.sort(key=lambda r:(r['group_number'],r['unit_number']));store_plan(s,rows);s[key(s,'selected_act')]=other


def remove_act(s,group):
    rows=s[plan_key(s)]
    if len({r['group_number'] for r in rows})==1:return
    for n in [r['unit_id'] for r in rows if r['group_number']==group]:remove(s,n)
    current=s[plan_key(s)];s[selected_key(s)]=current[0]['unit_id'];s[key(s,'selected_act')]=current[0]['group_number']


def move(s,n,delta):
    capture(s);rows=deepcopy(s[plan_key(s)]);group=next(r['group_number'] for r in rows if r['unit_id']==n)
    members=[i for i,r in enumerate(rows) if r['group_number']==group];i=next(i for i in members if rows[i]['unit_id']==n);j=members.index(i)+delta
    if 0<=j<len(members):rows[i],rows[members[j]]=rows[members[j]],rows[i];store_plan(s,rows)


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
