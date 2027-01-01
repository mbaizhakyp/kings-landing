// Ephemeral controls. No identifiers, analytics events or browser storage.
let airFrame=0,airSync=null,airLast=0,flightFrame=0,timeFrame=0;
let freeFlight=false,freeFrame=0,freeLast=0;
const flightKeys=new Set(),frameTimes=[];
let lastReport=0;
function recordFrame(){
 if(!edition.stats)return;
 const now=performance.now();
 if(frameTimes.length&&now-frameTimes.at(-1)>350)frameTimes.length=0;
 frameTimes.push(now);
 while(now-frameTimes[0]>1000)frameTimes.shift();
 if(now-lastReport<200)return;
 lastReport=now;
 $('rate').textContent=frameTimes.length>2?Math.round((frameTimes.length-1)*1000/Math.max(1,now-frameTimes[0]))+' fps':'Idle';
 $('triangleCount').textContent=(city.tris/1e6).toFixed(2)+'M triangles';
 $('renderSize').textContent=city.canvas.width+' × '+city.canvas.height;
 clearTimeout(recordFrame.idle);
 recordFrame.idle=setTimeout(()=>{$('rate').textContent='Idle'},520);
}
function queueAtmosphere(){
 if(airFrame||document.hidden||S.mode!=='model'||!city?.playback)return;
 airFrame=requestAnimationFrame(refreshAir);
}
function refreshAir(now){
 airFrame=0;
 if(S.mode!=='model'||S.loading||!city?.playback||document.hidden||request||refinement||presses.size)return;
 const g=city.gl;
 if(g.isContextLost())return;
 if(now-airLast<1000/25||airSync&&g.clientWaitSync(airSync,0,0)===g.TIMEOUT_EXPIRED){queueAtmosphere();return}
 if(airSync)g.deleteSync(airSync);
 city.present(city.playback);recordFrame();airLast=now;
 airSync=g.fenceSync(g.SYNC_GPU_COMMANDS_COMPLETE,0);g.flush();
 queueAtmosphere();
}
function haltAir(){
 cancelAnimationFrame(airFrame);airFrame=0;
 if(airSync&&city&&!city.gl.isContextLost())city.gl.deleteSync(airSync);
 airSync=null;
 if(city)city.playback=null;
}
function useLayer(layer,draw=true){
 if(!['lit','wire','clay','material'].includes(layer))return;
 if(layer!=='wire')clearEdges(city);
 edition.layer=layer;
 $('layerDesc').textContent={
  wire:'Visible triangle edges, including roofs, towers and individual trees.',
  clay:'A neutral surface reveals the shape and depth of the city.',
  material:'A study of the palette and surface grain before final lighting.',
  lit:'The finished city with sun, haze and reflections.'
 }[layer];
 for(const e of $('layersList').children)attr(e,e.dataset.layer===layer);
 if(layer!=='lit')stopDay();
 if(draw)askDraw(false);
}
function setWeather(weather){
 if(!['clear','mist','rain'].includes(weather))return;
 edition.weather=weather;
 for(const e of $('skies').children)attr(e,e.dataset.weather===weather);
 if(edition.layer!=='lit')useLayer('lit');
 askDraw(false);
}
function syncClock(){
 const hour=edition.hour;
 $('clockDisplay').textContent=hour===null?headings[S.light]:clockText(hour);
 $('clock').value=hour===null?({A:900,M:420,E:720,W:1050,X:1173})[S.light]:Math.min(1439,Math.round(hour*60));
 if(hour!==null){
  $('lightLabel').textContent=clockText(hour);$('period').textContent=clockText(hour);
 }
}
function setHour(t,drag=false){
 if(edition.layer!=='lit')useLayer('lit');
 edition.hour=clamp(t,0,23.999);
 syncClock();askDraw(drag);
}
function stopDay(){
 cancelAnimationFrame(timeFrame);timeFrame=0;
 attr($('dayCycle'),false);$('dayCycle').textContent='Play a full day';
}
function playDay(){
 if(timeFrame){stopDay();askDraw(false);return}
 const start=performance.now(),origin=Number($('clock').value)/60;
 let last=-Infinity;
 function advance(now){
  if(S.mode!=='model'||document.hidden){stopDay();return}
  const t=Math.min(1,(now-start)/48000);
  if(now-last>125||t===1){setHour((origin+24*t)%24,true);last=now}
  if(t===1){stopDay();askDraw(false);return}
  timeFrame=requestAnimationFrame(advance);
 }
 attr($('dayCycle'),true);$('dayCycle').textContent='Stop clock';
 timeFrame=requestAnimationFrame(advance);
}
function choosePanel(name){
 if(!['flight','sky','layers','director'].includes(name))return;
 for(const e of $('studioTabs').children){
  attr(e,e.dataset.tab===name);$(e.dataset.tab+"Page").hidden=e.dataset.tab!==name;
 }
 updateLens();
}
function studioOpen(show,tab=null){
 if(show&&(S.mode!=='model'||!city?.ready||S.loading))return;
 if(show){
  if(freeFlight)exitFree();
  if(S.placing)leaveWalk();
  if(S.inspection)surveyToggle(false);
  if(S.measuring)setMeasure(false);
  setLightBox(false);syncClock();updateLens();
  if(tab)choosePanel(tab);
 }
 $('studio').hidden=!show;
 $('studioBtn').setAttribute('aria-expanded',String(show));
}
function updateLens(){
 if(!S.cam)return;
 const mm=18/Math.tan(S.cam.fov*rad*.5)/(innerWidth/innerHeight);
 $('focalValue').textContent=mm.toFixed(1)+' mm';
 $('focalControl').value=mm;
 for(const e of $('prime').children)attr(e,Math.abs(Number(e.dataset.mm)-mm)<.1);
}
function lensAt(mm){
 if(!S.cam||S.mode!=='model')return;
 S.cam.fov=clamp(2*Math.atan(18/mm/(innerWidth/innerHeight))*deg,5,117);
 updateLens();askDraw(true);
}
function snapshotURL(){
 const url=new URL(location.href);url.search='';url.hash='';
 const c=S.cam;
 const data=[...c.focus,c.range,c.yaw,c.pitch,c.fov,c.shift||0,S.angle,S.lift];
 url.searchParams.set('mode','model');url.searchParams.set('view',keys[S.model]);
 url.searchParams.set('pose',data.map(n=>+n.toFixed(5)).join(','));
 url.searchParams.set('sun',S.light);
 if(edition.hour!==null)url.searchParams.set('time',edition.hour.toFixed(4));
 if(edition.weather!=='clear')url.searchParams.set('weather',edition.weather);
 if(onlineEdition)url.searchParams.set('dragon',dragon.enabled?'on':'off');
 if(edition.layer!=='lit')url.searchParams.set('layer',edition.layer);
 return url.href;
}
async function copyShot(){
 const link=snapshotURL();
 try{await navigator.clipboard.writeText(link);notice('Camera link copied')}
 catch{$('shotLink').hidden=false;$('shotLink').value=link;$('shotLink').select()}
}
// Eye and aim knots in metres. Cubic interpolation preserves the tangent at
// each hill. The route is high enough to clear the tallest modeled spires.
const flightKnots=[
 [[-932,-1210,182],[-77,12,127],'Blackwater Bay'],
 [[-380,-590,214],[-20,7,118],'The fleet'],
 [[153,-235,268],[-40,6,116],'The Red Keep'],
 [[233,166,286],[-135,98,101],'Aegon’s Hill'],
 [[-131,469,256],[-583,639,96],'The rooftops'],
 [[-519,918,279],[-715,692,76],'The Dragonpit'],
 [[-1046,852,282],[-1101,415,114],'The northern wall'],
 [[-1430,482,238],[-1096,392,103],'The Great Sept'],
 [[-1234,92,253],[-643,211,83],'Visenya’s Hill'],
 [[-858,-329,201],[-97,66,104],'River Row'],
 [[-752,-866,160],[-13,8,114],'Blackwater Bay']
];
function cubicPath(index,t,field){
 const point=i=>flightKnots[clamp(i,0,flightKnots.length-1)][field];
 const a=point(index-1),b=point(index),c=point(index+1),d=point(index+2);
 return b.map((v,k)=>v+.5*t*((c[k]-a[k])+t*((2*a[k]-5*v+4*c[k]-d[k])+t*(3*(v-c[k])+d[k]-a[k]))));
}
function routePose(t){
 if(edition.route?.dragon)return followDragon(t);
 const u=clamp(t,0,1)*(flightKnots.length-1),i=Math.min(flightKnots.length-2,Math.floor(u));
 const eye=cubicPath(i,u-i,0),focus=cubicPath(i,u-i,1),d=sub(focus,eye),range=len(d);
 Object.assign(S.cam,{focus,range,pitch:Math.asin(d[2]/range)*deg,yaw:Math.atan2(d[0],d[1])*deg,shift:0,fov:clamp(54/(innerWidth/innerHeight),31,70)});
 $('routeName').textContent=flightKnots[Math.round(u)][2];$('routePosition').value=Math.round(t*1000);
 askDraw(true);
}
function pauseRoute(){
 if(!edition.route)return;
 edition.route.playing=false;cancelAnimationFrame(flightFrame);flightFrame=0;
 $('routePause').textContent='Play';$('routePause').setAttribute('aria-label','Play flight');
 askDraw(false);
}
function flyFrame(now){
 const route=edition.route;
 if(!route?.playing)return;
 if(document.hidden||S.mode!=='model'){pauseRoute();return}
 route.t=clamp(route.t+Math.min(100,now-route.last)*Number($('flightSpeed').value)/(route.dragon?dragonPeriod*1000:70000),0,1);
 route.last=now;routePose(route.t);
 if(route.t>=1){pauseRoute();return}
 flightFrame=requestAnimationFrame(flyFrame);
}
function resumeRoute(){
 if(!edition.route)return;
 if(edition.route.t>=1)edition.route.t=0;
 edition.route.last=performance.now();edition.route.playing=true;
 $('routePause').textContent='Pause';$('routePause').setAttribute('aria-label','Pause flight');
 flightFrame=requestAnimationFrame(flyFrame);
}
function flyReady(){
 studioOpen(false);stopWalking();setLightBox(false);stopDay();useLayer('lit');
 if(S.inspection)surveyToggle(false);
 if(S.measuring)setMeasure(false);
 S.drop=null;S.look=false;S.free=true;S.cam={...S.cam};city.setCam(S.cam);
}
function launchRoute(){
 if(S.loading||!city?.ready)return;
 flyReady();edition.route={t:0,playing:false};
 $('routeBar').hidden=false;
 routePose(0);resumeRoute();updateSound();
}
function exitRoute(keep=true){
 if(!edition.route)return;
 cancelAnimationFrame(flightFrame);flightFrame=0;
 if(edition.route.dragon){dragon.clock=dragonTime();dragon.epoch=performance.now()}
 edition.route=null;$('routeBar').hidden=true;
 if(keep)updateSound();
 if(keep&&S.cam&&S.mode==='model'){
  S.drop={focus:S.cam,title:'Aerial view',x:S.cam.focus[0],y:S.cam.focus[1]};
  syncHeader();askDraw(false);
 }
}
function enterFree(){
 if(!city?.ready||S.loading)return;
 flyReady();
 const eye=eyePosition();eye[2]=Math.max(eye[2],241);
 S.cam.range=80;S.cam.shift=0;S.cam.pitch=-20;S.cam.fov=51;
 S.cam.focus=add(eye,mul(basis(S.cam.yaw,S.cam.pitch).f,S.cam.range));
 S.look=true;freeFlight=true;updateSound();
 $('flightPad').hidden=$('leaveFlight').hidden=false;
 notice('Drag to steer · W A S D to fly · E and Q for altitude',4200);
 askDraw(false);
}
function exitFree(keep=true){
 if(!freeFlight)return;
 freeFlight=false;if(keep)updateSound();cancelAnimationFrame(freeFrame);freeFrame=0;flightKeys.clear();
 $('flightPad').hidden=$('leaveFlight').hidden=true;
 if(keep&&S.mode==='model'){S.drop={focus:S.cam,title:'Free flight',x:S.cam.focus[0],y:S.cam.focus[1]};syncHeader();askDraw(false)}
}
function flyMove(t){
 if(!freeFlight||!flightKeys.size||document.hidden){freeFrame=0;flightKeys.clear();askDraw(false);return}
 const dt=clamp(t-freeLast,0,65)*.001;freeLast=t;
 const b=basis(S.cam.yaw,S.cam.pitch),held=k=>Number(flightKeys.has(k));
 const v=add(add(mul(b.f,held('w')-held('s')),mul(b.r,held('d')-held('a'))),[0,0,held('e')-held('q')]);
 S.cam.focus=add(S.cam.focus,mul(unit(v),dt*(held('shift')?225:62)));
 protectEye();askDraw(true);freeFrame=requestAnimationFrame(flyMove);
}
function flyKey(key){
 flightKeys.add(key);
 if(!freeFrame){freeLast=performance.now();freeFrame=requestAnimationFrame(flyMove)}
}

const onlineEdition=document.documentElement.hasAttribute('data-portfolio');
let citySound=null;
function ambienceName(){
 const key=current().cam||keys[S.model];
 if(freeFlight||edition.route)return 'wind';
 if(['Garden','The cistern','Fountain'].includes(key))return 'garden';
 if(S.walk||['Market','Through Flea Bottom','Steps','Hanging linen','Kingsgate'].includes(key))return 'street';
 return 'quay';
}
function updateSound(){
 if(!onlineEdition)return;
 if(!edition.sound||document.hidden||S.mode!=='model'){
  citySound?.pause();return;
 }
 const track=ambienceName();
 if(citySound?.dataset.track!==track){
  citySound?.pause();
  citySound=new Audio('sound/'+track+'.m4a');
  citySound.loop=true;citySound.dataset.track=track;
 }
 const selected=citySound;
 selected.volume=edition.volume;
 selected.play().catch(()=>{
  if(selected!==citySound||!edition.sound||document.hidden||S.mode!=='model')return;
  $('listen').checked=edition.sound=false;
  notice('Sound paused. Enable ambience again to play.');
 });
}
function clearWorld(){
 stopDay();edition.hour=null;edition.live=false;$('living').checked=false;
 setWeather('clear');setSun('A');syncClock();
}
function modeExit(mode){
 stopWings();haltAir();exitRoute(false);exitFree(false);studioOpen(false);stopDay();
 if(mode!=='model'){
  $('thirds').hidden=$('performance').hidden=true;
  useLayer('lit',false);citySound?.pause();
 }
}
function modeEntered(){
 updateSound();
 if(S.mode==='model'){
  if(onlineEdition&&dragon.enabled&&!dragon.asset&&!(S.sequence===1&&new URL(location.href).searchParams.get('dragon')==='follow'))enableDragon(true);
  syncClock();updateLens();
  $('performance').hidden=!edition.stats;
  $('thirds').hidden=!$('thirdsCheck').checked;
  for(const e of $('layersList').children)attr(e,e.dataset.layer===edition.layer);
 }
 if(S.sequence>1&&!reducedMotion.matches){
  $('experience').classList.add('modeChange');
  clearTimeout(modeEntered.timer);
  modeEntered.timer=setTimeout(()=>$('experience').classList.remove('modeChange'),400);
 }
}
function handleStudioKey(ev,k){
 if(k==='escape'){
  if(edition.route){exitRoute();return true}
  if(freeFlight){exitFree();return true}
  if(!$('studio').hidden){studioOpen(false);$('studioBtn').focus();return true}
 }
 if(ev.target.matches('input,select'))return false;
 if(S.mode!=='model'||S.loading)return false;
 if(freeFlight&&['g','v','l','r','k','b','t','h','m'].includes(k))exitFree();
 if(edition.route&&k===' '&&!ev.target.closest('button')){
  edition.route.playing?pauseRoute():resumeRoute();return true;
 }
 if(k==='j'){
  if(!ev.repeat){exitRoute();studioOpen($('studio').hidden)}
  return true;
 }
 if(freeFlight&&['a','s','w','d','e','q','shift'].includes(k)){flyKey(k);return true}
 if(edition.route&&['a','s','w','d','e','q','g','v','l','r','k','b','t','h','m'].includes(k))exitRoute();
 return false;
}
function initStudio(){
 initDragon();
 $('studioBtn').onclick=()=>studioOpen($('studio').hidden);
 $('studioClose').onclick=()=>{studioOpen(false);$('studioBtn').focus()};
 for(const e of $('studioTabs').children)e.onclick=()=>choosePanel(e.dataset.tab);
 for(const e of $('skies').children)e.onclick=()=>setWeather(e.dataset.weather);
 for(const e of $('layersList').children)e.onclick=()=>useLayer(e.dataset.layer);
 for(const e of $('prime').children)e.onclick=()=>lensAt(Number(e.dataset.mm));
 $('clock').oninput=e=>{stopDay();setHour(Number(e.target.value)/60,true)};
 $('clock').onchange=()=>askDraw(false);
 $('dayCycle').onclick=playDay;
 $('living').onchange=e=>{edition.live=e.target.checked;useLayer('lit')};
 $('worldReset').onclick=clearWorld;
 $('listen').closest('label').hidden=!onlineEdition;
 $('listen').onchange=e=>{edition.sound=e.target.checked;$('volumeRow').hidden=!edition.sound;updateSound()};
 $('volume').oninput=e=>{edition.volume=Number(e.target.value)/100;if(citySound)citySound.volume=edition.volume};
 $('perfCheck').onchange=e=>{
  edition.stats=e.target.checked;frameTimes.length=0;$('performance').hidden=!edition.stats;
  if(edition.stats){lastReport=-1000;recordFrame()}
 };
 $('thirdsCheck').onchange=e=>{$('thirds').hidden=!e.target.checked};
 $('studioStill').onclick=saveView;$('studioUSD').onclick=prepareCamera;
 $('studioLink').onclick=copyShot;
 $('focalControl').oninput=e=>lensAt(Number(e.target.value));
 $('focalControl').onchange=()=>askDraw(false);
 $('launchFlight').onclick=launchRoute;
 $('routePause').onclick=()=>edition.route?.playing?pauseRoute():resumeRoute();
 $('routeExit').onclick=()=>exitRoute();
 $('routePosition').oninput=e=>{
  if(!edition.route)return;
  pauseRoute();routePose(edition.route.t=Number(e.target.value)/1000);
 };
 $('freeFly').onclick=enterFree;$('leaveFlight').onclick=()=>exitFree();
 for(const e of $('flightPad').children){
  e.onpointerdown=ev=>{e.setPointerCapture(ev.pointerId);flyKey(e.dataset.plane)};
  e.onlostpointercapture=()=>flightKeys.delete(e.dataset.plane);
 }
 $('stage').addEventListener('pointerdown',()=>{
  if(edition.route)exitRoute();
  if(!$('studio').hidden&&innerWidth<=720)studioOpen(false);
 },true);
 $('stage').addEventListener('wheel',()=>{if(edition.route)exitRoute()},{capture:true,passive:true});
 $('hud').addEventListener('click',ev=>{
  if(edition.route&&!ev.target.closest('#routeBar'))exitRoute();
  if(!ev.target.closest('#studio,#studioBtn,#routeBar,#flightPad,#leaveFlight')){
   studioOpen(false);
   if(freeFlight)exitFree();
  }
 },true);
 window.addEventListener('keyup',e=>flightKeys.delete(e.key.toLowerCase()));
 window.addEventListener('blur',()=>{flightKeys.clear();if(edition.route)pauseRoute()});
 document.addEventListener('visibilitychange',()=>{
  if(document.hidden){stopDay();if(edition.route)pauseRoute()}
  else queueAtmosphere();
  updateSound();
 });
 if(onlineEdition){
  $('home').title='Back to the portfolio';$('home').setAttribute('aria-label','Back to the portfolio');
  $('home').onclick=()=>location.assign('./');
 }
}
async function startEdition(){
 const query=new URL(location.href).searchParams;
 const choice=query.get('dragon');
 dragon.enabled=onlineEdition&&(choice==='on'||choice==='follow'||(!choice&&!navigator.connection?.saveData&&!reducedMotion.matches));
 $('showDragon').checked=dragon.enabled;
 const mode=['model','tour'].includes(query.get('mode'))?query.get('mode'):'gallery';
 const view=query.get('view');
 const place=mode==='model'?keys.indexOf(view):INDEX[mode].findIndex(r=>r.key===view);
 if(Object.hasOwn(LIGHTS,query.get('sun')))S.light=query.get('sun');
 await selectView(mode,Math.max(0,place));
 if(mode!==S.mode||S.sequence!==1||!$('failure').hidden)return;
 if(mode==='model'){
  const pose=(query.get('pose')||'').split(',').map(Number);
  if(pose.length===10&&pose.every(Number.isFinite)&&pose.every(v=>Math.abs(v)<1e5)){
   const [x,y,z,range,yaw,pitch,fov,shift,angle,lift]=pose;
   if(range>0&&range<9000&&Math.abs(pitch)<90&&fov>=5&&fov<=117&&Math.abs(shift)<2){
    Object.assign(S.cam,{focus:[x,y,z],range,yaw,pitch,fov,shift});
    setSun(S.light,clamp(angle,-180,180),clamp(lift,-85,85));
   }
  }
  if(query.has('time')&&Number.isFinite(Number(query.get('time'))))setHour(Number(query.get('time')));
  if(query.has('weather'))setWeather(query.get('weather'));
  if(query.has('layer'))useLayer(query.get('layer'));
  if(query.has('studio'))studioOpen(true,query.get('studio'));
  if(choice==='follow')await enableDragon(true,true);
  else if(query.get('flight')==='1'){if(reducedMotion.matches)studioOpen(true,'flight');else launchRoute()}
 }
 if(query.has('map'))openMap();
}
