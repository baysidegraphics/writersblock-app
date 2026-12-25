/* Presentation only: keep existing widgets mounted and all server actions intact. */
export default function(component) {
 const doc=component.parentElement.ownerDocument,view=doc.defaultView;
 const data=component.data,docs=data.documents;
 const single=view.matchMedia('(max-width:899px), (max-width:1439px) and (orientation:portrait)');
 let panel=doc.documentElement.dataset.wbsWorkspacePanel||'create',ticket=0,disposed=false;
 if(!['menu','create','quill'].includes(panel))panel='create';
 const owned=new Map();let wanted;
 const columns='[data-testid="stColumn"],[data-testid="column"]';
 function paint(el,prop,value){
  if(!el)return;
  let entries=owned.get(el);if(!entries){entries=new Map();owned.set(el,entries);}
  if(!entries.has(prop))entries.set(prop,{value:el.style.getPropertyValue(prop),priority:el.style.getPropertyPriority(prop),last:''});
  wanted.add(entries.get(prop));entries.get(prop).last=value;
  if(el.style.getPropertyValue(prop)!==value||el.style.getPropertyPriority(prop)!=='important')el.style.setProperty(prop,value,'important');
  entries.get(prop).last=el.style.getPropertyValue(prop);
 }
 function restore(el,prop,entry){
  if(el.style.getPropertyValue(prop)===entry.last){
   if(entry.value)el.style.setProperty(prop,entry.value,entry.priority);else el.style.removeProperty(prop);
  }
 }
 const nav=doc.createElement('nav');nav.id='wbs-workspace-controls';nav.setAttribute('aria-label','Workspace panels');
 Object.assign(nav.style,{position:'fixed',right:'12px',bottom:'10px',display:'flex',gap:'4px',padding:'5px',background:'#0b1928',border:'2px solid #20bfff',borderRadius:'9px',zIndex:'2000002'});
 for(const [name,label] of [['menu','Menu'],['create','Create'],['quill','Quill'],['resources','Resources']]){
  const button=doc.createElement('button');button.type='button';button.dataset.panel=name;button.textContent=label;
  button.setAttribute('aria-pressed',String(name===panel));
  Object.assign(button.style,{minWidth:'62px',minHeight:'44px',padding:'8px',font:'14px Arial,sans-serif',color:'#f5f5f5',background:'transparent',border:'0',borderRadius:'6px',cursor:'pointer'});
  nav.append(button);
 }
 doc.body.append(nav);
 function quillParts(){
  const marker=doc.querySelector('.wbs-quill-v18-marker,.wbs-quill-v18-collapsed-marker');
  if(!marker)return {};
  const host=marker.closest(columns);if(!host)return {};
  const ghosts=[];let outer=host;
  for(let p=host.parentElement;p&&!p.matches('[data-testid="stMainBlockContainer"]');p=p.parentElement){
   if(p.matches(columns)){
    // An ancestor containing the author form is not the Quill side column.
    const authorContent=Array.from(p.querySelectorAll('p,h1,h2,h3,textarea,input,select,button')).some(el=>!host.contains(el));
    if(p.querySelector('.wbs-concept-form-anchor')||authorContent)break;
    ghosts.push(p);outer=p;
   }
  }
  const group=outer.parentElement;
  const centre=group&&Array.from(group.children).find(el=>el.matches(columns)&&el!==outer);
  return {host,ghosts,group,centre,collapsed:marker.classList.contains('wbs-quill-v18-collapsed-marker')};
 }
 function layout(){
  ticket=0;if(disposed)return;wanted=new Set();
  const desktop=view.innerWidth>=1440,small=single.matches,sidebar=doc.querySelector('[data-testid="stSidebar"]');
  const main=doc.querySelector('[data-testid="stMainBlockContainer"]');
  const q=quillParts();
  const landscapeWorkspace=!desktop&&!small;
  if(landscapeWorkspace&&q.centre){
   // Keep the writing area within the viewport; scrolling it must not move Menu or Quill.
   const top=Math.max(112,Math.round(q.centre.getBoundingClientRect().top));
   paint(q.centre,'height',`calc(100dvh - ${top+12}px)`);
   paint(q.centre,'min-height','0');paint(q.centre,'overflow-y','auto');
   paint(q.centre,'overflow-x','hidden');paint(q.centre,'overscroll-behavior-y','contain');
   paint(q.centre,'padding-bottom','24px');
   const mainScroller=main?.closest('[data-testid="stMain"]');
   if(mainScroller)paint(mainScroller,'overflow-y','hidden');
   if(sidebar){paint(sidebar,'top','100px');paint(sidebar,'height','calc(100dvh - 112px)');}
  }
  if(sidebar&&!desktop){
   // Streamlit pads the scrolling shell as well as the user-content wrapper.
   // Remove the duplicate inset so the approved fixed panel width is usable.
   sidebar.querySelectorAll('[data-testid="stSidebarContent"]').forEach(el=>{
    paint(el,'padding-left','0');paint(el,'padding-right','0');paint(el,'scrollbar-gutter','auto');
   });
   sidebar.querySelectorAll('[data-testid="stSidebarUserContent"]').forEach(el=>{paint(el,'padding-left','8px');paint(el,'padding-right','8px');});
   if(small){
    for(const [k,v] of Object.entries({position:'fixed',top:'100px',bottom:'72px',left:'0',right:'0',width:'100%',minWidth:'0',maxWidth:'100%',height:'auto',marginLeft:'0',transform:'none',zIndex:'100001',display:panel==='menu'?'block':'none'}))paint(sidebar,k.replace(/[A-Z]/g,c=>'-'+c.toLowerCase()),v);
   }else if(sidebar.getAttribute('aria-expanded')!=='false'){
    for(const prop of ['width','min-width','max-width'])paint(sidebar,prop,'272px');
    paint(sidebar,'flex','0 0 272px');
   }
   sidebar.querySelectorAll('.st-key-wbs_reference_stage_navigation').forEach(el=>{paint(el,'padding-left','6px');paint(el,'padding-right','6px');});
   sidebar.querySelectorAll('[class*="st-key-nav_"] button').forEach(el=>{paint(el,'padding-left','28px');paint(el,'padding-right','4px');});
   if(!small)sidebar.querySelectorAll('[class*="st-key-nav_"] button [data-testid="stMarkdownContainer"] p').forEach(el=>{
    paint(el,'white-space','nowrap');paint(el,'font-size','14px');
   });
  }
  if(main){
   paint(main,'width','100%');paint(main,'max-width','100%');paint(main,'min-width','0');
   if(!desktop){paint(main,'padding-left','12px');paint(main,'padding-bottom',small?'86px':'24px');}
   paint(main,'padding-right',small||!q.host?'12px':q.collapsed?'70px':desktop?'365px':'300px');
   if(!small&&sidebar?.getAttribute('aria-expanded')==='false')paint(main,'padding-left','64px');
  }
  const menuOpenButton=doc.querySelector('[data-testid="stExpandSidebarButton"]');
  if(menuOpenButton)paint(menuOpenButton,'display',small?'none':'flex');
  if(q.host){
   for(const ghost of q.ghosts){
    for(const [k,v] of Object.entries({position:'static',width:small?'100%':'0',minWidth:'0',maxWidth:small?'100%':'0',flex:small?'1 1 100%':'0 0 0px',padding:'0',border:'0',overflow:'visible',...(small?{height:'auto',maxHeight:'none',top:'auto'}:{})}))paint(ghost,k.replace(/[A-Z]/g,c=>'-'+c.toLowerCase()),v);
   }
   if(q.centre){
    for(const [k,v] of Object.entries({width:'100%',minWidth:'0',maxWidth:'100%',flex:'1 1 0px',display:small&&panel!=='create'?'none':'block'}))paint(q.centre,k.replace(/[A-Z]/g,c=>'-'+c.toLowerCase()),v);
   }
   if(small){
    // Native column wrappers can retain desktop widths/containing blocks on iOS.
    // Keep both panel paths full width without moving React-owned widgets.
    for(const target of [q.centre,q.host])for(let p=target?.parentElement;p&&p!==main;p=p.parentElement){
     paint(p,'min-width','0');paint(p,'max-width','100%');paint(p,'transform','none');paint(p,'contain','none');paint(p,'container-type','normal');
     if(p.matches(columns)||p.matches('[data-testid="stHorizontalBlock"],[data-testid="stVerticalBlock"]'))paint(p,'width','100%');
    }
    q.host.querySelectorAll(':scope > [data-testid="stVerticalBlock"]').forEach(el=>{paint(el,'width','100%');paint(el,'min-width','0');paint(el,'max-width','100%');});
    if(q.centre){
     paint(q.centre,'padding-left','0');paint(q.centre,'padding-right','0');
     q.centre.querySelectorAll('[data-testid="stHorizontalBlock"]').forEach(group=>{
      if(group.contains(q.host))return;
      const children=Array.from(group.children).filter(el=>el.matches(columns));
      if(children.length>1&&group.querySelector('input,textarea,select,[data-testid="stSelectbox"]')){
       paint(group,'flex-direction','column');paint(group,'gap','12px');
       for(const child of children){paint(child,'width','100%');paint(child,'min-width','0');paint(child,'max-width','100%');paint(child,'flex','1 1 auto');}
      }
     });
    }
   }
   if(!desktop){
   const phoneHeight=Math.max(220,view.innerHeight-190)+'px';
   const values={position:small?'relative':'fixed',top:small?'auto':'112px',bottom:small?'auto':'12px',right:small?'auto':'12px',left:'auto',width:small?'100%':q.collapsed?'44px':'272px',minWidth:'0',maxWidth:small?'100%':q.collapsed?'44px':'272px',height:small?phoneHeight:'auto',maxHeight:small?phoneHeight:'calc(100dvh - 124px)',overflowY:'auto',overflowX:'hidden',boxSizing:'border-box',zIndex:'100002',display:small&&panel!=='quill'?'none':'block'};
   for(const [key,value] of Object.entries(values))paint(q.host,key.replace(/[A-Z]/g,c=>'-'+c.toLowerCase()),value);
   paint(q.host,'padding',q.collapsed?'4px':'12px');
   q.host.querySelectorAll('[data-testid="stImage"]').forEach(el=>paint(el,'max-width','100%'));
   if(!q.collapsed)q.host.querySelectorAll('img').forEach(el=>{paint(el,'width','80px');paint(el,'max-width','100%');paint(el,'height','auto');});
   q.host.querySelectorAll('button').forEach(button=>{
    if(button.textContent.trim().startsWith('WHAT CAN QUILL DO?'))button.querySelectorAll('p').forEach(el=>{paint(el,'font-size','14px');paint(el,'white-space','nowrap');});
   });
   q.host.querySelectorAll('.st-key-wbs_quill_voice_gender_v32 [role="radiogroup"]').forEach(el=>paint(el,'padding-left','0'));
   if(q.collapsed)q.host.querySelectorAll('img,.wbs-quill-v18-collapse-title').forEach(el=>paint(el,'display','none'));
   }
   if(q.centre){
    const openSidebar=sidebar&&sidebar.getAttribute('aria-expanded')!=='false';
    const available=q.centre.getBoundingClientRect().width||(view.innerWidth-(small?0:openSidebar?(desktop?336:272):0)-(small?0:q.collapsed?70:desktop?365:300)-24);
    if(available<=520)q.centre.querySelectorAll('[data-testid="stHorizontalBlock"]').forEach(group=>{
     const fields=Array.from(group.children).filter(el=>el.matches(columns));
     if(fields.length===2&&group.querySelector('input,textarea,select,[data-testid="stSelectbox"]')){
      paint(group,'flex-direction','column');
      fields.forEach(el=>{paint(el,'width','100%');paint(el,'max-width','100%');paint(el,'flex','1 1 auto');});
     }else if(fields.length===3&&[fields[0],fields[2]].every(el=>!el.textContent.trim()&&!el.querySelector('input,textarea,select'))){
      paint(fields[0],'display','none');paint(fields[2],'display','none');
      paint(fields[1],'width','100%');paint(fields[1],'max-width','100%');paint(fields[1],'flex','1 1 auto');
     }
    });
   }
  }
  nav.style.display=small?'flex':'none';
  nav.style.left=small?'8px':'auto';nav.style.right=small?'8px':'12px';nav.style.bottom='8px';
  nav.style.justifyContent=small?'space-around':'flex-start';
  for(const b of nav.children){b.setAttribute('aria-pressed',String(b.dataset.panel===panel));b.style.background=b.dataset.panel===panel?'#193b4e':'transparent';}
  for(const [el,entries] of owned){
   for(const [prop,entry] of entries)if(!wanted.has(entry)){restore(el,prop,entry);entries.delete(prop);}
   if(!entries.size)owned.delete(el);
  }
 }
 function schedule(){if(!ticket&&!disposed)ticket=view.requestAnimationFrame(layout);}
 function nativeClick(selector){const button=doc.querySelector(selector);if(button)button.click();return !!button;}
 const dialog=doc.createElement('dialog');dialog.id='wbs-workspace-resources';dialog.setAttribute('aria-label','WBS Resources');
 dialog.style.cssText='width:min(920px,calc(100vw - 24px));height:min(88dvh,1000px);max-height:88dvh;padding:12px;background:#15181b;color:#f5f5f5;border:1px solid #37566c;border-radius:10px;';
 const row=doc.createElement('div');Object.assign(row.style,{display:'flex',gap:'12px',marginBottom:'12px'});
 const selector=doc.createElement('select');selector.setAttribute('aria-label','Choose a resource');selector.style.cssText='flex:1;min-width:0;min-height:44px;font:16px Arial;background:#25282b;color:#f5f5f5;';
 for(const [filename,item] of Object.entries(docs)){const option=doc.createElement('option');option.value=filename;option.textContent=item.title;selector.append(option);}
 const close=doc.createElement('button');close.type='button';close.textContent='Close';close.style.cssText='min-height:44px;padding:8px 14px;background:#25282b;color:#fff;border:1px solid #47515b;border-radius:6px;';
 const frame=doc.createElement('iframe');frame.title='Selected resource document';frame.style.cssText='width:100%;height:calc(100% - 64px);border:0;display:block;background:#15181b;';
 frame.setAttribute('sandbox','allow-scripts allow-same-origin allow-forms allow-downloads allow-modals allow-popups');
 row.append(selector,close);dialog.append(row,frame);doc.body.append(dialog);
 function showDocument(filename,fragment=''){
  if(!docs[filename])return;
  selector.value=filename;
  const item=docs[filename];
  frame.srcdoc=item.interactive?data.worksheet:'<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>'+data.referenceCss+'\nbody{margin:0;padding:16px!important}.resource-document{border:0;background:#15181b}</style></head><body><section class="resources" style="display:block;max-width:100%;padding:0"><article class="resource-document">'+item.html+'</article></section></body></html>';
  frame.dataset.fragment=fragment;
 }
 function openResource(filename='trial-guide.html',fragment=''){
  showDocument(filename,fragment);if(!dialog.open)dialog.showModal();
 }
 const navClick=event=>{
  const button=event.target.closest('button[data-panel]');if(!button)return;
  const name=button.dataset.panel;
  if(name==='resources'){
   const menu=doc.querySelector('.wbs-header-resources');
   if(!single.matches&&menu){menu.open=true;menu.querySelector('summary')?.focus();}
   else openResource();
   return;
  }
  if(single.matches){
   panel=name;
   doc.documentElement.dataset.wbsWorkspacePanel=panel;
   if(name==='quill')nativeClick('.st-key-wbs_quill_open_v32 button');
  }else if(name==='menu'){
   const sidebar=doc.querySelector('[data-testid="stSidebar"]');
   nativeClick(sidebar&&sidebar.getAttribute('aria-expanded')!=='false'?'[data-testid="stSidebarCollapseButton"] button':'[data-testid="stExpandSidebarButton"]');
  }else if(name==='quill'){
   nativeClick(doc.querySelector('.wbs-quill-v18-collapsed-marker')?'.st-key-wbs_quill_open_v32 button':'.st-key-wbs_quill_collapse_v32 button');
  }
  schedule();
 };
 nav.addEventListener('click',navClick);
 const routeLink=event=>{
  if(single.matches&&event.target.closest?.('[data-testid="stSidebarCollapseButton"],.st-key-wbs_quill_collapse_v32,.st-key-wbs_quill_collapse_v34')){panel='create';doc.documentElement.dataset.wbsWorkspacePanel=panel;schedule();}
  const link=event.target.closest&&event.target.closest('a[href]');
  if(!link||event.defaultPrevented||event.button!==0||event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;
  let url;try{url=new URL(link.href,doc.baseURI);}catch{return;}
  if(!['https://writersblockstudios.com','https://www.writersblockstudios.com'].includes(url.origin))return;
  const key=url.pathname.replace(/^\//,'').replace(/\/$/,'');
  const file=docs[key]?key:docs[key+'.html']?key+'.html':null;
  if(file){
   if(single.matches){event.preventDefault();openResource(file,url.hash);return;}
   // Retain the owner's accepted independent resource windows on wider screens.
   const width=Math.min(920,Math.max(320,view.innerWidth-48));
   const height=Math.min(760,Math.max(320,view.innerHeight-48));
   const popup=view.open('about:blank','_blank',`popup=yes,width=${width},height=${height},resizable=yes,scrollbars=yes`);
   if(!popup)return; // Preserve the link's normal separate-tab fallback.
   event.preventDefault();popup.opener=null;
   const meta=popup.document.createElement('meta');meta.name='referrer';meta.content='no-referrer';popup.document.head.append(meta);
   url.searchParams.set('wbs_reference','1');popup.location.replace(url.href);
  }
 };
 doc.addEventListener('click',routeLink,true);
 const frameLoad=()=>{
  if(selector.value!=='project-planning-sheet.html'){
   try{
    const inner=frame.contentDocument;
    inner.querySelectorAll('table').forEach(table=>{
     const wrap=inner.createElement('div');wrap.className='resource-table';wrap.tabIndex=0;
     wrap.setAttribute('role','region');wrap.setAttribute('aria-label','Scrollable reference table');
     table.replaceWith(wrap);wrap.append(table);
     const headings=Array.from(table.querySelectorAll('thead th')).map(cell=>cell.textContent.trim());
     const rows=Array.from(table.querySelectorAll('tbody tr'));
     if(headings.length<2||!rows.length||rows.some(row=>row.cells.length!==headings.length)||table.querySelector('[colspan],[rowspan]'))return;
     const cards=inner.createElement('div');cards.className='resource-table-cards';
     for(const row of rows){
      const card=inner.createElement('section'),title=inner.createElement('h3'),list=inner.createElement('dl');
      title.textContent=row.cells[0].textContent.trim();card.append(title,list);
      for(let i=1;i<headings.length;i++){
       const term=inner.createElement('dt'),value=inner.createElement('dd');
       term.textContent=headings[i];value.textContent=row.cells[i].textContent.trim();list.append(term,value);
      }
      cards.append(card);
     }
     wrap.classList.add('has-card-view');wrap.after(cards);
    });
    inner.addEventListener('click',routeLink,true);
    inner.querySelectorAll('a[href^="http"]').forEach(a=>{a.target='_blank';a.rel='noopener noreferrer';});
    if(frame.dataset.fragment)inner.getElementById(frame.dataset.fragment.slice(1))?.scrollIntoView();
   }catch{/* A user-followed external link is outside this reader. */}
  }
 };
 frame.addEventListener('load',frameLoad);
 selector.addEventListener('change',()=>showDocument(selector.value));
 close.addEventListener('click',()=>dialog.close());
 const transferMessage=event=>{
  if(event.source===frame.contentWindow&&event.origin===view.location.origin&&event.data?.type==='wbs-planning-transfer'&&dialog.open)dialog.close();
 };
 view.addEventListener('message',transferMessage);
 const observer=new view.MutationObserver(schedule);
 observer.observe(doc.body,{childList:true,subtree:true,attributes:true,attributeFilter:['aria-expanded','class']});
 view.addEventListener('resize',schedule);single.addEventListener('change',schedule);schedule();
 return ()=>{
  disposed=true;if(ticket)view.cancelAnimationFrame(ticket);observer.disconnect();
  view.removeEventListener('resize',schedule);single.removeEventListener('change',schedule);
  view.removeEventListener('message',transferMessage);doc.removeEventListener('click',routeLink,true);
  nav.removeEventListener('click',navClick);frame.removeEventListener('load',frameLoad);
  for(const [el,entries] of owned)for(const [prop,entry] of entries)restore(el,prop,entry);
  nav.remove();dialog.remove();
 };
}
