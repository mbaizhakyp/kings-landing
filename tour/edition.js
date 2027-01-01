// Studio features are off by default. A regular visit uses the original shaders,
// render targets, colour grading and camera selection.
const edition={
 layer:'lit',weather:'clear',live:false,hour:null,route:null,
 stats:false, sound:false,volume:.5, lens:false, transitioning:false
};
const reducedMotion=matchMedia('(prefers-reduced-motion: reduce)');
const easeInOut=t=>t*t*(3-2*t);
function clockText(t){
 const n=Math.round(t*60)%1440;
 return String(Math.floor(n/60)).padStart(2,'0')+':'+String(n%60).padStart(2,'0');
}
// Art-directed solar path. These are local story hours, not astronomical data.
const sunTrack=[
 [0,45,10,'X',.47],[4,69,6,'X',.75],[5.75,88,3,'W',.73],
 [7,103,13,'M',1],[10,140,39,'A',1.06],[12,180,58,'E',1.11],
 [15,221,35,'A',1],[17.5,251,16,'W',1],[18.6,265,4,'W',.77],
 [19.55,274,2,'X',1.22],[21,299,19,'X',.82],[24,405,10,'X',.47]
];
function daylight(t){
 const i=Math.max(1,sunTrack.findIndex(p=>p[0]>=t));
 const a=sunTrack[i-1],b=sunTrack[i],u=(t-a[0])/(b[0]-a[0]),v=easeInOut(u);
 const lerp=(x,y,k=v)=>x+(y-x)*k;
 const az=lerp(a[1],b[1],u),height=lerp(a[2],b[2],u);
 const l=LIGHTS[a[3]],r=LIGHTS[b[3]];
 const light=rig(a[3],az-l.az,height-l.h);
 for(const key of ['SkyTint','Haze','Key','Ambient','Mood']){
  const power=key==='Mood'?1:lerp(a[4],b[4]);
  light[key]=l[key].map((x,j)=>lerp(x,r[key][j])*power);
 }
 // The same HDR panorama rotates continuously with the time slider.
 light.Bearing=.5+106.8/360+az/360;
 return light;
}
function studioLight(city){
 const light=edition.hour===null?rig(city.key,city.sunOffset,city.lift):daylight(edition.hour);
 if(edition.weather!=='clear'){
  const mist=edition.weather==='mist';
  light.Mood=light.Mood.slice();light.Mood[0]*=mist?4.9:3.2;
  light.Mood[2]*=mist?.88:.58;
  light.Key=light.Key.map(x=>x*(mist?.64:.24));
  light.SkyTint=light.SkyTint.map((x,i)=>x*[.81,.93,1.04][i]);
  light.Haze=light.Haze.map((x,i)=>x*(mist?1.08:.68)*[.91,1,1.02][i]);
 }
 return light;
}
const studioVertex=cityGL.replace('void main(){',`
uniform float Seconds, Actor;
void main(){`).replace('gl_Position=clipCamera(P);',`
 float phase=dot(vec2(RowX.w,RowY.w),vec2(.031,.047));
 if(Actor==1.){
  // The local Y axis spans both wings. Travel and banking are world-space.
  float wing=abs(Metric.y);
  float beat=sin(Seconds*10.+phase*7.);
  float arc=phase+Seconds*.31;
  P.xy+=vec2(cos(arc)-cos(phase),sin(arc)-sin(phase))*11.;
  P.z+=1.25*sin(arc*2.)+wing*wing*(beat*.43+.1);
 }else if(Actor==2.){
  float turn=sin(Seconds*1.15+phase)*.009;
  P.z+=.114*sin(1.39*Seconds+phase)+Metric.y*turn;
  P.xy+=vec2(-.12,.074)*sin(.62*Seconds+phase);
  if(m==127)P.xy+=vec2(.07,-.033)*sin(P.z*.6+Seconds*1.44);
 }else if(Actor==3.&&(m==72||m==73||m==75||m==41)){
  float wind=sin(dot(P.xy,vec2(2.1,1.1))+P.z*.77+Seconds*3.1);
  P.xy+=vec2(.072,.031)*wind;
 }
 gl_Position=clipCamera(P);`);
function actorType(index){
 if(index>=512&&index<=516)return 1;
 if(index>=518&&index<=526)return 2;
 if(index===273||index===277||index>=675&&index<=695)return 3;
 return 0;
}
const atmosphereFragment=postFrag
 .replace('uniform sampler2D Swell,Tracks;',`
 uniform float Seconds, Rain;
 uniform sampler2D Swell,Tracks;`)
 .replace('vec2 a=p.xy*(1./92.16);','vec2 a=(p.xy+vec2(.27,-.17)*Seconds)*(1./92.16);')
 .replace('r*a*.421+.157','r*a*.421+.157-vec2(.006,.002)*Seconds')
 .replace('color=vec4(rgb*edge+grain,1.);',`
 if(Rain>.5){
  vec2 q=gl_FragCoord.xy;
  float drops=0.;
  for(int j=0;j<3;j++){
   float f=float(j);
   vec2 uv=vec2(q.x+.126*q.y,q.y+Seconds*(851.+f*280.))/vec2(8.+6.*f,82.+f*59.);
   vec2 cell=floor(uv);
   float seed=hash(cell+137.*f);
   float along=fract(uv.y);
   float dx=abs(fract(uv.x)-.1-seed*.8);
   float line=(1.-smoothstep(.014,.093,dx))*smoothstep(.11,.2,along)*(1.-smoothstep(.2,.56,along));
   drops+=line*step(.71,hash(cell.yx+31.))*smoothstep(0.,1.+f*2.,z);
  }
  rgb=mix(rgb,vec3(.79,.86,.9),min(.34,drops*.15));
 }
 color=vec4(rgb*edge+grain,1.);`);
// Explicit diagnostic shaders keep the physical materials in the beauty pass.
const studyFragment=camGL+`
in vec3 P;
in vec4 Metric;
flat in int m;
uniform highp sampler2DArray Surface;
uniform sampler2D Palette;
uniform float Study;
out vec4 color;
void main(){
 vec3 n=normalize(cross(dFdx(Metric.xyz),dFdy(Metric.xyz)));
 if(dot(n,Eye-P)<0.)n=-n;
 float shade=.36+.58*max(.0,dot(n,normalize(vec3(-.48,-.54,.88))))+.09*n.z;
 vec3 clay=vec3(.96,.865,.718)*shade*mix(.65,1.,Metric.w);
 color=vec4(clay,1.);
 if(Study>1.5){
  vec3 base=texelFetch(Palette,ivec2(m,0),0).rgb;
  vec2 uv=abs(n.z)>.66?P.xy:abs(n.x)>abs(n.y)?P.yz:P.xz;
  float pattern=texture(Surface,vec3(uv/4.,m==2?3.:1.)).g;
  color=vec4(base*(.73+.36*pattern)*(.73+.4*shade),1.);
 }
 if(Study<.5)color=vec4(.025,.065,.08,1.);
}`;
const edgesFragment=`
out vec4 color;
void main(){color=vec4(.94,.803,.528,1.);}`;

// Lazily build real edge pairs from the same element buffers as the triangles.
// Read only when entering the optional technical view. Following frames reuse them.
function edgeDraw(gl,cache,type,count,offset,instances){
 const bytes=type===gl.UNSIGNED_INT?4:2;
 const source=gl.getParameter(gl.ELEMENT_ARRAY_BUFFER_BINDING);
 let edges=cache.get(source);
 if(!edges){
  const length=gl.getBufferParameter(gl.ELEMENT_ARRAY_BUFFER,gl.BUFFER_SIZE)/bytes;
  const A=bytes===4?Uint32Array:Uint16Array;
  const tri=new A(length),lines=new A(length*2);
  gl.getBufferSubData(gl.ELEMENT_ARRAY_BUFFER,0,tri);
  for(let i=0;i<length;i+=3){
   const j=i*2;
   lines[j]=tri[i];lines[j+1]=lines[j+2]=tri[i+1];
   lines[j+3]=lines[j+4]=tri[i+2];lines[j+5]=tri[i];
  }
  edges=gl.createBuffer();cache.set(source,edges);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,edges);
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,lines,gl.STATIC_DRAW);
 }else gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,edges);
 gl.drawElementsInstanced(gl.LINES,count*2,type,offset*2,instances);
 gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,source);
}
function studyPass(renderer,view,lighting){
 const gl=renderer.gl,mode=edition.layer;
 renderer.materialStudy??=compile(gl,cityGL,studyFragment);
 renderer.bind(renderer.drawn);
 renderer.select(view,false,false);
 const s=renderer.materialStudy;
 renderer.setupCommon(s,view,lighting,0);
 s.set('Study',mode==='wire'?0:mode==='clay'?1:2);
 renderer.tris=renderer.drawList(s);
 if(mode==='wire'){
  renderer.edgeProgram??=compile(gl,cityGL,edgesFragment);
  renderer.edgeBuffers??=new Map();
  renderer.edgeProgram.use();renderer.edgeProgram.all(view);
  gl.depthFunc(gl.LEQUAL);
  renderer.drawList(renderer.edgeProgram,renderer.draws,renderer.edgeBuffers);
  gl.depthFunc(gl.LESS);
 }
 presentSize(renderer,view);
 gl.bindFramebuffer(gl.READ_FRAMEBUFFER,renderer.drawn.f);
 gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,null);
 const {w,h}=renderer.drawn;
 gl.blitFramebuffer(0,0,w,h,0,0,w,h,gl.COLOR_BUFFER_BIT,gl.NEAREST);
 gl.bindFramebuffer(gl.FRAMEBUFFER,null);
}
function presentSize(city,view){
 city.view=view;
 const {w,h}=city.drawn;
 if(city.canvas.width!==w)city.canvas.width=w;
 if(city.canvas.height!==h)city.canvas.height=h;
}
function clearEdges(city){
 if(!city?.edgeBuffers)return;
 for(const buffer of city.edgeBuffers.values())city.gl.deleteBuffer(buffer);
 city.edgeBuffers.clear();
}
