/* Presentation only: remove hosting badges that overlap WBS navigation. */
export default function(component) {
 const own=component.parentElement.ownerDocument,documents=[own],styles=[];
 try {
  const outer=own.defaultView.parent.document;
  if(outer!==own)documents.push(outer);
 }catch{/* An unrelated cross-origin host is outside the application's styling scope. */}
 for(const doc of documents){
  const style=doc.createElement('style');
  style.dataset.wbsHostingBadges='hidden';
  style.textContent=`
   a[href="https://streamlit.io/cloud"],
   [class*="_profilePreview_"]:has([data-testid="appCreatorAvatar"]),
   a:has(img[alt="App Creator Avatar"]){display:none!important;}
  `;
  doc.head.append(style);styles.push(style);
 }
 return ()=>styles.forEach(style=>style.remove());
}
