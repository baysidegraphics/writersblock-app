export default function(component) {
  const {parentElement, data, setStateValue} = component;
  const textarea=parentElement.querySelector('textarea');
  const ink=parentElement.querySelector('.wbs-page-ink');
  const counter=parentElement.querySelector('.wbs-page-count');
  const wordCount=parentElement.querySelector('.wbs-selected-page-words');
  const summary=parentElement.querySelector('.wbs-page-word-summary');
  const limitWarning=parentElement.querySelector('.wbs-page-limit-warning');
  const token=/\[Page Turn\]|\[PAGE TURN\]/g;
  if(document.activeElement!==textarea && textarea.value!==data.source) textarea.value=data.source;
  let offsets=[0];
  function updateWordCount(){
    const parts=textarea.value.split(token);
    const page=Math.min(parts.length,Math.max(1,Number(counter.value)||1));
    const counts=parts.map(part=>part.trim()?part.trim().split(/\s+/u).length:0);
    const words=counts[page-1];
    const limit=Number(data.maxWordsPerPage)||0;
    if(summary)summary.textContent=counts.reduce((sum,n)=>sum+n,0).toLocaleString()+' story words · '+parts.length+' story pages · '+data.allocation+' allocated pages';
    if(limitWarning){
      const over=counts.map((count,i)=>count>limit?'Page '+(i+1)+' ('+count+' words)':null).filter(Boolean);
      limitWarning.textContent=limit && over.length?'Above your maximum of '+limit+' words per page: '+over.join(', ')+'. Editing and saving remain available.':'';
      limitWarning.style.display=limit && over.length?'block':'none';
    }
    if(wordCount)wordCount.textContent='';
    if(parts.length>Number(data.allocation)){limitWarning.textContent=parts.length+' story pages exceed the '+data.allocation+' allocated pages. Your complete text is retained.';limitWarning.style.display='block';}
  }
  function paint() {
    const source=textarea.value; const measuredWidth=textarea.clientWidth;
    if(ink._wbsSource===source && ink._wbsWidth===measuredWidth){updateWordCount();return;}
    ink._wbsSource=source;ink._wbsWidth=measuredWidth;ink.replaceChildren();let start=0;let count=1;offsets=[0];
    for(const hit of source.matchAll(token)) {
      ink.appendChild(document.createTextNode(source.slice(start,hit.index)));
      const span=document.createElement('span');span.className='wbs-page-turn-token';
      span.textContent=hit[0];span.dataset.nextPage=String(++count);ink.appendChild(span);
      start=hit.index+hit[0].length;offsets.push(start);
    }
    ink.appendChild(document.createTextNode(source.slice(start)+'\n'));
    ink.style.width=textarea.clientWidth+'px';ink.scrollTop=textarea.scrollTop;ink.scrollLeft=textarea.scrollLeft;
    const selected=Math.min(count,Math.max(1,Number(counter.value)||1));
    if(counter.options.length!==count) {
      counter.replaceChildren();
      for(let page=1;page<=count;page++){const option=document.createElement('option');option.value=String(page);option.textContent='Select Page — Page '+page;counter.appendChild(option);}
    }
    counter.value=String(selected);counter.dataset.pageCount=String(count);updateWordCount();
  }
  function paragraphTurns(value){
    return value.replace(/(\[Page Turn\]|\[PAGE TURN\])([ \t\r\n]*)/g,(_,marker,space)=>marker+((space.match(/\n/g)||[]).length>=2?space:'\n\n'));
  }
  function normalizeInput(){
    const before=textarea.value, start=textarea.selectionStart, end=textarea.selectionEnd;
    const after=paragraphTurns(before);
    if(before===after)return;
    const position=offset=>{
      let shift=0;
      for(const hit of before.matchAll(/(\[Page Turn\]|\[PAGE TURN\])([ \t\r\n]*)/g)){
        const boundary=hit.index+hit[1].length;
        if(offset<boundary)break;
        const replacement=paragraphTurns(hit[0]);
        if(offset<=hit.index+hit[0].length)return hit.index+shift+replacement.length;
        shift+=replacement.length-hit[0].length;
      }
      return offset+shift;
    };
    textarea.value=after;textarea.setSelectionRange(position(start),position(end));
  }
  function input(){normalizeInput();paint();setStateValue('text',textarea.value);}
  function sync(){ink.scrollTop=textarea.scrollTop;ink.scrollLeft=textarea.scrollLeft;}
  function selectPage(){
    const page=Math.min(offsets.length,Math.max(1,Number(counter.value)||1));
    const offset=offsets[page-1];textarea.focus();textarea.setSelectionRange(offset,offset);
    const markers=ink.querySelectorAll('.wbs-page-turn-token');
    textarea.scrollTop=page===1?0:Math.max(0,markers[page-2].offsetTop-12);sync();updateWordCount();
  }
  counter.addEventListener('change',selectPage);
  textarea.addEventListener('input',input);textarea.addEventListener('scroll',sync);
  window.addEventListener('resize',paint);paint();
  return ()=>{counter.removeEventListener('change',selectPage);textarea.removeEventListener('input',input);textarea.removeEventListener('scroll',sync);window.removeEventListener('resize',paint);};
}
