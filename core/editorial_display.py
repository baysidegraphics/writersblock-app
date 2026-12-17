"""Read-only editorial presentation; never changes report evidence or scoring."""
import re
from core.editorial_scoring import digest,review_packet

def manuscript_locations(state,artifact):
    """Map only an exact matching report to its actual saved manuscript units.

    Historical reports with changed source/organization keep their original
    manuscript paragraph reference. Never infer old chapter boundaries from a
    newer manuscript or guess between duplicated text units.
    """
    if artifact.get('input_signature')!=digest(review_packet(state)):return []
    from core.manuscript_structure import profile,unit_plan,blocks
    spec=profile(state['active_format_id']);writing=blocks(state)
    plan=unit_plan(state)
    if state['active_format_id'] in {'screenplay','stage_play','podcast_script'}:
        plan=sorted(plan,key=lambda row:(row['group_number'],row['unit_number']))
    else:plan=sorted(plan,key=lambda row:row['unit_id'])
    source=str(state.get('current_draft_output') or '')
    order=[int(row['unit_id']) for row in plan if int(row['unit_id']) in writing]
    order+=sorted(set(writing)-set(order))
    if '\n\n'.join(writing[n] for n in order)!=source:return []
    rows={int(row['unit_id']):row for row in plan};cursor=0;result=[]
    for n in order:
        text=writing[n];row=rows.get(n,{})
        number=row.get('unit_number',n) if spec['structured_editor'] else n
        label=spec['unit']+' '+str(number)
        if spec['structured_editor'] and spec['group'] and row.get('group_number'):
            label=spec['group']+' '+str(row['group_number'])+', '+label.lower()
        result.append((cursor,cursor+len(text),label,text))
        cursor+=len(text)+2
    return result

def location_label(ref,locations):
    start=ref.get('start');end=ref.get('end')
    if type(start) is int and type(end) is int:
        first=next((r for r in locations if r[0]<=start<r[1]),None)
        last=next((r for r in locations if r[0]<=end-1<r[1]),None)
        def label(row,position):
            paragraph=1+len(list(re.finditer(r'\n\s*\n',row[3][:position-row[0]])))
            return row[2]+', paragraph '+str(paragraph)
        if first and last:
            return label(first,start) if first==last else label(first,start)+' to '+label(last,end-1)
    # Keep the stored historical reference, stripping technical audit offsets.
    value=str(ref.get('location') or 'Manuscript location unavailable')
    return re.sub(r',?\s*(?:line\s+\d+(?:[–-]\d+)?|characters?\s+\d+(?:[–-]\d+)?)','',value,flags=re.I).strip(' ,')

def unique_texts(*texts):
    """Suppress exact duplicate explanations only; do not paraphrase AI findings."""
    result=[];seen=set()
    for text in texts:
        key=' '.join(str(text).split()).casefold()
        if key and key not in seen:result.append(str(text));seen.add(key)
    return result

def criterion_evidence(row):
    result=[];seen=set()
    for ref in row['evidence']+[r for issue in row['issues'] for r in issue['evidence']]:
        key=(ref.get('start'),ref.get('end'),ref['quote'])
        if key not in seen:result.append(ref);seen.add(key)
    return result

def calculation_details(st,report):
    from core.editorial_scoring import parse
    try:artifact=parse(report)
    except (ValueError,TypeError,KeyError):return
    if not artifact:return
    st.markdown('**Calculation details for the current report**')
    for row in artifact['criteria']:
        deductions=' + '.join(str(i['deduction']) for i in row['issues']) or '0'
        st.caption(row['title']+': max(0, 100 − ('+deductions+')) = '+str(row['score'])+'/100')
    st.caption('Overall: ('+' + '.join(str(row['score']) for row in artifact['criteria'])+') / '+str(len(artifact['criteria']))+' = '+str(artifact['overall'])+'/100')
