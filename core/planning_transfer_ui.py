"""Authenticated Planning Sheet handoff and explicit draft review."""
from .planning_transfer import FORMATS, validate_payload, prepare, apply, has_work, review_signature

_component=None
_component_runtime=None
BRIDGE_JS=r'''
export default function(component){
 const {parentElement,data,setStateValue}=component;
 const view=parentElement.ownerDocument.defaultView;
 const handled=new Set(data.handled||[]);
 const valid=p=>p&&p.version===1&&typeof p.requestId==='string'&&p.requestId.length<=80&&p.fields&&JSON.stringify(p).length<=32000;
 const receive=p=>{if(!valid(p)||handled.has(p.requestId))return false;setStateValue('incoming',p);return true;};
 const listener=event=>{
  if(![view.location.origin,'https://writersblockstudios.com','https://www.writersblockstudios.com'].includes(event.origin))return;
  if(event.data?.type!=='wbs-planning-transfer'||!valid(event.data.payload))return;
  if(receive(event.data.payload))event.source?.postMessage({type:'wbs-planning-received',requestId:event.data.payload.requestId},event.origin==='null'?'*':event.origin);
 };
 view.addEventListener('message',listener);
 const readFragment=()=>{
  if(!view.location.hash.startsWith('#wbs-plan='))return;
  try{
   const encoded=view.location.hash.slice(10);
   if(encoded.length>43000)throw Error('too large');
   const bytes=Uint8Array.from(atob(encoded.replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0));
   const p=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes));
   if(handled.has(p.requestId)){view.history.replaceState(null,'',view.location.pathname+view.location.search);return;}
   receive(p);
  }catch{setStateValue('incoming',{invalid:true});}
 };
 readFragment();view.addEventListener('hashchange',readFragment);
 return ()=>{view.removeEventListener('message',listener);view.removeEventListener('hashchange',readFragment);};
}
'''

def permitted(state,auth=None):
    from core.membership_access import edition
    row=getattr(auth,'account',None) if auth is not None else None
    if isinstance(row,dict) and row.get('is_active') is False:
        return {'short_story'} if row.get('demo_active') is True else set()
    tier=edition(state)
    if state.get('demo_mode') or tier=='trial':return {'short_story'}
    if state.get('licensed_mode') or tier in ('developer','studio'):return set(FORMATS)
    return set()

def render_pending(st, auth):
    state=st.session_state
    owner=str(auth.owner_id or '')
    pending=state.get('_wbs_plan_pending')
    if not pending:return
    if pending['owner']!=owner:
        state.pop('_wbs_plan_pending',None);return
    payload=pending['payload'];plan=validate_payload(payload)
    fmt=plan['format_id'];allowed=permitted(state)
    with st.container(border=True,key='wbs_planning_transfer_review'):
        st.subheader('Planning Sheet → Concept Development')
        if fmt not in allowed:
            st.warning('Your membership does not include this writing format. Your current project is unchanged. Choose Short Story for Trial, or upgrade.')
            if st.button('Dismiss transfer',key='wbs_plan_dismiss'):
                state.pop('_wbs_plan_pending',None);st.rerun()
            return
        # A worksheet is the starting point of its own project. Never merge it
        # into whichever saved project happens to be open in this session.
        mode='new'
        prepared=prepare(state,payload,mode=mode,permitted_formats=allowed)
        st.write('New project: '+(plan['fields']['projectTitle'] or 'Untitled project')+' · '+FORMATS[fmt])
        st.caption('Opens a new, unsaved project in Concept Development. Review and edit the fields there, then save. Existing saved projects stay unchanged. No AI request or charge.')
        if prepared['unmatched']:st.info('Unmatched information will be retained in Planning Sheet Notes & Reference in Stage 1.')
        signature=review_signature(state)
        confirmation=True
        if has_work(state):
            message='Start a new project from this worksheet. I have saved any current edits I want to keep. Existing saved projects will remain unchanged.'
            confirmation=st.checkbox(message,key='wbs_plan_confirm_'+plan['requestId']+'_'+signature[:16]+'_'+mode)
        left,right=st.columns(2)
        with left:
            if st.button('TRANSFER TO CONCEPT DEVELOPMENT',key='wbs_plan_apply',type='primary',disabled=not confirmation):
                # Revalidate identity and membership on the action, never from the payload.
                try:
                    if str(auth.require_owner())!=owner:
                        st.error('Account changed. Reopen the Planning Sheet after signing in again.');return
                    apply(state,payload,mode=mode,permitted_formats=permitted(state,auth),expected_signature=signature,confirmed=confirmation)
                except (ValueError,PermissionError) as exc:
                    st.error(str(exc));return
                state.pop('_wbs_plan_pending',None)
                state['_wbs_plan_notice']='Transferred “'+str(state.get('project_title') or 'Untitled draft')+'” to '+FORMATS[fmt]+' — Concept Development. Review the fields below, then save when ready. Transfer itself did not save a project, make an AI request or incur a charge.'
                st.rerun()
        with right:
            if st.button('Cancel transfer',key='wbs_plan_cancel'):
                state.pop('_wbs_plan_pending',None);st.rerun()

def receive(st,auth,*,event=None,bridge=True,on_received=None):
    """Called after the ordinary access gate and before any project widgets."""
    global _component, _component_runtime
    state=st.session_state
    if not auth.subject or not auth.owner_id:return
    owner=str(auth.owner_id)
    handled=list(state.get('_wbs_plan_handled') or [])
    if bridge:
        import streamlit
        from streamlit.runtime import get_instance
        runtime=get_instance()
        if _component is None or _component_runtime is not runtime:
            _component=streamlit.components.v2.component('wbs_planning_transfer',js=BRIDGE_JS)
            _component_runtime=runtime
        result=_component(key='wbs_planning_transfer',height=0,data={'handled':handled},on_incoming_change=lambda:None)
        event=result.incoming
    if event:
        try:
            plan=validate_payload(event)
            if plan['requestId'] not in handled:
                if state.get('_wbs_plan_pending'):
                    st.warning('Review or cancel the current planning transfer before submitting another one.')
                else:
                    if on_received is not None:
                        try:on_received(event)
                        except OSError:
                            st.error('The worksheet backup could not be written. Keep the worksheet open and download JSON before continuing.')
                            return
                    state['_wbs_plan_pending']={'owner':owner,'payload':event}
                    state['_wbs_plan_handled']=(handled+[plan['requestId']])[-40:]
                    st.rerun()
        except ValueError as exc:
            st.warning(str(exc))
    if state.get('_wbs_plan_notice'):st.success(state.pop('_wbs_plan_notice'))
    render_pending(st,auth)

def render_notes(context):
    """Unknown planning information stays editable in persisted format metadata."""
    st=context['st'];state=st.session_state;fmt=state.get('active_format_id')
    values=(state.get('format_template_values') or {}).get(fmt) or {}
    if 'planning_sheet_notes' not in values:return
    from core.format_services import key
    with st.expander('Planning Sheet Notes & Reference',expanded=True):
        widget=key(context,fmt,'planning_sheet_notes')
        notes=st.text_area('Unmatched planning information — review and edit',value=values['planning_sheet_notes'],height=180,key=widget)
        if notes!=values['planning_sheet_notes']:
            state['format_template_values']={**state['format_template_values'],fmt:{**values,'planning_sheet_notes':notes}}
