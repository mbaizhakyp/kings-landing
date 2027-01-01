// The observer position is the ground contact, measured in scene meters.
// No eye offset is baked into the underlying placement or the distance tool.
const observerHeight=1.68;
const footStarts=[
 ['Market','Market','The market'],['Steps','Steps','The Sept steps'],
 ['The cistern','Court','Fountain court'],['Kingsgate','Gate','Red Keep gate'],
 ['Arena','Ruin','The Dragonpit'],['Quarterdeck','Deck','Quarterdeck']
];
let groundPatch=null,walkingFrame=0,walkTime=0,paceFast=false;
const directions=new Set();
function clearPace(){
 cancelAnimationFrame(walkingFrame);walkingFrame=0;walkTime=0;directions.clear();
}
function stopWalking(){
 clearPace();S.walk=null;S.placing=false;
 $('walkBox').hidden=$('walkPad').hidden=true;
 $('walkBtn').setAttribute('aria-expanded','false');attr($('walkBtn'),false);
 $('stage').classList.remove('placing');
 groundPatch=null;
}
function walkDisplay(){
 attr($('walkBtn'),S.walk||S.placing);
 $('walkBtn').title=S.walk?'Leave Walk · G':'Walk at eye level · G';
 $('walkBtn').setAttribute('aria-expanded',String(!!S.placing));
 $('walkBox').hidden=!S.placing;
 $('stage').classList.toggle('placing',!!S.placing);
 $('walkPad').hidden=!(S.walk&&!S.inspection&&!S.measuring&&!S.sunOpen);
 if(S.walk){
  $('ordinal').textContent='On foot  ·  '+S.walk.point[2].toFixed(1)+' m above water';
  if(!S.inspection&&!S.measuring)$('caption').textContent='Drag to look. Walk with W A S D or double-click the ground.';
 }else if(S.placing)$('caption').textContent='Walk follows the ground at a height of 1.68 m.';
}
function leaveWalk(){
 stopWalking();syncHeader();askDraw(false);
}
function stairTread(hit){
 // The face a person sees from below is the riser, not the top plane.
 // Resolve the press to the tread immediately behind that riser.
 if(hit?.index!==299)return null;
 const [x,y,z]=hit.pos;
 if(Math.abs(x+1095)>7.34)return null;
 for(const [first,base] of [[284.32,57.88],[299.47,63.28],[314.62,68.68]]){
  if(y<first-.064||y>first+10.97)continue;
  const k=clamp(Math.floor((y-first+.061)/.365),0,29),level=base+.18*(k+1);
  if(z>=level-.217&&z<=level+.047)return [x,first+(k+.5)*.365,level];
 }
 return null;
}
function suitable(hit){
 if(stairTread(hit))return true;
 if(!hit||hit.index<0||hit.slope<.8||hit.pos[2]<.012||[56,66,67,68].includes(hit.m))return false;
 return !['canopy','people','trees'].includes(TABLE.tags[hit.index][1]);
}
function landing(hit){
 if(!suitable(hit))return null;
 groundPatch??=new GroundPatch(surveyMesh);
 const center=stairTread(hit);
 return center?groundPatch.position(...center,.1,.1):groundPatch.position(...hit.pos,.142,.14);
}
function below(eye){
 const hit=surveyMesh.trace(eye,[0,0,-1]);
 if(!hit||eye[2]-hit.pos[2]>7.9)return null;
 return landing(hit);
}
function feetCamera(point,yaw,pitch){
 const aspect=innerWidth/innerHeight;
 const range=16,eye=add(point,[0,0,observerHeight]);
 const fov=clamp(2*Math.atan(1.31/aspect)*deg,49,76);
 return {yaw,pitch,range,fov,shift:0,focus:add(eye,mul(basis(yaw,pitch).f,range))};
}
function standAt(p,yaw,pitch){
 clearPace();notice('');S.placing=false;
 S.walk={point:p};S.look=true;S.free=true;
 S.cam=feetCamera(p,yaw,clamp(pitch,-21,29));city.setCam(S.cam);
 syncHeader();askDraw(false);
}
function startOnFoot(name){
 const cam=modelCamera(name),at=below(MODEL.cams[name].eye);
 if(!at)return notice('Try clear ground or another starting point.');
 S.model=keys.indexOf(name);S.drop=null;
 standAt(at,cam.yaw,cam.pitch);
}
async function standOn(hit){
 const point=landing(hit);
 if(!point)return notice('Choose level ground with room to stand.',3200);
 const pose=surveyFrame(),yaw=Math.atan2(pose.Fwd[0],pose.Fwd[1])*deg;
 const pitch=clamp(Math.asin(clamp(pose.Fwd[2],-1,1))*deg,-3,15);
 const [area,subject]=whatIsHere(hit);
 const title=area==='Vegetation'?wardAt(...point):(subject==='Terrain'||subject==='Stone paving')?area:subject;
 const drop={x:point[0],y:point[1],title,walking:true,focus:feetCamera(point,yaw,pitch)};
 if(S.mode!=='model'){
  S.light=current().sun;S.angle=0;S.lift=0;
  const old=S.sequence;
  await selectView('model',Math.max(0,keys.indexOf(current().cam)),drop);
  if(S.sequence!==old+1||!city?.ready||!$('failure').hidden)return;
 }else{
  if(S.inspection)surveyToggle(false);
  S.drop=drop;
 }
 standAt(point,yaw,pitch);
}
async function chooseFeet(u,v){
 const hit=await findSurface(u,v);
 if(hit&&(S.placing||S.walk))standOn(hit);
}
async function walkMode(){
 if(S.mode!=='model'||S.loading||!city?.ready)return;
 if(S.walk||S.placing){leaveWalk();return}
 const scene=S.sequence;
 if(!await prepareSurvey()||scene!==S.sequence)return;
 if(S.inspection&&suitable(S.selected))return standOn(S.selected);
 if(S.inspection)surveyToggle(false);if(S.measuring)setMeasure(false);
 setLightBox(false);
 const p=below(eyePosition());
 if(p){standAt(p,S.cam.yaw,S.cam.pitch);return}
 S.placing=true;
 if(S.hide)setUI(true);
 syncHeader();
}
function stepFeet(distance){
 if(!S.walk||!directions.size||!city?.ready||S.mode!=='model')return;
 const x=Number(directions.has('d'))-Number(directions.has('a'));
 const y=Number(directions.has('w'))-Number(directions.has('s'));
 if(!(x||y))return;
 const c=S.cam,b=basis(c.yaw,0),d=mul(add(mul(b.f,y),mul(b.r,x)),distance/Math.hypot(x,y));
 groundPatch??=new GroundPatch(surveyMesh);
 const old=S.walk.point,next=groundPatch.move(old,d[0],d[1]);
 if(old===next)return;
 c.focus=add(c.focus,sub(next,old));
 S.walk.point=next;
 if(Math.round(next[2]*10)!==Math.round(old[2]*10))walkDisplay();
 askDraw(true);
}
function paceFrame(time){
 if(!S.walk||!directions.size||S.loading||S.mode!=='model'||!city?.ready||document.hidden||
   $('atlas').open||$('guide').open||$('cameraLab').open){clearPace();return}
 const dt=clamp(time-walkTime,0,140);
 stepFeet(dt*(paceFast?.00364:.00159));walkTime=time;
 walkingFrame=requestAnimationFrame(paceFrame);
}
function paceKey(k,fast){
 paceFast=fast;
 if(directions.has(k))return;
 directions.add(k);
 if(!walkingFrame){
  walkTime=performance.now();stepFeet(fast?.224:.117);
  walkingFrame=requestAnimationFrame(paceFrame);
 }
}
function releaseFoot(k){
 if(k==='shift')paceFast=false;
 if(directions.delete(k)&&!directions.size){clearPace();askDraw(false)}
}
function initWalk(){
 $('walkBtn').onclick=walkMode;$('walkClose').onclick=leaveWalk;
 $('inspectWalk').onclick=()=>{if(S.selected)standOn(S.selected)};
 for(const [name,key,label] of footStarts){
  const button=el('button'),thumb=el('img');thumb.alt='';thumb.draggable=false;
  if($('bin-thumb-'+key))thumb.src='data:image/webp;base64,'+source64('thumb-'+key);
  button.append(thumb,el('span','',label));button.onclick=()=>startOnFoot(name);$('walkStarts').append(button);
 }
 window.addEventListener('keyup',e=>releaseFoot(e.key.toLowerCase()));
 window.addEventListener('blur',clearPace);document.addEventListener('visibilitychange',clearPace);
 for(const btn of $('walkPad').children){
  const direction=btn.dataset.dir;
  btn.addEventListener('pointerdown',e=>{e.preventDefault();btn.setPointerCapture(e.pointerId);paceKey(direction,false)});
  for(const type of ['pointerup','pointercancel','lostpointercapture'])btn.addEventListener(type,()=>releaseFoot(direction));
  btn.addEventListener('click',e=>{if(e.detail===0){paceKey(direction,false);releaseFoot(direction)}});
 }
}
