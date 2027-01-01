const mapPlaces=[
 ['Capital','The three hills',[-817,719],[-893,902]],
 ['Kingsgate','The Red Keep gate',[-335,58],[-580,-13]],
 ['The cistern','The fountain court',[-114,13],[-306,-222]],
 ['The crown','The Red Keep',[42,11],[267,-118]],
 ['Dragonpit','The Dragonpit',[-510,851],[-326,1040]],
 ['Market','The market',[-1096,262],[-1316,152]],
 ['Bells','The Great Sept',[-1095,398],[-1319,564]],
 ['Harbor','The harbor',[-820,-124],[-843,-349]],
 ['Farmland','The orchards',[-1860,441],[-1911,704]],
 ['Kingsroad','The Kingsroad',[-988,1238],[-1102,1357]],
 ['The western road','The western road',[-2024,265],[-1945,24]]
];
const pinOffsets={Pit:[-643,1165],Deck:[-392,-366],Gate:[-563,20],Court:[119,-180],Aegon:[-300,401],Ruin:[-378,1037],Market:[-1305,100],Steps:[-935,481],Lights:[-1545,473],Palace:[366,244],Harbor:[-771,-397],Road:[-1911,704],Aloft:[-954,778]};
function openMap(){if(!$('plan').getAttribute('src'))$('plan').src=mediaURL('map','image/svg+xml');drawMap(S.mode==='model',!!S.walk);$('atlas').showModal()}
function jumpMap(ev){
 if(ev.target.tagName!=='IMG'||$('places').getAttribute('aria-pressed')!=='true')return;
 const [u,v]=logicalUV(ev.clientX,ev.clientY,$('plan').getBoundingClientRect());
 const x=u*2870-2150,y=1510-v*2100;
 const districts=[
  [48,11,'The Red Keep'],[-105,49,'The royal terraces'],[-354,70,'The Red Keep gate'],
  [-1115,350,'Visenya’s Hill'],[-504,844,'Rhaenys’s Hill'],[-665,382,'The old quarter'],
  [-1801,201,'The orchards'],[-1523,795,'The western wall'],[-1236,1345,'The Kingsroad'],
  [-900,833,'The northern quarter'],[-117,748,'The eastern wall'],[-864,-63,'The quays'],
  [-464,-353,'Blackwater Bay'],[541,-488,'Blackwater Bay'],[462,353,'The Narrow Sea'],[265,1017,'The Narrow Sea']
 ];
 let name='The capital',nearest=Infinity;
 for(const [a,b,n]of districts){
  const d=Math.hypot(x-a,y-b);if(d<nearest){nearest=d;name=n}
 }
 $('atlas').close();
 if(S.mode!=='model'){S.light=current().sun;S.angle=0;S.lift=0}
 selectView('model',keys.indexOf('Capital'),{x,y,title:name});
}
function droppedCam(){
 if(S.drop.focus)return {...S.drop.focus,focus:S.drop.focus.focus.slice()};
 const {x,y}=S.drop,z=city.height(x,y);
 const urban=Math.hypot(x+5,y)<126&&z>=20;
 return {focus:[x,y,z+(urban?72:12)],range:urban?476:392,yaw:10,pitch:-56,fov:clamp(46/(innerWidth/innerHeight),33,65),shift:0};
}
function sightOnMap(field){
 const n=current(),model=S.mode==='model',tour=S.mode==='tour';
 if(model&&!S.cam||tour&&!S.sphere)return;
 const view=model?S.cam:tour?S.sphere:modelCamera(n.cam);
 const eye=model?eyePosition():tour?n.pos:MODEL.cams[n.cam].eye;
 // Clip the bearing to the chart. Distant shots enter from over the frame.
 const px=eye[0]+2150,py=1510-eye[1],dx=Math.sin(view.yaw*rad),dy=-Math.cos(view.yaw*rad);
 let near=0,far=1e5;
 for(const [x,d,limit] of [[px,dx,2870],[py,dy,2100]]){
  if(Math.abs(d)<1e-6){if(x<26||x>limit-26)return;continue}
  const a=(26-x)/d,b=(limit-26-x)/d;
  near=Math.max(near,Math.min(a,b));far=Math.min(far,Math.max(a,b));
 }
 if(far<near)return;
 const x=px+near*dx,y=py+near*dy;
 const arrow=el('div','sight');
 const descr=near>0?'View from '+Math.round(near)+' m beyond the map':'Camera position and direction';
 arrow.setAttribute('aria-label',descr);
 Object.assign(arrow.style,{left:x*100/2870+'%',top:y*100/2100+'%',transform:'translate(-50%,-50%) rotate('+view.yaw+'deg)'});
 const span=Math.min(far-near,near>0?414:clamp((view.range||245)*.7,112,360));
 if(span>75&&Math.abs(view.pitch)<84){
  const line=document.createElementNS(vg,'path');
  line.setAttribute('d','M'+x+' '+y+'l'+(dx*span)+' '+(dy*span));
  line.setAttribute('stroke','#9ee8fb');line.setAttribute('stroke-width','4.7');
  line.setAttribute('stroke-linecap','round');line.setAttribute('stroke-dasharray','7 17');
  line.setAttribute('opacity','.78');$('stems').prepend(line);
 }
 if(near>0)arrow.classList.add('offshore');
 field.appendChild(arrow);
}
function drawMap(model,feet=false){
 $('plan').onpointermove=$('plan').onpointerleave=null;
 $('plan').classList.remove('nearRoad');
 $('plan').onclick=jumpMap;
 $('chart').classList.toggle('interactive',model&&!feet);
 $('mapHint').textContent=feet?streetHelp:model?'Click the plan to explore any point. Blue shows your viewing direction.':'Choose a stop to look around. Blue shows your viewing direction.';
 $('pinList').scrollTop=0;
 attr($('stops'),!model);attr($('places'),model&&!feet);attr($('footMap'),feet);
 const field=$('pins'),list=$('pinList'),under=$('stems');
 for(const n of [field,list,under])n.replaceChildren();
 const pos=(x,y)=>[x+2150,1510-y];
 if(feet)traceLanes(under);
 const places=feet?footMap:model?mapPlaces:INDEX.tour.map(({key,title,pos})=>[key,title,pos,pinOffsets[key]||pos]);
 for(let j=0;j<places.length;j++){
  const [id,name,pivot,offset]=places[j],c=pos(...pivot),pin=pos(...offset);
  const l=document.createElementNS(vg,'path');l.setAttribute('d','M'+c.join(',')+'L'+pin.join(','));under.appendChild(l);
  const d=document.createElementNS(vg,'circle');d.setAttribute('cx',c[0]);d.setAttribute('cy',c[1]);d.setAttribute('r',7.4);under.appendChild(d);
  const listItem=el('button',null,name);listItem.prepend(el('i',null,number(j+1)));list.appendChild(listItem);
  const tag=el('button','cartPin',number(j+1));tag.title=name;tag.setAttribute('aria-label','Map marker '+name);
  Object.assign(tag.style,{left:pin[0]*100/2870+'%',top:pin[1]*100/2100+'%'});field.appendChild(tag);
  for(const [a,b] of [[tag,listItem],[listItem,tag]]){
   attr(a,feet?!!S.walk&&(S.drop?S.drop.pin:current().key)===id:!S.drop&&(model?S.mode==='model':S.mode==='tour')&&current().key===id);
   a.onmouseenter=a.onfocus=()=>b.classList.add('lit');a.onmouseleave=a.onblur=()=>b.classList.remove('lit');
   a.onclick=()=>{
    $('atlas').close();
    if(feet){streetEntrance(pivot,name,id);return}
    if(model){
     if(S.mode!=='model'){S.light=current().sun;S.angle=0;S.lift=0}
     selectView('model',keys.indexOf(id));
    }else selectView('tour',j);
   };
  }
 }
 sightOnMap(field);
 requestAnimationFrame(()=>{
  const chosen=list.querySelector('[aria-pressed="true"]');
  if(chosen&&$('atlas').open){
   const box=list.getBoundingClientRect(),item=chosen.getBoundingClientRect();
   if(item.bottom>box.bottom||item.top<box.top)list.scrollTop+=item.top-(box.top+box.height*.5-item.height*.5);
  }
 });
}
const focal={Western:[.53,.444],Blackwater:[.671,.443],Midnight:[.683,.432],Bells:[.413,.414],Nocturne:[.414,.406],Ship:[.673,.461],Raven:[.53,.47],Twilight:[.56,.488]};
function positionPlate(){
 if(S.mode!=='gallery')return;
 const p=S.picture,w=innerWidth,h=innerHeight;
 const factor=(S.fit?Math.min:Math.max)(w/p.w,h/p.h)*p.scale;
 const a=p.w*factor,b=p.h*factor;
 p.x=a>w?clamp(p.x,w-a,0):(w-a)*.5;p.y=b>h?clamp(p.y,h-b,0):(h-b)*.5;
 p.a=a;p.b=b;
 $('plate').style.transform='translate3d('+p.x+'px,'+p.y+'px,0) scale('+factor+')';
 $('stage').style.cursor=(S.inspection||S.measuring)?'crosshair':p.scale>1?'grab':'zoom-in';
 $('fitBtn').hidden=Math.abs(Math.log((w/h)/(p.w/p.h)))<.005;
 placeDivider();showMarker();paintMeasure();
}
function resetPicture(){
 const p=S.picture,weights=focal[current().key]||[.5,.5];
 p.scale=1;
 const factor=(S.fit?Math.min:Math.max)(innerWidth/p.w,innerHeight/p.h);
 p.x=(innerWidth-p.w*factor)*weights[0];p.y=(innerHeight-p.h*factor)*weights[1];
 positionPlate();
}
function changePicture(f,u,v){
 const p=S.picture;
 const s=clamp(p.scale*f,1,9.75)/p.scale;
 p.x+=(1.-s)*(innerWidth*u-p.x);p.y+=(1.-s)*(innerHeight*v-p.y);
 p.scale*=s;
 if(p.scale<=1.00001)resetPicture();else positionPlate();
}
let lastSlide=null,skyBox=null,city=null,cityWork=null,cacheSequence=0;
async function plateView(row,number){
 const url=mediaURL(row.key);
 const img=new Image();img.src=url;
 try{await img.decode()}catch(e){URL.revokeObjectURL(url);throw e}
 if(number!==S.sequence){URL.revokeObjectURL(url);return}
 const plane=$('plate');
 if(lastSlide)URL.revokeObjectURL(lastSlide);
 lastSlide=url;
 plane.alt=row.title+'. '+row.desc;plane.src=url;
 S.picture.w=img.naturalWidth;S.picture.h=img.naturalHeight;
 plane.width=S.picture.w;plane.height=S.picture.h;
 resetPicture();
}
async function tourView(row,n){
 if(!skyBox){
  const g=makeContext($('sphere'));
  skyBox={g,s:compile(g,quadVtx,panoFrag),key:null,tex:null};
 }
 const {g}=skyBox;
 if(skyBox.key!==row.key){
  const im=await loadBitmap(row.key);
  if(n!==S.sequence)return;
  const limit=g.getParameter(g.MAX_TEXTURE_SIZE);
  let source=im;
  if(im.width>limit){
   source=document.createElement('canvas');source.width=limit;source.height=limit/2;
   source.getContext('2d').drawImage(im,0,0,source.width,source.height);
  }
  if(skyBox.tex)g.deleteTexture(skyBox.tex);
  skyBox.tex=texture2d(g,source);skyBox.key=row.key;
  const error=g.getError();
  if(error!==g.NO_ERROR){
   skyBox.key=null;throw Error('The browser could not fit this panorama in graphics memory. Close other 3D tabs and try again.');
  }
 }
 buildTargets();resetTour(false);
}
function resetTour(draw=true){
 const e=current();
 S.sphere={yaw:e.yaw,pitch:e.pitch,fov:clamp(e.fov/Math.min(1,Math.max(.766,innerWidth/innerHeight)),41,89)};
 if(draw)drawSphere();
}
function drawSphere(){
 if(!skyBox||S.mode!=='tour'||!S.sphere||!skyBox.tex)return;
 const {s,g}=skyBox;
 const {w,h}=uploadCanvas($('sphere'),6.4e6,Math.min(2,Math.max(1.27,devicePixelRatio)));
 const c=S.sphere,b=basis(c.yaw,c.pitch),t=Math.tan(c.fov*rad*.5);
 s.use();s.tex('Image',0,skyBox.tex);s.all({Fwd:b.f,Right:b.r,Up:b.u,Fr:[t*w/h,t]});
 g.viewport(0,0,w,h);g.drawArrays(g.TRIANGLES,0,3);
 labelDegrees(c.yaw);updateTargets();showMarker();paintMeasure();
}
const locations={
 Deck:[['Harbor',235.5,10.1],['map',27,-30.8,'City map'],['Gate',7,5.9],['Court',54.9,16.7]],
 Gate:[['Court',101,15.4],['Market',282,4.4],['Aegon',347,34.8]],
 Court:[['Gate',282,4.1],['Aegon',106,27.4],['Deck',211,4.1]],
 Aegon:[['Aloft',307.5,52.6],['Palace',107.4,-3.7],['Court',120,-11.1],['Gate',152,-39.1],['Lights',279.6,-4],['Ruin',356,-12],['Deck',168.3,-12.9]],
 Ruin:[['Pit',21,-37.9],['Aloft',325,61.3],['Aegon',160,-2.2],['Lights',239,-1.6],['Market',222,-9.6]],
 Market:[['Steps',0,14.3],['Lights',337,23],['Deck',177.5,2],['Gate',85.1,2]],
 Steps:[['Market',181,-17],['Lights',353,26],['Deck',154.9,-3.56]],
 Lights:[['Market',92.9,-14.1],['Steps',67.86,-4.1],['Aegon',106,-1.8],['Ruin',52.1,1.1]],
 Pit:[['Ruin',201,35.1],['Aloft',214,57.9]],
 Aloft:[['Gate',138.2,-47.8],['Aegon',128,-52.8],['Ruin',34.9,-60.1],['Market',234.5,-55.6],['Palace',114.4,-26.6],['Road',261.8,-21.2]],
 Palace:[['Court',239,-14],['Aegon',300,-7]],
 Road:[['Lights',85,-7]],
 Harbor:[['Deck',55,-5],['Aegon',43,16.2]]
};
function buildTargets(){
 const parent=$('targets');parent.replaceChildren();
 for(const [destination,angle,elevation,text] of locations[current().key]||[]){
  const id=selectedTour(destination);
  if(id===-1&&destination!=='map')continue;
  const name=text||INDEX.tour[id].title;
  const b=el('button','spot');b.setAttribute('aria-label','Open '+name);
  b.appendChild(el('span',null,name));
  b.dir3=basis(angle,elevation).f;
  if(destination==='map'){b.dataset.icon='map';icon(b,'map')}
  b.onclick=ev=>{ev.stopPropagation();if(destination==='map')openMap();else selectView('tour',id)};
  parent.appendChild(b);
 }
}
function updateTargets(){
 const parent=$('targets'),c=S.sphere;
 parent.hidden=S.inspection||S.measuring||S.mode!=='tour'||!S.destinations||S.hide||!c;
 if(parent.hidden)return;
 const b=basis(c.yaw,c.pitch),t=Math.tan(c.fov*rad*.5);
 const occupied=[];
 for(const pin of parent.children){
  const p=projectPt(pin.dir3,b,innerWidth/innerHeight,t);
  pin.hidden=true;if(!p)continue;
  const x=p[0]*innerWidth,y=p[1]*innerHeight;
  if(x<52||y<103||x>innerWidth-95||y>innerHeight-119||occupied.some(o=>Math.hypot(x-o[0],y-o[1])<58))continue;
  pin.hidden=false;occupied.push([x,y]);pin.style.left=x+'px';pin.style.top=y+'px';
 }
}
function modelCamera(name){
 const slot=MODEL.cams[name];
 const aspect=clamp(innerWidth/innerHeight,1.14,2.61);
 const r=lengths[name]||400;
 const cam={focus:add(slot.eye,mul(slot.aim,r)),range:r,yaw:Math.atan2(slot.aim[0],slot.aim[1])*deg,pitch:Math.asin(clamp(slot.aim[2],-1,1))*deg,
  fov:clamp(2*Math.atan(18/slot.lens/aspect)*deg,12,89),shift:slot.shift};
 // Preserve the eye point but center the headland in narrow portrait crops.
 if(name==='Blackwater'&&innerWidth<innerHeight){
  cam.yaw+=8.9*clamp((1-innerWidth/innerHeight)/.5,0,1);
  cam.focus=add(slot.eye,mul(basis(cam.yaw,cam.pitch).f,r));
 }
 return cam;
}
function startModel(row){
 S.cam=S.drop?droppedCam():modelCamera(row.cam);S.free=false;
 S.look=!S.drop&&['Market','Arena','Kingsgate','The cistern','Quarterdeck','Steps','Fountain','Promenade','Plaza','Chart','Approach','Nave','Garden','Procession','Along River Row','Through Flea Bottom','West gate road','The northern road','The eastern lane','Hanging linen','West breakwater','West quay'].includes(row.cam);
 if(city)city.setCam(S.cam);
}
function eyePosition(){const c=S.cam;return sub(c.focus,mul(basis(c.yaw,c.pitch).f,c.range))}
function protectEye(){
 const c=S.cam,eye=eyePosition();
 const min=Math.max(1.7,city.height(eye[0],eye[1])+1.46);
 if(eye[2]<min)c.focus[2]+=min-eye[2];
 if(eye[2]>4650)c.focus[2]+=4650-eye[2];
 for(let i=0;i<2;i++)c.focus[i]=clamp(c.focus[i],[-5350,-3710][i],[3024,3570][i]);
 S.free=true;
}
function lookAt(a,h){
 if(!city||!S.cam)return;
 const c=S.cam,p=eyePosition();
 c.yaw=clampIndex(c.yaw+a,360);
 c.pitch=clamp(c.pitch+h,-89.5,S.look?89.5:48);
 if(S.look)c.focus=add(p,mul(basis(c.yaw,c.pitch).f,c.range));
 if(!S.look)protectEye();
 S.free=true;
}
function panModel(x,y){
 const c=S.cam,b=basis(c.yaw,c.pitch),scale=c.range*Math.tan(c.fov*.5*rad)*2/innerHeight;
 c.focus=add(c.focus,add(mul(b.r,-x*scale),mul(b.u,y*scale)));
 protectEye();
}
function focusHere(x,y){
 const c=S.cam,p=city.focusAt(x,y);if(!p)return notice('Choose a building, the water or the ground.');
 const eye=eyePosition(),vec=sub(p,eye),r=clamp(len(vec),2.,7300.);
 c.focus=p;c.range=Math.max(2.1,r*.77);
 c.yaw=Math.atan2(vec[0],vec[1])*deg;
 c.pitch=clamp(Math.asin(clamp(vec[2]/r,-1,1))*deg,-88,45);
 c.shift=0;S.look=false;
 protectEye();syncHeader();askDraw(false);
}
let request=0,inFlight=null,settle=0,wants=null,refinement=null;
function cancelRefinement(){
 clearTimeout(settle);refinement=null;wants=null;
 if(request)cancelAnimationFrame(request);
 request=0;
}
function refineAfter(ms){
 clearTimeout(settle);
 settle=setTimeout(()=>{
  if(S.mode!=='model'||!city?.ready||presses.size||directions.size)return;
  wants=false;
  if(!request)request=requestAnimationFrame(sendDraw);
 },ms);
}
function askDraw(quick=true){
 if(S.mode!=='model'||!city?.ready)return;
 // A new camera always wins over unfinished work for the previous pose.
 refinement=null;wants=true;
 if(!presses.size)refineAfter(quick?150:65);
 if(!request)request=requestAnimationFrame(sendDraw);
}
function sendDraw(){
 request=0;if(S.mode!=='model'||!city?.ready||!S.cam)return;
 const g=city.gl;
 if(inFlight){
  if(g.clientWaitSync(inFlight,0,0)===g.TIMEOUT_EXPIRED){request=requestAnimationFrame(sendDraw);return}
  g.deleteSync(inFlight);inFlight=null;
 }
 try{
  if(wants===true){
   wants=null;city.draw(true);
  }else{
   refinement??=city.render(false);wants=null;
   if(refinement.next().done)refinement=null;
  }
  inFlight=g.fenceSync(g.SYNC_GPU_COMMANDS_COMPLETE,0);g.flush();
  if(refinement){request=requestAnimationFrame(sendDraw);return}
  if(edition.stats)recordFrame();
  if(!$('studio').hidden)updateLens();
  labelDegrees(S.cam.yaw);paintMeasure();showMarker();
 }catch(e){cancelRefinement();reportIssue(e)}
}
async function modelView(row,id){
 if(!city){
  city=new CityRenderer($('scene'),MODEL);
  cityWork=city.setup().catch(e=>{city=null;cityWork=null;throw e});
 }
 await cityWork;if(id!==S.sequence)return;
 city.changeSun(S.light,S.angle,S.lift);
 startModel(row);
 if(loadingPreview?.moved&&loadingPreview.sequence===id){
  Object.assign(S.cam,loadingPreview.cam);protectEye();
 }
 stopPreview();syncHeader();
}
function setMeasure(enabled){
 if(enabled&&S.placing)stopWalking();
 if(enabled&&S.inspection)surveyToggle(false);
 S.measuring=enabled;S.marks=[];
 if(enabled)setLightBox(false);
 modeOfSurvey();
 paintMeasure();
}
async function selectMeasure(u,v){
 if(!S.measuring)return;
 const hit=await findSurface(u,v);
 if(!hit||!S.measuring)return;
 if(S.marks.length===2)S.marks=[];
 S.marks.push(hit.pos);paintMeasure();
 notice('');fieldCaption();
}
function paintMeasure(){
 const panel=$('measureLayer');
 const show=S.measuring&&!S.hide&&S.marks.length>0;
 panel.hidden=!show;if(!show)return;
 const view=surveyFrame(),projections=[];
 for(let i=0;i<2;i++){
  const pt=S.marks[i],node=$('marker'+i),p=pt&&screenAt(pt,view);
  if(!p){node.hidden=true;continue}
  const [x,y]=p;
  node.hidden=false;node.style.left=x+'px';node.style.top=y+'px';projections.push([x,y]);
 }
 const both=projections.length===2&&projections.some(([x,y])=>x>=0&&x<=innerWidth&&y>=0&&y<=innerHeight);
 $('rulerLine').hidden=!both;$('rulerLine').style.display=both?'block':'none';$('reading').hidden=!both;
 if(!both)return;
 const [[x0,y0],[x1,y1]]=projections;
 for(const [a,b] of Object.entries({x1:x0,y1:y0,x2:x1,y2:y1}))$('spanLine').setAttribute(a,b);
 const d=sub(S.marks[0],S.marks[1]);
 const meters=x=>x.toLocaleString('en',{minimumFractionDigits:1,maximumFractionDigits:1})+' m';
 const read=$('reading');
 const distance=el('strong',null,'≈ '+meters(len(d)));
 const axes=el('span',null,meters(Math.hypot(d[0],d[1]))+' across  ·  '+meters(Math.abs(d[2]))+' high');
 read.replaceChildren(distance,axes);
 const pad=read.offsetWidth*.5+14;
 read.style.left=clamp((x0+x1)*.5,pad,innerWidth-pad)+'px';read.style.top=clamp((y0+y1)*.5-34,36,innerHeight-36)+'px';
}
async function selectView(mode,position,drop=null){
 modeExit(mode);stopPreview();cancelRefinement();stopWalking();S.drop=drop;
 if(mode!=='model'&&city?.ready)city.trim(Infinity);S.inspection=false;S.selected=null;S.surveyNo=(S.surveyNo||0)+1;
 $('inspectCard').hidden=$('inspectMark').hidden=true;
 const i=++S.sequence;clearComparison();
 clearTimeout(settle);setLightBox(false);
 S.marks=[];S.measuring=false;S.free=false;document.body.classList.remove('surveying');
 $('stage').style.cursor='';$('failure').hidden=true;
 $('measureLayer').hidden=true;$('targets').hidden=true;notice('');
 S.mode=mode;S[mode]=Math.max(0,position);const c=current();
 syncHeader();
 busy(mode==='model'?'Preparing the city':mode==='tour'?'Opening the panorama':'Opening the view');
 try{
  if(mode==='gallery')await plateView(c,i);
  if(mode==='tour')await tourView(c,i);
  if(mode==='model')await modelView(c,i);
  if(i!==S.sequence)return;
  $('plate').hidden=mode!=='gallery';$('sphere').hidden=mode!=='tour';$('scene').hidden=mode!=='model';
  if(mode==='tour')drawSphere();
  if(mode==='model'){city.draw(true);refineAfter(75);labelDegrees(S.cam.yaw)}
  busy('');modeEntered();
 }catch(e){if(i===S.sequence){stopPreview();reportIssue(e)}}
}
