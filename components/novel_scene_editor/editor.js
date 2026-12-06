export default function({parentElement,data,setStateValue}) {
 const box=parentElement.querySelector('textarea'),location=parentElement.querySelector('.location');
 if(box.value!==data.source && document.activeElement!==box)box.value=data.source;
 if(!box.dataset.chosen)location.textContent='Click in Scene Text to select the image insertion point.';
 function remember(){
  const pos=box.selectionStart;
  const before=box.value.slice(Math.max(0,pos-45),pos),after=box.value.slice(pos,pos+45);
  box.dataset.chosen='yes';
  location.textContent='Image insertion point: '+(pos===0?'Start of scene ':before)+'│'+(pos===box.value.length?' End of scene':after);
  setStateValue('document',{text:box.value,offset:Array.from(box.value.slice(0,pos)).length,selected:true});
 }
 box.onmouseup=remember;box.onkeyup=remember;box.oninput=remember;box.onblur=remember;
}
