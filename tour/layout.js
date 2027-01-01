const vg='http://www.w3.org/2000/svg', keys=Object.keys(MODEL.cams);
const S={mode:'gallery',gallery:0,tour:0,model:keys.indexOf('Blackwater'),sequence:0,loading:false,hide:false,
  fit:false,picture:{scale:1,x:0,y:0,w:1,h:1},look:false,light:'A',angle:0,lift:0,free:false,
  marks:[],measuring:false,destinations:true,sunOpen:false,custom:false};
const number=n=>String(n).padStart(2,'0');
const headings={A:'Afternoon',M:'First light',E:'High sun',W:'Golden hour',X:'Blue hour'};
const descriptive={Bells:'The Great Sept',Aegon:'Aegon’s High Hill',Blackwater:'Blackwater Bay',Kingsgate:'The Red Keep gate',Highcourt:'Maegor’s Holdfast',Market:'The market',Steps:'The Sept steps',Dragonpit:'The Dragonpit',Arena:'Inside the Dragonpit','The cistern':'The fountain court','The ridge':'Rhaenys’s Hill',Rhaenys:'The northern gate',Harbor:'The harbor',Farmland:'The orchards',Capital:'The capital',Sept:'Visenya’s Hill',Kingsroad:'The Kingsroad',Quarterdeck:'The quarterdeck',Chart:'The pilot’s chart',Mariners:'The eastern shore',Breakwater:'Beyond the breakwater',Garden:'The palace gardens',Crown:'The Red Keep',Hightide:'High tide',Queensway:'Queensway',Redroofs:'Red roofs','The crown':'The royal terraces',Court:'The embankment',Nave:'The west front',Bridges:'The high bridges',Lookout:'The lookout',Straits:'The straits',Fountain:'The fountain',Promenade:'The promenade',Battlements:'The battlements',Pavilion:'The pavilion',Hill:'The bell tower',Approach:'The procession',Approaches:'The approach to the Sept',Beacon:'The beacon',West:'Western districts',Eaves:'At the eaves',Quarter:'The old quarter',Plaza:'The upper plaza',Narrows:'The narrows',Arrivals:'The quays','The watch':'The watch',Procession:'The steps at noon'};
const modelBook=keys.map((k,i)=>({key:k,cam:k,title:descriptive[k]||k,ix:i}));
const lengths={'Along River Row':51,'Through Flea Bottom':62,'Hanging linen':57,'The northern road':81,'The eastern lane':56,'West quay':57,'West breakwater':163,'West gate road':74,'The western road':1560,'Blackwater':1160,'Bells':252,'Aegon':530,'Capital':2325,'Market':120,'The ridge':112,'The crown':304,'Harbor':792,'Quarterdeck':399,'Chart':1.62,'Kingsgate':123,'Highcourt':190,'Hill':329,'Breakwater':1542,'The cistern':43,'The watch':301,'Steps':171,'Arena':61,'Garden':139,'Dragonpit':104,'Fountain':44,'Promenade':88,'Rhaenys':231,'Farmland':1512,'Kingsroad':1096,'Straits':1820,'Approaches':202,'Eaves':209,'Quarter':216,'Redroofs':389,'Crown':689,'Sept':284,'Hightide':630,'Battlements':965,'Queensway':758,'Narrows':1518,'Pavilion':128,'Bridges':222,'West':836,'Beacon':491,'Court':275,'Approach':109,'Nave':59,'Plaza':159,'Lookout':944,'Full tide':545,'Seven towers':202,'Arrivals':626,'Mariners':745,'Procession':110};
const prevNext=()=>S.mode==='model'?modelBook:INDEX[S.mode];
const current=()=>{
 const view=prevNext()[S[S.mode]];
 return S.drop&&S.mode==='model'?{...view,key:'',title:S.drop.title,pos:[S.drop.x,S.drop.y,city?.ready?city.height(S.drop.x,S.drop.y):50]}:view;
};
const selectedTour=k=>INDEX.tour.findIndex(x=>x.key===k);
const selectedGallery=k=>INDEX.gallery.findIndex(x=>x.key===k);
const clampIndex=(i,len)=>((i%len)+len)%len;
function el(tag,cn,content){
 const x=document.createElement(tag);if(cn)x.className=cn;if(content!=null)x.textContent=content;return x;
}
function attr(btn,b){btn.setAttribute('aria-pressed',String(!!b))}
function icon(btn,name){
 let svg=btn.querySelector('svg');
 if(!svg){svg=document.createElementNS(vg,'svg');svg.setAttribute('aria-hidden','true');svg.appendChild(document.createElementNS(vg,'use'));btn.prepend(svg)}
 svg.firstElementChild.setAttribute('href','#'+name);
}
function dl(blob,title){
 const a=document.createElement('a');if(!blob)return notice('This browser could not save the view.');
 const url=typeof blob==='string'?blob:URL.createObjectURL(blob);a.href=url;a.download=title;a.hidden=true;
 document.body.appendChild(a);a.click();a.remove();
 setTimeout(()=>URL.revokeObjectURL(url),60000);
}
function saveView(){
 if(S.loading)return;
 const c=current();
 if(S.mode==='gallery'&&lightWipe.active)return saveComparison();
 if(S.mode==='model'){
  const canvas=$('scene');
  if(!city||!city.ready||!canvas.width)return;
  try{cancelRefinement();city.draw(false);canvas.toBlob(b=>dl(b,'King’s Landing — '+c.title+'.png'),'image/png')}catch(e){notice('The snapshot could not be saved.')}
 }else dl(mediaURL(c.key),'King’s Landing — '+c.title+(S.mode==='tour'?' 360°':'')+'.webp');
}
let messageTimer,waitTimer;
function notice(msg,delay=2360){
 clearTimeout(messageTimer);$('note').textContent=msg;$('note').hidden=!msg;
 if(msg&&delay)messageTimer=setTimeout(()=>$('note').hidden=true,delay);
}
function busy(text){
 S.loading=!!text;clearTimeout(waitTimer);$('stage').classList.toggle('busy',S.loading);
 if(text){
  $('busyText').textContent=text;
  waitTimer=setTimeout(()=>{$('busy').hidden=false},180);
 }else $('busy').hidden=true;
}
function reportIssue(e){
 busy('');$('failure').hidden=false;
 $('cause').textContent=e.message||String(e);
}
function setUI(show){
 S.hide=!show;$('hud').hidden=!show;$('showBtn').hidden=show;
 if(!show){setLightBox(false);if(S.placing)leaveWalk()}
 updateTargets();
 if(show)recenterStrip();if(lightWipe.active)placeDivider();showMarker();paintMeasure();
}
function recenterStrip(){
 if(S.mode==='model'||S.hide)return;
 const film=$('strip'),b=film.querySelector('[aria-pressed=true]');if(!b)return;
 film.style.removeProperty('width');film.style.removeProperty('flex');
 const cs=getComputedStyle(film),gap=parseFloat(cs.columnGap),pad=parseFloat(cs.paddingLeft)+parseFloat(cs.paddingRight);
 const step=b.getBoundingClientRect().width+gap;
 const count=Math.min(film.children.length,Math.max(1,Math.floor((film.getBoundingClientRect().width+gap-pad+.15)/step)));
 film.style.flex='0 0 auto';film.style.width=(count*step-gap+pad)+'px';
 film.scrollLeft=Math.max(0,S[S.mode]-Math.floor(count/2))*step;
}
function paintStrip(){
 const strip=$('strip');
 if(strip.dataset.mode!==S.mode){
  strip.replaceChildren();strip.dataset.mode=S.mode;
  if(S.mode!=='model')prevNext().forEach((row,i)=>{
   const b=el('button','shot');b.title=row.title;b.setAttribute('aria-label',row.title);
   const img=el('img');img.alt='';img.draggable=false;
   img.src=mediaURL('thumb-'+row.key);b.appendChild(img);
   b.addEventListener('click',()=>selectView(S.mode,i));strip.appendChild(b);
  });
 }
 if(S.mode!=='model'){
  [...strip.children].forEach((b,i)=>attr(b,i===S[S.mode]));
  requestAnimationFrame(recenterStrip);
 }else{
  const list=$('cameras');
  if(S.drop&&!list.querySelector('option[value=""]')){
   const choice=new Option('Map location','');choice.disabled=true;list.prepend(choice);
  }
  if(!S.drop)list.querySelector('option[value=""]')?.remove();
  if(S.drop)list.options[0].textContent=S.drop.walking?S.drop.title:S.drop.focus?'Selected point':'Map location';
  list.value=current().key;
 }
}
function syncHeader(){
 const view=current(),tour=S.mode==='tour',real=S.mode==='model';
 document.body.dataset.mode=S.mode;
 for(const btn of $('modes').children)attr(btn,btn.dataset.mode===S.mode);
 $('ordinal').textContent=real&&S.drop?(S.drop.focus?'Surface view':'Map location'):(real?'Camera ':tour?'Stop ':'Plate ')+number(S[S.mode]+1)+' / '+number(prevNext().length);
 $('period').textContent=headings[real?S.light:view.sun];
 $('headline').textContent=view.title;
 $('focusLabel').textContent=real?'Center this point':'Explore in 3D';
 $('caption').textContent=real?(S.inspection?'Click a building, a surface or a ship to inspect it.':S.measuring?'Click two surfaces to measure their distance.':S.look?'Drag to look around. Use W A S D to move.':'Drag to orbit. Double-click a surface to center it.'):view.desc;
 const t=real?'Save 3D snapshot':tour?'Save 360° panorama':'Save image';
 $('saveBtn').title=t;$('saveBtn').setAttribute('aria-label',t);
 $('stage').setAttribute('aria-label',view.title+' · '+(real?'Interactive 3D':tour?'360° panorama':'Rendered view'));
 attr($('fitBtn'),S.fit);attr($('targetBtn'),S.destinations);attr($('rulerBtn'),S.measuring);attr($('travelBtn'),S.look);
 $('travelLabel').textContent=S.look?'Look around':'Orbit';icon($('travelBtn'),S.look?'eye':'orbit');
 attr($('inspectBtn'),S.inspection);
 $('stage').classList.toggle('ruling',S.measuring||S.inspection);
 document.title=view.title+' · King’s Landing';
 paintStrip();syncLight();setComparisonUI();fieldCaption();walkDisplay();
 if(S.mode==='model'){syncClock();if(edition.sound)updateSound()}
 if(S.walk){
  $('travelLabel').textContent='Orbit';icon($('travelBtn'),'orbit');attr($('travelBtn'),false);
  $('travelBtn').title='Leave Walk and orbit · V';
 }else $('travelBtn').title='Switch between orbit and look around · V';
 $('travelBtn').setAttribute('aria-label',$('travelLabel').textContent);
}
function syncLight(){
 const l=LIGHTS[S.light];
 $('lightLabel').textContent=headings[S.light];
 $('azimuth').value=S.angle;$('elevation').value=clamp(l.h+S.lift,1,85);
 $('azVal').textContent=clampIndex(90-(l.az+S.angle),360)+'°';
 $('elVal').textContent=(l.h+S.lift)+'°';
 for(const b of $('rigs').children)attr(b,b.dataset.sun===S.light);
 if(S.mode==='model')$('period').textContent=headings[S.light]+(S.angle||S.lift?' · Custom':'');
}
function setLightBox(show){
 if(show)studioOpen(false);
 if(show&&S.placing)leaveWalk();
 if(show&&S.inspection)surveyToggle(false);
 S.sunOpen=show&&S.mode==='model';
 if(S.walk)walkDisplay();
 $('lightBox').hidden=!S.sunOpen;$('lightBtn').setAttribute('aria-expanded',String(S.sunOpen));
}
function setSun(key,angle=0,lift=0,moving=false){
 stopDay();edition.hour=null;
 S.light=key;S.angle=angle;S.lift=lift;syncLight();
 if(S.mode==='model'&&city&&city.ready){
  city.changeSun(key,angle,lift);
  askDraw(moving);
 }
}
function closest(items,c,id){
 const direct=items.findIndex(v=>v.cam===c.cam);if(direct>=0&&!S.drop)return direct;
 const pos=c.pos||MODEL.cams[c.cam].eye;
 let chosen=id||0,score=Infinity;
 for(let i=0;i<items.length;i++){
  const d=len(sub(items[i].pos||MODEL.cams[items[i].cam].eye,pos));
  if(d<score){score=d;chosen=i}
 }return chosen;
}
function switchMode(m){
 if(m===S.mode)return;
 const old=current();
 if(m==='tour'){
  const id=old.portal||(!S.drop&&({Blackwater:'Deck',Bells:'Lights',Chart:'Deck','The crown':'Aegon',Highcourt:'Court',Fountain:'Court','The ridge':'Ruin',Garden:'Court',Arena:(selectedTour('Pit')>=0?'Pit':'Ruin'),'The western road':(selectedTour('Road')>=0?'Road':'Market'),Capital:'Aloft',Harbor:'Deck',Sept:'Market',Nave:'Market',Kingsgate:'Gate'})[old.cam]);
  const i=id?selectedTour(id):-1;
  selectView(m,i>=0?i:closest(INDEX.tour,old,S.tour));
 }else if(m==='model'){
  S.light=old.sun;S.angle=0;S.lift=0;
  selectView(m,Math.max(0,keys.indexOf(old.cam)));
 }else{
  const ix=INDEX.gallery.findIndex(p=>p.cam===old.cam&&p.sun===(old.sun||S.light));
  selectView(m,ix>=0?ix:closest(INDEX.gallery,old,S.gallery));
 }
}
function cycleView(step){selectView(S.mode,clampIndex(S[S.mode]+step,prevNext().length))}
function resetView(){
 if(S.loading)return;
 if(S.inspection)surveyToggle(false);if(S.measuring)setMeasure(false);
 if(S.mode==='gallery'){S.fit=false;lightWipe.ratio=.5;resetPicture();attr($('fitBtn'),S.fit)}
 else if(S.mode==='tour')resetTour();
 else if(S.walk&&S.drop?.walking){const {x,y,focus:c}=S.drop;const p=sub(c.focus,mul(basis(c.yaw,c.pitch).f,c.range));standAt([x,y,p[2]-observerHeight],c.yaw,c.pitch)}
 else{stopWalking();startModel(current());syncHeader();askDraw(false)}
}
function labelDegrees(yaw){
 if(S.mode!=='gallery')$('needle').setAttribute('transform','rotate('+(-yaw)+' 31 31)');
}
function initToolbar(){
 for(const btn of document.querySelectorAll('[data-icon]'))icon(btn,btn.dataset.icon);
 for(const c of modelBook)$('cameras').append(new Option(number(c.ix+1)+'  ·  '+c.title,c.cam));
 for(const k of ['M','E','A','W','X']){
  const b=el('button',null,headings[k]);b.dataset.sun=k;const dot=el('i');
  dot.style.background='linear-gradient('+({M:'#d98b5f,#ffc8a3,#a7aba1',E:'#628ca9,#a6d5ee,#f7eac8',A:'#929eab,#e8d9b9,#ac8a6a',W:'#693e40,#efa55b,#dfc488',X:'#151d45,#496a91,#a68a67'}[k])+')';
  b.prepend(dot);b.onclick=()=>setSun(k);$('rigs').append(b);
 }
 $('home').onclick=()=>{S.fit=false;selectView('gallery',0)};
 for(const b of $('modes').children)b.onclick=()=>switchMode(b.dataset.mode);
 $('cameras').onchange=e=>{selectView('model',keys.indexOf(e.target.value));e.target.blur()};
 $('back').onclick=()=>cycleView(-1);$('next').onclick=()=>cycleView(1);
 $('returnGallery').onclick=()=>selectView('gallery',S.gallery);
 $('infoBtn').onclick=()=>$('guide').showModal();$('guideClose').onclick=()=>$('guide').close();
 $('mapBtn').onclick=()=>openMap();$('mapClose').onclick=()=>$('atlas').close();
 $('mapSave').onclick=()=>dl(mediaURL('atlas','image/svg+xml'),'King’s Landing — City plan.svg');
 $('stops').onclick=()=>drawMap(false);$('places').onclick=()=>drawMap(true);$('footMap').onclick=()=>drawMap(true,true);
 for(const id of ['atlas','guide','cameraLab'])$(id).addEventListener('click',ev=>{
  const r=$(id).getBoundingClientRect();
  if(ev.target===$(id)&&(ev.clientX<r.left||ev.clientX>r.right||ev.clientY<r.top||ev.clientY>r.bottom))$(id).close();
 });
 $('fitBtn').onclick=()=>{S.fit=!S.fit;attr($('fitBtn'),S.fit);resetPicture()};
 $('targetBtn').onclick=()=>{if(S.inspection||S.measuring){surveyToggle(false);setMeasure(false);S.destinations=false}S.destinations=!S.destinations;attr($('targetBtn'),S.destinations);updateTargets()};
 $('sizeBtn').onclick=toggleScreen;
 $('saveBtn').onclick=saveView;
 $('hideBtn').onclick=()=>setUI(false);$('showBtn').onclick=()=>setUI(true);
 $('zoomIn').onclick=()=>zoomBy(1.33,.5,.5,false);$('zoomOut').onclick=()=>zoomBy(1/1.33,.5,.5,false);
 $('resetBtn').onclick=resetView;
 $('compass').onclick=()=>{if(S.mode==='tour'){S.sphere.yaw=0;drawSphere()}else if(S.mode==='model'){lookAt(-S.cam.yaw,0);askDraw(false)}};
 $('lightBtn').onclick=()=>setLightBox(!S.sunOpen);$('lightClose').onclick=()=>setLightBox(false);
 $('travelBtn').onclick=()=>{stopWalking();S.look=!S.look;syncHeader()};
 $('rulerBtn').onclick=()=>setMeasure(!S.measuring);
 $('lightReset').onclick=()=>setSun(S.light);
 for(const ctrl of [$('azimuth'),$('elevation')]){
  ctrl.oninput=()=>setSun(S.light,Number($('azimuth').value),Number($('elevation').value)-LIGHTS[S.light].h,true);
  ctrl.onchange=()=>askDraw(false);
 }
}
