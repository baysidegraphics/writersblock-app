"""YouTube Stage 3: one working script buffer and existing cursor/image services."""
from core.writer_credit_runtime import generate_content as credit_generate, action_scope
from copy import deepcopy
from hashlib import sha256
import json,re
from core.structure_ui import widget_key
from core.manuscript_structure import unit_plan,canonical_plan,blocks,unit_heading,profile
from formats.novel_prose_novella.scene_workspace import image_panel,CSS


def render(context):
    st=context['st'];s=st.session_state
    st.html('<style>'+CSS+'</style>')
    plan_key=widget_key(s,'working_plan')
    if plan_key not in s:
        s[plan_key]=unit_plan(s) or [dict(unit_id=1,group_number=1,group_title='',unit_number=1,title='Segment 1',detail='')]
    try:plan=canonical_plan(s,deepcopy(s[plan_key]))
    except (ValueError,TypeError) as exc:st.error(str(exc));return
    groups=sorted({r['group_number'] for r in plan})
    if not groups:return
    titles={r['group_number']:r['group_title'] for r in plan}
    group_key=widget_key(s,'group_selected')
    if s.get(group_key) not in groups:s[group_key]=groups[0]
    with st.container(key='wbs_youtube_navigator_dropdown',border=False):
        with st.expander('Scene Navigator',expanded=False):
            group=st.selectbox('Episode / Short',groups,format_func=lambda n:'Episode / Short '+str(n)+(' — '+titles[n] if titles[n] else ''),key=group_key)
            available={r['unit_id']:r for r in plan if r['group_number']==group}
            selected_key=widget_key(s,'unit_selected')
            if s.get(selected_key) not in available:s[selected_key]=next(iter(available))
            spec=profile(s['active_format_id'])
            selected=st.selectbox('Segment',list(available),format_func=lambda n:unit_heading(spec,available[n]),key=selected_key)
    buffer_key=widget_key(s,'text_buffers');buffers=deepcopy(s.get(buffer_key) or {});writing=blocks(s)
    editor_key=widget_key(s,'text_'+str(selected))
    if editor_key not in s:s[editor_key]=buffers.get(selected,writing.get(selected,''))
    from .script_editor import render as script_editor
    editor_column,tool_column=st.columns([3,2],gap='medium')
    with editor_column,st.container(key='wbs_youtube_current_work',border=False):
        st.subheader('YouTube Shorts Editor')
        st.markdown('**'+unit_heading(spec,available[selected])+'**')
        text=script_editor(st,str(s.get(editor_key) or ''),editor_key)
        buffers[selected]=text;s[buffer_key]=buffers
    with tool_column,st.container(key='wbs_youtube_revision_controls',border=False):
        tools(context,selected,editor_key)
        image_panel(context,selected,editor_key)


def tools(context,unit,key):
    st=context['st'];s=st.session_state
    with st.container(key='wbs_youtube_rewrite_panel',border=False):
        st.subheader('YouTube Shorts Rewrite Controls')
        if not s.get('plot_outline') and st.button('Generate Plot Outline',key=widget_key(s,'prepare_outline')):
            try:
                context['require_product_access']('plot');context['require_demo_action_available']('plot')
                factory=context.get('create_bridge_adapter')
                if factory is None:raise ValueError('The WritersBlock writing service is unavailable.')
                result=factory(backend=s.get('backend')).execute('Generate plot outline',s,prepared_context={'series_aware_story_seed':context['get_series_aware_story_seed'](),'effective_format_type':context['get_effective_format_type'](),'format_development_context':context['get_full_project_continuity_context'](),'quill_format_instructions':s.get('quill_format_instructions',''),'quill_template_context':context['refresh_quill_template_context'](),'initial_scene_length_guidance':''},action_payload={'initial_scene_length_guidance':'','chosen_option':s.get('chosen_option'),'chosen_option_text':context['get_plot_dialogue_context'](),'tone_style':s.get('tone_style'),'author_style':s.get('author_style')})
                if not result.success or not context['ai_output_is_usable'](result.output):raise ValueError('Plot outline generation failed. Your script is unchanged.')
                s['plot_outline']=result.output;s['_wbs_stage3_unsaved_changes']=True
                context['mark_demo_action_used']('plot')
            except Exception as exc:st.error(str(exc))
        scope=st.selectbox('Rewrite Scope',['Selected Segment','Full Storyline Outline'],key=widget_key(s,'rewrite_scope'))
        modes=['Creative Script Rewrite','Strengthen Opening Hook','Improve Narration','Improve Dialogue','Strengthen Visual Storytelling','Improve Pacing and Audience Retention','Strengthen Closing / Call to Action','Condense Script to Target Duration']
        if s.get(widget_key(s,'rewrite_mode')) in ['Creative Script Rewrite / Improve Scene','Polish Only / Do Not Change Story']:s[widget_key(s,'rewrite_mode')]='Creative Script Rewrite'
        if s.get(widget_key(s,'rewrite_length')) in ['Condense for Tighter Pacing','Custom Word Count']:s[widget_key(s,'rewrite_length')]='Keep Current Length'
        if s.get(widget_key(s,'rewrite_dialogue')) not in [None,'Maintain Current Style','Conversational','Energetic and Engaging','Concise and Direct','Narration Forward','Dialogue Forward','Visual Storytelling Forward']:s[widget_key(s,'rewrite_dialogue')]='Maintain Current Style'
        mode=st.selectbox('Rewrite Mode',modes,key=widget_key(s,'rewrite_mode'))
        length=st.selectbox('Target Script Length',['Keep Current Length','Shorten Script','Expand Script','Match Project Video Duration'],key=widget_key(s,'rewrite_length'))
        dialogue=st.selectbox('Dialogue / Narration Treatment',['Maintain Current Style','Conversational','Energetic and Engaging','Concise and Direct','Narration Forward','Dialogue Forward','Visual Storytelling Forward'],key=widget_key(s,'rewrite_dialogue'))
        preserve=st.checkbox('Preserve Existing Message and Key Content',key=widget_key(s,'rewrite_preserve'))
        exact=st.checkbox('Direct Script Change / Obey My Instructions Exactly',key=widget_key(s,'rewrite_exact'))
        direction=st.text_area('Specific Rewrite Direction (optional)',height=130,key=widget_key(s,'rewrite_direction'),placeholder='Describe the changes you want to this YouTube Shorts script.')
        from core.manuscript_structure import values
        development=values(s)
        duration=str(development.get('target_duration') or s.get('target_duration') or '')
        source=str(s.get(key) or '') if scope=='Selected Segment' else str(s.get('plot_outline') or '')
        identity=(str(s.get('current_project_id')),str(s.get('_wbs_active_saved_session_row_id')),scope,unit)
        signature=sha256(json.dumps([identity,source,mode,length,dialogue,preserve,exact,direction,duration,development],ensure_ascii=False).encode()).hexdigest()
        proposal_key=widget_key(s,'rewrite_proposal')
        if st.button('Preview Rewritten YouTube Shorts Script',key=widget_key(s,'rewrite_preview'),type='primary',use_container_width=True):
            try:
                if exact:
                    proposal=direction
                    if not proposal.strip():raise ValueError('Enter the replacement text first.')
                else:
                    context['require_product_access']('plot');context['require_demo_action_available']('plot')
                    backend=s.get('backend');client=getattr(backend,'client',None);model=getattr(backend,'model_name',None)
                    if client is None or not model:raise ValueError('The writing service is unavailable. Your script is unchanged.')
                    rule=context['get_dialogue_style_instruction']() if dialogue=='Maintain Current Style' else dialogue
                    instruction=('Revise the selected YouTube Shorts script. Return finished script text only, preserving author content, dialogue and cues unless requested. Keep planning instructions out of the script.' if scope=='Selected Segment' else 'Revise the STORY OUTLINE only. Preserve every [BEAT N] heading and all existing field tags. Return the complete revised outline, without commentary.')
                    instruction+='\nPreserve the project target video duration: '+(duration or 'Use the existing project duration requirements.')+'\nKeep all narration, dialogue, visual directions, on-screen text, timing information and production cues appropriate to the saved project requirements.'
                    if preserve:instruction+='\nPreserve the existing message, factual claims and key content. Do not omit, contradict or invent key information.'
                    response=credit_generate(client.models, wbs_action='rewrite_unit',model=model,contents=instruction+'\nMode: '+mode+'\nLength: '+length+'\nDialogue / Narration Treatment: '+str(rule)+'\nAuthor direction: '+direction+'\nProject development requirements: '+json.dumps(development,ensure_ascii=False)+'\nApproved direction: '+str(s.get('chosen_option_text') or '')+'\nSOURCE:\n'+source)
                    proposal=str(getattr(response,'text','') or '')
                    if not proposal.strip():raise ValueError('The writing service returned no usable text. Original retained.')
                if scope=='Full Storyline Outline':
                    if re.findall(r'(?im)^\s*\[BEAT\s+(\d+)\]',source)!=re.findall(r'(?im)^\s*\[BEAT\s+(\d+)\]',proposal):raise ValueError('Outline beat identifiers changed. Original retained.')
                    tags=re.findall(r'\[[A-Z][A-Z &0-9]*\]',source)
                    if any(proposal.count(tag)!=source.count(tag) for tag in set(tags)):raise ValueError('Outline fields changed. Original retained.')
                s[proposal_key]=(identity,signature,proposal)
            except Exception as exc:st.error(str(exc))
        proposal=s.get(proposal_key)
        if proposal and proposal[:2]==(identity,signature):
            from html import escape
            st.html('<div class="wbs-youtube-rewrite-preview">'+escape(proposal[2])+'</div>')
            def accept():
                if scope=='Selected Segment':
                    if str(s.get(key) or '')!=source:return
                    s[key]=proposal[2];s.pop(key+'_insertion_point',None)
                    buffers=deepcopy(s.get(widget_key(s,'text_buffers')) or {});buffers[unit]=proposal[2];s[widget_key(s,'text_buffers')]=buffers
                else:
                    if str(s.get('plot_outline') or '')!=source:return
                    s['plot_outline']=proposal[2];s['_wbs_stage3_unsaved_changes']=True
                s.pop(proposal_key,None)
            st.button('Accept Rewrite',on_click=accept,key=widget_key(s,'accept_rewrite'))
            st.button('Discard',on_click=lambda:s.pop(proposal_key,None),key=widget_key(s,'discard_rewrite'))

        with st.expander('Edit Scene Text Manually',expanded=False):
            manual_key=widget_key(s,'manual_script_'+str(unit))
            current=str(s.get(key) or '')
            if s.get(manual_key)!=current:s[manual_key]=current
            def manual_change():
                s[key]=str(s.get(manual_key) or '')
                s.pop(key+'_insertion_point',None)
                buffers=deepcopy(s.get(widget_key(s,'text_buffers')) or {});buffers[unit]=s[key];s[widget_key(s,'text_buffers')]=buffers
                s.pop(proposal_key,None)
            st.text_area('Scene text',key=manual_key,height=250,on_change=manual_change,disabled=bool(s.get('_reference_story_preview')))
