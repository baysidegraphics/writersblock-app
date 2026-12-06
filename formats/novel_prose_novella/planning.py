"""Advanced blueprint planning within Novel/Novella, saved as optional metadata."""
from core.format_services import data,put_data,key
FIELDS=(('structure_model','Structure / Act Model'),('character_arcs','Character Arcs'),('plot_threads','Subplots and Plot Threads'),('chapter_plan','Chapter and Scene Plan'),('turning_points','Turning Points and Midpoint'),('continuity','Continuity and Research Notes'),('payoffs','Climax, Resolution and Payoffs'))
def render(context):
    st=context['st'];state=st.session_state;fmt='novel_prose_novella';values=data(state,fmt)
    with st.expander('Advanced Novel Blueprint Planning',expanded=False):
        st.caption('Optional planning retained within Novel / Novella. Saving this plan never replaces manuscript scenes or generates text.')
        for name,label in FIELDS:values[name]=st.text_area(label,value=str(values.get(name) or ''),key=key(context,fmt,'blueprint_'+name))
    put_data(state,fmt,values)
