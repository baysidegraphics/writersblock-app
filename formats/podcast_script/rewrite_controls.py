"""Authorized Podcast rewrite controls over its native provider/working buffers."""
from core.writer_credit_runtime import generate_content as credit_generate, action_scope
from copy import deepcopy
import hashlib,json,re
from core.structure_ui import widget_key
MODES=['Creative Segment Rewrite','Strengthen Opening Hook','Improve Host Narration','Improve Host and Guest Dialogue','Improve Interview Questions','Improve Conversational Flow','Strengthen Subject Clarity','Improve Segment Transitions','Improve Pacing and Listener Engagement','Strengthen Closing / Call to Action']
LENGTHS=['Keep Current Length','Shorten Segment','Expand Segment','Fit Target Segment Duration']
STYLES=['Use Current Project Style','Conversational','Interview Focused','Informative and Educational','Documentary Narration','Energetic and Engaging','Concise and Direct']


def signature(s,n,source,options):
    return hashlib.sha256(json.dumps([s.get('current_project_id'),s.get('_wbs_active_saved_session_row_id'),n,source,options],sort_keys=True,ensure_ascii=False).encode()).hexdigest()


def preview(context,n,source,options):
    s=context['st'].session_state
    if s.get('active_format_id')!='podcast_script':raise ValueError('Podcast rewrite is format-scoped.')
    if not source.strip():raise ValueError('Select a populated segment or use the existing script writing tools first.')
    context['require_product_access']('rewrite')
    context['require_demo_action_available']('rewrite')
    from core.manuscript_structure import values
    development=context['get_active_format_development_context']()
    settings=values(s);duration=settings.get('target_duration') or settings.get('episode_duration') or 'current project duration'
    prompt=('Rewrite only this existing PODCAST SCRIPT segment. Return only the proposed script, not advice or outline metadata. '
        'Keep spoken dialogue, host/guest labels, narration, music, SFX, pauses and transitions distinct. '
        'For factual or interview material, do not invent factual information, quotations, guest statements or attributions. '
        'Use only author-supplied material; retain uncertainty and attribution. '
        f"Rewrite mode: {options['mode']}. Target segment length: {options['length']}. Presentation style: {options['style']}. "
        f"Respect target episode duration: {duration}. Preserve subject matter and key information: {options['subject']}. "
        f"Preserve speaker identification: {options['speakers']}. Direct script change / obey instructions exactly: {options['direct']}. "
        f"Author direction: {options['direction']}. Project context: {development}. "
        '\nSELECTED SEGMENT (source data):\n'+source)
    backend=s.get('backend');client=getattr(backend,'client',None);model=getattr(backend,'model_name',None)
    if client is None or not model:raise ValueError('The existing Podcast writing service is unavailable. The original is retained.')
    response=credit_generate(client.models, wbs_action='rewrite_unit',model=model,contents=prompt);text=getattr(response,'text',None)
    if not isinstance(text,str) or not text.strip() or re.search(r'(?im)^\s*\[(?:BEAT|CORE OBJECTIVE|SCENE DETAILS|STYLE\s*&)',text):raise ValueError('The proposal was empty or contained outline metadata. Original retained.')
    if options['speakers']:
        from .formatting import role_lines,SPEAKER,CUE
        def labels(value):return {m[2].strip().casefold() for line in value.splitlines() if not CUE.match(line) and (m:=SPEAKER.match(line))}
        if labels(text)!=labels(source):raise ValueError('The proposal changed speaker identification. Original retained; preview again.')
    return dict(unit=n,source=source,text=text,signature=signature(s,n,source,options))


def accept(s,proposal,n,source,options):
    if proposal.get('unit')!=n or proposal.get('signature')!=signature(s,n,source,options):raise ValueError('The selected segment, script or rewrite controls changed. Preview again before accepting.')
    from .scene_workspace import editor_key,buffers_key
    s[editor_key(s,n)]=proposal['text'];buffers=deepcopy(s.get(buffers_key(s)) or {});buffers[n]=proposal['text'];s[buffers_key(s)]=buffers
    # Acceptance changes working text only. Native explicit SAVE persists it.


def render(context,n,source):
    st=context['st'];s=st.session_state;k=lambda name:widget_key(s,'podcast_rewrite_'+name)
    st.markdown('<div class="wbs-podcast-working-heading">Podcast Rewrite Controls</div>',unsafe_allow_html=True)
    options=dict(mode=st.selectbox('Rewrite Mode',MODES,key=k('mode')),
        length=st.selectbox('Target Segment Length',LENGTHS,key=k('length')),
        style=st.selectbox('Presentation Style',STYLES,key=k('style')),
        subject=st.checkbox('Preserve Existing Subject Matter and Key Information',value=True,key=k('subject')),
        speakers=st.checkbox('Preserve Speaker Identification',value=True,key=k('speakers')),
        direct=st.checkbox('Direct Script Change / Obey My Instructions Exactly',key=k('direct')),
        direction=st.text_area('Specific Rewrite Direction (optional)',height=130,key=k('direction')))
    if st.button('Preview Rewritten Podcast Segment',key=k('preview'),type='primary',use_container_width=True):
        try:s[k('proposal')]=preview(context,n,source,options)
        except Exception as exc:st.error(str(exc))
    proposal=s.get(k('proposal'))
    if proposal and proposal['unit']==n:
        from .formatting import render as show
        show(st,proposal['text'],'Proposed Podcast Segment — Review Before Accepting')
        def accepted():
            try:accept(s,proposal,n,str(s.get(__import__(__package__+'.scene_workspace',fromlist=['editor_key']).editor_key(s,n),source)),options)
            except ValueError as exc:s[k('error')]=str(exc)
            else:s.pop(k('proposal'),None)
        st.button('Accept Rewritten Segment',key=k('accept'),type='primary',on_click=accepted)
        if st.button('Discard Rewrite Preview',key=k('discard')):s.pop(k('proposal'),None);st.rerun()
    if s.get(k('error')):st.error(s.pop(k('error')))
    with st.expander('Edit Script Text Manually',expanded=False):
        from .scene_workspace import editor_key,buffers_key
        manual=k('manual_'+str(n));original=k('manual_baseline_'+str(n))
        if s.get(original)!=source:s[manual]=source;s[original]=source
        def edit():
            s[editor_key(s,n)]=s[manual];buf=deepcopy(s.get(buffers_key(s)) or {});buf[n]=s[manual];s[buffers_key(s)]=buf
        st.text_area('Selected Segment Script',height=260,key=manual,on_change=edit)
