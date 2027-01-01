const presses=new Map();
let multi=null,lastTap=0,stamp=0,lastXY=null,reframe=0;
function uv(ev){return logicalUV(ev.clientX,ev.clientY,$('stage').getBoundingClientRect())}
function zoomBy(factor,u=.5,v=.5,quick=true){
 if(S.loading)return;
 if(S.mode==='gallery')changePicture(factor,u,v);
 if(S.mode==='tour'&&S.sphere){
  S.sphere.fov=clamp(S.sphere.fov/factor,19.3,101.5);drawSphere();
 }
 if(S.mode==='model'&&S.cam){
  const c=S.cam;
  if(S.look)c.fov=clamp(c.fov/factor,10.8,106);
  else{
   const k=clamp(c.range/factor,2.45,7470);
   if(c.range>4&&(Math.abs(u-.5)+Math.abs(v-.5))>.032){
    const b=basis(c.yaw,c.pitch),q=Math.tan(rad*c.fov*.5),a=innerWidth/innerHeight;
    const offset=add(mul(b.r,(2*u-1)*q*a),mul(b.u,(1-2*v+2*c.shift*a)*q));
    c.focus=add(c.focus,mul(offset,(c.range-k)*.79));
   }
   c.range=k;protectEye();
  }
  askDraw(quick);
 }
}
function toggleZoom(x,y){
 if(S.loading)return;
 if(S.mode==='gallery'){
  if(S.picture.scale>=1.3)resetPicture();
  else changePicture(2.145,x,y);
 }else if(S.mode==='tour'){
  if(S.sphere.fov<43)resetTour();
  else{
   const c=S.sphere,b=basis(c.yaw,c.pitch),f=Math.tan(.5*rad*c.fov);
   const v=unit(add(add(b.f,mul(b.r,(x*2-1)*f*innerWidth/innerHeight)),mul(b.u,(1-2*y)*f)));
   c.yaw=Math.atan2(v[0],v[1])*deg;c.pitch=Math.asin(v[2])*deg;
   c.fov=37;drawSphere();
  }
 }else if(S.walk)chooseFeet(x,y);else if(!S.measuring)focusHere(x,y);
}
function startDrag(e){
 if(e.target.closest('button')||S.loading)return;
 if(e.pointerType!=='touch'&&e.button>2)return;
 if(S.sunOpen)setLightBox(false);
 const stage=$('stage');
 stage.setPointerCapture(e.pointerId);
 presses.set(e.pointerId,{x:e.clientX,y:e.clientY,ex:e.clientX,ey:e.clientY,button:e.button,t:performance.now(),pinched:presses.size>0});
 if(presses.size>1)for(const p of presses.values())p.pinched=true;
 multi=null;stage.classList.add('drag');
}
function pointerMove(e){
 const p=presses.get(e.pointerId);
 if(!p||S.loading)return;
 const dx=e.clientX-p.x,dy=e.clientY-p.y;
 if(!dx&&!dy)return;
 p.x=e.clientX;p.y=e.clientY;
 if(presses.size>1){
  const [a,b]=Array.from(presses.values());
  const d=Math.max(1,Math.hypot(a.x-b.x,a.y-b.y));
  if(multi)zoomBy(d/multi,(a.x+b.x)/innerWidth*.5,(a.y+b.y)/innerHeight*.5);
  multi=d;return;
 }
 if(S.mode==='gallery'){
  S.picture.x+=dx;S.picture.y+=dy;positionPlate();
 }else if(S.mode==='tour'){
  const c=S.sphere,step=2*deg*Math.tan(c.fov*.5*rad)/innerHeight;
  c.yaw=clampIndex(c.yaw-dx*step,360);c.pitch=clamp(c.pitch+dy*step,-89.87,89.87);drawSphere();
 }else if(S.mode==='model'){
  const scale=clamp(1.43*S.cam.fov,58,157)/innerHeight;
  if(!S.walk&&(p.button===1||p.button===2||e.shiftKey))panModel(dx,dy);
  else lookAt(-dx*scale,dy*scale);
  askDraw(true);
 }
}
function finishDrag(e){
 const p=presses.get(e.pointerId);
 if(!p)return;
 presses.delete(e.pointerId);multi=null;
 if(presses.size<1){
  $('stage').classList.remove('drag');
  if(S.mode==='model')askDraw(false);
 }
 if(e.type!=='pointerup'||p.pinched||p.button!==0||S.loading)return;
 const elapsed=performance.now()-p.t,dx=e.clientX-p.ex,dy=e.clientY-p.ey;
 if(S.mode==='gallery'&&!S.inspection&&!S.measuring&&!lightWipe.active&&S.picture.a<innerWidth*1.05&&S.picture.scale<1.01&&Math.abs(dx)>Math.max(65,innerWidth*.145)&&Math.abs(dx)>Math.abs(dy)*1.7&&elapsed<1280){cycleView(dx<0?1:-1);return}
 if(Math.hypot(dx,dy)>6||elapsed>687)return;
 const [x,y]=uv(e);
 if(S.placing){chooseFeet(x,y);return}
 if(S.measuring){selectMeasure(x,y);return}
 if(S.inspection){surveyHere(x,y);return}
 const now=performance.now();
 if(lastXY&&now-lastTap<352&&Math.hypot(lastXY[0]-x,lastXY[1]-y)<.047){lastTap=0;lastXY=null;toggleZoom(x,y)}
 else{lastTap=now;lastXY=[x,y]}
}
function arrows(ev){
 if(ev.key==='ArrowLeft'||ev.key==='ArrowRight'){cycleView(ev.key==='ArrowRight'?1:-1);return true}
 return false;
}
function moveModel(k,fast){
 if(!city?.ready||S.mode!=='model')return;
 if(S.walk){
  if(k==='q'||k==='e'){leaveWalk();if(k==='q')return}
  else return paceKey(k,fast);
 }
 const c=S.cam,b=basis(c.yaw,0),amount=(fast?4:1)*clamp(c.range*.023,1.3,55);
 const v=({w:b.f,a:mul(b.r,-1),s:mul(b.f,-1),d:b.r,q:[0,0,-1],e:[0,0,1]})[k];
 c.focus=add(c.focus,mul(v,amount));protectEye();askDraw(true);
}
function controls(ev){
 if(ev.defaultPrevented||ev.metaKey||ev.ctrlKey||ev.altKey||$('atlas').open||$('guide').open||$('cameraLab').open)return;
 const k=ev.key.toLowerCase();
 if(handleStudioKey(ev,k)){ev.preventDefault();return}
 if(k==='escape'){
  if(S.sunOpen)setLightBox(false);else if(S.measuring)setMeasure(false);else if(S.inspection)surveyToggle(false);else if(S.walk||S.placing)leaveWalk();else if(lightWipe.wanted)compareLight();else if(S.hide)setUI(true);
  return;
 }
 if(ev.target.matches('input,select'))return;
 if(k==='?'||k==='i')$('guide').showModal();
 else if(k==='c'&&S.mode==='gallery'&&comparisonPlate())compareLight();
 else if(k==='h')setUI(S.hide);
 else if(k==='f')toggleScreen();
 else if(k==='m')openMap();
 else if(k==='k')prepareCamera();
 else if(k==='r')resetView();
 else if(k==='l'&&S.mode==='model')setLightBox(!S.sunOpen);
 else if(k==='g'&&S.mode==='model'){if(!ev.repeat)walkMode()}
 else if(k==='shift'&&S.walk){paceFast=true;return}
 else if(k==='v'&&S.mode==='model')$('travelBtn').click();
 else if(k==='p'&&S.mode==='tour')$('targetBtn').click();
 else if(k==='b')surveyToggle(!S.inspection);
 else if(k==='t')setMeasure(!S.measuring);
 else if(k==='1'||k==='2'||k==='3')switchMode(['gallery','tour','model'][Number(k)-1]);
 else if(k==='+'||k==='='||k==='arrowup')zoomBy(1.167);
 else if(k==='-'||k==='_'||k==='arrowdown')zoomBy(1/1.167);
 else if(!S.loading&&S.mode==='model'&&['w','a','s','d','q','e'].includes(k))moveModel(k,ev.shiftKey);
 else if(!arrows(ev))return;
 ev.preventDefault();
}
function fullscreenChanged(){
 const full=!!(document.fullscreenElement||document.webkitFullscreenElement);
 icon($('sizeBtn'),full?'small':'big');
 $('sizeBtn').setAttribute('aria-label',full?'Exit full screen':'Full screen');
 $('sizeBtn').title=(full?'Exit full screen':'Full screen')+' · F';
}
async function toggleScreen(){
 try{
  const root=document.documentElement;
  if(document.fullscreenElement||document.webkitFullscreenElement)await (document.exitFullscreen||document.webkitExitFullscreen).call(document);
  else if(root.requestFullscreen||root.webkitRequestFullscreen)await (root.requestFullscreen||root.webkitRequestFullscreen).call(root);
  else setUI(S.hide);
 }catch(e){notice('Use the full-screen command in your browser.')}
}
function resize(){
 cancelAnimationFrame(reframe);
 reframe=requestAnimationFrame(()=>{
  if(S.loading)return;
  if(S.mode==='gallery')resetPicture();
  if(S.mode==='tour')drawSphere();
  if(S.mode==='model'){
   if(!S.free&&S.cam)Object.assign(S.cam,S.drop?droppedCam():modelCamera(current().cam));
   askDraw(true);
  }
  recenterStrip();
 });
}
function initInteraction(){
 const stage=$('stage');
 stage.addEventListener('pointerdown',startDrag);
 stage.addEventListener('pointermove',pointerMove);
 for(const key of ['pointerup','pointercancel','lostpointercapture'])stage.addEventListener(key,finishDrag);
 stage.addEventListener('contextmenu',e=>{if(S.mode!=='gallery')e.preventDefault()});
 stage.addEventListener('wheel',e=>{
  e.preventDefault();const [x,y]=uv(e);
  const amount=e.deltaY*(e.deltaMode===1?23:e.deltaMode===2?300:1);
  const d=clamp(amount*(e.ctrlKey?.012:.00236),-.45,.45);
  zoomBy(Math.exp(-d),x,y);
 },{passive:false});
 $('strip').addEventListener('wheel',e=>{if(Math.abs(e.deltaY)>Math.abs(e.deltaX)){$('strip').scrollLeft+=e.deltaY;e.preventDefault()}},{passive:false});
 window.addEventListener('keydown',controls);
 window.addEventListener('resize',resize);
 for(const event of ['fullscreenchange','webkitfullscreenchange'])document.addEventListener(event,fullscreenChanged);
 for(const surface of ['sphere','scene']){
  const canvas=$(surface);
  canvas.addEventListener('webglcontextlost',e=>{
   e.preventDefault();
   if(surface==='scene'){haltAir();cancelRefinement();city=null;cityWork=null;inFlight=null}
   else skyBox=null;
   if((surface==='scene'&&S.mode==='model')||(surface==='sphere'&&S.mode==='tour')){
    ++S.sequence;reportIssue(Error('The browser paused graphics to free memory. You can still use the gallery or reload the viewer.'));
   }
  });
  canvas.addEventListener('webglcontextrestored',()=>{
   if(S.mode===(surface==='scene'?'model':'tour'))selectView(S.mode,S[S.mode]);
  });
 }
}
try{
 initToolbar();initComparison();initSurvey();initWalk();initCamera();initInteraction();
 initStudio();startEdition().catch(reportIssue);
}catch(e){reportIssue(e)}
