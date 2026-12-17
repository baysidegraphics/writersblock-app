"""Original publisher presentation helpers; no provider, database-write or account functions.
Recovered from the owner-supplied original deployment source for modular parity.
"""
import json
import math
import re
from io import BytesIO
from docx import Document
from docx.shared import Pt


RUBRIC = {
    "craft": "Writing & storytelling craft",
    "structure": "Structure and pacing",
    "audience": "Audience / genre fit",
    "distinctiveness": "Distinctiveness",
    "publication": "Publisher submission readiness",
    "positioning": "Commercial positioning clarity",
}


def parse_assessment_json(raw: str) -> dict:
    """Reject incomplete/unstructured model output rather than invent scores."""
    content = str(raw or "").strip()
    if content.startswith("```"):
        content = re.sub(r"^```(?:json)?\s*", "", content, flags=re.I)
        content = re.sub(r"\s*```$", "", content)
    try:
        result = json.loads(content)
    except json.JSONDecodeError as exc:
        raise ValueError("The AI returned an unreadable assessment. No report was saved.") from exc
    if not isinstance(result, dict):
        raise ValueError("The AI did not return a complete assessment.")
    scores = result.get("scores")
    if not isinstance(scores, dict):
        raise ValueError("The AI did not supply the required scoring breakdown.")
    normalized_scores = {}
    for key in RUBRIC:
        number = scores.get(key)
        if isinstance(number, bool) or not isinstance(number, (int, float)) or not math.isfinite(number) or not 0 <= number <= 100:
            raise ValueError(f"The assessment score for {key} was missing or invalid.")
        # Historical reports retain their exact original component values.
        normalized_scores[key] = number
    result["scores"] = normalized_scores
    for name in ("verdict", "overview", "reader_audience", "market_fit", "amazon_positioning", "audiobook_positioning", "limitations"):
        if not isinstance(result.get(name), str) or not result[name].strip():
            raise ValueError(f"The assessment is missing {name}.")
        result[name] = result[name].strip()[:12_000]
    for name in ("strengths", "improvements", "next_steps"):
        items = result.get(name)
        if not isinstance(items, list) or not items or not all(isinstance(item, str) for item in items):
            raise ValueError(f"The assessment is missing its {name} list.")
        result[name] = [item[:1400] for item in items[:12]]
    return result


def publisher_readiness_index(scores: dict) -> int:
    """Transparent heuristic aggregate of six editorial scores—not a sales forecast."""
    return round(sum(scores[name] for name in RUBRIC) / len(RUBRIC))


def assessment_docx(title, doc):
    """Print-ready report; does not include or rewrite the original manuscript."""
    if doc.get('schema_version') in {'publisher-readiness-v3', 'publisher-readiness-v4'}:
        from core.publisher_report_v3 import report_docx
        return report_docx(title, doc)
    output = Document()
    output.add_heading("Publisher & Market Readiness Assessment", 0)
    output.add_paragraph(str(title))
    output.add_paragraph("AI editorial opinion only — not a verified sales or publication forecast.")
    report = doc["report"]
    output.add_heading("Assessment", level=1)
    output.add_paragraph(report["verdict"])
    output.add_paragraph(report["overview"])
    output.add_heading("Publisher Readiness Index (AI rubric average)", level=1)
    output.add_paragraph(f"{doc.get('readiness_index', publisher_readiness_index(report['scores']))}/100 — NOT a probability of sales or acceptance.")
    output.add_heading("Editorial Scores (out of 100)", level=1)
    for key, label in RUBRIC.items():
        output.add_paragraph(f"{label}: {report['scores'][key]}/100", style="List Bullet")
    for name, label in (("reader_audience", "Reader / Listener Audience"),
                        ("market_fit", "Market-Fit Hypotheses"),
                        ("amazon_positioning", "Amazon Positioning to Research"),
                        ("audiobook_positioning", "Audiobook Considerations"),
                        ("strengths", "Strengths"), ("improvements", "Priority Improvements"),
                        ("next_steps", "Recommended Next Steps"),
                        ("limitations", "Limitations and Evidence Gaps")):
        output.add_heading(label, level=1)
        value = report[name]
        if isinstance(value, list):
            for item in value:
                output.add_paragraph(item, style="List Bullet")
        else:
            output.add_paragraph(value)
    buffer = BytesIO()
    output.save(buffer)
    return buffer.getvalue()


def show_report(st, *, report_document, title):
    if report_document.get('format_id') in {
        'short_story', 'novel_prose_novella', 'poetry', 'screenplay', 'stage_play',
        'youtube_shorts', 'audiobook', 'childrens_picture_book', 'podcast_script',
        'biography_memoir', 'childrens_interactive_educational',
    }:
        from core.publisher_stacked import show
        return show(st, report_document=report_document, title=title)
    if report_document.get('schema_version') in {'publisher-readiness-v3', 'publisher-readiness-v4'}:
        from core.publisher_report_v3 import show
        return show(st, report_document=report_document, title=title)
    report = report_document["report"]
    st.subheader("Publisher & Market Readiness Report")
    st.caption("Independent AI editorial assessment · This is NOT a probability of sales or publisher acceptance.")
    st.metric("Publisher Readiness Index", f"{report_document.get('readiness_index', publisher_readiness_index(report['scores']))}/100")
    st.caption("Simple average of six editorial scoring dimensions, not a probability of publication or sales.")
    st.markdown(f"**Editorial verdict:** {report['verdict']}")
    st.write(report["overview"])
    cols = st.columns(3)
    for index, (name, label) in enumerate(RUBRIC.items()):
        with cols[index % 3]:
            st.metric(label, f"{report['scores'][name]}/100")
    for key, name in (("reader_audience", "Intended Readers / Listeners"),
                      ("market_fit", "Market Fit — Hypotheses Only"),
                      ("amazon_positioning", "Amazon Categories, Keywords & Positioning to Research"),
                      ("audiobook_positioning", "Audiobook Readiness")):
        st.markdown(f"**{name}**")
        st.write(report[key])
    for key, name in (("strengths", "Strengths"), ("improvements", "Recommended Improvements"),
                      ("next_steps", "Next Steps")):
        st.markdown(f"**{name}**")
        for item in report[key]:
            st.write("• " + item)
    st.info(report["limitations"])
    safe_name = re.sub(r"[^\w-]+", "_", str(title or "manuscript")).strip("_")[:55] or "manuscript"
    st.download_button("Download Publisher Assessment (.docx)", data=assessment_docx(title, report_document),
                       file_name=f"{safe_name}_publisher_assessment.docx",
                       mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                       type="primary", use_container_width=True)


def render_publisher_submission_checklist(st, *, project_id, format_id, format_name):
    """Optional, local-only writer checklist at the END of Stage 5.

    Never modifies manuscript/project records and never calls the assessment AI.
    Format-specific labels remain isolated from the drafting engines.
    """
    from core.publisher_report_v3 import checklist
    return checklist(st, project_id=project_id, format_id=format_id)
