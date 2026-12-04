"""Poetry-specific, advisory form checks; never alter a poem."""
from collections import Counter
from .state import poems,values,exact_signature
from core.format_services import put_data

def report(state):
    style=values(state).get('poetry_style','Free Verse');lines=['POETRY FORM GUIDANCE — ADVISORY','Poetry form and formatting review — '+style,'Checks are advisory; rhythm, pronunciation, meter and rhyme require author judgment.']
    for n,p in enumerate(poems(state),1):
        text=p['text'];nonblank=[line for line in text.split('\n') if line.strip()]
        lines+=['','Poem '+str(n)+': '+str(p.get('title') or 'Untitled'),str(len(nonblank))+' nonblank lines; blank stanza lines and indentation retained; alignment: '+p.get('alignment','Left')+'.']
        repeats=[line for line,count in Counter(nonblank).items() if count>1]
        if repeats:lines.append('Repeated lines for author review: '+repr(repeats))
        if style=='Sonnet' and len(nonblank)!=14:lines.append('Form guidance: a conventional sonnet has 14 lines; author variations are allowed.')
        if style=='Haiku' and len(nonblank)!=3:lines.append('Form guidance: review the chosen traditional or contemporary haiku approach; no syllable count is certified.')
        if style=='Limerick' and len(nonblank)!=5:lines.append('Form guidance: conventional limericks have five lines; review AABBA rhyme and anapestic movement.')
        if style in ('Sonnet','Rhymed Poetry','Limerick'):lines.append('Review end words for the selected rhyme scheme: '+', '.join(line.split()[-1] for line in nonblank))
        if style in ('Sonnet','Blank Verse'):lines.append('Read aloud to check the preferred meter, stress pattern and intentional substitutions.')
        if style=='Spoken Word':lines.append('Rehearse performance pacing, breath, pauses and delivery cues; keep cues distinct from spoken text.')
        if style in ('Free Verse','Custom / Other'):lines.append('Review line breaks, stanza spacing, indentation and visual arrangement against author intent.')
    return '\n'.join(lines)

def run(context):
    from core.saved_scene_state import saved_snapshot_for_session
    from core.text import get_text_signature
    state=context['st'].session_state;saved=saved_snapshot_for_session(state)
    if exact_signature(state)!=exact_signature(saved):raise ValueError('Save current poems and setup before the review.')
    from core.integrity_review import run as run_integrity
    text=run_integrity(context)
    state['_poetry_form_guidance']=report(saved)
    from core.publisher_assessment import read_saved_revision
    row,verified,_=read_saved_revision(context['supabase'],state['current_project_id'],context['get_current_user_id'](),state['_wbs_active_saved_session_row_id'],'poetry')
    if verified.get('project_integrity_report')!=text:raise ValueError('The saved Integrity Report could not be verified.')
    from core.save_conflicts import remember_checkpoint
    remember_checkpoint(state,state['current_project_id'],row)
    from datetime import datetime,timezone
    raw=values(state);raw['review_generated_at']=datetime.now(timezone.utc).isoformat(timespec='seconds');put_data(state,'poetry',raw)
    raw=values(state);raw['poetry_review_signature']=exact_signature(state);put_data(state,'poetry',raw)
    from core.format_services import save_checkpoint
    if not save_checkpoint(context,'poetry'):raise ValueError('The exact formatting review could not be saved.')

def ready(state):
    from core.integrity_review import ready as integrity_ready
    return state.get('project_integrity_status')=='PASS' and integrity_ready(state) and values(state).get('poetry_review_signature')==exact_signature(state)
