"""Author-selected planning estimates, stored in the existing format metadata."""
import math,re
from core.format_services import data,put_data

FORMAT='childrens_picture_book'


def estimates(state):
    values=data(state,FORMAT)
    match=re.match(r'(\d+)',str(values.get('page_format') or ''))
    total=max(1,int(values.get('total_page_count') or (match.group(1) if match else 32)))
    reserved=max(0,min(total-1,int(values.get('non_story_page_count',4))))
    story=max(1,total-reserved);target=max(0,int(state.get('picture_book_word_target') or 500))
    return dict(total_pages=total,non_story_pages=reserved,story_pages=story,target_words=target,
                average=target/story,suggested_maximum=max(1,math.ceil(target/story)),illustrations=story)


def maximum(state):
    value=data(state,FORMAT).get('maximum_words_per_page')
    return int(value) if value is not None and int(value)>0 else None


def render(context):
    st=context['st'];state=st.session_state;values=data(state,FORMAT);plan=estimates(state)
    st.subheader('Story Page and Illustration Planning')
    scope=str(state.get('current_project_id') or 'new')+'_'+str(state.get('_wbs_active_saved_session_row_id') or 'draft')
    total=st.number_input('Total Page Count',min_value=1,value=plan['total_pages'],step=1,key='format_field_pb_total_pages_'+scope)
    reserved=st.number_input('Estimated non-story pages',min_value=0,max_value=max(0,int(total)-1),value=min(plan['non_story_pages'],max(0,int(total)-1)),step=1,key='format_field_pb_reserved_pages_'+scope+'_'+str(total),
        help='Estimated pages reserved for title, copyright and other front/back matter. This is planning only; it never inserts or removes pages.')
    values.update(total_page_count=int(total),non_story_page_count=int(reserved));put_data(state,FORMAT,values);plan=estimates(state)
    st.markdown('**Estimated story pages:** '+str(plan['story_pages'])+' · **Suggested average:** '+format(plan['average'],'.1f')+' words per story page')
    st.caption(str(plan['target_words'])+' target words ÷ '+str(plan['story_pages'])+' estimated story pages. Non-story pages default to four and may be changed above.')
    key='format_field_pb_max_page_words_'+scope
    if key not in state:state[key]=maximum(state) or plan['suggested_maximum']
    if st.button('Use Suggested Maximum — '+str(plan['suggested_maximum'])+' Words',key='pb_accept_page_max_'+scope):state[key]=plan['suggested_maximum']
    selected=st.number_input('Maximum Words Per Page',min_value=1,step=1,key=key,
        help='An author-adjustable planning limit. Stage 3 warns above this value but never blocks editing or saving.')
    values=data(state,FORMAT);values.update(maximum_words_per_page=int(selected),estimated_story_pages=plan['story_pages'],
        suggested_average_words_per_page=plan['average'],estimated_illustration_count=plan['illustrations'])
    put_data(state,FORMAT,values)
    st.markdown('**Estimated illustrations:** '+str(plan['illustrations'])+' · Initially one illustration per story page.')
    st.caption('These settings are saved with the project by the existing SAVE control. They do not change the manuscript, page-turn locations or version number.')
