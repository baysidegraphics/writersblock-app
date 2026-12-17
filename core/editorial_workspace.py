"""Universal Stage 4 reporting page, using existing format-owned approval gates."""
import base64
from html import escape
from pathlib import Path
from core.editorial_profiles import profile,PROFILES
from core.editorial_scoring import parse,HISTORY,THRESHOLD

METHODOLOGY_NOTE='WBS methodology: each criterion starts at 100; critical −40, major −15, minor −5, minimum 0. Equal criterion weights. Green ≥80. Critical findings block approval even when the overall score is green.'
EVIDENCE_NOTE='Scores are evidence-anchored AI editorial judgments using WBS deductions. Exact quotes and arithmetic are checked in code; factual truth and literary quality still require human review.'

def approval_note(st,text='Approval requires a current, saved satisfactory report.'):
    st.markdown('<p class="wbs-editorial-approval-note">'+escape(text)+'</p>',unsafe_allow_html=True)

def score_bar(st,title,score,*,overall=False):
    color='#16A34A' if score>=THRESHOLD else '#DC2626'
    st.markdown('<div class="wbs-editorial-score" data-overall="'+str(overall).lower()+'"><div class="wbs-editorial-score-heading"><p class="wbs-editorial-score-title">'+escape(title)+'</p><p class="wbs-editorial-score-value">'+str(score)+'/100</p></div>'
      '<div role="meter" aria-label="'+escape(title,quote=True)+'" aria-valuemin="0" aria-valuemax="100" aria-valuenow="'+str(score)+'" '
      'style="height:10px;background:#34383D;border-radius:3px;margin:8px 0 16px">'
      '<div style="height:100%;width:'+str(score)+'%;background:'+color+';border-radius:3px"></div></div></div>',unsafe_allow_html=True)

def response(st,heading,texts):
    content=''.join('<p class="wbs-editorial-response-text">'+escape(text).replace('\n','<br>')+'</p>' for text in texts)
    st.markdown('<div class="wbs-editorial-response"><p class="wbs-editorial-response-heading"><strong>'+escape(heading)+'</strong></p>'+content+'</div>',unsafe_allow_html=True)

def evidence(st,refs,locations=()):
    from core.editorial_display import location_label
    for ref in refs:
        # Plain text, with original line breaks; manuscript HTML is never executed.
        text=escape(ref['quote'])
        if st.session_state.get('active_format_id')=='biography_memoir':
            from formats.biography_memoir.image_markers import PATTERN
            import re
            text=re.sub(PATTERN,lambda match:'<span class="wbs-editorial-image-marker">'+match.group()+'</span>',text)
        st.markdown('<div class="wbs-editorial-quotation"><div class="wbs-editorial-response"><p class="wbs-editorial-response-heading"><strong>Location</strong></p><p class="wbs-editorial-response-text">'+escape(location_label(ref,locations))+'</p></div><blockquote class="wbs-editorial-evidence">“'+text.replace('\n','<br>')+'”</blockquote></div>',unsafe_allow_html=True)

def show_report(st,report):
    try:artifact=parse(report)
    except (ValueError,TypeError,KeyError):
        st.error('This saved report is incomplete or invalid. It cannot authorize approval.');return
    if not artifact:
        st.caption('Historical report — original result retained. Numerical scores were not collected; none have been invented.')
        st.markdown(report);return
    if artifact.get('sample') and st.session_state.get('_inspection_route'):
        st.warning('SYNTHETIC DISPLAY SAMPLE — not a live assessment, operational PASS or owner approval.')
    score_bar(st,'Overall editorial score',artifact['overall'],overall=True)
    from core.editorial_display import manuscript_locations,unique_texts,criterion_evidence
    locations=manuscript_locations(st.session_state,artifact)
    if artifact['critical']:st.error('Critical findings block approval regardless of the overall score.')
    elif not artifact['approval_eligible']:approval_note(st,'Correct the reported deficiencies and save a new satisfactory report before approval.')
    for row in artifact['criteria']:
        with st.container(border=True,key='wbs_editorial_criterion_'+row['id']):
            score_bar(st,row['title'],row['score'])
            response(st,'Findings',unique_texts(row['findings'],*(issue['finding'] for issue in row['issues'])))
            response(st,'Justification for Score',unique_texts(row['justification'],*(issue['severity'].title()+': '+issue['justification'] for issue in row['issues'])))
            evidence(st,criterion_evidence(row),locations)
            response(st,'Recommended Corrections',unique_texts(*(issue['correction'] for issue in row['issues'])) if row['issues'] else ['No corrections required.'])
            if row['issues']:
                response(st,'Stage to revisit',[str(row['review_stage'])+' — '+{1:'Concept Development',2:'Plot Architecture / Organization',3:'Scene Scripting / Manuscript Editor'}[row['review_stage']]])
    response(st,'Assessment limitations',[artifact['limitations']])
    if artifact.get('created_at'):st.caption('Report: '+artifact['created_at']+' · Revision '+str(artifact.get('revision_id',''))+' · '+artifact['methodology'])

def approve(context):
    st=context['st'];state=st.session_state;fmt=state['active_format_id']
    from core.integrity_review import ready
    from core.editorial_service import read_revision
    if not ready(state) or not parse(state.get('project_integrity_report')):raise ValueError('A current scored editorial report is required; historical reports are retained for comparison.')
    read_revision(context)
    if fmt=='short_story':
        context['wbs_stage4_accept_and_save']()
        for component in ('title','manuscript','integrity'):context['wbs_stage4_save_final_acceptance'](component)
        return True
    from core.manuscript_structure import profile as structure_profile,unit_plan,commit
    if structure_profile(fmt)['structured_editor']:
        return commit(context,unit_plan(state),accept=True)
    if fmt=='poetry':
        from formats.poetry.state import exact_signature
        from core.format_services import data,put_data
        values=data(state,fmt);values['poetry_review_signature']=exact_signature(state);put_data(state,fmt,values)
    from core.format_services import approve as owned_approve
    if fmt=='childrens_interactive_educational' and '_wbs_educational_acceptance' in context:
        from core.format_services import data,put_data
        before=data(state,fmt);checks=context['_wbs_educational_acceptance']
        if not checks.get('adult_review_complete') or (before.get('subject_area')=='Science & Discovery' and not checks.get('science_accuracy_review')):
            raise ValueError('Complete the existing adult and source-based science review confirmations before approval.')
        values={**before,**checks};put_data(state,fmt,values)
        try:result=owned_approve(context,fmt)
        except Exception:put_data(state,fmt,before);raise
        if not result:put_data(state,fmt,before)
        return result
    return owned_approve(context,fmt)

def render(context):
    st=context['st'];state=st.session_state;fmt=state['active_format_id'];spec=profile(fmt)
    main,right=st.columns([2.65,1.15],gap='large')
    with main,st.container(key='wbs_editorial_reporting'):
        # Reuse actual approved shallow artwork, without changing master assets.
        svg=(Path(__file__).resolve().parents[1]/'assets/short_story/stage-4-shallow.svg').read_text(encoding='utf-8')
        svg=svg.replace('Short Story',escape(spec['name'])).replace('font-size="18"','font-size="14"').replace('font-size="34"','font-size="28"')
        st.markdown('<img alt="Stage 4 — Editorial &amp; Publisher Review" style="display:block;width:100%;height:auto;margin-bottom:20px" src="data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode()+'">',unsafe_allow_html=True)
        from core.structure_ui import project_header
        project_header(context,show=False)
        revision=context.get('_wbs_display_revision')
        revision_label='V-'+str(revision) if revision is not None else 'Revision unverified'
        st.markdown('<div style="font:700 14px Arial;margin:0 0 16px">Current Project Title/Version</div><div id="wbs-editorial-project-title" class="wbs-editorial-project-title" style="color:#00AEFF!important;background:transparent!important;font:400 16px Arial!important;margin:0 0 20px">'+escape(str(state.get('project_title') or 'Untitled Project'))+' — '+escape(revision_label)+'</div>',unsafe_allow_html=True)
        if fmt=='childrens_interactive_educational':
            from formats.childrens_interactive_educational.manuscript_view import editorial
            editorial(context)
        st.markdown('<h3>Project Integrity Review</h3>',unsafe_allow_html=True)
        st.caption('Reporting only. Make corrections in the indicated original stage, save them, then run a new report. Prior reports remain available for comparison.')
        pending=state.get('_wbs_editorial_pending_report')
        request=st.button('Run Project Integrity Report',key='run_project_integrity_final_review',type='primary',use_container_width=True,disabled=bool(pending) or bool(state.get('demo_mode')))
        st.caption('API usage: running this report sends the complete saved manuscript and relevant setup to your configured Gemini model. One AI generation plus model/token preflight requests; provider usage charges may apply. A new report after corrections uses another request. Opening saved reports makes no AI request. No automatic retries.')
        if request:
            try:
                from core.integrity_review import run
                with st.spinner('Reviewing the complete saved manuscript…'):run(context)
            except Exception as exc:
                # Only safe domain messages are exposed; provider/credential errors are not.
                st.error(str(exc) if isinstance(exc,ValueError) else 'Editorial report could not be saved. The prior report is retained; approval remains blocked.')
            else:st.rerun()
        if pending:
            st.warning('An AI response is retained in this session awaiting a confirmed save. Recovery below makes no AI request.')
            if st.button('Save retained editorial report — no AI request',key='wbs_editorial_recover'):
                try:
                    from core.editorial_service import persist
                    persist(context,pending)
                except (ValueError,RuntimeError):st.error('The saved revision changed or storage is unavailable. The response is retained; no report was overwritten. Reload and compare before requesting another assessment.')
                else:st.rerun()
        current=state.get('project_integrity_report') or ''
        with st.container(border=True,key='wbs_editorial_current_report'):
            if current:show_report(st,current)
            else:st.info('No saved Project Integrity Report for this revision.')
        history=state.get(HISTORY) or []
        prior=[r for r in history if r.get('report') and r['report']!=current]
        if prior:
            with st.expander('Previous Integrity Reports — compare after corrections',expanded=False):
                choice=st.selectbox('Saved report',range(len(prior)),format_func=lambda i:str(prior[i].get('archived_at','Historical'))+' · '+str(prior[i].get('status',''))+' · '+str(i+1),key='wbs_editorial_history_choice')
                show_report(st,prior[choice]['report'])
        with st.expander('Format-specific editorial criteria and sources',expanded=False):
            st.caption(METHODOLOGY_NOTE)
            st.caption(EVIDENCE_NOTE)
            from core.editorial_display import calculation_details
            calculation_details(st,current)
            st.write('Professional guidance informs these editorial questions. The numerical deductions and equal weighting are WBS methodology, not an industry scoring standard.')
            for criterion in spec['criteria']:st.markdown('**'+criterion['title']+'** — '+criterion['guidance'])
            st.write('WBS severity guidance: '+spec['severity_guidance'])
            for source in spec['sources']:st.markdown('['+source['title']+']('+source['url']+')')
        from core.integrity_review import ready
        try:eligible=ready(state) and bool(parse(current))
        except (ValueError,TypeError,KeyError):eligible=False
        if not eligible:approval_note(st)
        from core.text import get_text_signature
        identity=fmt+'_'+str(state.get('current_project_id'))+'_'+str(state.get('_wbs_active_saved_session_row_id'))+'_'+get_text_signature(current)[:12]
        confirmed=st.checkbox('I reviewed the saved title, complete manuscript, format-specific editorial requirements and current Integrity Report.',key='wbs_editorial_confirm_'+identity)
        if fmt=='childrens_interactive_educational':
            from core.format_services import data
            values=data(state,fmt)
            adult=st.checkbox('Adult review completed: vocabulary, inclusion, accessibility, instructions and material safety.',value=bool(values.get('adult_review_complete')),key='wbs_editorial_adult_'+identity)
            checks={'adult_review_complete':adult}
            if values.get('subject_area')=='Science & Discovery':
                checks['science_accuracy_review']=st.checkbox('Science explanations checked against the recorded sources.',value=bool(values.get('science_accuracy_review')),key='wbs_editorial_science_'+identity)
            context['_wbs_educational_acceptance']=checks
            confirmed=confirmed and all(checks.values())
        if fmt=='biography_memoir':st.caption('Edit source, chronology, interview and fact-check records in Stage 1 — Research & Reference Files. Edit chapter prose in Stage 3. These records remain subject to the existing factual validation gates.')
        if st.button('Approve And Save Editorial Review',key='wbs_editorial_approve_'+identity,type='primary',use_container_width=True,disabled=not (eligible and confirmed)):
            try:accepted=approve(context)
            except (ValueError,RuntimeError) as exc:st.error(str(exc))
            else:
                if accepted:st.success('Editorial approval saved to the current revision.');st.rerun()
        # Existing destination gates, never bypassed by a numerical score.
        columns=st.columns(2)
        for column,label,target,export in ((columns[0],'Continue to Publisher & Market Readiness >','Publisher Assessment',False),
                                           (columns[1],'Continue to Final Manuscript >','Isolation Guardrail',True)):
            with column:
                accepted=eligible and bool(context['wbs_editorial_ready_for_assessment']())
                if st.button(label,key='wbs_editorial_continue_'+str(export),disabled=not accepted,use_container_width=True,type='primary'):
                    context['wbs_request_stage_change'](target,export_view=export)
        if st.button('< Return to Scene Scripting',key='wbs_editorial_back_to_editor',type='primary'):
            context['wbs_request_stage_change']('Plot Architect',export_view=False)
    with right:
        from core.format_services import coach
        coach(context)
    st.markdown(STYLE,unsafe_allow_html=True)

STYLE='''<style>
#wbs-editorial-project-title{color:#00AEFF!important;-webkit-text-fill-color:#00AEFF!important;background:transparent!important;font:400 16px Arial,sans-serif!important}
.st-key-wbs_editorial_reporting{color:#FAFAFA;font-family:Arial,sans-serif}
.st-key-wbs_editorial_reporting .st-key-wbs_editorial_current_report,.st-key-wbs_editorial_reporting [class*="st-key-wbs_editorial_criterion_"]{border:1px solid #42657D!important;border-radius:8px!important;background:#17191B}
.st-key-wbs_editorial_reporting h3{font-size:22.4px!important;font-weight:700!important}
body:has(#wbs-editorial-project-title) .st-key-wbs_editorial_reporting .wbs-editorial-evidence{border:0!important;border-left:2px solid #42657D!important;border-radius:0!important;background:transparent!important;box-shadow:none!important;margin:4px 0 8px!important;padding:4px 12px!important;font:italic 700 14px/1.5 Arial,sans-serif!important;color:#CBD2DC!important;-webkit-text-fill-color:#CBD2DC!important;white-space:pre-wrap}
body:has(#wbs-editorial-project-title) .st-key-wbs_editorial_reporting :is(.wbs-editorial-response,.wbs-editorial-quotation){background:transparent!important;border:0!important;padding:0!important;margin:0!important}
body:has(#wbs-editorial-project-title) .st-key-wbs_editorial_reporting :is(.wbs-editorial-response-heading,.wbs-editorial-location){margin:0 0 4px!important;padding:0!important;font:400 14px/1.5 Arial,sans-serif!important}
body:has(#wbs-editorial-project-title) .st-key-wbs_editorial_reporting .wbs-editorial-response-text{margin:0 0 4px!important;padding:0!important;font:400 14px/1.5 Arial,sans-serif!important}
.st-key-wbs_editorial_reporting [class*="st-key-wbs_editorial_criterion_"]{gap:8px!important}
body:has(#wbs-editorial-project-title) .st-key-wbs_editorial_reporting .wbs-editorial-approval-note{font:400 12px/1.5 Arial,sans-serif!important;background:transparent!important;border:0!important;padding:0!important;color:#CBD2DC!important;-webkit-text-fill-color:#CBD2DC!important}
.st-key-wbs_editorial_reporting .wbs-editorial-score{font:16px/1.5 Arial,sans-serif}
.st-key-wbs_editorial_reporting .wbs-editorial-score strong{font:700 16px/1.5 Arial,sans-serif!important}
body:has(#wbs-editorial-project-title) .st-key-wbs_editorial_reporting .wbs-editorial-image-marker{color:#FF6B6B!important;-webkit-text-fill-color:#FF6B6B!important;font:inherit!important}
.st-key-wbs_editorial_reporting .st-key-run_project_integrity_final_review button{background:#DC2626!important;border:1px solid #DC2626!important;color:white!important}
body:has(#wbs-editorial-project-title) .st-key-wbs_editorial_reporting :is(.st-key-wbs_editorial_continue_False,.st-key-wbs_editorial_continue_True,.st-key-wbs_editorial_back_to_editor) button:enabled{background:#DC2626!important;border:1px solid #DC2626!important;color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important}
</style>'''

from core.report_formatting import stylesheet as report_stylesheet
STYLE += report_stylesheet('editorial')
