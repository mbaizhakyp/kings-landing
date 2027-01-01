// Wyvern by vinish.dev, CC BY 4.0. See NOTICES.md and bake_wyvern.py.
// Reuse the city's Z-up camera, sun basis, atmospheric extinction and film curve.
const wingSpace=`
uniform vec3 Origin;
vec3 solar(vec3 p){
 vec3 r=p-Origin;
 return vec3(dot(r,SR),dot(r,SU),-dot(r,Sun))/104.+.5;
}`;
const wingVertex=camGL+sunGL+wingSpace+`
layout(location=0) in vec3 Place;
layout(location=1) in vec3 Normal;
layout(location=2) in float SurfaceID;
layout(location=3) in vec2 UV;
layout(location=4) in vec4 Joints;
layout(location=5) in vec4 Weights;
uniform mat4 Bones[47];
uniform mat3 Basis;
uniform float LightPass,Phase,Turn;
out vec3 Position,Shade,Local;
out vec2 Coord;
flat out int Kind;
void main(){
 ivec4 j=ivec4(Joints);
 mat4 skin=Bones[j.x]*Weights.x+Bones[j.y]*Weights.y+Bones[j.z]*Weights.z+Bones[j.w]*Weights.w;
 vec3 rest=Place/4096.;
 Local=rest;
 float skull=1.-smoothstep(-2.01,-1.63,rest.y);
 rest= mix(rest,vec3(0.,-1.82,3.23)+(rest-vec3(0.,-1.82,3.23))*vec3(1.49,1.16,1.29),skull);
 vec3 p=(skin*vec4(rest,1.)).xyz;
 // Additional lag behind the bank and lift in the trailing membrane.
 float tail=smoothstep(1.2,4.5,rest.y)*(1.-smoothstep(.25,1.,abs(rest.x)));
 p.x+=tail*(.29*sin(Phase*.5-rest.y*1.25)+Turn*1.28);
 p.z+=tail*(.22*sin(Phase-rest.y)+.55);
 float span=smoothstep(.62,4.55,abs(rest.x));
 p.x*=1.+.19*span;
 p.z+=.13*span*sin(Phase+rest.y*1.24);
 p.z+=.035*span*float(SurfaceID==2.)*sin(Phase*2.+rest.x*3.+rest.y*4.);
 Position=Origin+Basis*(p-vec3(0.,0.,3.53))*7.55;
 Shade=Basis*mat3(skin)*Normal;Coord=UV;Kind=int(SurfaceID);
 gl_Position=LightPass>.5?vec4(solar(Position)*2.-1.,1.):clipCamera(Position);
}`;
const wingFrag=camGL+sunGL+commonGL+wingSpace+`
uniform highp sampler2DArray Hide;
uniform highp sampler2DShadow WingMap;
uniform highp sampler2D CityDepth;
in vec3 Position,Shade,Local;
in vec2 Coord;
flat in int Kind;
out vec4 color;
void main(){
 if(gl_FragCoord.z>texelFetch(CityDepth,ivec2(gl_FragCoord.xy),0).x)discard;
 vec3 v=Eye-Position;float dist=length(v);v/=dist;
 vec3 n=normalize(Shade);
 if(dot(n,v)<0.)n=-n;
 vec3 a=dFdx(Position),b=dFdy(Position);
 vec2 u=dFdx(Coord),w=dFdy(Coord);
 vec3 s=cross(b,n),t=cross(n,a);
 vec3 T=s*u.x+t*w.x,B=s*u.y+t*w.y;
 float inv=inversesqrt(max(1e-14,max(dot(T,T),dot(B,B))));
 float layer=float(min(Kind,3)*2);
 vec3 tex=texture(Hide,vec3(Coord,layer)).rgb;
 vec3 m=texture(Hide,vec3(Coord,layer+1.)).xyz*2.-1.;
 float detail=1.-smoothstep(90.,320.,dist);
 float relief=(Kind<4?.86:.18)*(.45+.55*detail);
 vec3 N=normalize(n+relief*inv*(T*m.x+B*m.y));
 vec3 base=vec3(.041,.041,.045);
 if(Kind==1)base=vec3(.10,.079,.064);
 if(Kind==2)base=vec3(.139,.032,.024);
 if(Kind==3)base=vec3(.069,.057,.053);
 if(Kind==4)base=vec3(.098,.077,.063);
 if(Kind==5)base=vec3(.58,.44,.29);
 if(Kind==6)base=vec3(.28,.037,.03);
 if(Kind==7)base=vec3(.83,.32,.02);
 float grain=texture(Grain,Coord*2.).r-.5;
 float mottling=dot(tex,vec3(.32,.58,.1));
 base*=clamp(mottling*1.68+.29+grain*.18,.38,1.53);
 // Rest-space overlapping scutes follow the bend of the neck and tail.
 vec2 cell=vec2(Local.y-.62*Local.z,Local.x+.71*Local.z)*vec2(21.,19.);
 cell.x+=.5*mod(floor(cell.y),2.);
 vec2 xy=fract(cell)-.5;
 float lip=length(xy*vec2(.77,1.04));
 float ridge=(1.-smoothstep(.34,.51,lip))*(.52+xy.x*.65);
 float speckle=hash(floor(cell));
 float fade=1.-smoothstep(.29,.8,max(fwidth(cell.x),fwidth(cell.y)));
 float pits=texture(Grain,(Local.xy+Local.z*.6)*.135).x;
 if(Kind==0){
  base*=mix(1.,.43+ridge*.88+speckle*.45,fade);
  base*=.78+pits*.43;
  N=normalize(N+fade*.32*(normalize(a)*dFdx(ridge)+normalize(b)*dFdy(ridge)));
 }else if(Kind==2){
  float fold=sin(Local.x*17.+Local.z*34.+Local.y*13.+pits*1.3);
  base*=.58+.26*pits+fold*.074+.35*mottling;
  N=normalize(N+fold*.073*T*inv);
 }else if(Kind==4||Kind==3){
  base*=.65+.81*Coord.y+.22*pits;
 }
 float wrap=clamp((dot(Sun,N)+.12)/1.12,0.,1.);
 vec3 q=solar(Position+n*.17);q.z-=.0017;
 float lit=texture(WingMap,q);
 float fres=pow(1.-max(dot(v,N),0.),4.);
 vec3 h=normalize(v+Sun);
 float sheen=pow(max(dot(h,N),0.),Kind==2?12.:38.)*(Kind==2?.021:.073);
 vec3 c=base*(Ambient*(.62+.42*N.z)+Key*lit*wrap);
 c+=Key*lit*(sheen*wrap+fres*.055)+Ambient*fres*.12;
 if(Kind==2){
  float through=max(0.,-dot(n,Sun));
  c+=vec3(.215,.047,.026)*Key*through*(.31+mottling)*(.32+lit*.68)*(.65+.55*pits);
 }
 if(Kind==7)c+=vec3(.55,.13,.004);
 float edge=1.-.17*dot(gl_FragCoord.xy/vec2(textureSize(CityDepth,0))-.5,gl_FragCoord.xy/vec2(textureSize(CityDepth,0))-.5);
 color=vec4(film(fogMix(c,dist))*edge,1.);
}`;
const wingShadow=camGL+sunGL+wingSpace+`
uniform highp sampler2DShadow WingMap;
uniform highp sampler2D CityDepth;
in vec2 vUV;
out vec4 color;
void main(){
 vec3 ray=direction(vUV);
 float d=rangeTo(texture(CityDepth,vUV).r);
 float sea=ray.z<-.0001?-Eye.z/ray.z:1.e7;
 vec3 q=solar(Eye+ray*min(d,sea));
 if(q.z<.0||any(greaterThan(abs(q.xy-.5),vec2(.498))))discard;
 float r=clamp(.001+.0018*q.z,.001,.009);
 vec3 p=vec3(q.xy,min(q.z,.999));
 float shade=1.-.25*(texture(WingMap,p+vec3(r,r,0.))+texture(WingMap,p+vec3(-r,r,0.))+
  texture(WingMap,p+vec3(-r,-r,0.))+texture(WingMap,p+vec3(r,-r,0.)));
 color=vec4(.045,.052,.064,shade*(sea<d?.21:.36)*smoothstep(.04,.34,Sun.z));
}`;

async function loadWyvern(city){
 const response=await fetch('dragon/wyvern.bin');
 if(!response.ok)throw Error('Dragon download failed');
 const bytes=await new Response(response.body.pipeThrough(new DecompressionStream('deflate'))).arrayBuffer();
 let offset=0;
 function read(){
  const n=new DataView(bytes).getUint32(offset,true);offset+=4;
  const data=new Uint8Array(bytes,offset,n);offset+=(n+3)&~3;
  return data;
 }
 read(); // Embedded asset credit
 const maps=await Promise.all(Array.from({length:8},()=>createImageBitmap(new Blob([read()],{type:'image/jpeg'}),{resizeWidth:512,resizeHeight:512})));
 const stride=47*16,poses=new Float32Array(bytes,offset,48*stride);offset+=poses.byteLength;
 const g=city.gl;
 const skin=compile(g,wingVertex,wingFrag),depth=compile(g,wingVertex,emptyFrag),shadow=compile(g,quadVtx,wingShadow);
 const atlas=g.createTexture(),target=g.TEXTURE_2D_ARRAY;
 g.bindTexture(target,atlas);
 g.texStorage3D(target,10,g.RGBA8,512,512,8);
 maps.forEach((im,i)=>{
  g.texSubImage3D(target,0,0,0,i,512,512,1,g.RGBA,g.UNSIGNED_BYTE,im);
  im.close();
 });
 g.generateMipmap(target);
 const lods=Array.from({length:3},()=>{
  const vao=g.createVertexArray();g.bindVertexArray(vao);
  g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,read(),g.STATIC_DRAW);
  function attr(i,n,type,norm,start){
   g.enableVertexAttribArray(i);g.vertexAttribPointer(i,n,type,norm,24,start);
  }
  attr(0,3,g.SHORT,false,0);attr(1,3,g.BYTE,true,6);attr(2,1,g.UNSIGNED_BYTE,false,9);
  attr(3,2,g.HALF_FLOAT,false,10);attr(4,4,g.UNSIGNED_BYTE,false,14);attr(5,4,g.UNSIGNED_BYTE,true,18);
  const indices=read();
  g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ELEMENT_ARRAY_BUFFER,indices,g.STATIC_DRAW);
  g.bindVertexArray(null);
  return {vao,count:indices.length/2};
 });
 const map=city.target(512,512,true);
 for(const shader of [skin,depth]){
  shader.bones=g.getUniformLocation(shader.p,'Bones[0]');
  shader.basis=g.getUniformLocation(shader.p,'Basis');
 }
 return {skin,depth,shadow,map,atlas,lods,poses,stride,bones:new Float32Array(stride)};
}

// A closed circuit of the headland and three hills. Distance, rather than
// spline parameter, drives the flight so the longest leg never accelerates.
const dragonKnots=[
 [235,-406,165],[-74,-473,142],[-411,-327,136],[-808,-194,168],
 [-1095,57,221],[-1356,386,245],[-1161,797,235],[-759,946,208],
 [-490,731,202],[-270,474,234],[51,309,269],[309,119,230],[424,-170,183]
];
function dragonPoint(u){
 const i=Math.floor(u),t=u-i,n=dragonKnots.length;
 const at=j=>dragonKnots[(i+j+n)%n],a=at(-1),b=at(0),c=at(1),d=at(2);
 return b.map((v,k)=>v+.5*t*((c[k]-a[k])+t*((2*a[k]-5*v+4*c[k]-d[k])+t*(3*(v-c[k])+d[k]-a[k]))));
}
function circuit(){
 const points=[dragonKnots[0]],distance=[0];
 for(let i=1;i<=dragonKnots.length*32;i++){
  const point=dragonPoint(i/32);
  distance.push(distance[i-1]+len(sub(point,points[i-1])));points.push(point);
 }
 const total=distance.at(-1);
 return t=>{
  const s=((t%1)+1)%1*total;
  let a=0,b=distance.length-1;
  while(b-a>1){const m=(a+b)>>1;if(distance[m]<s)a=m;else b=m}
  return dragonPoint((a+(s-distance[a])/(distance[b]-distance[a]))/32);
 };
}
const dragonPath=circuit(),dragonPeriod=154;
const dragon={enabled:false,loading:null,asset:null,epoch:0,clock:0,frame:0,due:0,last:0,dirty:null,scene:null,sync:null};
function dragonTime(){
 if(edition.route?.dragon)return edition.route.t*dragonPeriod;
 return dragon.clock+(performance.now()-dragon.epoch)*.001;
}
function flightPose(seconds){
 const t=seconds/dragonPeriod,origin=dragonPath(t);
 const heading=dt=>unit(sub(dragonPath(t+dt+.001),dragonPath(t+dt-.001)));
 const f=heading(0),l=unit(cross([0,0,1],f)),up=cross(f,l);
 const bank=clamp(dot(sub(heading(.009),heading(-.009)),l)*3.1,-.63,.63);
 const x=add(mul(l,Math.cos(bank)),mul(up,-Math.sin(bank)));
 const z=unit(cross(f,x));
 return {origin,f,bank,basis:[...x,...mul(f,-1),...z]};
}
function followDragon(t){
 const {origin,f}=flightPose(t*dragonPeriod);
 const side=unit(cross(f,[0,0,1]));
 const az=1.03+.78*Math.cos(t*pi*6);
 const distance=clamp(174/(innerWidth/innerHeight),114,152);
 const eye=add(origin,add(mul(add(mul(f,-Math.cos(az)),mul(side,-Math.sin(az))),distance),[0,0,distance*(.24+.21*Math.sin(t*pi*8))]));
 const focus=add(origin,add(mul(f,5),[0,0,1.25])),d=sub(focus,eye),range=len(d);
 Object.assign(S.cam,{focus,range,pitch:Math.asin(d[2]/range)*deg,yaw:Math.atan2(d[0],d[1])*deg,shift:0,fov:clamp(81/(innerWidth/innerHeight),41,78)});
 $('routeName').textContent='Dragon flight';$('routePosition').value=Math.round(t*1000);
 askDraw(true);
}
function wingBounds(view,p,w,h,r=51){
 const v=sub(p,view.Eye),z=dot(view.Fwd,v);
 if(z<-r)return null;
 const spans=[];
 for(const [axis,slope,offset,size] of [[view.Right,view.Fr[0],0,w],[view.Up,view.Fr[1],view.Shift,h]]){
  const d=dot(v,axis),start=z-r,end=z+r;
  const lo=(d-r)/Math.max(.001,(d-r)<0?start:end),hi=(d+r)/Math.max(.001,(d+r)>0?start:end);
  const a=Math.max(0,Math.floor((lo/slope-offset+1)*size*.5));
  const b=Math.min(size,Math.ceil((hi/slope-offset+1)*size*.5));
  if(b<=a)return null;
  spans.push(a,b);
 }
 return [spans[0],spans[2],spans[1]-spans[0],spans[3]-spans[2]];
}
function wingUnion(a,b){
 if(!a||!b)return a||b;
 const x=Math.min(a[0],b[0]),y=Math.min(a[1],b[1]);
 return [x,y,Math.max(a[0]+a[2],b[0]+b[2])-x,Math.max(a[1]+a[3],b[1]+b[3])-y];
}
function animateWings(asset,t){
 const {bones,poses,stride}=asset;
 // Four strokes followed by a glide with residual motion in the primaries.
 const beat=t/2.18,cycle=beat%6;
 const phase=cycle<4?cycle%1:.019*Math.sin((cycle-4)*pi*3);
 const u=((phase+1)%1)*48,i=Math.floor(u),v=u-i;
 const a=i*stride,b=((i+1)%48)*stride;
 for(let k=0;k<stride;k++)bones[k]=poses[a+k]*(1-v)+poses[b+k]*v;
 return pi*2*beat;
}
function drawWyvern(renderer,state){
 const g=renderer.gl,{view,lighting,w,h,draft}=state;
 const seconds=dragonTime(),pose=flightPose(seconds),p=pose.origin;
 const area=wingBounds(view,p,w,h);
 // Bound the cylinder of sunlight between the flying mesh and sea level.
 const sun=lighting.Sun;
 let shade=null;
 if(sun[2]>.05&&!draft){
  const end=sub(p,mul(sun,p[2]/sun[2]));
  shade=wingUnion(wingBounds(view,end,w,h),area);
  if(!shade)shade=wingBounds(view,mul(add(p,end),.5),w,h);
  if(shade&&shade[2]*shade[3]>.5*w*h&&view.Eye[2]<80)shade=null;
 }
 dragon.dirty=wingUnion(area,shade);
 if(!dragon.dirty)return;
 const asset=dragon.asset,{map,skin,depth,shadow,atlas,lods,bones}=asset;
 const phase=animateWings(asset,seconds);
 const pixels=38*h/(view.Fr[1]*Math.max(1,dot(view.Fwd,sub(p,view.Eye))));
 const level=pixels>315?0:pixels>95?1:2;
 dragon.level=level;
 function setup(s){
  s.use();s.all(view);s.all(lighting);s.set('Origin',p);
  if(s!==depth){
   s.tex('CityDepth',0,renderer.drawn.depth);
   s.tex('WingMap',1,map.depth);
  }
 }
 function mesh(s,l){
  setup(s);s.set('LightPass',s===depth?1:0);s.set('Phase',phase);s.set('Turn',pose.bank);
  g.uniformMatrix4fv(s.bones,false,bones);g.uniformMatrix3fv(s.basis,false,pose.basis);
  if(s===skin){
   s.tex('Hide',2,atlas,g.TEXTURE_2D_ARRAY);s.tex('Grain',3,renderer.grain);
  }
  g.bindVertexArray(l.vao);g.drawElements(g.TRIANGLES,l.count,g.UNSIGNED_SHORT,0);g.bindVertexArray(null);
 }
 renderer.bind(map);mesh(depth,lods[level]);
 g.bindFramebuffer(g.FRAMEBUFFER,null);g.viewport(0,0,w,h);
 g.enable(g.SCISSOR_TEST);
 if(shade){
  g.scissor(...shade);g.disable(g.DEPTH_TEST);
  g.enable(g.BLEND);g.blendFuncSeparate(g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA,g.ZERO,g.ONE);
  setup(shadow);g.drawArrays(g.TRIANGLES,0,3);g.disable(g.BLEND);
 }
 if(area){
  g.scissor(...area);g.enable(g.DEPTH_TEST);g.clear(g.DEPTH_BUFFER_BIT);
  mesh(skin,lods[level]);renderer.tris+=lods[level].count/3;
 }
 g.disable(g.DEPTH_TEST);g.disable(g.SCISSOR_TEST);
}

// Restore just the last covered rectangle from the existing postprocess
// buffers. Static buildings never go back through the geometry pipeline.
function wingFrame(now){
 dragon.frame=0;
 const state=dragon.scene;
 if(!state||!dragon.enabled||document.hidden||S.mode!=='model'||city.playback||request||refinement||presses.size||edition.route?.dragon)return;
 const g=city.gl;
 if(g.isContextLost())return;
 // Accumulate fractional time. Testing each frame against a hard 33.33 ms
 // interval would silently halve the rate on 31 Hz animation schedulers.
 if(now+.6<dragon.due||dragon.sync&&g.clientWaitSync(dragon.sync,0,0)===g.TIMEOUT_EXPIRED){
  dragon.frame=requestAnimationFrame(wingFrame);return;
 }
 if(dragon.sync)g.deleteSync(dragon.sync);
 dragon.sync=null;
 if(dragon.dirty){
  g.enable(g.SCISSOR_TEST);g.scissor(...dragon.dirty);
  city.present(state,true);g.disable(g.SCISSOR_TEST);
 }
 city.tris=state.cityCount;drawWyvern(city,state);
 dragon.last=now;
 dragon.due=Math.max((dragon.due||now)+1000/30,now+1000/30-5);
 if(dragon.dirty){
  dragon.sync=g.fenceSync(g.SYNC_GPU_COMMANDS_COMPLETE,0);g.flush();
  recordFrame();dragon.frame=requestAnimationFrame(wingFrame);
 }else dragon.timer=setTimeout(resumeWings,220);
}
function resumeWings(){
 if(!dragon.frame&&dragon.scene&&!document.hidden)dragon.frame=requestAnimationFrame(wingFrame);
}
function stopWings(){
 cancelAnimationFrame(dragon.frame);dragon.frame=0;clearTimeout(dragon.timer);
 dragon.scene=null;dragon.dirty=null;dragon.due=0;
 if(dragon.sync&&city&&!city.gl.isContextLost())city.gl.deleteSync(dragon.sync);
 dragon.sync=null;
}
function compositeWings(renderer,state){
 if(!dragon.enabled||!dragon.asset||edition.layer!=='lit'||S.mode!=='model')return;
 state.cityCount??=renderer.tris;
 renderer.tris=state.cityCount;
 drawWyvern(renderer,state);
 if(!state.draft&&!renderer.playback&&!edition.route?.dragon){
  dragon.scene=state;resumeWings();
 }
}
async function enableDragon(on,follow=false){
 const seq=S.sequence;
 if(!onlineEdition||!city?.ready||S.mode!=='model')return;
 $('showDragon').checked=dragon.enabled=on;
 if(!on){
  stopWings();if(edition.route?.dragon)exitRoute();
  askDraw(false);return;
 }
 if(edition.layer!=='lit')useLayer('lit');
 if(!dragon.asset){
  $('dragonHint').textContent='Loading the flight…';
  try{
   dragon.loading??=loadWyvern(city);
   dragon.asset=await dragon.loading;
  }catch(err){
   console.warn('Dragon unavailable',err);dragon.loading=null;
   $('showDragon').checked=dragon.enabled=false;
   $('dragonHint').textContent='Dragon unavailable. Select again to retry.';
   return;
  }
  $('dragonHint').textContent='Circle the hills with the dragon or watch from the city.';
 }
 if(!dragon.enabled||S.mode!=='model'||S.sequence!==seq)return;
 dragon.clock=0;dragon.epoch=performance.now();
 if(follow){
  flyReady();edition.route={t:0,playing:false,dragon:true};
  $('routeBar').hidden=false;routePose(0);updateSound();
  if(!reducedMotion.matches)resumeRoute();else pauseRoute();
 }else askDraw(false);
}
function initDragon(){
 $('dragonTools').hidden=!onlineEdition;
 $('showDragon').onchange=e=>enableDragon(e.target.checked);
 $('chaseDragon').onclick=()=>enableDragon(true,true);
 document.addEventListener('visibilitychange',()=>{
  if(!dragon.enabled||edition.route?.dragon)return;
  if(document.hidden)dragon.clock=dragonTime();
  else{dragon.epoch=performance.now();resumeWings()}
 });
}
