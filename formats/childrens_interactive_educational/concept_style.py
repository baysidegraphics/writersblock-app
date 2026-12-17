"""Educational Concept uses the approved scoped master styling."""
from html import escape
from .master_style import STYLE

def note(st,text,kind):
    return st.markdown('<p class="wbs-edu-note">'+escape(str(text))+'</p>',unsafe_allow_html=True)

def render(context,content):
    context['st'].markdown(STYLE,unsafe_allow_html=True)
    return content()
