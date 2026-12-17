"""Stage 4 editorial criteria. These are WBS applications of professional guidance.

Equal weights and severity deductions are owner-approved WBS methodology, not
numerical standards endorsed by the cited organizations. No Stage 5 dependency.
"""
VERSION = 'wbs-editorial-1.0'
SOURCES = {
 'fiction': ('CIEP — Introduction to Fiction Editing', 'https://www.ciep.uk/learn-and-develop/training-courses/introduction-to-fiction-editing-e-learning.html'),
 'poetry': ('Poetry Foundation — Learning the Poetic Line', 'https://www.poetryfoundation.org/articles/70144/learning-the-poetic-line'),
 'image': ('Poetry Foundation — Learning Image and Description', 'https://www.poetryfoundation.org/articles/70212/learning-image-and-description'),
 'screen': ('Academy Nicholl — Scoring Rubric', 'https://www.oscars.org/sites/oscars/files/2025-05/Nicholl_Scoring_Rubric_0.pdf'),
 'theatre': ('Dramatists Guild — Script Formats', 'https://www.dramatistsguild.com/script-formats'),
 'shorts': ('YouTube Help — Three-minute Shorts', 'https://support.google.com/youtube/answer/15424877?hl=en'),
 'audio': ('ACX — Director’s Notes', 'https://www.acx.com/mp/blog/directors-notes-for-your-acx-production'),
 'picture': ('SCBWI — Professional event notes', 'https://www.scbwi.org/regions/longislandny/event-notes'),
 'podcast': ('Solutions Journalism Network — Teaching Audio Stories and Podcasts', 'https://www.solutionsjournalism.org/learning-lab/toolkits-guides/module/guidance-teaching-audio-stories-and-podcasts'),
 'life': ('Oral History Association — Best Practices', 'https://oralhistory.org/best-practices/'),
 'learning': ('NAEYC — Developmentally Appropriate Practice', 'https://www.naeyc.org/resources/position-statements/dap/principles'),
 'access': ('CAST — Universal Design for Learning', 'https://udlguidelines.cast.org/'),
}
# id, heading, professional editorial question. Every criterion has equal weight.
PROFILES = {
 'short_story': ('Short Story', ('fiction',), [
  ('arc','Story arc and causality','Does the short story establish and resolve its central conflict coherently, allowing intentional open endings?'),
  ('character','Character motivation','Are decisions and relationships intelligible and consistent with the depicted circumstances?'),
  ('voice','Voice and point of view','Check intentional narrative distance, tense and viewpoint; do not impose first person or a different style.'),
  ('scene','Scene purpose and pacing','Check scene contribution, transitions, proportion and unnecessary repetition within a short narrative.'),
  ('dialogue','Dialogue and narration','Check speaker identification, credible exchanges and purposeful balance with narration.'),
  ('continuity','Continuity and language','Find evidenced contradictions, missing referents and material sentence-level errors; respect deliberate dialect.')]),
 'novel_prose_novella': ('Novel / Novella', ('fiction',), [
  ('architecture','Long-form narrative architecture','Assess sustained main arc, subordinate strands, causal links and earned resolution across chapters.'),
  ('development','Character development','Trace motivation, evolving relationships and credible changes over the complete narrative.'),
  ('perspective','Narrative perspective','Check consistency and deliberate transitions in viewpoint, voice, tense and narrative distance.'),
  ('chapters','Chapter progression and pacing','Check chapter function, scene transitions, escalation and proportion over the whole book.'),
  ('world','World and timeline continuity','Cross-check time, place, established facts and unresolved narrative promises.'),
  ('prose','Prose and dialogue','Assess clarity, speaker distinction, repetition and sentence-level control in the chosen style.')]),
 'poetry': ('Poetry', ('poetry','image'), [
  ('line','Lineation and stanza design','Assess line endings, enjambment, stanza boundaries and spacing in relation to the author’s chosen form.'),
  ('sound','Sound and rhythm','Assess audible pattern, breath and deliberate repetition; do not certify meter or impose conventional form on free verse.'),
  ('imagery','Imagery and precision','Assess sensory specificity, figurative coherence and purposeful diction.'),
  ('movement','Poetic movement','Assess shifts in thought, feeling and image without requiring a prose plot or a resolved ending.'),
  ('voice','Poetic voice','Assess intentional register, speaker and ambiguity; distinguish deliberate fragmentation from accidental confusion.'),
  ('collection','Poem integrity and sequence','Check titles, boundaries, repeated material and collection progression while preserving indentation and individual forms.')]),
 'screenplay': ('Screenplay', ('screen',), [
  ('story','Dramatic story and stakes','Assess screen story causality, stakes and resolution; nonlinear structure is acceptable when intelligible.'),
  ('character','Character and agency','Assess distinctive roles, motivation and choices that drive dramatic change.'),
  ('visual','Visual action','Assess filmable action and observable behavior rather than unexplained interior narration.'),
  ('dialogue','Dialogue and subtext','Assess distinct voices, purposeful exchanges, subtext and consistent tone.'),
  ('sequence','Scenes and sequences','Assess scene purpose, transitions, escalation and continuity; optional acts or sequences are not mandatory.'),
  ('clarity','Script clarity','Check scene headings, action/character/dialogue distinction and timeline; do not certify rendered margins or production readiness from text alone.')]),
 'stage_play': ('Stage Play', ('theatre',), [
  ('action','Live dramatic action','Assess conflict, stakes and consequential choices in a live theatrical narrative; this is a WBS craft criterion.'),
  ('roles','Roles and dialogue','Assess playable objectives, distinct speakers and understandable exchanges, including intentional silence.'),
  ('stagecraft','Stage directions and performability','Assess readable directions and intelligible entrances, exits and physical action without prescribing a production design.'),
  ('acts','Act and scene progression','Assess breaks, transitions and dramatic progression in the selected structure; no arbitrary act count.'),
  ('continuity','Theatrical continuity','Cross-check cast presence, location, props and time; distinguish deliberate theatrical convention.'),
  ('readability','Reading-script clarity','Check speaker labels and clear act/scene references; Guild format examples are guidance, not universal submission rules.')]),
 'youtube_shorts': ('YouTube Shorts', ('shorts',), [
  ('opening','Opening and audience promise','Assess whether the opening makes the intended subject or action clear; this WBS editorial judgment does not predict retention.'),
  ('focus','Focused progression','Assess a coherent short-form progression and an earned payoff without requiring a fiction arc.'),
  ('speech','Speakable language','Assess compact, intelligible voiceover or dialogue and avoidance of unexplained references.'),
  ('visual','Visual and spoken coordination','Check that shot directions, captions and spoken content support the same meaning.'),
  ('timing','Script timing and scope','Assess feasibility for the declared duration; Shorts may be up to three minutes. Script estimates cannot verify actual video runtime or eligibility.'),
  ('claims','Claim clarity and close','Identify unsupported assertions in supplied material and unclear calls to action; no invented engagement guarantees.')]),
 'audiobook': ('Audiobook', ('audio',), [
  ('listening','Listening comprehension','Assess references, sentences and transitions when heard without a visible page.'),
  ('narration','Narrative delivery','Assess consistent narrative voice, pacing opportunities and tone cues without prescribing an actor’s performance.'),
  ('speakers','Character and speaker distinction','Check attribution and character changes that a listener must follow.'),
  ('pronunciation','Pronunciation and performance notes','Identify names, places and ambiguous pronunciations needing author notes; do not invent pronunciations or accents.'),
  ('adaptation','Audio adaptation and cues','Check handling of visual references, notes and production cues so the spoken script remains understandable.'),
  ('continuity','Chapter and factual continuity','Check chapter order, repeated passages and supplied factual consistency. Recorded noise, peaks and ACX audio compliance require actual audio and are not certified here.')]),
 'childrens_picture_book': ('Children’s Picture Book', ('picture','learning'), [
  ('audience','Developmental and read-aloud fit','Assess vocabulary, concepts, emotional demands and read-aloud clarity for the stated audience without imposing a universal word count.'),
  ('story','Complete story and child agency','Assess understandable progression, stakes and meaningful action appropriate to the declared book, without adult-fiction criteria.'),
  ('turns','Author-controlled page turns','Assess anticipation and continuity at the saved explicit page-turn markers; never invent, move or redistribute turns.'),
  ('illustration','Text and illustration relationship','Check assigned illustration descriptions and text for complementary meaning and contradictions; do not judge nonexistent artwork.'),
  ('rhythm','Read-aloud rhythm','Assess sentence flow, purposeful repetition and pronunciation in the author’s selected prose or verse style.'),
  ('pages','Page sequence and clarity','Check saved page order, references and layout assignments, identifying manuscript locations; do not regenerate layouts or certify print files.')]),
 'podcast_script': ('Podcast Script', ('podcast',), [
  ('purpose','Episode purpose and structure','Assess a clear audio premise, coherent development and a useful close appropriate to the show format.'),
  ('hosts','Host and guest voices','Check speaker attribution, understandable questions and natural exchanges; do not fabricate interviews.'),
  ('audio','Audio-first clarity','Assess listening comprehension, signposting and explanations of material unavailable visually.'),
  ('segments','Segment flow and timing','Assess transitions, declared timing and pacing; runtime remains an estimate until recorded.'),
  ('evidence','Claims and attribution','Check supplied sources, quotations, uncertainty and distinction between reporting and opinion; unsupported external facts remain unverified.'),
  ('cues','Production-cue clarity','Distinguish spoken words, music, sound and editorial notes; do not certify final audio or RSS delivery.')]),
 'biography_memoir': ('Biography / Autobiography / Memoir', ('life',), [
  ('facts','Factual support and references','Trace supplied assertions to author-provided records or identify unresolved attribution; no external truth certification or invented sources.'),
  ('chronology','Chronology and context','Check dates, life stages and deliberate time shifts against the supplied chronology.'),
  ('recollection','Recollection and uncertainty','Preserve remembered, disputed and inferred status; do not present recollection as verified documentation.'),
  ('quotation','Quotations and representation','Check quoted wording, attribution and contextual representation against supplied records; flag privacy concerns for author review without legal certification.'),
  ('narrative','Life-writing narrative','Assess focus, transitions and meaning within the chosen life scope without demanding a fictional arc.'),
  ('voice','Author voice and manuscript integrity','Assess clarity and consistent perspective while preserving image markers, reference IDs and the author’s supplied experience.')]),
 'childrens_interactive_educational': ('Children’s Interactive / Educational', ('learning','access'), [
  ('objective','Learning purpose and alignment','Assess whether explanations, questions and activities consistently serve the declared learning goals, subject and instructional approach.'),
  ('development','Developmental appropriateness','Assess language, reading-level suitability, grammar, readability, conceptual load, challenge and emotional demands for the stated age and supplied reading/access needs; do not infer ability from age alone.'),
  ('accuracy','Explanations and answer accuracy','Check supplied facts, worked examples and answers; identify unresolved claims and do not invent verification.'),
  ('interaction','Instructions and feedback','Check that learners can understand instructions, questions, task steps, response expectations and answer guidance. Check printed choices and their stated destinations or responses for consistency with the planned learning units.'),
  ('access','Inclusive access and agency','Assess representation, choice, barriers and alternative ways to engage or respond where the format permits.'),
  ('sequence','Learning sequence and safety','Assess story/activity scaffolding, logical progression, completeness and consistency of page-turn and illustration markers, and age-appropriate activity safeguards. Preserve author page order and distinguish learner content from adult answer guidance. A manuscript review cannot independently certify educational accuracy, learning outcomes or a deployed interactive product.')]),
}

def profile(fmt):
    name, sources, criteria = PROFILES[fmt]
    return {'format_id':fmt,'name':name,'version':VERSION,'severity_guidance':SEVERITY[fmt],
            'sources':[{'title':SOURCES[s][0],'url':SOURCES[s][1]} for s in sources],
            'criteria':[{'id':i,'title':t,'guidance':g} for i,t,g in criteria]}

# Impact examples guide editorial severity; these remain WBS judgments. A quoted
# convention alone never establishes that the author made an editorial error.
SEVERITY = {
 'short_story':'Critical: an evidenced contradiction destroys the central causal resolution. Major: a sustained unclear motivation or transition obstructs understanding. Minor: a localized wording or attribution defect. An intentional open ending is not a defect.',
 'novel_prose_novella':'Critical: incompatible major plot facts make the central resolution unintelligible. Major: a broken subplot, sustained viewpoint confusion or chapter discontinuity. Minor: a localized continuity or prose lapse. Multiple viewpoints are legitimate.',
 'poetry':'Critical: demonstrably missing or corrupted supplied poem text prevents intended reading. Major: an unintended form or speaker disruption substantially obscures the intended reading. Minor: a localized accidental wording inconsistency. Free verse, ambiguity and unconventional lineation are not inherently defects.',
 'screenplay':'Critical: an evidenced causal contradiction makes the dramatic action impossible to follow. Major: sustained unfilmable exposition or unclear scene/speaker continuity. Minor: a localized heading or attribution defect. Nonlinear structure and absent act labels are not inherently defects.',
 'stage_play':'Critical: conflicting entrances or actions make the central dramatic event unintelligible under the stated theatrical convention. Major: sustained unplayable directions or unclear speaker attribution. Minor: a local direction or reference lapse. Stylized or nonrealist theatre is legitimate.',
 'youtube_shorts':'Critical: a concrete harmful instruction or contradiction invalidates the central factual premise. Major: sustained audiovisual mismatch or scope incompatible with the declared duration. Minor: a local caption or verbal ambiguity. No manuscript-only prediction of retention or platform certification.',
 'audiobook':'Critical: a material omission or contradiction makes the spoken narrative impossible to understand. Major: sustained unidentified speakers or essential unexplained visual references. Minor: an isolated unclear pronunciation note. Never grade nonexistent audio noise, mastering or actor performance.',
 'childrens_picture_book':'Critical: a concrete unsafe instruction or missing essential story content defeats the intended child use. Major: saved turns disrupt essential continuity or text contradicts supplied illustration assignments. Minor: a local read-aloud ambiguity. Do not invent or move page turns.',
 'podcast_script':'Critical: a material misquotation evidenced by supplied records or a concrete harmful instruction invalidates the episode. Major: sustained unclear attribution or segment logic. Minor: a local cue or signposting ambiguity. A script cannot certify actual runtime, recording or RSS compliance.',
 'biography_memoir':'Critical: a material claim demonstrably contradicts supplied records or an invented quotation is evidenced. Major: sustained chronology or attribution confusion. Minor: a local reference-label or wording lapse. Recollection and missing external verification are not proof of falsehood; disclose uncertainty.',
 'childrens_interactive_educational':'Critical: a concretely unsafe activity instruction or demonstrably wrong core teaching answer defeats the learning goal. Major: missing activity steps or sustained developmental mismatch. Minor: a local instruction ambiguity. Do not infer disability, learning success or deployed accessibility from a script alone.',
}
