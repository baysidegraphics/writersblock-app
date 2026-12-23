"""Validated, deterministic Planning Sheet -> editable Stage 1 draft.

No network, model, ledger, persistence or authentication calls live here.
Only the verified application entry point may supply the permitted formats.
"""
from copy import deepcopy
from hashlib import sha256
import json
import re
from uuid import uuid4
from template_registry import FORMAT_OPTIONS, get_template, get_quill_instructions, get_format_display_name
from wbs_format_guard import FORMAT_LEGACY

FORMATS = dict(FORMAT_OPTIONS)
FIELDS = ('projectTitle','projectType','audience','mainIdea','toneStyle','scope','finishedResult','notes')
ALIASES = {label.casefold(): fmt for fmt, label in FORMAT_OPTIONS}
ALIASES.update({fmt: fmt for fmt in FORMATS})
ALIASES.update({'novel / prose':'novel_prose_novella','novel':'novel_prose_novella',
 'novella':'novel_prose_novella','screenplay / script':'screenplay',
 'stage play':'stage_play','children’s storybook':'childrens_picture_book',
 "children's storybook":'childrens_picture_book'})
PREMISE = {'short_story':'story_premise','novel_prose_novella':'story_premise',
 'screenplay':'logline','stage_play':'premise','youtube_shorts':'core_message',
 'childrens_picture_book':'story_idea','podcast_script':'episode_objective',
 'biography_memoir':'central_theme','poetry':'theme'}
AUDIENCE = {'youtube_shorts':'audience','podcast_script':'target_audience'}
SCOPE = {'short_story':'target_length','novel_prose_novella':'length_range',
 'screenplay':'target_runtime','stage_play':'target_runtime','youtube_shorts':'target_duration',
 'audiobook':'target_length','podcast_script':'target_duration'}

def validate_payload(payload):
    if not isinstance(payload, dict) or set(payload) != {'version','requestId','fields'} or type(payload['version']) is not int or payload['version'] != 1:
        raise ValueError('This planning transfer is not supported. Reopen the current Planning Sheet.')
    request = payload['requestId']
    if not isinstance(request,str) or not re.fullmatch(r'[a-zA-Z0-9_-]{8,80}',request):
        raise ValueError('Invalid planning transfer identifier.')
    fields = payload['fields']
    if not isinstance(fields,dict) or set(fields)-set(FIELDS):
        raise ValueError('Unexpected planning fields. No project was changed.')
    cleaned = {}
    for key in FIELDS:
        value=fields.get(key,'')
        if not isinstance(value,str) or len(value)>8000 or any(ord(ch)<32 and ch not in '\n\r\t' for ch in value):
            raise ValueError('A planning field is invalid or too long. No project was changed.')
        cleaned[key]=value.strip()
    if len(json.dumps(cleaned,ensure_ascii=False).encode('utf-8'))>24000:
        raise ValueError('This planning sheet is too long to transfer. Shorten it before trying again.')
    fmt=ALIASES.get(cleaned['projectType'].casefold())
    if fmt not in FORMATS:
        raise ValueError('Choose one of the 11 current writing formats before transferring.')
    return {'version':1,'requestId':request,'fields':cleaned,'format_id':fmt}

def review_signature(state):
    keys=('current_project_id','_wbs_active_saved_session_row_id','project_title','active_format_id',
          'format_template_values','story_seed','tone_style','current_draft_output','scene_blocks',
          'plot_outline','project_stage')
    return sha256(json.dumps({k:state.get(k) for k in keys},sort_keys=True,default=str).encode()).hexdigest()

def has_work(state):
    return bool(state.get('current_project_id') or state.get('project_title') or state.get('story_seed')
                or state.get('current_draft_output') or state.get('scene_blocks')
                or any(state.get('format_template_values',{}).values()))

def prepare(state, payload, *, mode, permitted_formats):
    plan=validate_payload(payload)
    fmt=plan['format_id'];fields=plan['fields']
    if fmt not in permitted_formats:
        raise PermissionError('This format is outside your membership. Your current project was not changed.')
    if mode not in ('current','new'):
        raise ValueError('Choose the current Concept or a separate new draft.')
    if mode=='current' and state.get('active_format_id')!=fmt:
        raise ValueError('A different writing format requires a separate new draft.')
    current={} if mode=='new' else deepcopy((state.get('format_template_values') or {}).get(fmt) or {})
    values=deepcopy(current);updates={};unmatched=[]
    schema={field['key']:field for field in get_template(fmt).get('concept_fields',[])}
    if fields['projectTitle']:
        if mode=='current' and state.get('current_project_id'):
            if fields['projectTitle']!=state.get('project_title'):
                unmatched.append(('Requested project title (saved title retained)',fields['projectTitle']))
        else:updates['project_title']=fields['projectTitle']
    if fields['mainIdea']:
        updates['story_seed']=fields['mainIdea']
        if fmt in PREMISE:values[PREMISE[fmt]]=fields['mainIdea']
    if fields['audience']:
        age_key=next((key for key in ('age_range','age_band','audience_age_group') if key in schema),None)
        age_options=list(schema.get(age_key,{}).get('options') or [])
        if fmt=='childrens_interactive_educational':age_options.append('6–8')
        if age_key and fields['audience'] in age_options:
            values[age_key]=fields['audience']
        else:
            destination=AUDIENCE.get(fmt,'audience_details')
            if destination in schema:values[destination]=fields['audience']
            else:unmatched.append(('Target audience / previous audience answer',fields['audience']))
    if fields['toneStyle']:
        if fmt!='poetry':updates['tone_style']=fields['toneStyle']
        if fmt=='podcast_script':values['narration_style']=fields['toneStyle']
        elif 'tone' in schema and fields['toneStyle'] in schema['tone'].get('options',[]):values['tone']=fields['toneStyle']
        else:unmatched.append(('Dialogue tone / previous style answer',fields['toneStyle']))
    if fields['scope']:
        destination=SCOPE.get(fmt)
        choices=schema.get(destination,{}).get('options',[])
        if fmt=='novel_prose_novella':choices=['Author-defined / Unspecified','Under 20,000 words','20,000–40,000 words','40,000–65,000 words','65,000–100,000 words','100,000+ words']
        if destination and fields['scope'] in choices:values[destination]=fields['scope']
        elif fmt=='childrens_picture_book' and re.fullmatch(r'[\d,]+ words',fields['scope']):
            count=int(fields['scope'].replace(',','').split()[0])
            age_text=str(values.get('age_range') or '')
            match=re.search(r'(\d{1,2})\s*[-–]\s*(\d{1,2})',age_text)
            bounds=sorted(map(int,match.groups())) if match else [3,8]
            maximum=400 if bounds==[2,5] or bounds[1]<=5 else 600 if bounds[1]<=8 else 800
            if match and 100<=count<=maximum:
                updates['picture_book_word_target']=count
                updates['_wbs_picture_book_budget_age']='–'.join(map(str,bounds))
            else:unmatched.append(('Target length (outside the selected age budget; review)',fields['scope']))
        else:unmatched.append(('Target length / previous scope answer',fields['scope']))
    if fields['finishedResult']:
        ending_key=next((key for key in ('ending_direction','ending_feel') if key in schema),None)
        if ending_key and fields['finishedResult'] in schema[ending_key].get('options',[]):
            values[ending_key]=fields['finishedResult']
        else:unmatched.append(('Ending direction / previous finished-result answer',fields['finishedResult']))
    if fields['notes']:unmatched.append(('Additional planning notes',fields['notes']))
    if unmatched:
        block='Planning Sheet reference\n'+'\n\n'.join(label+':\n'+text for label,text in unmatched)
        existing=str(values.get('planning_sheet_notes') or '').strip()
        if block not in existing:values['planning_sheet_notes']='\n\n'.join(v for v in (existing,block) if v)
    # Retain the exact author-selected subtype without guessing a word target.
    if fmt=='novel_prose_novella' and fields['projectType'].casefold() in ('novel','novella'):
        values['work_type']='Novella' if fields['projectType'].casefold()=='novella' else 'Novel'
    return {'plan':plan,'format_id':fmt,'values':values,'updates':updates,'mode':mode,
            'signature':review_signature(state),'unmatched':unmatched}

def apply(state, payload, *, mode, permitted_formats, expected_signature, confirmed=False):
    if review_signature(state)!=expected_signature:
        raise ValueError('Your project changed. Review the transfer again before applying it.')
    if has_work(state) and not confirmed:
        raise ValueError('Confirm the change to the current workspace before transferring.')
    prepared=prepare(state,payload,mode=mode,permitted_formats=permitted_formats)
    fmt=prepared['format_id']
    # Everything above is validated before the first mutation.
    if mode=='new':
        from core.new_project import clear_author_content
        clear_author_content(state)
        for key in list(state):
            if str(key).startswith(('quill_','wbs_quill_','_wbs_quill_')):
                state.pop(key,None)
        for key in ('current_project_id','_wbs_active_saved_session_row_id','_wbs_loaded_saved_session_id',
                    '_wbs_loaded_project_id','_wbs_loaded_project_title','_wbs_loaded_manuscript_version_id',
                    'wbs_locked_format_id','_wbs_locked_project_id','_wbs_last_saved_work_signature',
                    '_wbs_last_saved_project_id','_wbs_saved_session_to_select','_wbs_loaded_concept_version_baseline',
                    '_wbs_unlocked_saved_stage'):
            state.pop(key,None)
    # Old widget buffers must not overwrite transferred values on the next run.
    for key in list(state):
        if str(key).startswith(('format_field_','starting_source_','custom_plot_line_input_',
                                'wbs_format_picker_','_wbs_save_continue_')) and key!='starting_source_mode':
            state.pop(key,None)
    for key in ('project_title_input','wbs_format_template_selector','wbs_project_choice'):
        state.pop(key,None)
    if 'picture_book_word_target' in prepared['updates']:
        for key in list(state):
            if str(key).startswith('_wbs_pb_target_input_'):state.pop(key,None)
    state['_wbs_draft_scope_id']=uuid4().hex
    state['format_template_values']={**(state.get('format_template_values') or {}),fmt:prepared['values']}
    state.update(prepared['updates'])
    state.update(active_format_id=fmt,format_type=FORMAT_LEGACY[fmt],active_format_template=get_template(fmt),
                 quill_format_name=get_format_display_name(fmt),quill_format_instructions=get_quill_instructions(fmt),
                 project_stage='Intake',export_view=False,show_saved_version_manager=False)
    if prepared['updates'].get('story_seed'):
        state['starting_source_mode']='Story Idea';state['version_source_mode']='Custom Plot Line'
    state.pop('wbs_pending_stage_change',None)
    state.pop('_wbs_project_start_requested',None)
    return prepared
