from core.format_services import data,key,edit_table,save_scene,coach,advance
from core.domain_validation import number
from . import FORMAT_ID
from .scenes import completed_blocks
from .validation import AGE_GUIDANCE

def render(context):
    st=context['st'];st.header('3. Educational Story, Questions and Printable Exercises')
    values=data(st.session_state,FORMAT_ID)
    st.caption(AGE_GUIDANCE.get(values.get('age_band'),{}).get('guidance','Choose ages 3–9 in Learning Setup.'))
    numbers=sorted({number(row.get('unit_number')) for row in values.get('units') or [] if number(row.get('unit_number'))})
    if not numbers:st.info('Organize learning units before writing the story.');return
    from core.children_publication import controls,illustration_controls,spec
    from core.children_arrangements import STYLES,thumbnail
    from .master_style import section
    with st.container(border=True,key='wbs_edu_book_setup'):
        section(st,'Book Setup and Illustration Layout')
        controls(context,'scene')
        st.caption(str(len(numbers))+' planned learning units. Native unit and activity pages are retained; no 16/32-page limit is imposed.')
        for index,(column,style) in enumerate(zip(st.columns(5),STYLES),1):
            with column:
                dimensions=spec(st.session_state)
                st.image(thumbnail(style,dimensions['width'],dimensions['height']),width='stretch')
                st.markdown('**'+str(index)+' — '+STYLES[style]+'**')
        illustration_controls(context,'education-unit',numbers)
    with st.expander('Page and Learning-Unit Navigator',expanded=False):
        selected=st.selectbox('Learning Unit',numbers,key=key(context,FORMAT_ID,'unit_selected'))
        st.caption('Plan learning-unit order and printed choice destinations in Stage 2. Questions, activities and answer guidance remain below the editor.')
    titles={number(row.get('unit_number')):str(row.get('title') or '') for row in values.get('units') or []}
    blocks=completed_blocks(st.session_state.get('scene_blocks') or {})
    from .rewrite_controls import apply_pending,render as rewrite
    editor_key=key(context,FORMAT_ID,'unit_text_'+str(selected))
    apply_pending(context,selected,editor_key)
    left,right=st.columns([.6,.4],gap='large')
    with left,st.container(border=True,key='wbs_edu_manuscript_editor'):
        section(st,'Learning Unit '+str(selected)+(' — '+titles[selected] if titles.get(selected) else ''))
        from .page_turn_editor import instructions,editor
        instructions(st)
        text=editor(st,blocks.get(selected,st.session_state.get('current_draft_output','') if not blocks else ''),editor_key)
        st.caption('To identify an illustration location, type [Insert Image: description] inline.')
    with right,st.container(border=True,key='wbs_edu_rewrite_controls'):
        rewrite(context,selected,text)
    with st.expander('Questions, Adult Guidance and Printable Activities',expanded=False):
        edit_table(context,FORMAT_ID,'questions','Questions and Adult Answer Guidance',('question_id','unit_number','prompt','answer_or_guidance'))
        edit_table(context,FORMAT_ID,'activities','Printable Activities and Exercises',('activity_id','unit_number','title','instructions','materials','adult_steps','answer_or_observation','safety_notes','exercise_type'))
    if st.button('Save Story Unit And Activities',key='edu_scene_save',type='primary'):
        try:
            if save_scene(context,FORMAT_ID,selected,text) and set(numbers)<=set(completed_blocks(st.session_state.get('scene_blocks') or {})):
                advance(context,'Isolation Guardrail')
        except ValueError as exc:st.warning(str(exc))
    if st.button('Open Educational Editorial Review',key='edu_to_review'):advance(context,'Isolation Guardrail')
    coach(context)
