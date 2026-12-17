"""Approved Stage 5 visual master for the eleven active formats. Never changes report data or scoring."""
from html import escape
import re


def stylesheet():
    from core.report_formatting import stylesheet as shared_stylesheet
    return shared_stylesheet('publisher')


def text(value):
    return escape(str(value)).replace('\n', '<br>')


def paragraph(value, *, heading=False, large=False):
    size = 24 if large else 16 if heading else 14
    weight = 700 if heading or large else 400
    return f'<p style="font:{weight} {size}px/20px Arial,sans-serif!important;color:#F3F4F6!important;margin:0!important;padding:0!important">{text(value)}</p>'


def group(heading, values):
    if isinstance(values, str): values = [values]
    return '<div class="wbs-publisher-group" style="margin:12px 0 0!important">' + \
        '<p class="wbs-publisher-subheading" style="font:700 14px/20px Arial,sans-serif!important;margin:0 0 4px!important;padding:0!important;color:#F3F4F6!important">' + text(heading) + '</p>' + \
        ''.join(paragraph(value) for value in values) + '</div>'


def panel(heading, content, *, kind='assessment', score_label=None):
    inline_score = '' if score_label is None else '<p class="wbs-publisher-heading-score">' + text(score_label) + '</p>'
    return '<section class="wbs-publisher-panel" data-kind="' + kind + '" style="box-sizing:border-box!important;width:100%!important;border:1px solid #42657D!important;border-radius:8px!important;background:#17191B!important;padding:16px!important;margin:0 0 16px!important">' + \
        '<div class="wbs-publisher-heading">' + paragraph(heading, heading=True) + inline_score + '</div>' + content + '</section>'


def score(value, label, *, overall=False, show_label=True):
    if value is None: return group('Score', ['Unverified — no numerical score assigned.'])
    return '<div class="wbs-publisher-score" style="margin:12px 0 0!important">' + (paragraph(label, large=overall) if show_label else '') + \
        f'<div role="meter" aria-label="{escape(label, quote=True)}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="{value}" style="height:10px!important;background:#34383D!important;border-radius:3px!important;margin:12px 0!important"><div class="wbs-score-{"green" if value >= 80 else "red"}" style="width:{value}%"></div></div></div>'


def evidence(refs, source):
    html = ''
    for ref in refs:
        if ref['kind'] != 'manuscript':
            html += group('Saved setup evidence', str(ref['path']) + ': ' + str(ref['value']))
            continue
        start = ref.get('start', 0)
        location = ''
        if source[start:ref.get('end')] == ref['quote']:
            # Only human-readable paragraph locations; preserve exact quotations.
            number = len(re.findall(r'\n\s*\n', source[:start])) + 1
            location = group('Location', 'Manuscript, paragraph ' + str(number))
        html += location + '<blockquote class="wbs-publisher-evidence" style="font:italic 700 14px/20px Arial,sans-serif!important;color:#E5E7EB!important;border:0!important;border-left:2px solid #38A9F5!important;background:transparent!important;box-shadow:none!important;padding:0 0 0 12px!important;margin:12px 0 0!important">“' + text(ref['quote']) + '”</blockquote>'
    return html


def show(st, *, report_document, title):
    from core.publisher_report_v3 import criterion_details, narrative, score_label
    from core.publisher_presentation import assessment_docx, RUBRIC, publisher_readiness_index
    report = report_document['report']
    current = report_document.get('schema_version') in {'publisher-readiness-v3', 'publisher-readiness-v4'}
    source = str(st.session_state.get('current_draft_output') or '')
    index = report['readiness_index'] if current else report_document.get('readiness_index', publisher_readiness_index(report['scores']))
    label = score_label(report) if current else str(index) + '/100'
    content = panel('Editorial Quality Index',
        score(index, label, overall=True, show_label=False) + group('Editorial Verdict', report['verdict']) + group('Overview', report['overview']) +
        group('Assessment qualification', 'Independent AI editorial assessment. This is not a probability of sales or publisher acceptance.'), kind='overall', score_label=label)
    if current:
        for item in report['criteria']:
            item_score = str(item['score']) + '/100' if item['status'] == 'assessed' else item['status'].replace('_', ' ').title()
            body = score(item['score'], item_score, show_label=False) if item['status'] == 'assessed' else ''
            body += group('Findings', item['weaknesses'] or ['No weaknesses identified within the supplied evidence.'])
            body += group('Justification for Score', item['explanation'])
            if item['applicability_reason']: body += group('Applicability', item['applicability_reason'])
            body += evidence(item['references'], source)
            body += group('Recommended Improvements', item['improvements'] or ['No corrections required.'])
            if item['limitations']: body += group('Limitations', item['limitations'])
            content += panel(item['label'], body, score_label=item_score)
        # Keep each independent verification domain separate from editorial scores.
        domains = report.get('assessment_dimensions', {})
        for key, heading in [('submission_readiness', 'Submission Readiness'), ('technical_production', 'Technical Production Compliance')]:
            if key not in domains: continue
            domain = domains[key]
            body = group('Status', domain['status'].replace('_', ' ').title()) + group('Qualification', domain['limitation'])
            for row in domain['findings']:
                body += group(row['requirement'], [row['status'].replace('_', ' ').title() + ' — ' + row['explanation']])
            content += panel(heading, body, kind=key)
        moved = {'Editorial Quality — WBS Methodology', 'Submission Readiness — Separate Verification',
                 'Technical Production Compliance — Separate Verification', 'Assessment Standards and Source References'}
        for heading, values in narrative(report):
            if heading not in moved: content += panel(heading, group('Assessment', values), kind='summary')
        # Narrative references are retained, including evidence attached to findings.
        for key in ('strengths', 'critical_deficiencies', 'recommendations'):
            refs = [ref for item in report[key] for ref in item.get('references', [])]
            if refs: content += panel(key.replace('_', ' ').title() + ' — Manuscript Evidence', evidence(refs, source), kind='evidence')
    else:
        for key, heading in RUBRIC.items():
            item_score = str(report['scores'][key]) + '/100'
            content += panel(heading, score(report['scores'][key], item_score, show_label=False), score_label=item_score)
        for key, heading in [('reader_audience', 'Intended Readers / Listeners'), ('market_fit', 'Market Fit — Hypotheses Only'),
                             ('amazon_positioning', 'Amazon Categories, Keywords & Positioning to Research'), ('audiobook_positioning', 'Audiobook Readiness'),
                             ('strengths', 'Strengths'), ('improvements', 'Recommended Improvements'), ('next_steps', 'Next Steps'), ('limitations', 'Limitations')]:
            content += panel(heading, group('Assessment', report[key]), kind='summary')
    st.markdown(stylesheet(), unsafe_allow_html=True)
    st.markdown('<div id="wbs-publisher-stacked74">' + content + '</div>', unsafe_allow_html=True)
    with st.expander('Assessment methodology, calculations and source references', expanded=False):
        if current:
            st.write(f"WBS weighted methodology · {report['profile_id']} · Profile {report['profile_version']} · Methodology {report['methodology_version']}")
            st.write('Numerical weights are WBS methodology, not an industry numerical scoring standard. Score bars: green from 80; red below 80. Unverified or inapplicable criteria do not receive invented scores.')
            for item in report['criteria']: st.write(item['label'] + ': ' + criterion_details(item))
            if 'assessment_dimensions' in report: st.write(report['assessment_dimensions']['editorial_quality']['weighting_basis'])
            for heading, values in narrative(report):
                if heading == 'Assessment Standards and Source References':
                    st.markdown('**' + heading + '**')
                    for value in values: st.write(value)
        else: st.write('Historical methodology: simple average of the six original editorial scores. Original scores and assessment content retained without conversion.')
    safe_name = re.sub(r'[^\w-]+', '_', str(title or 'manuscript')).strip('_')[:55] or 'manuscript'
    st.download_button('Download Publisher Assessment (.docx)', data=assessment_docx(title, report_document),
        file_name=safe_name + '_publisher_assessment.docx', mime='application/vnd.openxmlformats-officedocument.wordprocessingml.document', type='primary', use_container_width=True)
