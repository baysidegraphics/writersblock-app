"""Weighted Stage 5 report content using the existing master controls and containers."""
from io import BytesIO
import re


def score_label(report):
    value = report['readiness_index']
    return 'Incomplete' if value is None else f'{value:.1f}/100'


def criterion_details(item):
    score = 'Unverified' if item['score'] is None else str(item['score']) + '/100'
    if item['status'] == 'not_applicable': score = 'Not applicable'
    weight = float(item['effective_weight'])
    contribution = item['weighted_contribution']
    return f'{score} · Applied weight: {weight:.6g}% · Weighted contribution: ' + ('—' if contribution is None else f'{float(contribution):.6g}')


def narrative(report):
    if 'assessment_dimensions' in report:
        domains = report['assessment_dimensions']
        yield 'Editorial Quality — WBS Methodology', [score_label(report), domains['editorial_quality']['weighting_basis']]
        for key, heading in [('submission_readiness', 'Submission Readiness — Separate Verification'),
                             ('technical_production', 'Technical Production Compliance — Separate Verification')]:
            domain = domains[key]
            yield heading, [domain['status'].replace('_', ' ').title(), domain['limitation']] + [
                row['status'].title() + ': ' + row['requirement'] + ' — ' + row['explanation']
                for row in domain['findings']]
    yield 'Principal Strengths', [x['text'] for x in report['strengths']] or ['No demonstrated principal strengths identified.']
    yield 'Critical Deficiencies', [x['text'] for x in report['critical_deficiencies']] or ['None identified within the supplied evidence.']
    yield 'Recommended Improvements', [x['kind'].title() + ': ' + x['text'] for x in report['recommendations']]
    yield 'Intended Audience', [report['audience_positioning']]
    yield 'Market Positioning — Hypotheses Only', [report['market_positioning'], report['market_research_status']]
    yield 'Format-Specific Readiness Observations', [report['readiness_observations']]
    yield 'Professional Submission Considerations', report['submission_considerations']
    yield 'Assessment Limitations', report['essential_evidence_gaps'] + report['limitations'] + [report['disclaimer']]
    if 'standards_provenance' in report:
        yield 'Assessment Standards and Source References', [
            s['organization'] + ' — ' + s['title'] + ' · ' + s['url'] +
            ' · Scope: ' + s['scope'] + ' · Checked: ' + s['checked_on']
            for s in report['standards_provenance']['sources']]


def report_docx(title, document):
    from docx import Document
    report = document['report']; output = Document()
    output.add_heading('Publisher & Market Readiness Assessment', 0)
    output.add_paragraph(str(title))
    output.add_paragraph(f"Profile: {report['profile_id']} {report['profile_version']} · Methodology: {report['methodology_version']}")
    output.add_heading('WBS Editorial Quality Index' if 'assessment_dimensions' in report else 'Publisher Readiness Index', 1); output.add_paragraph(score_label(report))
    output.add_heading('Editorial Verdict', 1); output.add_paragraph(report['verdict'])
    output.add_paragraph(report['overview'])
    for item in report['criteria']:
        output.add_heading(item['label'], 2)
        output.add_paragraph(criterion_details(item)); output.add_paragraph(item['explanation'])
        if item['applicability_reason']: output.add_paragraph(item['applicability_reason'])
        for label, key in (('Weakness', 'weaknesses'), ('Improvement', 'improvements'), ('Limitation', 'limitations')):
            for text in item[key]: output.add_paragraph(label + ': ' + text)
        for ref in item['references']:
            output.add_paragraph('Evidence: ' + (f"Characters {ref['start']}–{ref['end']}: {ref['quote']}" if ref['kind'] == 'manuscript' else str(ref['path']) + ': ' + str(ref['value'])))
    for heading, paragraphs in narrative(report):
        output.add_heading(heading, 1)
        for text in paragraphs: output.add_paragraph(text)
    stream = BytesIO(); output.save(stream); return stream.getvalue()


def show(st, *, report_document, title):
    from core.publisher_profiles import get_profile
    report = report_document['report']
    st.subheader('Publisher & Market Readiness Report')
    st.caption('Independent AI editorial assessment · This is NOT a probability of sales or publisher acceptance.')
    st.metric('WBS Editorial Quality Index' if 'assessment_dimensions' in report else 'Publisher Readiness Index', score_label(report))
    st.caption(f"WBS weighted methodology · {report['profile_id']} · Profile {report['profile_version']}")
    st.markdown('**Editorial verdict:** ' + report['verdict']); st.write(report['overview'])
    cols = st.columns(3)
    for index, item in enumerate(report['criteria']):
        with cols[index % 3]:
            st.markdown('**' + item['label'] + '**')
            st.write(criterion_details(item)); st.write(item['explanation'])
            if item['applicability_reason']: st.write(item['applicability_reason'])
            for key in ('weaknesses', 'improvements', 'limitations'):
                for text in item[key]: st.write(key.title() + ': ' + text)
            for ref in item['references']:
                st.caption('Evidence: ' + (f"Characters {ref['start']}–{ref['end']}: {ref['quote']}" if ref['kind'] == 'manuscript' else str(ref['path']) + ': ' + str(ref['value'])))
    for heading, paragraphs in narrative(report):
        st.markdown('**' + heading + '**')
        for text in paragraphs: st.write(text)
    safe_name = re.sub(r'[^\w-]+', '_', str(title or 'manuscript')).strip('_')[:55] or 'manuscript'
    st.download_button('Download Publisher Assessment (.docx)', data=report_docx(title, report_document),
        file_name=safe_name + '_publisher_assessment.docx',
        mime='application/vnd.openxmlformats-officedocument.wordprocessingml.document', type='primary', use_container_width=True)


def checklist(st, *, project_id, format_id):
    from core.publisher_profiles import get_profile
    profile = get_profile(format_id)
    st.subheader('📋 Optional Publisher Submission Checklist')
    st.caption('Recommended for submission-oriented projects. Author-controlled review; external requirements remain unverified until independently checked.')
    statuses = ('Unverified', 'Incomplete', 'Complete — author reviewed', 'Not applicable')
    with st.expander('Publisher Readiness — ' + profile['name'] + ' (Optional)', expanded=False):
        key = '_wbs_publisher_profile_checklist_' + str(project_id) + '_' + format_id + '_' + profile['version']
        for index, label in enumerate(profile['checklist']):
            status = st.selectbox(label, statuses, key=key + '_' + str(index))
            if status == 'Not applicable':
                reason = st.text_area('Reason not applicable — ' + label, key=key + '_' + str(index) + '_reason')
                if not reason.strip(): st.caption('Not-applicable status requires an author explanation; this requirement is still unverified.')
        st.text_area('Publisher’s special requirements (if any)', key=key + '_requirements',
            help='Record submission standards supplied by the intended publisher. This does not change the manuscript.')
        st.caption('Manual submission review only. These states do not alter scores, establish external verification or make AI requests.')
