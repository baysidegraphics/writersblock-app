from core.format_services import edit_fields,edit_table,save_checkpoint,advance,coach,select_format
from . import FORMAT_ID,TEMPLATE
from .state import get_data
from .validation import AGE_GUIDANCE

from core.extended_concept import render_concept

def render_domain(context):
    st=context['st']
    from core.children_publication import controls
    controls(context,'concept')
    from copy import deepcopy
    fields=deepcopy([field for field in TEMPLATE['concept_fields'] if field['key']!='project_title'])
    for field in fields:
        if field['key']=='age_band':field['options']=['3–4','5–6','6–8','7–9']
    edit_fields(context,FORMAT_ID,fields,columns=2)
    values=get_data(st.session_state);guidance=AGE_GUIDANCE.get(values.get('age_band'),{})
    from .concept_style import note
    note(st,guidance.get('guidance','Choose an age band.')+' Use this book on paper with an adult; answers and progress are checked by the teacher.','output')
    from .teacher_setup import vocabulary,references
    vocabulary(context)
    with st.expander('Teaching References',expanded=False):
        references(context)


def render(context):
    from .concept_style import render as render_page_style
    from .teacher_setup import ConceptUI
    page=dict(context);page['st']=ConceptUI(context['st'])
    template={**TEMPLATE,'description':''}
    return render_page_style(page,lambda:render_concept(page,FORMAT_ID,template,render_domain))
