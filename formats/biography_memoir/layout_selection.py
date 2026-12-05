"""Biography Concept's illustrated, single-choice layout selector."""
from core.image_placement import settings,KEY
from core.publication_choices import choices,selected,thumbnail
from core.structure_ui import widget_key


def choose(context,layout,identity):
    state=context['st'].session_state
    if (state.get('active_format_id')!='biography_memoir'
            or identity!=(state.get('current_project_id'),state.get('_wbs_active_saved_session_row_id'))):return
    if layout not in dict(choices(state)):raise ValueError('Unknown Biography layout')
    raw=settings(state);raw['layout_style']=layout;state[KEY]=raw
    for option,label in choices(state):
        state[widget_key(state,'biography_layout_'+option)]=option==layout


def render(context):
    st=context['st'];state=st.session_state
    if state.get('active_format_id')!='biography_memoir':raise ValueError('Biography layout selector used for another format')
    options=choices(state)
    current=selected(state)
    identity=(state.get('current_project_id'),state.get('_wbs_active_saved_session_row_id'))
    st.markdown(CSS,unsafe_allow_html=True)
    with st.container(key='wbs_bio_layout_selection',border=False,gap='small'):
        st.subheader('Select Your Desired Layout')
        with st.container(key='wbs_bio_layout_gallery',border=False,gap='small'):
            for column,(layout,label) in zip(st.columns(3,gap='medium'),options):
                with column:
                    with st.container(horizontal=True,horizontal_alignment='center',gap=None):
                        st.image(thumbnail(layout,label),width=160)
                    with st.container(horizontal=True,horizontal_alignment='center',gap=None):
                        control=widget_key(state,'biography_layout_'+layout)
                        if control not in state:state[control]=current==layout
                        st.checkbox(label,key=control,on_change=choose,args=(context,layout,identity))


CSS='''<style>
body .st-key-wbs_bio_layout_selection.st-key-wbs_bio_layout_selection.st-key-wbs_bio_layout_selection.st-key-wbs_bio_layout_selection.st-key-wbs_bio_layout_selection h3 {
 display:block!important;width:100%!important;background:#1B3658!important;color:#FFFFFF!important;
 -webkit-text-fill-color:#FFFFFF!important;font-size:1.2rem!important;font-weight:700!important;
 padding:.55rem .7rem!important;border-radius:5px!important;line-height:1.3!important;box-sizing:border-box!important;margin:0!important;
}
body .st-key-wbs_bio_layout_selection.st-key-wbs_bio_layout_selection.st-key-wbs_bio_layout_selection.st-key-wbs_bio_layout_selection.st-key-wbs_bio_layout_selection h3 * {
 color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;
}
body .st-key-wbs_bio_layout_gallery.st-key-wbs_bio_layout_gallery.st-key-wbs_bio_layout_gallery.st-key-wbs_bio_layout_gallery {
 padding-top:.75rem!important;margin-top:0!important;box-sizing:border-box!important;
}
body .st-key-wbs_bio_layout_selection.st-key-wbs_bio_layout_selection [data-testid="stCheckbox"] label p {
 color:#000000!important;font-weight:700!important;text-align:center!important;
}
body .st-key-wbs_bio_layout_selection.st-key-wbs_bio_layout_selection.st-key-wbs_bio_layout_selection.st-key-wbs_bio_layout_selection
 [data-testid="stCheckbox"] label[data-baseweb="checkbox"] > span:first-of-type {
 background-color:#FFFFFF!important;border:2px solid #000000!important;border-radius:3px!important;
 width:18px!important;height:18px!important;opacity:1!important;
}
body .st-key-wbs_bio_layout_selection.st-key-wbs_bio_layout_selection.st-key-wbs_bio_layout_selection.st-key-wbs_bio_layout_selection
 [data-testid="stCheckbox"] label[data-baseweb="checkbox"]:has(input:not(:checked)) > span:first-of-type {
 background-image:none!important;
}
body .st-key-wbs_bio_layout_selection.st-key-wbs_bio_layout_selection.st-key-wbs_bio_layout_selection.st-key-wbs_bio_layout_selection
 [data-testid="stCheckbox"] label[data-baseweb="checkbox"]:has(input:checked) > span:first-of-type {
 background-image:url("data:image/svg+xml,%3Csvg xmlns='http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg' viewBox='0 0 18 18'%3E%3Cpath d='M3 9l4 4 8-8' fill='none' stroke='%23000000' stroke-width='2'/%3E%3C/svg%3E")!important;
}
</style>'''
