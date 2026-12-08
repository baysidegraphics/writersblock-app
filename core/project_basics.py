"""Approved shared Project Basics presentation over existing project state.

Subtitle metadata lives in the existing format_template_values JSON. This
module never saves, creates a revision, renames a saved project or assigns a
series. Existing explicit controls retain those responsibilities.
"""
from core.format_services import data,put_data

SUBTITLE_KEY='project_subtitle'
PROJECT_BASICS_STYLE = """<style>
/* Approved Project Basics and Development headers only; no sidebar/Quill rules. */
 .st-key-wbs_center_project_basics [data-testid="stMarkdownContainer"] h3,
.st-key-wbs_center_development [data-testid="stMarkdownContainer"] h3,
div[data-testid="stColumn"]:has(.wbs-concept-form-anchor):not(:has(.wbs-quill-v18-marker))
:is(.st-key-wbs_center_project_basics,.st-key-wbs_center_development)
[data-testid="stMarkdownContainer"] h3 {
    background: #1B3658 !important;
    color:#ffffff !important;
    border-radius:5px !important;
    padding:.55rem .7rem !important;
    margin:0 0 .6rem !important;
}
.st-key-wbs_center_project_basics {
    background:#E3DACA !important;
    border:1px solid #a0a0a0 !important;
    border-radius:12px !important;
    box-sizing:border-box !important;
    padding:.85rem 1rem !important;
}
.st-key-wbs_project_basics_type [data-testid="stRadio"] [role="radiogroup"] {
    display:grid !important;
    grid-template-columns:repeat(2,minmax(0,1fr)) !important;
    width:100% !important;
    max-width:34rem !important;
    margin-inline:auto !important;
    gap:.65rem !important;
    align-items:stretch !important;
}
.st-key-wbs_project_basics_type [data-testid="stRadio"] [role="radiogroup"] > label {
    width:100% !important;
    min-width:0 !important;
    height:2.75rem !important;
    min-height:2.75rem !important;
    box-sizing:border-box !important;
    margin:0 !important;
    justify-content:center !important;
    align-items:center !important;
    white-space:nowrap !important;
}
.st-key-wbs_project_basics_type [data-testid="stRadio"] [role="radiogroup"] > label p,
.st-key-wbs_project_basics_type [data-testid="stRadio"] [role="radiogroup"] > label span {
    white-space:nowrap !important;
}
.st-key-wbs_project_basics_series [data-testid="stExpander"] {
    margin:0 !important;
}
</style>"""


def subtitle(context,fmt):
    st=context['st'];state=st.session_state;values=data(state,fmt)
    current=str(values.get(SUBTITLE_KEY) or '')
    widget=context['get_active_format_widget_key'](SUBTITLE_KEY)
    text=st.text_input('Subtitle / Description',value=current,key=widget,
                       help='Optional project description. The project title and revision number remain unchanged.')
    # An untouched empty field must not dirty historical saved revisions.
    if text!=current:
        values[SUBTITLE_KEY]=text;put_data(state,fmt,values)
    return text


def title(context,fmt):
    st=context['st'];state=st.session_state
    project=str(context['get_active_project_id']() or '')
    if project:
        anchor=str(state.get('_wbs_loaded_project_title') or '').strip() if str(state.get('_wbs_loaded_project_id') or '')==project else ''
        if anchor and state.get('project_title')!=anchor:state['project_title']=anchor
        name=context['get_project_title']()
        # Saved titles retain the existing Rename Project workflow.
        st.text_input('Project Title',value=name,disabled=True,
                      key=context['get_active_format_widget_key']('project_basics_title_'+context['get_text_signature'](name)[:12]))
    else:
        state['project_title']=st.text_input('Project Title',value=state.get('project_title') or '',
            key='project_title_input').strip()


def writing_format(context,fmt):
    from template_registry import FORMAT_OPTIONS,get_template,get_quill_instructions,get_format_display_name
    from wbs_format_guard import FORMAT_LEGACY
    st=context['st'];state=st.session_state;from template_registry import selectable_formats
    options=[name for name,_ in selectable_formats(fmt)]
    saved=bool(context['get_active_project_id']())
    if 'wbs_format_template_selector' not in state:state['wbs_format_template_selector']=fmt
    selected=st.selectbox('Writing Format',options,index=options.index(fmt),format_func=get_format_display_name,
        key=context['get_active_format_widget_key']('writing_format_display') if saved else 'wbs_format_template_selector')
    if selected!=fmt:
        if saved:
            from core.format_adaptation import begin_adaptation
            try:
                begin_adaptation(context,selected)
            except ValueError as exc:
                st.warning(str(exc));return
            st.rerun()
            return
        # Preserve optional draft metadata while choosing a format before save.
        current=data(state,fmt);all_values=dict(state.get('format_template_values') or {})
        destination=dict(all_values.get(selected) or {})
        if SUBTITLE_KEY in current and SUBTITLE_KEY not in destination:
            destination[SUBTITLE_KEY]=current[SUBTITLE_KEY];all_values[selected]=destination
            state['format_template_values']=all_values
        state.update(active_format_id=selected,format_type=FORMAT_LEGACY[selected],
            active_format_template=get_template(selected),quill_format_instructions=get_quill_instructions(selected),
            quill_format_name=get_format_display_name(selected))
        st.rerun()


def project_type(context,fmt):
    st=context['st'];state=st.session_state;project=str(context['get_active_project_id']() or '')
    membership=context['get_series_metadata_by_project']() if context['get_current_user_id']() else {}
    member=membership.get(project) or {};registered=str(member.get('series_name') or '').strip()
    # Preserve recovered historical membership when the read-only catalog is incomplete.
    if project and not registered and state.get('project_scope')=='Book in a Series':
        registered=str(state.get('series_name') or '').strip()
    options=['Standalone Book','Book in a Series']
    saved_scope=options[1] if registered else options[0]
    default=saved_scope if project else str(state.get('project_scope') or options[0])
    scope=(project or 'new',str(state.get('_wbs_active_saved_session_row_id') or ''),registered)
    if state.get('_wbs_simple_series_context')!=scope or 'project_scope_selector' not in state:
        state['_wbs_simple_series_context']=scope;state['project_scope_selector']=default if default in options else options[0]
        state['wbs_confirm_series_link']=False;state['wbs_confirm_series_removal']=False
        state.pop('wbs_simple_series_choice',None);state.pop('wbs_simple_series_new_name',None)
    with st.container(key='wbs_project_basics_type',gap='small'):
        chosen=st.radio('Project Type',options,
            horizontal=True,width='stretch',key='project_scope_selector',format_func=lambda value:'Standalone Story' if value==options[0] else 'Story in a Series')
    if not project:state['project_scope']=chosen
    elif registered:
        state['project_scope']=saved_scope;state['series_name']=registered
        state['series_key']=context['make_series_key'](registered)
        if member.get('series_book_number'):state['series_book_number']=int(member['series_book_number'])
    # A saved project's series remains governed by the original explicitly
    # confirmed Save Project to Series action; browsing a radio never assigns it.
    return chosen


def series_assignment(context,fmt,chosen):
    st=context['st'];state=st.session_state;project=str(context['get_active_project_id']() or '')
    with st.container(key='wbs_project_basics_series',gap='small'):
        if project:
            context['render_save_open_project_to_series']()
            actual='Book in a Series' if str(state.get('series_name') or '').strip() else 'Standalone Book'
            if chosen!=actual and not context.get('_hide_series_confirmation_caption'):st.caption('Confirm saved-project series changes with Save Project to Series.')
            return
        if chosen!='Book in a Series':
            state['series_name']='';state['series_key']='';state['series_reference_ids']=[]
            return
        known=list(context['get_existing_series_names']());options=known+['Create New Series']
        existing=str(state.get('series_name') or '')
        if 'wbs_simple_series_choice' not in state:
            state['wbs_simple_series_choice']=existing if existing in known else 'Create New Series'
        left,right=st.columns([1,1],gap='small')
        with left:choice=st.selectbox('Select Series:',options,key='wbs_simple_series_choice')
        with right:
            selected=st.text_input('New Series Name:',key='wbs_simple_series_new_name',max_chars=80).strip() if choice=='Create New Series' else choice
        state['series_name']=selected;state['series_key']=context['make_series_key'](selected)
        state['series_continuity_mode']='Strict'
        if selected:
            state['series_book_number']=context['get_next_series_book_number'](selected)
            candidates=context['get_series_reference_candidates']()
            project_ids=context['get_unambiguous_series_project_ids'](state['series_key'],before_number=state['series_book_number'])
            state['series_reference_ids']=[c['id'] for c in candidates if str(c.get('project_id')) in project_ids]
            state['series_selection_signature']=str(state['series_key'])+':'+str(state['series_book_number'])
        else:
            state['series_reference_ids']=[]
            st.caption('Enter a series name before saving the project.')


def render(context,fmt,*,series_only_when_selected=True):
    st=context['st']
    # Native 1:6:1 columns center the panel at approximately 75% of the working column.
    with st.container(key='wbs_project_basics_alignment',gap='small'):
        _,middle,_=st.columns([1,6,1],gap='small')
        with middle:
            with st.container(border=True,key='wbs_center_project_basics',gap='small'):
                st.markdown('### Project Basics')
                left,right=st.columns([3,2],gap='small',vertical_alignment='top')
                with left:title(context,fmt)
                with right:subtitle(context,fmt)
                _,format_column,_=st.columns([1,2,1],gap='small')
                with format_column:writing_format(context,fmt)
                chosen=project_type(context,fmt)
                if not series_only_when_selected or chosen=='Book in a Series':
                    series_assignment(context,fmt,chosen)
                state=st.session_state
                if state.get('_wbs_saved_concept_missing_fields'):
                    with st.expander('Historical Development Setup details',expanded=False):
                        st.caption('Some settings were not included in the historical saved project. Current template defaults are not verified original choices.')
                if state.get('_wbs_series_conflict_for_review'):
                    st.caption('Historical series positions differed. Saved stories were not changed; use the existing Series Assignment controls to confirm changes.')
