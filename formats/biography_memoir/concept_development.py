from core.format_services import edit_fields
from . import FORMAT_ID,TEMPLATE

from core.extended_concept import render_concept

def render_domain(context):
    st=context['st']
    edit_fields(context,FORMAT_ID,[field for field in TEMPLATE['concept_fields'] if field['key']!='project_title'],columns=2)
    from .research_page import navigation_key
    with st.container(key='wbs_bio_research_link',horizontal=True,horizontal_alignment='center',gap=None):
        if st.button('Research & Reference Files',key=navigation_key(context,'open'),width='content'):
            # Defer navigation until the rest of Concept has collected live edits.
            context['_biography_open_research']=True


def render(context):
    from .research_page import current_view,navigate,render as render_research
    if current_view(context)=='research':return render_research(context)
    from .concept_style import render as render_page_style
    result=render_page_style(context,lambda:render_concept(context,FORMAT_ID,TEMPLATE,render_domain))
    if context.pop('_biography_open_research',False):navigate(context,'research')
    return result
