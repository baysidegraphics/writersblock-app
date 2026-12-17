"""Biography Concept presentation; all visual rules use the master stylesheet."""
import re

def render(context,content):
    st=context['st']
    class ConceptUI:
        def __getattr__(self,name):return getattr(st,name)
        def header(self,body,*args,**kwargs):
            if re.match(r'^\W*(?:Step|Stage)\s+1',str(body),re.I):
                from .presentation import banner
                return banner(st,1)
            return st.header(body,*args,**kwargs)
        def markdown(self,body,*args,**kwargs):
            if 'wbs-development-heading-group' in str(body):
                body=re.sub(r'<div class="wbs-development-setup-note"[^>]*>.*?</div>','',str(body),flags=re.S)
            return st.markdown(body,*args,**kwargs)
    context['st']=ConceptUI()
    try:return content()
    finally:context['st']=st
