"""Stage 4 report presentation; existing execution and approval services are retained."""
import re
from html import escape
from .state import values,exact_signature
from .review import ready,run,report

def status(state,readonly=False):
    if readonly:return 'Sample Preview — Not Validated'
    value=state.get('project_integrity_status') or ''
    if value=='Running':return 'Running'
    if value=='Outdated':return 'Outdated'
    if value in ('FAILED','FAIL','WARNINGS'):return 'FAIL'
    if not str(state.get('project_integrity_report') or '').strip():return 'Not Run'
    return 'PASS' if ready(state) else 'Outdated'

def findings(text):
    # Status belongs in the single status row, never repeated inside findings.
    return '\n'.join(line for line in str(text or '').splitlines()
        if not re.match(r'^\s*(?:OVERALL STATUS|INTEGRITY STATUS|PROJECT INTEGRITY (?:REVIEW|STATUS))\s*:',line,re.I)).strip()

def guidance(state):
    lines=report(state).splitlines()[3:]
    lines=[re.sub(r'^(\d+) nonblank lines; blank stanza lines and indentation retained; alignment: (.+)\.$',r'\1 lines; \2 alignment.',line) for line in lines]
    return '\n'.join(lines).strip()

def readable(st,text,kind):
    st.html('<div class="wbs-poetry-integrity-'+kind+'" style="background:#E3DACA;color:#000000;white-space:pre-wrap;line-height:1.5;padding:0;margin:6px 0">'+escape(text)+'</div>')

def notice(st,text):
    st.html('<div class="wbs-poetry-integrity-notice" style="background:#D9EAF7;color:#000000;padding:7px 10px;margin:0;line-height:1.35">'+escape(text)+'</div>')

def render(context):
    st=context['st'];state=st.session_state
    from core.saved_scene_state import saved_snapshot_for_session
    readonly=bool(state.get('_reference_story_preview'))
    current=exact_signature(state)==exact_signature(saved_snapshot_for_session(state))
    with st.container(key='wbs_poetry_integrity_section'):
        st.subheader('Project Integrity / Final Review')
        row=st.empty();row.markdown('**Integrity Status: '+status(state,readonly)+'**')
        stamp=values(state).get('review_generated_at')
        if stamp and not readonly:st.markdown('Report generated: '+str(stamp))
        if readonly:notice(st,'Execution is unavailable in this read-only sample.')
        elif not current:notice(st,'Save manuscript corrections, then rerun Integrity before approval.')
        elif status(state)=='Outdated':notice(st,'This report is outdated. Rerun Integrity before editorial approval.')
        if st.button('Run Project Integrity Report',key='poetry_integrity',disabled=readonly or not current):
            state['project_integrity_status']='Running';row.markdown('**Integrity Status: Running**')
            try:
                with st.spinner('Running Project Integrity Review...'):run(context)
            except Exception:
                state['project_integrity_status']='FAILED'
                row.markdown('**Integrity Status: FAIL**')
                notice(st,'Integrity could not complete. Approval remains blocked; retry the report.')
            else:st.rerun()
        if not readonly and state.get('project_integrity_report'):
            text=findings(state['project_integrity_report'])
            if text:st.markdown(context['render_project_integrity_report_html'](text),unsafe_allow_html=True)
        with st.expander('Poetry Form Guidance',expanded=False):
            text=guidance(state)
            if text:readable(st,text,'guidance')
