"""Work-type planning within the existing Novel / Prose / Novella format."""
from copy import deepcopy
FORMAT='novel_prose_novella'
TYPES={
 'Novel':dict(words='70,000–100,000 words',chapters='20–40 chapters',chapter_length='2,000–5,000 words per chapter',plot='Allow sustained character arcs and layered conflict; develop supporting subplots only when they serve the central story.',pacing='Balance escalation, discoveries and reflective scenes across a longer arc.',organization='Chapters may contain multiple scenes and beats; vary chapter lengths to support turning points.',editorial='Assess long-form continuity, subplot payoff, character development and sustained pacing.'),
 'Novella':dict(words='20,000–40,000 words',chapters='8–16 chapters',chapter_length='1,500–3,000 words per chapter',plot='Favor a focused central conflict and a small number of supporting threads; preserve every author-approved subplot.',pacing='Prefer concentrated escalation and economical transitions while retaining necessary character development.',organization='Use compact chapters or longer continuous sections; scenes and beats should serve the main arc.',editorial='Assess concentration, economy, emotional completeness and resolution without demanding novel-scale complexity.'),
 'Other Prose Fiction':dict(words='Author-defined; no universal word-count range',chapters='Author-defined; chapters are optional where the work calls for continuous prose',chapter_length='Variable; match the chosen narrative form',plot='Follow the author-defined prose form; use only the complexity and subplots appropriate to its intent.',pacing='Evaluate rhythm against the stated form and purpose rather than novel or novella conventions.',organization='Use chapters, scenes and beats flexibly within the existing chapter editor; no sections are created or removed automatically.',editorial='Assess the stated form, voice, coherence and completeness without imposing novel or novella expectations.')}


def settings(state):
    raw=((state.get('format_template_values') or {}).get(FORMAT) or {})
    legacy='Novella' if str(raw.get('book_scale') or '').lower().startswith('novella') else 'Novel'
    kind=raw.get('work_type',legacy)
    if kind not in TYPES:kind='Novel'
    return kind,raw


def guidance(state):
    if state.get('active_format_id')!=FORMAT:return ''
    kind,raw=settings(state);p=TYPES[kind]
    lines=['Work Type: '+kind,'Recommendations only: '+p['words']+'; '+p['chapters']+'; '+p['chapter_length']+'.']
    for key,label in [('author_word_target','Author manuscript word target'),('author_chapter_target','Author planned chapters'),('author_chapter_words','Author preferred chapter length')]:
        if raw.get(key):lines.append(label+': '+str(raw[key]))
    if raw.get('length_range'):lines.append('Selected manuscript range: '+str(raw['length_range']))
    lines += [p['plot'],p['pacing'],p['organization'],p['editorial'], 'Author targets override recommendations. Shorter or longer manuscripts are valid. Never fail integrity solely for length, chapter count or number of subplots. Preserve saved chapters, approved Plot A/B/C and writing; offer changes as proposals only.']
    return '\n'.join(lines)


def controls(context):
    st=context['st'];state=st.session_state;kind,old=settings(state)
    from core.structure_ui import widget_key
    raw=deepcopy(old)
    st.subheader('Novel / Novella Development Setup')
    # Retain historical planning metadata without a duplicate format selector.
    raw.setdefault('work_type',kind)
    ranges=['Author-defined / Unspecified','Under 20,000 words','20,000–40,000 words','40,000–65,000 words','65,000–100,000 words','100,000+ words','Custom Word Count']
    chosen=raw.get('length_range','Custom Word Count' if raw.get('author_word_target') else ranges[0])
    raw['length_range']=st.selectbox('Target Manuscript Length',ranges,index=ranges.index(chosen) if chosen in ranges else 0,key=widget_key(state,'length_range'))
    if raw['length_range']=='Custom Word Count':
        entered=st.text_input('Custom Word Count',value=str(raw.get('author_word_target') or ''),key=widget_key(state,'custom_word_count'),help='Enter any positive whole number. No novel or novella length limit is enforced.')
        if entered.strip().isdigit() and int(entered)>0:raw['author_word_target']=int(entered)
        elif entered.strip():st.warning('Enter a positive whole-number word target.')
    prefs=deepcopy(raw.get('structure_preferences') or {})
    chapter_default=int(raw.get('author_chapter_target',prefs.get('group_target',0)) or 0)
    with st.expander('Chapter & Scene Planning — Optional',expanded=False):
        chapter_count=st.number_input('Preferred Chapter Count',min_value=0,value=chapter_default,step=1,key=widget_key(state,'author_chapter_target'),help='Optional planning target. Zero means unspecified; no chapters are created or removed.')
        raw['author_chapter_target']=chapter_count
        if chapter_count!=chapter_default:prefs['group_target']=chapter_count
        raw['author_chapter_words']=st.number_input('Preferred Words Per Chapter',min_value=0,value=int(raw.get('author_chapter_words') or 0),step=1,key=widget_key(state,'author_chapter_words'),help='A preference, not a mandatory chapter length. Zero means unspecified.')
        prefs['unit_target']=st.number_input('Planned Number of Scenes',min_value=0,value=int(prefs.get('unit_target') or 0),step=1,key=widget_key(state,'unit_target'),help='Planning only. Does not create, renumber or rewrite saved scenes; zero means unspecified.')
    raw['structure_preferences']=prefs
    raw['book_scale']=('Custom: '+str(raw.get('author_word_target') or 'unspecified')+' words') if raw['length_range']=='Custom Word Count' else raw['length_range']
    update(state,raw)


def chapter_word_target(state):
    kind,raw=settings(state)
    return int(raw.get('author_chapter_words') or {'Novel':3000,'Novella':2000,'Other Prose Fiction':1500}[kind])


def update(state,raw):
    previous_kind,old=settings(state)
    changed=raw.get('work_type',previous_kind)!=previous_kind or raw.get('length_range')!=old.get('length_range') or any(int(raw.get(k) or 0)!=int(old.get(k) or 0) for k in ('author_word_target','author_chapter_target','author_chapter_words'))
    state['format_template_values']={**(state.get('format_template_values') or {}),FORMAT:deepcopy(raw)}
    if changed and state.get('project_integrity_report'):
        # Retain the old report, but do not approve a new work-type intent with it.
        state['project_integrity_source_signature']=''
        state['project_integrity_status']='STALE'
