"""Poem bodies stay exact in the existing project JSON; no schema or version migration."""
from copy import deepcopy
import hashlib,json
from core.format_services import data,put_data
FMT='poetry'
def values(state):return data(state,FMT)
def poems(state):
    raw=values(state)
    if 'poems' in raw:return deepcopy(raw['poems'])
    # Import a legacy/unstructured author manuscript as ONE exact poem, never split lines.
    text=str(state.get('current_draft_output') or '')
    return [{'id':'poem-1','title':'','text':text,'alignment':'Left'}]
def compose(rows):return '\n\n'.join((str(p.get('title') or '')+'\n' if p.get('title') else '')+str(p.get('text') or '') for p in rows)
def update(state,rows):
    raw=values(state);raw['poems']=deepcopy(rows);put_data(state,FMT,raw)
    state['scene_blocks']={n:(str(p.get('title') or '')+'\n' if p.get('title') else '')+str(p.get('text') or '') for n,p in enumerate(rows,1)}
    state['current_draft_output']=compose(rows)
def exact_signature(state):
    raw=values(state)
    for field in ('stage_unlocked','editorial_approval','poetry_review_signature','review_generated_at'):raw.pop(field,None)
    return hashlib.sha256(json.dumps([raw,state.get('current_draft_output'),state.get('publication_layout') or {}],sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def validate(state,complete=False):
    raw=values(state);errors=[]
    if not str(state.get('project_title') or '').strip():errors.append('Enter a project title.')
    rows=poems(state)
    if not isinstance(rows,list) or any(not isinstance(p,dict) or not isinstance(p.get('text',''),str) for p in rows):return errors+['Poems must be a list of exact text records.']
    ids=[p.get('id') for p in rows]
    if len(ids)!=len(set(ids)):errors.append('Poem identifiers must be unique.')
    if any(p.get('alignment','Left') not in ('Left','Center','Right') for p in rows):errors.append('Choose a supported poem alignment.')
    if complete:
        if not rows or any(not str(p.get('text') or '').strip() for p in rows):errors.append('Complete each poem before editorial acceptance.')
        if raw.get('poetry_style')=='Poetry Collection' and any(not str(p.get('title') or '').strip() for p in rows):errors.append('Give each collection poem a title.')
        if compose(rows)!=state.get('current_draft_output'):errors.append('Poem records and manuscript must match before export.')
    return errors


def is_approved(state):
    from core.format_services import approved_saved
    return approved_saved(state,FMT)
