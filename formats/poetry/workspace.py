"""Six poetry stages using the established project store, Quill and navigation."""
from uuid import uuid4
from core.format_services import data,put_data,key,save_checkpoint,approve,approved_saved,coach
from .state import values,poems,update,compose,validate
STAGES={'concept_development':1,'plot_architecture':2,'scene_scripting':3,'editorial_review':4,'publisher_assessment':5,'final_manuscript':6}
TITLES=('Concept Development','Plot Architecture','Scene Scripting','Editorial & Publisher Review','Publisher & Market Readiness','Final Manuscript')
STYLE_FIELDS={
 'Free Verse':(('line_preferences','Line and stanza preferences'),('visual_arrangement','Visual arrangement')),
 'Rhymed Poetry':(('rhyme_scheme','Rhyme scheme'),('stanza_structure','Stanza structure')),
 'Sonnet':(('sonnet_type','Sonnet type'),('rhyme_scheme','Rhyme scheme'),('meter','Meter preferences')),
 'Haiku':(('haiku_approach','Traditional or contemporary approach'),('syllable_guidance','Syllable guidance')),
 'Limerick':(('rhyme_scheme','Rhyme scheme — usually AABBA'),('meter','Rhythm and meter preferences')),
 'Blank Verse':(('meter','Unrhymed meter preferences'),('stanza_structure','Stanza / section structure')),
 'Narrative Poetry':(('narrative_arc','Narrative arc'),('voice','Speaker and point of view')),
 'Spoken Word':(('performance_pacing','Performance pacing'),('pause_preferences','Pauses and breath'),('delivery_cues','Delivery cues')),
 'Poetry Collection':(),
 'Custom / Other':(('custom_structure','Author-defined poetic structure'),)}

def fields(context,rows):
    st=context['st'];raw=values(st.session_state)
    for name,label in rows:
        options={'sonnet_type':['Shakespearean','Petrarchan','Spenserian','Custom / Other'],'haiku_approach':['Traditional','Contemporary']}
        if name in options:
            choices=options[name];value=raw.get(name,choices[0]);raw[name]=st.selectbox(label,choices,index=choices.index(value) if value in choices else 0,key=key(context,'poetry',name))
        else:
            widget=key(context,'poetry',name)
            if widget not in st.session_state:st.session_state[widget]=str(raw.get(name) or '')
            raw[name]=st.text_area(label,key=widget,height=90)
    put_data(st.session_state,'poetry',raw)

def concept(context):
    st=context['st'];state=st.session_state
    from core.project_basics import render
    render(context,'poetry')
    from templates.template_poetry import STYLES
    raw=values(state);style=raw.get('poetry_style','Free Verse')
    with st.container(border=True,key='wbs_center_development'):
        _development(context,raw,style)
    from .workflow_controls import sources
    sources(context)

def _development(context,raw,style):
    st=context['st'];state=st.session_state
    from templates.template_poetry import STYLES
    st.subheader('Poetry Development Setup')
    raw['poetry_style']=st.selectbox('Poetry Style',STYLES,index=STYLES.index(style) if style in STYLES else 0,key=key(context,'poetry','style'))
    raw['theme']=st.text_area('Theme / Creative Intention',value=str(raw.get('theme') or raw.get('collection_theme') or ''),key=key(context,'poetry','theme'))
    state['story_seed']=raw['theme']
    raw['font']=st.selectbox('Poetry Font',['Courier New','Times New Roman','Arial'],index=['Courier New','Times New Roman','Arial'].index(raw.get('font','Courier New')),key=key(context,'poetry','font'))
    raw['font_size']=st.number_input('Poetry Font Size',min_value=6,max_value=72,value=int(raw.get('font_size',12)),key=key(context,'poetry','font_size'))
    put_data(state,'poetry',raw);fields(context,STYLE_FIELDS[raw['poetry_style']])
    fields(context,(('themes','Themes and Emotional Movement'),('imagery','Imagery and Motifs'),('rhythm','Rhythm, Meter and Rhyme Plan'),('stanzas','Line and Stanza Plan')))

def architecture(context):
    st=context['st'];st.subheader('Plot Architecture')
    from .workflow_controls import architecture_choices
    architecture_choices(context)
    fields(context,(('architecture','Poem / Collection Structure'),))
    if values(st.session_state).get('poetry_style')=='Poetry Collection' or values(st.session_state).get('collection_organization'):
        fields(context,(('collection_organization','Sections and Poem Ordering'),))

def composition(context):
    st=context['st'];state=st.session_state;rows=poems(state)
    st.subheader('Scene Scripting')
    work,tools=st.columns([1.15,1],gap='large')
    with work,st.container(key='wbs_poetry_current_work',border=False):
        selected=st.selectbox('Select Poem',list(range(len(rows))),format_func=lambda n:rows[n].get('title') or 'Poem '+str(n+1),key=key(context,'poetry','selected_poem'))
        p=rows[selected];ident=p['id']
        p['title']=st.text_input('Poem Title',value=str(p.get('title') or ''),key=key(context,'poetry',ident+'_title'))
        p['alignment']=st.selectbox('Poem Alignment',['Left','Center','Right'],index=['Left','Center','Right'].index(p.get('alignment','Left')),key=key(context,'poetry',ident+'_alignment'))
        editor_key=key(context,'poetry',ident+'_body')
        if editor_key not in state:state[editor_key]=p.get('text','')
        if state.get('_reference_story_preview'):
            p['text']=st.text_area('Poem Text — exact lines and stanza spacing',key=editor_key,height=400)
        else:
            from .editor import render as scene_editor
            p['text']=scene_editor(st,str(state[editor_key]),editor_key)
        update(state,rows)
        from core.text import count_words
        st.markdown('<div class="wbs-poetry-working-note">Working Manuscript Word Count: '+str(count_words(compose(rows)))+' — includes unsaved edits</div>',unsafe_allow_html=True)
        add,up,down=st.columns(3)
        with add:
            if st.button('Add Poem',key='poetry_add'):
                rows.append(dict(id=uuid4().hex,title='',text='',alignment='Left'));update(state,rows);st.rerun()
        with up:
            if st.button('Move Poem Earlier',key='poetry_up',disabled=selected==0):
                rows[selected-1],rows[selected]=rows[selected],rows[selected-1];update(state,rows);st.rerun()
        with down:
            if st.button('Move Poem Later',key='poetry_down',disabled=selected==len(rows)-1):
                rows[selected+1],rows[selected]=rows[selected],rows[selected+1];update(state,rows);st.rerun()
        from formats.novel_prose_novella.scene_workspace import image_panel
        image_panel(context,ident,editor_key)
    with tools,st.container(key='wbs_poetry_rewrite_controls',border=False):
        from .workflow_controls import writing_tools
        writing_tools(context,ident,editor_key)
    from .exports import preview
    preview(st,state)

def editorial(context):
    st=context['st'];state=st.session_state
    from .exports import preview
    from .review import run,ready,report
    from .state import exact_signature
    from core.saved_scene_state import saved_snapshot_for_session
    st.subheader('Editorial & Publisher Review')
    preview_space=st.container()
    with st.expander('Review & Correct Manuscript',expanded=False):
        rows=poems(state);original=poems(state)
        for row in rows:
            row['text']=st.text_area(row.get('title') or 'Untitled Poem',value=row['text'],height=220,key=key(context,'poetry','review_'+row['id']))
        if rows!=original:
            update(state,rows)
            raw=values(state)
            raw.pop('editorial_approval',None);raw.pop('poetry_review_signature',None)
            put_data(state,'poetry',raw)
            state['project_integrity_status']='Outdated'
            state[key(context,'poetry','accept_review')]=False
            state[key(context,'poetry','accept_integrity')]=False
    with preview_space:preview(st,state)
    from .integrity_panel import render as integrity_panel
    integrity_panel(context)
    st.subheader('Final Editorial Acceptance')
    st.checkbox('Confirm final manuscript, poem titles, order and poetic formatting.',key=key(context,'poetry','accept_review'))
    st.checkbox('Confirm the current Project Integrity Report.',key=key(context,'poetry','accept_integrity'))

def save_editorial_changes(context):
    """Save current poem corrections without granting editorial approval."""
    st=context['st'];state=st.session_state
    from core.saved_scene_state import saved_snapshot_for_session
    from .state import exact_signature
    changed=exact_signature(state)!=exact_signature(saved_snapshot_for_session(state))
    if changed:
        raw=values(state);raw.pop('editorial_approval',None);raw.pop('poetry_review_signature',None)
        put_data(state,'poetry',raw);state['project_integrity_status']='Outdated'
    if not save_checkpoint(context,'poetry'):return False
    for row in poems(state):state.pop(key(context,'poetry',row['id']+'_body'),None)
    return True


def publisher(context):
    from .publisher import render
    render(context)

def final(context):
    st=context['st'];state=st.session_state
    from core.saved_scene_state import saved_snapshot_for_session
    from .exports import preview,build_text,build_docx,build_pdf
    from .review import ready
    if not approved_saved(state,'poetry') or not ready(state):
        st.warning('Approve the exact saved poems and formatting in Editorial Review before final output.');return
    saved=saved_snapshot_for_session(state);preview(st,saved)
    from core.text import safe_download_stem
    stem=safe_download_stem(saved.get('project_title'))
    # Existing exact-revision editorial gate above remains unchanged.
    from core.final_downloads import render as downloads
    downloads(st,build_docx(saved,False),build_text(saved,False),stem,docx_key='poetry_final_docx',txt_key='poetry_final_txt')
    from core.image_pdf import available
    if available():
        with st.expander('Additional export — PDF',expanded=False):
            try:pdf=build_pdf(saved,False)
            except (ValueError,ImportError) as exc:st.warning('PDF unavailable: '+str(exc))
            else:st.download_button('Download PDF',data=pdf,file_name=stem+'.pdf',mime='application/pdf')


def footer(context,stage):
    if stage==6:return
    st=context['st'];state=st.session_state
    from core.saved_scene_state import saved_snapshot_for_session
    def save_stage():
        if stage==4:
            from .state import exact_signature
            if exact_signature(state)!=exact_signature(saved_snapshot_for_session(state)):
                return save_editorial_changes(context)
            from .review import ready
            if not ready(state) or not state.get(key(context,'poetry','accept_review')) or not state.get(key(context,'poetry','accept_integrity')):
                if not ready(state):return save_editorial_changes(context)
                st.warning('Confirm both Final Editorial Acceptance checkboxes before approval.');return False
            return approve(context,'poetry')
        if stage==5:
            from .publisher import save_pending
            if not save_pending(context):return False
        return save_checkpoint(context,'poetry',min(stage+1,5))
    current=values(state);saved=saved_snapshot_for_session(state)
    exact=bool(saved.get('current_project_id') and current==values(saved) and state.get('current_draft_output')==saved.get('current_draft_output') and state.get('project_title')==saved.get('project_title'))
    valid=not validate(state,stage>=3)
    if stage>=4:
        from .review import ready
        valid=valid and approved_saved(state,'poetry') and ready(state)
    if stage==2:valid=valid and bool(current.get('selected_plan'))
    with st.container(key='wbs_poetry_navigation',border=True):
        with st.container(key='wbs_poetry_nav_row',horizontal=True,gap='small'):
            save=st.button('SAVE',type='primary',key='poetry_save')
            go=st.button('Continue to Next Stage',key='poetry_continue',disabled=not(exact and valid)) if stage<6 else False
        if save and save_stage():st.rerun()
        if go:
            if stage<=3:
                state['_wbs_unlocked_saved_stage']=max(int(state.get('_wbs_unlocked_saved_stage') or 1),stage+1)
            target={1:'Sandbox',2:'Plot Architect',3:'Isolation Guardrail',4:'Publisher Assessment',5:'Isolation Guardrail'}[stage]
            context['wbs_request_stage_change'](target,export_view=stage==5)

def run(name,namespace):
    from core.workflow_runtime import format_context
    context=format_context('poetry',namespace);st=context['st'];state=st.session_state
    if state.get('show_saved_version_manager'):
        from core.saved_version_manager import render
        return render(context)
    stage=6 if name=='editorial_review' and state.get('export_view') else STAGES.get(name,3)
    from core.shared_presentation import render
    from core.format_presentation import render_style
    render(st);render_style(st)
    from .presentation import install,title
    install(st,stage=stage)
    from quill.modular_context import prepare
    from core.structure_ui import project_header
    project_header(context,show=False)
    prepare(state,context.get('_wbs_display_revision'))
    with st.container(key='wbs_format_visual_surface',border=False):
        main,quill=st.columns([2.65,1.15],gap='large')
        with main,st.container(key='wbs_poetry_content'):
            from formats.short_story.stage_banner import render as banner
            banner(st,stage)
            if stage!=1:title(context)
            if stage in (2,3,4,5):
                with st.container(key='wbs_poetry_working_panel',border=True):
                    if stage==5:
                        with st.container(key='wbs_poetry_publisher_surface',border=False):publisher(context)
                    else:(concept,architecture,composition,editorial,publisher,final)[stage-1](context)
            else:(concept,architecture,composition,editorial,publisher,final)[stage-1](context)
        with quill:coach(context)
    footer(context,stage)
