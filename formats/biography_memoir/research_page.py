"""Biography-only auxiliary research view over the existing project-snapshot lists.

No database access, citation generation or workflow-stage changes belong here.
"""
from copy import deepcopy
from html import escape
from core.format_services import data,put_data,key,coach
from . import FORMAT_ID


SECTIONS=(
    ('sources','Research Sources','Source Record','SRC',
     'Document the origin of facts, quotations, photographs, letters and other research material.',(
        ('source_id','Source ID','text',()),
        ('kind','Source type / kind','select',('','Book','Article','Archive','Letter / Personal document','Website','Interview','Other')),
        ('title','Source title','text',()),
        ('creator','Author / Creator','text',()),
        ('publication_date','Publication / Record date','text',()),
        ('locator','Document location / URL / page numbers','area',()),
        ('reliability_notes','Reliability & research notes','area',()),
     )),
    ('timeline','Factual Timeline & Historical Context','Timeline Event','EVT',
     'Track key events chronologically and connect each event to documented evidence.',(
        ('event_id','Event ID','text',()),
        ('date','Date / Period','text',()),
        ('event','Event / Milestone','area',()),
        ('historical_context','Historical context','area',()),
        ('source_ids','Linked Source IDs','text',()),
        ('fact_status','Factual status','select',('needs verification','verified','recollection','disputed')),
        ('notes',"Author's notes",'area',()),
     )),
    ('interviews','Interviews & Recorded Permissions','Interview Record','INT',
     'Record interview evidence separately from consent and private editorial notes.',(
        ('interview_id','Interview ID','text',()),
        ('interview_date','Interview date','text',()),
        ('interviewee','Interviewee / Contributor','text',()),
        ('questions','Questions & topics discussed','area',()),
        ('notes','Interview / research notes — private','area',()),
        ('quoted_excerpt','Approved quotation / excerpt','area',()),
        ('consent','Permission / consent status','select',('','Not confirmed','Granted','Limited permission','Permission refused')),
        ('source_id','Linked Source ID','text',()),
     )),
    ('fact_checks','Claim-by-Claim Fact Checks','Fact-Check Record','CLM',
     'Maintain the existing claim, source and verification records here. Stage 4 reports on the saved records without editing them.',(
        ('claim_id','Claim ID','text',()),
        ('claim','Claim to check','area',()),
        ('source_ids','Linked Source IDs','text',()),
        ('status','Fact-check status','select',('needs verification','verified','recollection','disputed')),
        ('notes','Verification / uncertainty notes','area',()),
     )),
)
CONSENT_LABELS={'':'Not specified','Granted':'Written permission granted'}
FIELD_ROWS={
    'sources':(('source_id','kind'),('title',),('creator','publication_date'),('locator',),('reliability_notes',)),
    'timeline':(('event_id','date'),('event',),('historical_context',),('source_ids','fact_status'),('notes',)),
    'interviews':(('interview_id','interview_date'),('interviewee',),('questions',),('notes',),('quoted_excerpt',),('consent','source_id')),
    'fact_checks':(('claim_id','status'),('claim',),('source_ids',),('notes',)),
}
DATE_GUIDANCE='Use a year, YYYY-MM-DD, unknown or approximate. Explain uncertainty in the relevant notes.'
FIELD_HELP={
    ('sources','source_id'):'Keep an existing Source ID unchanged when other records refer to it.',
    ('sources','publication_date'):DATE_GUIDANCE,
    ('timeline','date'):DATE_GUIDANCE,
    ('timeline','source_ids'):'Enter the matching Source IDs separated by commas.',
    ('interviews','interview_date'):DATE_GUIDANCE,
    ('interviews','source_id'):'Enter the matching source or transcript ID. Separate multiple IDs with commas.',
    ('interviews','notes'):'Confidential research notes. These are excluded from publication exports.',
    ('interviews','questions'):'Private interview questions and topics. These are excluded from publication exports.',
    ('interviews','consent'):'Confidential permission record; excluded from publication exports. Approved excerpts require recorded granted permission.',
}


def navigation_key(context,destination):
    if destination not in {'open','back'}:raise ValueError('Unknown research navigation')
    return key(context,FORMAT_ID,'research_'+destination)


def current_view(context):
    state=context['st'].session_state
    if state.get('active_format_id')!=FORMAT_ID:raise ValueError('Biography research is format-specific')
    return context.get('_wbs_biography_research_view',state.get(key(context,FORMAT_ID,'research_view'),'development'))


def navigate(context,destination):
    if destination not in {'development','research'}:raise ValueError('Unknown Biography subpage')
    current_view(context)  # Refuse cross-format use.
    inspection=context.get('_wbs_biography_research_navigate')
    if inspection:return inspection(destination)
    st=context['st']
    st.session_state[key(context,FORMAT_ID,'research_view')]=destination
    st.rerun()


def next_identifier(rows,field,prefix):
    used={str(row.get(field) or '') for row in rows if isinstance(row,dict)}
    number=1
    while f'{prefix}-{number:03}' in used:number+=1
    return f'{prefix}-{number:03}'


def add_record(context,name):
    """Append only; preserve all existing IDs, unknown fields and record order."""
    spec=next(section for section in SECTIONS if section[0]==name)
    values=data(context['st'].session_state,FORMAT_ID)
    rows=values.get(name,[])
    if not isinstance(rows,list) or any(not isinstance(row,dict) for row in rows):
        raise ValueError('The saved research list is invalid; its value has been preserved.')
    rows=deepcopy(rows)
    identifier=spec[5][0][0]
    rows.append({identifier:next_identifier(rows,identifier,spec[3])})
    values[name]=rows
    put_data(context['st'].session_state,FORMAT_ID,values)


def _field(context,name,index,row,field):
    st=context['st'];name_key,label,kind,options=field
    value=row.get(name_key,'')
    widget=key(context,FORMAT_ID,f'research_{name}_{index}_{name_key}')
    help_text=FIELD_HELP.get((name,name_key))
    # Preserve non-text legacy values verbatim until the author explicitly edits.
    text='' if value is None else ', '.join(map(str,value)) if isinstance(value,list) else str(value)
    if kind=='select':
        choices=list(options)
        if text not in choices:choices.append(text)
        edited=st.selectbox(label,choices,index=choices.index(text),key=widget,
            help=help_text,
            format_func=lambda item:CONSENT_LABELS.get(item,item) if name_key=='consent' else item or 'Not specified')
    elif kind=='area':edited=st.text_area(label,value=text,key=widget,height=100,help=help_text)
    else:edited=st.text_input(label,value=text,key=widget,help=help_text)
    if edited!=text:row[name_key]=edited
    # Do not populate missing keys/defaults just by inspecting a saved record.


def _section(context,number,spec):
    st=context['st'];name,title,record_label,prefix,description,fields=spec
    values=data(st.session_state,FORMAT_ID);rows=values.get(name,[])
    from core.concept_sections import render_setup_note
    with st.container(key='wbs_bio_research_section_'+name,border=True,gap='small'):
        render_setup_note(st,description,title=f'{number}. {title}')
        if not isinstance(rows,list) or any(not isinstance(row,dict) for row in rows):
            st.warning('These saved records have an invalid structure. Their original value was preserved; editing is unavailable.')
            return False
        edited=deepcopy(rows)
        for index,row in enumerate(edited):
            with st.container(key=f'wbs_bio_research_record_{name}_{index}',border=True,gap='small'):
                st.markdown('<div class="wbs-bio-record-title">'+escape(f'{record_label} {index+1:02}')+'</div>',unsafe_allow_html=True)
                by_name={field[0]:field for field in fields}
                for names in FIELD_ROWS[name]:
                    group=[by_name[field_name] for field_name in names]
                    if len(group)==2:
                        for column,field in zip(st.columns(2,gap='medium'),group):
                            with column:_field(context,name,index,row,field)
                    else:
                        for field in group:_field(context,name,index,row,field)
        if edited!=rows:
            # Re-read to preserve any other in-memory format fields.
            values=data(st.session_state,FORMAT_ID);values[name]=edited
            put_data(st.session_state,FORMAT_ID,values)
        with st.container(key='wbs_bio_research_add_'+name,border=False,gap=None):
            clicked=st.button('+ Add '+record_label,key=key(context,FORMAT_ID,'research_add_'+name),use_container_width=True)
            if not rows:
                st.markdown('<div class="wbs-bio-research-empty">No records supplied yet.</div>',unsafe_allow_html=True)
    return clicked


def render(context):
    st=context['st'];current_view(context)
    st.markdown(CSS,unsafe_allow_html=True)
    main,quill=st.columns([2.65,1.15],gap='large')
    pending=[]
    with main:
        st.markdown('<span class="wbs-concept-form-anchor wbs-biography-research-page"></span>',unsafe_allow_html=True)
        st.markdown('<div class="wbs-bio-research-heading-group"><div class="wbs-bio-research-hero"><div class="wbs-bio-research-heading" role="heading" aria-level="1">Research &amp; References</div></div><div class="wbs-bio-research-information">Your entries stay with this working project when you return. Select SAVE below to save them to the current revision.</div></div>',unsafe_allow_html=True)
        for number,spec in enumerate(SECTIONS,1):
            if _section(context,number,spec):pending.append(spec[0])
        st.markdown('<div class="wbs-bio-research-privacy-note"><p>Maintain your research sources, historical events and interview records here for reference throughout your biography.</p><p>Research references may be included in a dedicated section of the final manuscript when that feature is available.</p><p>Private interview notes and permission records remain confidential and must not be included in published manuscripts.</p></div>',unsafe_allow_html=True)
        back=st.button('Return to Biography Development',key=navigation_key(context,'back'),use_container_width=True)
    with quill:
        st.markdown('<div class="wbs-writer-quill-sticky-anchor"></div>',unsafe_allow_html=True)
        coach(context)
    # Collect every visible record before rerunning for add or navigation.
    for name in pending:add_record(context,name)
    if back:navigate(context,'development')
    if pending:st.rerun()


CSS='''<style>
body .wbs-bio-research-hero.wbs-bio-research-hero.wbs-bio-research-hero.wbs-bio-research-hero.wbs-bio-research-hero {
 background:#1B3658!important;color:white!important;border-radius:8px;padding:.55rem .7rem;
}
body .wbs-bio-research-hero.wbs-bio-research-hero.wbs-bio-research-hero.wbs-bio-research-hero.wbs-bio-research-hero * {color:white!important;-webkit-text-fill-color:white!important;}
body .wbs-bio-research-heading.wbs-bio-research-heading {font-size:1.2rem;font-weight:700;line-height:1.3;margin:0;}
body .wbs-bio-research-information.wbs-bio-research-information {
 background:#D9EAF7!important;color:#000!important;-webkit-text-fill-color:#000!important;
 padding:.7rem 1rem;border-radius:6px;line-height:1.5;font-weight:400;height:auto;
}
body .wbs-bio-record-title.wbs-bio-record-title {color:#142840!important;font-weight:700;border-bottom:1px solid #C7B8A8;padding-bottom:.5rem;}
body .wbs-bio-research-copy.wbs-bio-research-copy {color:#000!important;font-weight:400;line-height:1.5;}
body .wbs-bio-research-information p {margin:.55rem 0 0!important;font-weight:400!important;}
body [class*="st-key-wbs_bio_research_add_"] {width:max-content!important;max-width:100%!important;}
/* Override the original Concept column gap on the Add container itself. */
body [class*="st-key-wbs_bio_research_add_"][class*="st-key-wbs_bio_research_add_"][class*="st-key-wbs_bio_research_add_"][class*="st-key-wbs_bio_research_add_"][class*="st-key-wbs_bio_research_add_"],
body [class*="st-key-wbs_bio_research_add_"][class*="st-key-wbs_bio_research_add_"][class*="st-key-wbs_bio_research_add_"][class*="st-key-wbs_bio_research_add_"][class*="st-key-wbs_bio_research_add_"] [data-testid="stVerticalBlock"] {gap:0!important;row-gap:0!important;}
body [class*="st-key-wbs_bio_research_add_"][class*="st-key-wbs_bio_research_add_"][class*="st-key-wbs_bio_research_add_"][class*="st-key-wbs_bio_research_add_"][class*="st-key-wbs_bio_research_add_"] > [data-testid="stElementContainer"] {margin-block:0!important;padding-block:0!important;}
body [class*="st-key-wbs_bio_research_add_"] button {border-radius:6px 6px 0 0!important;}
body .wbs-bio-research-empty.wbs-bio-research-empty {
 background:#F2E8A3!important;color:#000!important;-webkit-text-fill-color:#000!important;
 font-weight:400;padding:.4rem .7rem;line-height:1.35;margin:0;box-sizing:border-box;width:100%;border-radius:0 0 6px 6px;
}
body [class*="st-key-wbs_bio_research_section_" ] {background:#E3DACA!important;}
body [class*="st-key-wbs_bio_research_record_" ] {background:#ECE4D7!important;}
body .wbs-bio-research-privacy-note.wbs-bio-research-privacy-note {
 background:#F2E8A3!important;color:#000000!important;-webkit-text-fill-color:#000000!important;
 width:92%;max-width:100%;margin-inline:auto;padding:.7rem 1rem;border-radius:6px;
 box-sizing:border-box;text-align:center!important;font-weight:400;line-height:1.5;height:auto;
}
body .wbs-bio-research-privacy-note.wbs-bio-research-privacy-note p {
 color:#000000!important;-webkit-text-fill-color:#000000!important;text-align:center!important;
 font-weight:400!important;margin:0 0 .55rem!important;
}
body .wbs-bio-research-privacy-note.wbs-bio-research-privacy-note p:last-child {margin-bottom:0!important;}
</style>'''

CSS += """<style>
body .wbs-bio-research-heading-group {display:flex;flex-direction:column;gap:0;border-radius:8px;overflow:hidden;}
body .wbs-bio-research-heading-group .wbs-bio-research-hero {border-radius:8px 8px 0 0!important;}
body .wbs-bio-research-heading-group .wbs-bio-research-information {border-radius:0 0 6px 6px!important;margin:0!important;}
</style>"""
