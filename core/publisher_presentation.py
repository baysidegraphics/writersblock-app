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
        normalized_scores[key] = int(round(number))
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
    output = Document()
    output.add_heading("Publisher & Market Readiness Assessment", 0)
    output.add_paragraph(str(title))
    output.add_paragraph("AI editorial opinion only — not a verified sales or publication forecast.")
    report = doc["report"]
    output.add_heading("Assessment", level=1)
    output.add_paragraph(report["verdict"])
    output.add_paragraph(report["overview"])
    output.add_heading("Publisher Readiness Index (AI rubric average)", level=1)
    output.add_paragraph(f"{publisher_readiness_index(report['scores'])}/100 — NOT a probability of sales or acceptance.")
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
    report = report_document["report"]
    st.subheader("Publisher & Market Readiness Report")
    st.caption("Independent AI editorial assessment · This is NOT a probability of sales or publisher acceptance.")
    st.metric("Publisher Readiness Index", f"{publisher_readiness_index(report['scores'])}/100")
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
    st.subheader("📋 Optional Publisher Submission Checklist")
    st.caption(
        "Recommended for submission-oriented projects. This review is optional, "
        "does not alter your manuscript, and is not a substitute for an editor or a publisher's guidelines."
    )
    publisher_format = str(format_name or format_id or "").lower()
    if format_id == "childrens_picture_book":
        publisher_format = "picture book"
    elif format_id == "novel_prose_novella":
        publisher_format = "novel"
    elif format_id == "podcast_script":
        publisher_format = "podcast"
    elif format_id == "youtube_shorts":
        publisher_format = "youtube"
    publisher_checklists = {
        "picture_book": (
            "Children's Picture Book",
            ["Age-appropriate vocabulary and read-aloud rhythm", "Word count and page/spread pacing", "Illustration placement and page breaks", "Publisher’s special requirements (if any)"],
        ),
        "screenplay": (
            "Screenplay / Film",
            ["Scene headings, action, and dialogue conventions", "Consistent character cues and scene transitions", "Script length and requested screenplay layout", "Logline, synopsis, and submission specifications"],
        ),
        "stage_play": (
            "Stage Play",
            ["Acts/scenes and speaking-character conventions", "Stage directions and production practicality", "Cast list and approximate running time", "Requested dramatic-script submission format"],
        ),
        "audiobook": (
            "Audiobook",
            ["Narration-friendly wording and pronunciation notes", "Chapter/segment breaks and read-aloud pacing", "Rights, credits, and narrator requirements", "Audio production/submission specifications"],
        ),
        "podcast": (
            "Podcast",
            ["Episode and segment structure", "Host/guest cues, transitions, and timing", "Source/rights and production notes", "Platform or producer delivery requirements"],
        ),
        "youtube": (
            "YouTube Short",
            ["Opening hook and concise pacing", "Narration, visual cues, and on-screen wording", "Rights and platform-specific requirements", "Runtime and delivery specifications"],
        ),
        "commercial": (
            "Commercial",
            ["Clear message and call to action", "Claims, permissions, and required disclosures", "Scene/voiceover timing", "Client/platform delivery requirements"],
        ),
        "novel": (
            "Novel / Long-form Fiction",
            ["Opening pages, chapter sequence, and narrative consistency", "Target genre and manuscript length", "Synopsis, query materials, and submission sample", "Requested manuscript layout and house guidelines"],
        ),
        "short_story": (
            "Short Story",
            ["Complete narrative arc and consistent POV/tense", "Market word-count limit", "Requested manuscript and cover-letter format", "Publication rights and submission guidelines"],
        ),
        "standard": (
            "Standard Manuscript",
            ["Consistent headings, sections, and pagination", "Citations, references, and permissions where applicable", "Intended audience and editorial consistency", "Publisher's required file and house style"],
        ),
    }
    if "picture" in publisher_format and "book" in publisher_format:
        checklist_key = "picture_book"
    elif "screenplay" in publisher_format or "film" in publisher_format:
        checklist_key = "screenplay"
    elif "stage" in publisher_format or "dramatic" in publisher_format or "play" in publisher_format:
        checklist_key = "stage_play"
    elif "audio" in publisher_format:
        checklist_key = "audiobook"
    elif "podcast" in publisher_format:
        checklist_key = "podcast"
    elif "youtube" in publisher_format or "shorts" in publisher_format:
        checklist_key = "youtube"
    elif "commercial" in publisher_format:
        checklist_key = "commercial"
    elif "short story" in publisher_format:
        checklist_key = "short_story"
    elif "novel" in publisher_format or "novella" in publisher_format:
        checklist_key = "novel"
    else:
        checklist_key = "standard"
    publisher_label, publisher_points = publisher_checklists[checklist_key]
    with st.expander(f"Publisher Readiness — {publisher_label} (Optional)", expanded=False):
        st.write("**Submission checklist (writer-controlled):**")
        publisher_identity = str(project_id or "current")
        checklist_state_key = "_wbs_publisher_review_" + publisher_identity + "_" + checklist_key
        for index, check_text in enumerate(publisher_points):
            st.checkbox(check_text, key=f"{checklist_state_key}_{index}")
        publisher_specific = st.text_area(
            "Publisher’s special requirements (if any)",
            key=f"{checklist_state_key}_requirements",
            help="Record submission standards supplied by the intended publisher. This does not change the manuscript.",
        )
        completed = sum(bool(st.session_state.get(f"{checklist_state_key}_{index}")) for index in range(len(publisher_points)))
        st.caption(f"Checklist: {completed} of {len(publisher_points)} marked reviewed. "
                   "For manuscript continuity and editorial flags, use Stage 4 Project Integrity / Final Review.")
        if publisher_specific.strip():
            st.info("Publisher-specific requirements recorded for this review. Confirm these manually against the finished submission.")
        st.caption("This checklist is independent of the AI assessment above; no AI call is made by checking items.")
