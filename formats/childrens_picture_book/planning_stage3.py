"""Owner-approved four-step Picture Book Stage 3. Existing engines/save gates retained."""
from core.writer_credit_runtime import generate_content as credit_generate, action_scope
from copy import deepcopy
from html import escape
import hashlib,json
from . import planning
from .page_turns import author_source, working_key, pages, TOKEN
from core.structure_ui import widget_key

MODES=['Creative Story Rewrite','Simplify Language for Target Age','Improve Read-Aloud Flow','Strengthen Rhythm and Repetition','Improve Rhyme','Improve Character Dialogue','Strengthen Emotional Engagement','Strengthen Page Turns','Improve Text and Illustration Balance','Reinforce Story Message']
LENGTHS=['Keep Current Length','Shorten Text','Expand Text','Fit Selected Page Layout']
STYLES=['Use Current Project Style','Narration Forward','Balanced Narration and Dialogue','Dialogue Forward','Simple Read-Aloud Style','Rhythmic and Repetitive Style']


def signature(plan):return hashlib.sha256(json.dumps(plan,sort_keys=True,ensure_ascii=False).encode()).hexdigest()


def preview(context,source,plan,options):
    state=context['st'].session_state
    if options['direct']:replacement=options['direction']
    else:
        context['require_product_access']('rewrite')
        backend=state.get('backend');client=getattr(backend,'client',None);model=getattr(backend,'model_name',None)
        if client is None or not model:raise ValueError('The writing service is unavailable. The original story is retained.')
        development=context['get_active_format_development_context']()
        from .page_budget import maximum
        prompt=("Rewrite this existing CHILDREN'S PICTURE BOOK STORY, not a new story. Return only story text and editable [Page Turn] markers. "
                "Respect target reading age, reading level, existing characters, continuity, rhythm, rhyme, language and author instructions. "
                "Never generate, insert, delete, move or replace image assets. Illustration descriptions are separate planning instructions, not story prose. "
                f"Mode: {options['mode']}. Target text length: {options['length']}. Narration / dialogue style: {options['style']}. "
                f"Project development: {development}. Maximum words per page: {maximum(state) or 'project requirements'}. "
                f"Allocated pages: {plan['page_count']}. Page layout assignments: {plan['layouts']}. "
                f"Preserve page turns and illustration layouts: {options['preserve']}. "
                +('Retain every existing page boundary in its current sequence. Do not add or remove page-turn markers. ' if options['preserve'] else 'Page turns may change only as required by the author. Do not delete story content to fit an allocation. ')
                +f"Author direction: {options['direction']}\n\nCOMPLETE EXISTING STORY:\n{source}")
        response=credit_generate(client.models, wbs_action='page_turn_preview',model=model,contents=prompt)
        replacement=str(getattr(response,'text','') or '')
    if not replacement.strip():raise ValueError('No replacement story was supplied. Original retained.')
    if options['preserve'] and len(pages(replacement))!=len(pages(source)):
        raise ValueError('The rewrite changed page-turn boundaries while preservation was selected. Original retained.')
    return dict(source=source,proposal=replacement,plan_signature=signature(plan),preserve=options['preserve'])


def accept(state,proposal):
    current=state.get(working_key(state),author_source(state))
    if proposal['source']!=current or proposal['plan_signature']!=signature(planning.work(state)):
        raise ValueError('The story or layout plan changed. Preview again before accepting.')
    if proposal['preserve']:
        from .rewrite_controls import accept as accept_pages
        accept_pages(state,dict(source=current,proposal=proposal['proposal'],numbers=list(range(1,len(pages(current))+1))),current)
    else:
        state[working_key(state)]=proposal['proposal']
        state.pop(widget_key(state,'picture_accepted_pages'),None)
        counter=widget_key(state,'editor_replacement');state[counter]=int(state.get(counter,0))+1


def heading(st,text):st.markdown('<div class="wbs-p47-step-heading">'+escape(text)+'</div>',unsafe_allow_html=True)


def render(context):
    st=context['st'];state=st.session_state;plan=planning.work(state)
    key=lambda name:widget_key(state,'p47_'+name)
    source_key=working_key(state)
    if source_key not in state:state[source_key]=author_source(state)
    def set_option(field,widget):
        planning.work(state)[field]=state[widget]
    def set_assignment(number,widget):
        current=planning.work(state)
        try:updated=planning.assign(current,number,state[widget])
        except ValueError as exc:state[key('assignment_error')]=str(exc);updated=current
        state[widget_key(state,'picture_planning_work')]=updated
        for n in range(1,33):state[key('layout_'+str(n))]=updated['layouts'].get(str(n),0)
    with st.container(key='wbs_p47_setup',border=False):
        heading(st,'STEP 1 — Picture Book Setup')
        left,right=st.columns(2,gap='large')
        with left:
            options=list(context['PICTURE_BOOK_PAGE_SIZES'])
            size=st.selectbox('Picture Book Size',options,index=options.index(plan['size']),key=key('size'),on_change=set_option,args=('size',key('size')))
        with right:
            count=st.radio('Number of Pages',[16,32],index=0 if plan['page_count']==16 else 1,horizontal=True,format_func=lambda n:str(n)+' Pages',key=key('page_count'),on_change=set_option,args=('page_count',key('page_count')))
    with st.container(key='wbs_p47_references',border=False):
        heading(st,'STEP 2 — Illustration Layout Options')
        for start in (1,4):
            for column,number in zip(st.columns(3,gap='small'),range(start,start+3)):
                with column:
                    st.markdown('<div class="wbs-p47-layout-reference"><b>'+str(number)+'</b>'+planning.diagram(number)+'<strong>'+planning.TITLES[number]+'</strong></div>',unsafe_allow_html=True)
    with st.container(key='wbs_p47_page_layout',border=False):
        heading(st,'STEP 3 — Book Page Layout')
        error=state.pop(key('assignment_error'),None)
        if error:st.warning(error)
        for start in range(1,plan['page_count']+1,3):
            for column,number in zip(st.columns(3,gap='small'),range(start,min(start+3,plan['page_count']+1))):
                active=number<=plan['page_count'];assigned=plan['layouts'].get(str(number),0)
                with column,st.container(key='wbs_p47_page_'+str(number),border=False):
                    st.markdown('<span class="wbs-p47-page-state '+('assigned' if assigned else 'unassigned')+(' inactive' if not active else '')+'" style="display:none"></span><div class="wbs-p47-card-title">Page '+str(number)+'</div>',unsafe_allow_html=True)
                    if active:
                        choice=st.selectbox('Layout for Page '+str(number),[0,*planning.TITLES],index=[0,*planning.TITLES].index(assigned),format_func=lambda n:'Select Layout' if not n else str(n)+' — '+planning.TITLES[n],label_visibility='collapsed',key=key('layout_'+str(number)),on_change=set_assignment,args=(number,key('layout_'+str(number))))
                        st.markdown(planning.diagram(assigned) if assigned else '<div class="wbs-p47-unassigned">Not assigned</div>',unsafe_allow_html=True)
                    else:st.markdown('<div class="wbs-p47-unassigned">Inactive</div>',unsafe_allow_html=True)
    with st.container(key='wbs_p47_story',border=False):
        heading(st,'STEP 4 — Story Editing & Page Turns')
        left,right=st.columns([.6,.4],gap='small')
        with left,st.container(key='wbs_p47_editor_section',border=False):
            st.markdown('<div class="wbs-p47-working-heading">Page Turn Editor</div>',unsafe_allow_html=True)
            from .planning_editor import render as native_editor
            source=native_editor(st,state[source_key],key('editor_'+str(state.get(widget_key(state,'editor_replacement'),0))),source_key,plan['page_count'])
            state[source_key]=source
        with right,st.container(key='wbs_p47_rewrite_section',border=False):
            st.markdown('<div class="wbs-p47-working-heading">Picture Book Rewrite Controls</div>',unsafe_allow_html=True)
            mode=st.selectbox('Rewrite Mode',MODES,key=key('mode'))
            length=st.selectbox('Target Text Length',LENGTHS,key=key('length'))
            style=st.selectbox('Narration / Dialogue Style',STYLES,key=key('style'))
            preserve=st.checkbox('Preserve Page Turns and Illustration Layouts',value=True,key=key('preserve'))
            direct=st.checkbox('Direct Script Change / Obey My Instructions Exactly',key=key('direct'))
            direction=st.text_area('Specific Rewrite Direction',height=130,key=key('direction'))
            if st.button('Preview Rewritten Story',key=key('preview'),type='primary',use_container_width=True):
                try:state[key('proposal')]=preview(context,source,plan,dict(mode=mode,length=length,style=style,preserve=preserve,direct=direct,direction=direction))
                except Exception as exc:st.error(str(exc))
            proposal=state.get(key('proposal'))
            if proposal:
                st.text_area('Review Proposed Story',value=proposal['proposal'],disabled=True,height=260,key=key('review_'+hashlib.sha256(proposal['proposal'].encode()).hexdigest()[:12]))
                a,b=st.columns(2)
                with a:
                    if st.button('Accept Rewrite',key=key('accept'),type='primary'):
                        try:accept(state,proposal)
                        except ValueError as exc:st.error(str(exc))
                        else:state.pop(key('proposal'),None);st.rerun()
                with b:
                    if st.button('Discard Preview',key=key('discard')):state.pop(key('proposal'),None);st.rerun()
            with st.expander('Edit Story Text Manually',expanded=False):
                manual_key=key('manual')
                if state.get(key('manual_source'))!=source:state[manual_key]=source;state[key('manual_source')]=source
                def manual_changed():
                    state[source_key]=state[manual_key]
                    counter=widget_key(state,'editor_replacement');state[counter]=int(state.get(counter,0))+1
                st.text_area('Complete Story Text',key=manual_key,height=300,on_change=manual_changed)
    with st.container(key='wbs_p47_actions',horizontal=True,horizontal_alignment='center',gap='medium'):
        if st.button('SAVE',key=key('save'),type='primary',disabled=bool(state.get('demo_mode'))):
            try:planning.save(context)
            except Exception as exc:st.error(str(exc))
            else:st.rerun()
        from core.save_continue import continuation_ready,continue_stage
        enabled=planning.clean(state) and continuation_ready(context,'scene_scripting')
        if st.button('Move to Next Stage',key=key('continue'),type='primary',disabled=not enabled):
            if planning.clean(state):continue_stage(context,'scene_scripting')
