function mountPage(component) {
  const {parentElement,data,setStateValue}=component;
  const root=parentElement.querySelector('.picture-preview');
  if(data.review)root.classList.add('editorial-review');
  if(data.fixedLayout)root.classList.add('final-book-layout');
  const page=root.querySelector('.physical-page');
  const content=root.querySelector('.page-content');
  const header=root.querySelector('header');
  const footer=root.querySelector('footer');
  const warning=root.querySelector('.overflow-warning');
  content.innerHTML=data.body; // Server escapes every prose/filename value; image URLs are embedded PNG only.
  header.textContent='Page '+data.page;footer.textContent='— '+data.page+' —';
  warning.textContent='Page Overflow — the complete text and illustration do not fit this page. Full content remains scrollable below. Return to Story Editor and adjust [Page Turn] locations, or choose a different image size or placement. Nothing has been cut, rewritten or reduced in font size.';
  let last=Boolean(data.knownOverflow);
  function measure() {
    const width=page.getBoundingClientRect().width;
    if (!width) return;
    // Explicit border-box height prevents intrinsic text height from stretching a square into a rectangle.
    page.style.height=(width*data.height/data.width)+'px';
    page.style.aspectRatio=data.width+' / '+data.height;
    page.style.padding=(width*data.margin/data.width)+'px';
    page.style.fontSize=(data.review?Math.max(16,data.fontSize*width/(72*data.width)):data.fontSize*width/(72*data.width))+'px';
    page.style.rowGap=(width*.12/data.width)+'px';
    if(data.fixedLayout){
      const overflow=Array.from(content.querySelectorAll('.wbs-final-story')).some(e=>e.scrollHeight>e.clientHeight+1);
      root.dataset.overflow=String(overflow);
      if(overflow!==last){last=overflow;setStateValue('overflow',overflow);}
      return;
    }
    const geometry=data.geometry || {};
    const image=content.querySelector('img');
    const row=content.querySelector('.wbs-side-row');
    const side=content.querySelector('.wbs-side-illustration');
    const story=content.querySelector('.wbs-page-story');
    const scale=width/data.width;
    const usable=(data.width-2*data.margin)*scale;
    const imageWidth=Number(geometry.imageWidth || 0)*scale;
    const imageHeight=Number(geometry.imageHeight || 0)*scale;
    if (image) {
      // Use the selected physical dimensions, never an inherited cqw/container percentage.
      Object.assign(image.style,{width:imageWidth+'px',height:imageHeight+'px',maxWidth:'none',maxHeight:'none',objectFit:'contain'});
      root.dataset.imageWidthPercent=String(imageWidth/usable*100);
    }
    if (row && side && image) {
      // One prose flow: full-width lines above and below a left/right-centered
      // illustration, narrowed only across the image's actual vertical band.
      const gap=Math.min(usable*.025,Math.max(0,usable-imageWidth));
      const top=Math.max(0,(content.clientHeight-imageHeight)/2);
      const bottom=top+imageHeight;
      const exclusion=imageWidth+gap;
      Object.assign(row.style,{display:'flow-root',height:'auto',minHeight:'0',gridTemplateColumns:'none',gridTemplateRows:'none',gap:'0',alignItems:'normal'});
      if (story) row.insertBefore(side,story);
      Object.assign(side.style,{width:exclusion+'px',minWidth:'0',height:content.clientHeight+'px',float:geometry.placement==='Left of Text'?'left':'right',position:'relative',top:'auto',margin:'0',shapeOutside:'polygon(0px '+top+'px, '+exclusion+'px '+top+'px, '+exclusion+'px '+bottom+'px, 0px '+bottom+'px)'});
      Object.assign(image.style,{position:'absolute',top:top+'px',left:geometry.placement==='Left of Text'?'0':'auto',right:geometry.placement==='Right of Text'?'0':'auto',margin:'0',float:'none'});
      if (story) Object.assign(story.style,{display:'block',minWidth:'0',minHeight:'0',alignSelf:'auto',float:'none',width:'auto'});

    }
    const overflow=content.scrollHeight>content.clientHeight+1 || content.scrollWidth>content.clientWidth+1;
    root.dataset.overflow=String(overflow);
    if (overflow!==last) {last=overflow;setStateValue('overflow',overflow);}
  }
  const observer=new ResizeObserver(measure);observer.observe(page);observer.observe(content);
  const images=Array.from(content.querySelectorAll('img'));
  images.forEach(image=>image.addEventListener('load',measure));
  if (document.fonts) document.fonts.ready.then(measure);
  requestAnimationFrame(measure);
  return ()=>{observer.disconnect();images.forEach(image=>image.removeEventListener('load',measure));};
}

export default function(component) {
  if (!component.data.pages) return mountPage(component);
  const flags={};
  const cleanups=Array.from(component.parentElement.querySelectorAll('.spread-slot')).map((slot,index)=>mountPage({...component,parentElement:slot,data:component.data.pages[index],setStateValue:(name,value)=>{flags[index]=value;component.setStateValue('overflow',Object.values(flags).some(Boolean));}}));
  return ()=>cleanups.forEach(cleanup=>cleanup());
}
