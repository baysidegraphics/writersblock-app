export default function({parentElement,data,setStateValue}) {
 const box=parentElement.querySelector('.stage_play-editor'),choose=parentElement.querySelector('select');
 const types=['scene_heading','stage_direction','character','dialogue','parenthetical','entrance_exit','lighting','sound','prop','transition'];
 const next={scene_heading:'stage_direction',stage_direction:'stage_direction',character:'dialogue',dialogue:'stage_direction',parenthetical:'dialogue',transition:'scene_heading'};
 let current=null;
 function selection(){return box.getRootNode().getSelection?.()||window.getSelection()}
 function focused(){return box.contains(box.getRootNode().activeElement||document.activeElement)}
 function text(e){if(e.childNodes.length===1&&e.firstChild.nodeName==='BR')return '';let out='';for(const n of e.childNodes){if(n.nodeType===3)out+=n.textContent;else if(n.nodeName==='BR')out+='\n';else out+=text(n)}return out}
 function rows(){const out=Array.from(box.children).map(e=>({type:types.includes(e.dataset.type)?e.dataset.type:'stage_direction',text:text(e)}));return out.length?out:[{type:'stage_direction',text:box.textContent||''}]}
 function element(kind,value){const p=document.createElement('div');p.className='sp-element';p.dataset.type=kind;p.textContent=value;if(!value)p.append(document.createElement('br'));return p}
 function draw(){box.replaceChildren(...data.elements.map(r=>element(r.type,r.text)));box.dataset.loaded='yes';choose.value=data.elements[0]?.type||'stage_direction'}
 if(!box.dataset.loaded || (!focused()&&JSON.stringify(rows())!==JSON.stringify(data.elements)))draw();
 box.contentEditable=data.readonly?'false':'true';choose.disabled=!!data.readonly;
 function selected(){const s=selection();const node=s?.anchorNode;const p=(node?.nodeType===3?node.parentElement:node)?.closest?.('.sp-element');if(p&&box.contains(p))current=p;return current&&box.contains(current)?current:box.firstElementChild}
 function remember(){const p=selected();if(p)choose.value=p.dataset.type}
 function emit(){if(!data.readonly)setStateValue('document',{elements:rows()})}
 function caret(p){const r=document.createRange();r.selectNodeContents(p);r.collapse(true);const s=selection();s.removeAllRanges();s.addRange(r);current=p;box.focus();remember()}
 choose.onchange=()=>{if(data.readonly)return;const p=selected();if(p){p.dataset.type=choose.value;emit()}};
 box.onmouseup=remember;box.onkeyup=remember;box.oninput=()=>{if(!box.children.length){const value=box.textContent||'';const p=element('stage_direction',value);box.replaceChildren(p);const r=document.createRange();r.selectNodeContents(p);r.collapse(false);const sel=selection();sel.removeAllRanges();sel.addRange(r)}for(const child of box.children){child.classList.add('sp-element');if(!types.includes(child.dataset.type))child.dataset.type='stage_direction'}remember();emit()};box.onblur=emit;
 box.onkeydown=e=>{
  if(data.readonly)return;
  if(e.key==='Tab'){e.preventDefault();const p=selected();p.dataset.type=types[(types.indexOf(p.dataset.type)+(e.shiftKey?5:1))%6];remember();emit();return}
  if(e.key!=='Enter'||e.shiftKey)return;
  const sel=selection();if(!sel?.rangeCount)return;
  const r=sel.getRangeAt(0),p=(r.startContainer.nodeType===3?r.startContainer.parentElement:r.startContainer).closest('.sp-element');if(!p)return;
  e.preventDefault();const end=(r.endContainer.nodeType===3?r.endContainer.parentElement:r.endContainer).closest('.sp-element')||p;
  const before=document.createRange();before.selectNodeContents(p);before.setEnd(r.startContainer,r.startOffset);
  const after=document.createRange();after.selectNodeContents(end);after.setStart(r.endContainer,r.endOffset);
  const first=before.toString(),last=after.toString();let node=p.nextElementSibling;
  while(end!==p&&node){const following=node.nextElementSibling;const done=node===end;node.remove();if(done)break;node=following}
  p.textContent=first;if(!first)p.append(document.createElement('br'));
  const fresh=element(next[p.dataset.type]||'stage_direction',last);p.after(fresh);caret(fresh);emit();
 };
 function infer(line,prior){const t=line.trim();if(!t)return 'stage_direction';if(/^(ACT|SCENE)\s+\w+/i.test(t))return 'scene_heading';if(/^\[?(LIGHT|LIGHTING|LX)\b/i.test(t))return 'lighting';if(/^\[?(SOUND|SFX|MUSIC)\b/i.test(t))return 'sound';if(/^\[?PROPS?\b/i.test(t))return 'prop';if(/^\[?(ENTER|EXIT|EXEUNT)\b/i.test(t))return 'entrance_exit';if(/^\(.*\)$/.test(t))return 'parenthetical';if(t.startsWith('['))return 'stage_direction';if(t===t.toUpperCase()&&t.split(/\s+/).length<=6&&!/[.!?]$/.test(t))return 'character';return 'dialogue'}
 box.onpaste=e=>{
  if(data.readonly)return;e.preventDefault();
  const sel=selection();if(!sel?.rangeCount)return;const r=sel.getRangeAt(0);
  const p=(r.startContainer.nodeType===3?r.startContainer.parentElement:r.startContainer).closest('.sp-element');if(!p)return;
  const end=(r.endContainer.nodeType===3?r.endContainer.parentElement:r.endContainer).closest('.sp-element')||p;
  const before=document.createRange();before.selectNodeContents(p);before.setEnd(r.startContainer,r.startOffset);
  const after=document.createRange();after.selectNodeContents(end);after.setStart(r.endContainer,r.endOffset);
  const prefix=before.toString(),suffix=after.toString(),lines=e.clipboardData.getData('text/plain').replace(/\r\n/g,'\n').split('\n');
  let node=p.nextElementSibling;while(end!==p&&node){const following=node.nextElementSibling;const done=node===end;node.remove();if(done)break;node=following}
  p.textContent=prefix+lines[0];if(!prefix)p.dataset.type=infer(lines[0],p.previousElementSibling?.dataset.type);let last=p;
  for(const line of lines.slice(1)){const fresh=element(infer(line,last.dataset.type),line);last.after(fresh);last=fresh}
  const position=last.textContent.length;last.textContent+=suffix;if(!last.textContent)last.append(document.createElement('br'));
  const range=document.createRange();if(last.firstChild.nodeType===3)range.setStart(last.firstChild,position);else range.setStart(last,0);range.collapse(true);sel.removeAllRanges();sel.addRange(range);current=last;remember();emit();
 };
}
