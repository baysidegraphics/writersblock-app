"""Teacher-friendly Stage 1 fields over the existing educational value schema."""
from copy import deepcopy
import re
from core.format_services import data,put_data,key
from core.domain_validation import number

class ConceptUI:
    def __init__(self,ui):self.ui=ui
    def __getattr__(self,name):return getattr(self.ui,name)
    @property
    def session_state(self):return self.ui.session_state
    def selectbox(self,label,*args,**kwargs):
        if label=='Output':kwargs['format_func']=lambda value:'Printable Interactive Activity Book' if value=='Printable Activity Book' else value
        return self.ui.selectbox(label,*args,**kwargs)
    def text_area(self,label,*args,**kwargs):
        if label=='Learning Goals':kwargs['help']='State what children will know or be able to do. Set the audience with Age Band.'
        if label=='Story Premise:':kwargs['help']='Describe the story setting, characters and events that introduce the lesson. Keep educational objectives in Learning Goals.'
        return self.ui.text_area(label,*args,**kwargs)
    def expander(self,label,*args,**kwargs):
        if label=='Format organization — Learning units':label='Learning Unit Planning — Optional'
        return self.ui.expander(label,*args,**kwargs)
    def caption(self,text,*args,**kwargs):
        if str(text).startswith(('Zero means unspecified.','Age-specific learning units retain')):return None
        return self.ui.caption(text,*args,**kwargs)
    def markdown(self,text,*args,**kwargs):
        # Keep the established navy setup header, without an empty explanatory box.
        value=str(text)
        value=re.sub(r'<div class="wbs-development-setup-note"[^>]*>\s*</div>','',value)
        return self.ui.markdown(value,*args,**kwargs)


def _change(context,name,index=None):
    st=context['st'];s=st.session_state;fmt='childrens_interactive_educational';v=data(s,fmt)
    rows=deepcopy(v.get(name) or [])
    if index is None:
        row={'word':'','meaning':'','unit_number':''} if name=='vocabulary' else {'source_id':'S'+__import__('uuid').uuid4().hex[:8],'title':'','locator':'','claims_supported':''}
        rows.append(row)
    else:rows.pop(index)
    v[name]=rows;put_data(s,fmt,v)
    prefix=key(context,fmt,'teacher_'+name+'_')
    for field in list(s):
        if str(field).startswith(prefix):s.pop(field,None)


def _rows(context,name,title,fields):
    st=context['st'];s=st.session_state;fmt='childrens_interactive_educational';v=data(s,fmt);rows=deepcopy(v.get(name) or [])
    st.subheader(title)
    if not isinstance(rows,list):st.error('The existing entries could not be displayed. They have been preserved.');return
    for index,row in enumerate(rows):
        with st.container(border=True,key='wbs_edu_teacher_'+name+'_'+str(index)):
            st.markdown('**'+('Word ' if name=='vocabulary' else 'Teaching reference ')+str(index+1)+'**')
            for field,label,multiline in fields:
                widget=key(context,fmt,'teacher_'+name+'_'+str(index)+'_'+field)
                value=str(row.get(field) or '')
                updated=(st.text_area if multiline else st.text_input)(label,value=value,key=widget)
                if field=='unit_number':
                    if updated.strip() and number(updated) is None:
                        st.error('Enter a positive learning unit number, or leave it blank for all units.')
                    row[field]=number(updated) if number(updated) is not None else updated
                else:row[field]=updated
            st.button('Remove Word' if name=='vocabulary' else 'Remove Reference',key=key(context,fmt,'remove_teacher_'+name+'_'+str(index)),on_click=_change,args=(context,name,index))
    latest=data(s,fmt);latest[name]=rows;put_data(s,fmt,latest)
    st.button('Add Word' if name=='vocabulary' else 'Add Teaching Reference',key=key(context,fmt,'add_teacher_'+name),on_click=_change,args=(context,name))


def vocabulary(context):
    st=context['st'];s=st.session_state;fmt='childrens_interactive_educational'
    rows=deepcopy(data(s,fmt).get('vocabulary') or [])
    st.subheader('Vocabulary')
    if not isinstance(rows,list):st.error('The existing entries could not be displayed. They have been preserved.');return
    st.markdown('**Word · Child-Friendly Meaning · Learning Unit**')
    for index,row in enumerate(rows):
        prefix=key(context,fmt,'teacher_vocabulary_'+str(index)+'_')
        word=str(s.get(prefix+'word',row.get('word')) or '').strip()
        meaning=' '.join(str(s.get(prefix+'meaning',row.get('meaning')) or '').split())
        unit=s.get(prefix+'unit_number',row.get('unit_number'))
        label=(word or 'New vocabulary entry')+' — '+(meaning or 'Add a child-friendly meaning')+' — '+('Unit '+str(unit) if str(unit or '').strip() else 'All units')
        with st.expander(label,expanded=not bool(word)):
            left,middle,right=st.columns([1.2,3,1],gap='small')
            with left:row['word']=st.text_input('Word',value=str(row.get('word') or ''),key=prefix+'word')
            with middle:row['meaning']=st.text_area('Child-Friendly Meaning',value=str(row.get('meaning') or ''),key=prefix+'meaning',height=90)
            with right:
                updated=st.text_input('Learning Unit (optional)',value=str(row.get('unit_number') or ''),key=prefix+'unit_number')
                if updated.strip() and number(updated) is None:st.error('Enter a positive learning unit number, or leave blank for all units.')
                row['unit_number']=number(updated) if number(updated) is not None else updated
            st.button('Remove Word',key=key(context,fmt,'remove_teacher_vocabulary_'+str(index)),on_click=_change,args=(context,'vocabulary',index))
    latest=data(s,fmt);latest['vocabulary']=rows;put_data(s,fmt,latest)
    st.button('Add Word',key=key(context,fmt,'add_teacher_vocabulary'),on_click=_change,args=(context,'vocabulary'))


def references(context):
    _rows(context,'fact_sources','Teaching References',[('title','Reference Title',False),('locator','Web Address, Book or Page Reference',False),('claims_supported','Facts or Teaching Points Supported',True)])
