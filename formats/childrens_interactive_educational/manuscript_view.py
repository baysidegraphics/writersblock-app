"""Read-only educational content, including separate adult guidance."""
from html import escape
import re
from core.domain_validation import number
from .state import get_data
from .scenes import completed_blocks

def prose(st,value):
    html=escape(str(value or ''))
    html=re.sub(r'\[(?:Insert Image(?::[^\]\r\n]*)?|Page Turn)\]',lambda m:'<span class="wbs-edu-marker">'+m.group()+'</span>',html)
    st.markdown('<div class="wbs-edu-reading">'+html+'</div>',unsafe_allow_html=True)

def readonly(st,snapshot):
    values=get_data(snapshot);blocks=completed_blocks(snapshot.get('scene_blocks') or {})
    st.markdown('**Learning Goals**');prose(st,values.get('learning_goals'))
    for unit in sorted(values.get('units') or [],key=lambda u:int(u['unit_number'])):
        n=int(unit['unit_number'])
        st.markdown('**Unit '+str(n)+' — '+str(unit.get('title') or '')+'**')
        prose(st,unit.get('learning_goal'));prose(st,blocks.get(n,''))
        for word in values.get('vocabulary') or []:
            if not word.get('unit_number') or number(word['unit_number'])==n:prose(st,str(word.get('word') or '')+': '+str(word.get('meaning') or ''))
        for choice in values.get('choices') or []:
            if number(choice.get('unit_number'))==n:
                st.markdown('**Printed Choice**');prose(st,choice.get('prompt'))
                for suffix in ('a','b'):prose(st,str(choice.get('option_'+suffix) or '')+' — '+('Finish this learning path.' if str(choice.get('target_'+suffix)).upper()=='END' else 'Go to Unit '+str(choice.get('target_'+suffix))+'.'))
        for question in values.get('questions') or []:
            if number(question.get('unit_number'))==n:st.markdown('**Think, Talk or Draw**');prose(st,question.get('prompt'))
        for activity in values.get('activities') or []:
            if number(activity.get('unit_number'))==n:
                st.markdown('**Printable Exercise — '+str(activity.get('title') or '')+'**')
                prose(st,activity.get('materials'));prose(st,activity.get('instructions'))
    st.markdown('**Parent / Teacher Instructions and Answer Guide**')
    prose(st,values.get('adult_role'));prose(st,values.get('accessibility_notes'))
    for unit in values.get('units') or []:
        st.markdown('**Unit '+str(unit['unit_number'])+' — Adult Guidance**');prose(st,unit.get('adult_guidance'))
    for question in values.get('questions') or []:prose(st,'Question '+str(question.get('question_id') or '')+': '+str(question.get('answer_or_guidance') or ''))
    for activity in values.get('activities') or []:
        st.markdown('**'+str(activity.get('title') or '')+' — Adult Guidance**')
        for name in ('adult_steps','answer_or_observation','safety_notes'):prose(st,activity.get(name))
    st.markdown('**Teaching References**')
    for row in values.get('fact_sources') or []:prose(st,' · '.join(str(row.get(k) or '') for k in ('source_id','title','locator','claims_supported')))

def editorial(context):
    st=context['st']
    from .master_style import STYLE
    st.markdown(STYLE,unsafe_allow_html=True)
    from core.saved_scene_state import saved_snapshot_for_session
    with st.expander('Complete Educational Manuscript — Read Only',expanded=False):
        readonly(st,saved_snapshot_for_session(st.session_state))

class FinalPreview:
    def __init__(self,st):self.st=st
    def __getattr__(self,name):return getattr(self.st,name)
    def checkbox(self,label,*args,**kwargs):
        if label=='Show two-page spreads':return bool(kwargs.get('value',False))
        return self.st.checkbox(label,*args,**kwargs)

def final(st,saved):
    from .validation import validate
    with st.container(border=True,key='wbs_edu_final_manuscript'):
        if validate(saved,for_export=True):
            # Missing adult review or teaching details never hide existing writing.
            # This fallback is read-only and does not authorize export/approval.
            readonly(st,saved)
        else:
            from core.children_publication import render_educational
            render_educational(FinalPreview(st),saved)
