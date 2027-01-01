const lightWipe={active:false,wanted:false,ratio:.5,url:null,request:0,row:null,pointer:null};
function comparisonPlate(){
 if(S.mode!=='gallery')return null;
 const row=current();
 return INDEX.gallery.find(v=>v.cam===row.cam&&v.sun!==row.sun)||null;
}
function setComparisonUI(){
 const v=comparisonPlate(),w=lightWipe;
 const btn=$('compareBtn');
 btn.hidden=!v;attr(btn,w.wanted);
 if(v){
  btn.title=w.wanted?'Close comparison · C':'Compare with '+headings[v.sun].toLowerCase()+' · C';
  btn.setAttribute('aria-label',w.wanted?'Close lighting comparison':'Compare light');
 }
 if(S.mode!=='gallery')return;
 const save=w.active?'Save comparison':'Save image';
 $('saveBtn').setAttribute('aria-label',save);$('saveBtn').title=save;
 $('period').textContent=headings[current().sun]+(w.active?'   /   '+headings[w.row.sun]:'');
 $('caption').textContent=w.active?'Drag the divider to compare the light from the same camera.':current().desc;fieldCaption();
}
function clearComparison(){
 const w=lightWipe;w.request++;
 if(w.url)URL.revokeObjectURL(w.url);
 w.url=null;w.pointer=null;w.active=w.wanted=false;w.row=null;
 $('divider').hidden=$('overPlate').hidden=true;
 $('alternate').removeAttribute('src');
}
function placeDivider(){
 const w=lightWipe;if(!w.active)return;
 const p=S.picture,r=$('divider');
 const x0=Math.max(0,p.x),y0=Math.max(0,p.y),x1=Math.min(innerWidth,p.x+p.a),y1=Math.min(innerHeight,p.y+p.b);
 const x=x0+(x1-x0)*w.ratio;
 $('alternate').style.transform=$('plate').style.transform;
 $('overPlate').style.clipPath='inset(0 0 0 '+x+'px)';
 Object.assign(r.style,{left:x+'px',top:y0+'px',height:(y1-y0)+'px'});
 r.classList.toggle('tucked',S.hide);
 r.setAttribute('aria-valuenow',Math.round(w.ratio*100));
 r.setAttribute('aria-valuetext',Math.round(w.ratio*100)+'% '+headings[current().sun]+', '+Math.round((1-w.ratio)*100)+'% '+headings[w.row.sun]);
 $('leftLight').hidden=x<136;
 $('rightLight').hidden=x>innerWidth-199;
}
async function compareLight(){
 if(S.mode!=='gallery'||S.loading)return;
 const v=comparisonPlate(),w=lightWipe;
 if(w.wanted){clearComparison();setComparisonUI();return}
 if(!v){notice('Choose '+INDEX.gallery.filter(a=>INDEX.gallery.some(b=>a.cam===b.cam&&a.sun!==b.sun)).slice(0,2).map(i=>i.title).join(' or ')+' to compare lighting.');return}
 const n=++w.request;
 w.wanted=true;setComparisonUI();
 const url=URL.createObjectURL(new Blob([bytesFrom(v.key)],{type:'image/webp'}));
 try{
  const temp=new Image();temp.src=url;await temp.decode();
  if(n!==w.request){URL.revokeObjectURL(url);return}
  w.row=v;w.url=url;
  const img=$('alternate');img.width=S.picture.w;img.height=S.picture.h;img.alt=v.title+'. '+v.desc;img.src=url;
  $('leftLight').textContent=headings[current().sun];
  $('rightLight').textContent=headings[v.sun];
  w.ratio=.5;w.active=true;placeDivider();
  $('divider').hidden=$('overPlate').hidden=false;
  setComparisonUI();
 }catch(e){URL.revokeObjectURL(url);if(n===w.request){clearComparison();setComparisonUI();notice('The second view could not be opened.')}}
}
function saveComparison(){
 const w=lightWipe,p=S.picture;
 if(!w.active)return;
 const canvas=document.createElement('canvas');canvas.width=p.w;canvas.height=p.h;
 const g=canvas.getContext('2d',{alpha:false});
 const x=clamp(Math.round((parseFloat($('divider').style.left)-p.x)/p.a*p.w),0,p.w);
 g.drawImage($('plate'),0,0,p.w,p.h);
 if(x<p.w){
  g.save();g.beginPath();g.rect(x,0,p.w-x,p.h);g.clip();
  g.drawImage($('alternate'),0,0,p.w,p.h);g.restore();
 }
 g.fillStyle='rgba(255,250,242,.76)';g.fillRect(x-1,0,2,p.h);
 const name='King’s Landing — '+current().title+' — '+headings[current().sun]+' and '+headings[w.row.sun]+'.png';
 canvas.toBlob(blob=>dl(blob,name),'image/png');
}
function initComparison(){
 const grip=$('divider'),w=lightWipe;
 $('compareBtn').onclick=compareLight;
 const move=e=>{
  if(!w.active||e.pointerId!==w.pointer)return;
  const p=S.picture,edge=Math.max(0,p.x),end=Math.min(innerWidth,p.x+p.a);
  w.ratio=clamp((e.clientX-edge)/(end-edge),0,1);placeDivider();
 };
 grip.onpointerdown=e=>{
  if(e.button!==0||w.pointer!==null)return;
  e.preventDefault();grip.setPointerCapture(e.pointerId);w.pointer=e.pointerId;
  grip.classList.add('holding');move(e);
 };
 grip.onpointermove=move;
 for(const tag of ['pointerup','pointercancel','lostpointercapture'])grip.addEventListener(tag,e=>{
  if(e.pointerId!==w.pointer)return;
  w.pointer=null;grip.classList.remove('holding');
 });
 grip.addEventListener('wheel',e=>{
  e.preventDefault();
  const d=clamp(e.deltaY*(e.deltaMode===1?23:1)*(e.ctrlKey?.012:.00236),-.45,.45);
  zoomBy(Math.exp(-d),e.clientX/innerWidth,e.clientY/innerHeight);
 },{passive:false});
 grip.onkeydown=e=>{
  let step=e.shiftKey?.1:.025;
  if(e.key==='Home')w.ratio=0;
  else if(e.key==='End')w.ratio=1;
  else if(e.key==='ArrowRight'||e.key==='ArrowUp')w.ratio=clamp(w.ratio+step,0,1);
  else if(e.key==='ArrowLeft'||e.key==='ArrowDown')w.ratio=clamp(w.ratio-step,0,1);
  else if(e.key===' '||e.key==='Enter')w.ratio=.5;
  else return;
  placeDivider();e.stopPropagation();e.preventDefault();
 };
}
