const LIGHTS={
 A:{name:'Blackwater',az:238,h:25,sky:0,offset:-16,SkyTint:[.94,1.02,1.084],Haze:[.396,.479,.573],Key:[1.528,1.286,1.07],Ambient:[.295,.313,.349],Mood:[.000136,0,.434,.907]},
 M:{name:'First light',az:97,h:13,sky:0,offset:8,SkyTint:[1.,.943,.88],Haze:[.446,.506,.521],Key:[1.801,1.251,.809],Ambient:[.307,.334,.355],Mood:[.000185,0,.528,.957]},
 E:{name:'High sun',az:268,h:33,sky:1,offset:9,SkyTint:[.84,.961,1.142],Haze:[.291,.422,.551],Key:[1.46,1.29,1.141],Ambient:[.326,.375,.433],Mood:[.000132,0,.421,.861]},
 W:{name:'Golden hour',az:145,h:13,sky:1,offset:-66,SkyTint:[1.58,1.077,.827],Haze:[.61,.464,.392],Key:[1.811,1.136,.599],Ambient:[.345,.306,.292],Mood:[.000161,0,.476,.938]},
 X:{name:'Blue hour',az:243,h:21,sky:0,offset:-49,SkyTint:[.434,.847,1.417],Haze:[.047,.092,.172],Key:[.119,.169,.257],Ambient:[.063,.087,.137],Mood:[.000158,1.,.104,1.195]}
};
function rig(id,angle=0,lift=0){
 const o=LIGHTS[id],a=(o.az+angle)*rad,h=clamp((o.h+lift),1,86)*rad;
 const Sun=[Math.cos(a)*Math.cos(h),Math.sin(a)*Math.cos(h),Math.sin(h)];
 const SR=unit(cross([0,0,1],Sun)),SU=cross(Sun,SR);
 const Bearing=.5+((o.sky?72.3:34.8)-o.offset)/360+a/(2*pi);
 return {Sun,SR,SU,Bearing,SkyTint:o.SkyTint,Haze:o.Haze,Key:o.Key,Ambient:o.Ambient,Mood:o.Mood};
}
class CityRenderer{
 constructor(canvas,metadata){
  this.canvas=canvas;this.meta=metadata;
  this.gl=makeContext(canvas);this.key='A';this.sunOffset=0;this.lift=0;this.cam=null;
  this.shadowKey=null;this.detailKey=null;this.ready=false;
 }
 async setup(){
  const gl=this.gl;
  const tilesets=[["tile","block","fired","rock","soil","oak","road","paving","slate","plaster","cobble","crag","tower","coursed","tiled","paving01","foundation","streets","roman","linen","wool"],["tileHeight","blockHeight","firedHeight","rockHeight","soilHeight","oakHeight","roadHeight","pavingHeight","slateHeight","plasterHeight","cobbleHeight","cragHeight","towerHeight","coursedHeight","tiledHeight","paving01Height","foundationHeight","streetsHeight","romanHeight","linenHeight","woolHeight"],[null,"blockRough","firedRough","rockRough","soilRough","oakRough","roadRough","pavingRough","slateRough","plasterRough","cobbleRough","cragRough","towerRough","coursedRough","tiledRough","paving01Rough",null,"streetsRough","romanRough","linenRough","woolRough"]];
  const [blob,sky0,sky1,swell,tracks,tiles,relief,roughness]=await Promise.all([
   sceneMesh(),loadBitmap('evening_road_01'),loadBitmap('citrus_orchard'),loadBitmap('swell'),loadBitmap('tracks'),
   ...tilesets.map(row=>Promise.all(row.map(tag=>tag?loadBitmap(tag):null)))]);
  if(blob.byteLength!=this.meta.raw)throw Error('The 3D data is incomplete');
  this.components=new Uint8Array(blob);
  this.main=compile(gl,cityGL,cityFrag);
  // RoadCut is only used by the coarse tiles. Opaque foreground geometry
  // can use early depth rejection without executing a discard shader.
  this.moving=compile(gl,cityGL,movingFrag.replace(/if\(RoadCut[^;]+discard;/,''));
  this.preview=compile(gl,camGL+`
   layout(location=0) in vec4 encoded;
   uniform vec3 MinP,Span;
   out vec3 P;
   out vec4 Metric;
   flat out float identity;
   flat out int m;
   void main(){
    P=MinP+encoded.xyz*(Span/65535.);Metric=vec4(0.);
    int id=int(encoded.w+.5);
    m=id&255;identity=float(id>>8)/63.;
    gl_Position=clipCamera(P);
   }`,movingFrag);
  this.post=compile(gl,quadVtx,postFrag);
  this.depth=compile(gl,shadowGL,emptyFrag);
  this.pick=compile(gl,quadVtx,`
   uniform highp sampler2D Depth;uniform vec2 UV;
   out vec4 color;
   void main(){
    float x=texture(Depth,UV).x;
    uint q=uint(round(clamp(x,0.,1.)*16777215.));
    color=vec4(float((q>>16u)&255u),float((q>>8u)&255u),float(q&255u),255.)/255.;
   }`);
  this.single=this.target(1,1);
  this.sky=[sky0,sky1].map(im=>texture2d(gl,im));
  this.swell=texture2d(gl,swell,true);this.tracks=texture2d(gl,tracks);
  this.palette=this.tex(256,1,gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(blob,0,1024));
  this.points=this.tex(259,1,gl.RGBA32F,gl.RGBA,gl.FLOAT,new Float32Array(blob,this.meta.lamps,259*4));
  this.cells=this.tex(144,1536,gl.RGBA16UI,gl.RGBA_INTEGER,gl.UNSIGNED_SHORT,new Uint16Array(blob,this.meta.sectors,144*1536*4));
  this.hmap=new Uint8Array(blob,this.meta.height,this.meta.n*this.meta.n);
  this.heights=this.tex(this.meta.n,this.meta.n,gl.R8,gl.RED,gl.UNSIGNED_BYTE,this.hmap,true);
  let seed=634609;
  this.grain=this.tex(256,256,gl.R8,gl.RED,gl.UNSIGNED_BYTE,Uint8Array.from({length:65536},()=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed>>>24;}),true,true);
  // All diffuse layers are opaque. Retain every colour bit and mip level
  // while dropping the unused alpha channel from the texture array.
  const S=gl.TEXTURE_2D_ARRAY;
  this.texArray=gl.createTexture();gl.bindTexture(S,this.texArray);
  gl.texStorage3D(S,10,gl.RGB8,512,512,tiles.length);
  for(let i=0;i<tiles.length;++i)gl.texSubImage3D(S,0,0,0,i,512,512,1,gl.RGB,gl.UNSIGNED_BYTE,tiles[i]);
  gl.texParameteri(S,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(S,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
  gl.generateMipmap(S);
  const ext=gl.getExtension('EXT_texture_filter_anisotropic');if(ext)gl.texParameterf(S,ext.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(4,gl.getParameter(ext.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
  // The two scalar maps share lossless RG8 storage.
  this.reliefTex=gl.createTexture();gl.bindTexture(S,this.reliefTex);
  gl.texStorage3D(S,10,gl.RG8,512,512,tiles.length);
  const tmp=document.createElement('canvas');tmp.width=tmp.height=512;
  const copy=tmp.getContext('2d',{willReadFrequently:true});
  const interleaved=new Uint8Array(512*512*2);
  const scalar=(image,channel,tone=false)=>{
   if(image){
    copy.drawImage(image,0,0);
    const v=copy.getImageData(0,0,512,512).data;
    for(let i=0,j=channel;i<v.length;i+=4,j+=2)interleaved[j]=tone?(.27*v[i]+.62*v[i+1]+.11*v[i+2]):v[i];
   }else for(let j=channel;j<interleaved.length;j+=2)interleaved[j]=219;
  };
  for(let i=0;i<tiles.length;i++){
   // A uniformly white block displacement carries no relief. The natural
   // mortar contrast of that stone is a better sub-pixel normal source.
   scalar(i===12?tiles[i]:relief[i],0,i===12);scalar(roughness[i],1);
   gl.texSubImage3D(S,0,0,0,i,512,512,1,gl.RG,gl.UNSIGNED_BYTE,interleaved);
  }
  tmp.width=tmp.height=0;
  gl.texParameteri(S,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(S,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
  gl.generateMipmap(S);
  if(ext)gl.texParameterf(S,ext.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(4,gl.getParameter(ext.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
  const primary=packSmall(gl,blob,this.meta.draw,false);
  const {vbo,ibo}=primary;
  this.indexBuffer=ibo;
  this.draws=[];this.resident=[];
  this.foreground=[];let packed=0;
  const [rocksAt,rockBytes,rockIndices]=this.meta.normalStream;
  const normalBuffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,normalBuffer);
  gl.bufferData(gl.ARRAY_BUFFER,this.components.subarray(rocksAt,rocksAt+rockBytes),gl.STATIC_DRAW);
  const dyn=gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER,dyn);gl.bufferData(gl.ARRAY_BUFFER,48*this.meta.draw.reduce((n,o)=>n+o[4],1),gl.DYNAMIC_DRAW);
  this.dyn=dyn;this.slab=new Float32Array(12*this.meta.draw.reduce((n,o)=>n+o[4],1));let base=0;
  for(const [vo,nv,io,mo,ni,low,mid,high,mn,delta,near,far,cat,quick,reach] of this.meta.draw){
   const type=nv>=65536?gl.UNSIGNED_INT:gl.UNSIGNED_SHORT;
   const mat=new Float32Array(blob,mo,12*ni);
   const cen=add(mn,mul(delta,.5)),radius=len(delta)*.5;
   const metric=new Float32Array(ni*4);
   for(let i=0;i<ni;i++){
    let k=i*12,scale=0;
    for(let j=0;j<3;j++){
     const q=k+j*4;
     metric[4*i+j]=mat[q+3]+mat[q]*cen[0]+mat[q+1]*cen[1]+mat[q+2]*cen[2];
     scale=Math.max(scale,mat[q]*mat[q]+mat[q+1]*mat[q+1]+mat[q+2]*mat[q+2]);
    }
    metric[4*i+3]=Math.sqrt(scale)*radius;
   }
   const normals=rockIndices[this.draws.length];
   function record(buffer,offset,piece){
    const vao=gl.createVertexArray();gl.bindVertexArray(vao);
    gl.bindBuffer(gl.ARRAY_BUFFER,piece?.v||vbo);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,piece?.f||ibo);
    gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,4,gl.UNSIGNED_SHORT,false,8,piece?0:primary.vo.get(vo)||0);
    if(normals!==undefined){
     gl.bindBuffer(gl.ARRAY_BUFFER,piece?.profile||normalBuffer);gl.enableVertexAttribArray(4);
     gl.vertexAttribPointer(4,3,gl.BYTE,true,4,piece?0:normals);
    }
    gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
    for(let j=1;j<4;j++){
     gl.enableVertexAttribArray(j);gl.vertexAttribPointer(j,4,gl.FLOAT,false,48,offset+(j-1)*16);gl.vertexAttribDivisor(j,1);
    }
    gl.bindVertexArray(null);return vao;
   }
   const stage=record(dyn,base*4);
   const sections=nv<65536||[382,517].includes(this.draws.length)?partition(blob,this.meta.draw[this.draws.length]):null;
   const source=this.meta.draw[this.draws.length],offset=base*4;
   // Keep shared street geometry hot. Page large district meshes back into
   // GPU memory from the survey buffer only when a real pass needs them.
   const load=nv<65536?null:()=>{
    gl.bindVertexArray(null);
    const parts=compactMesh(gl,blob,source,normals===undefined?undefined:rocksAt+normals);
    for(const part of parts)part.vao=record(dyn,offset,part);
    return parts;
   };
   const pieces=load&&cat===10&&high<150000?load():null;
   this.draws.push({load:pieces?null:load,pieces,sections,mn,delta,io:primary.io.get(io)||0,type,ni,low,mid,high,near,far,cat,quick,reach,metric,mat,stage,base,number:this.draws.length});
   // Keep a separate compact set of instance offsets for the small
   // groups close enough to read while moving through the streets.
   const house=cat===1&&near===193;
   const landscape=cat===9&&this.draws.length-1>=551;
   const number=this.draws.length-1;
   const dock=number===517||number===382;
   const ship=number>=518&&number<=526;
   if(dock||ship||landscape||house||cat===4||cat===13||cat===10&&high<150000){
    const row=this.draws[this.draws.length-1];
    this.foreground.push({...row,load:null,pieces:dock?null:pieces?.map(part=>({...part,vao:record(dyn,packed*4,part)})),base:packed,stage:record(dyn,packed*4),
     dock,ship,cutoff:dock?360:ship?456:cat===4?51:cat===13?44:house?47:35});
    packed+=ni*12;
   }
   base+=ni*12;
  }
  // Every level of a single tree or limestone outcrop has the same transform.
  // Share a conservative bound, so only one level passes the distance tests.
  for(const group of this.meta.levels||[]){
   const items=group.map(i=>this.draws[i]);
   const high=items[items.length-1],bounds=high.metric;
   for(const it of items){
    if(it===high)continue;
    const q=it.metric;
    for(let j=0;j<bounds.length;j+=4){
     const dx=bounds[j]-q[j],dy=bounds[j+1]-q[j+1],dz=bounds[j+2]-q[j+2];
     bounds[j+3]=Math.max(bounds[j+3],q[j+3]+Math.sqrt(dx*dx+dy*dy+dz*dz));
    }
    it.metric=bounds;
   }
  }
  this.total=base;
  this.shortSlab=this.slab.subarray(0,packed);
  this.blocks=[];
  if(this.meta.sprint){
   const preview=packSmall(gl,blob,this.meta.sprint,true);
   const {vbo:v,ibo:f}=preview;
   for(const [vo,nv,io,count,mn,span,limit] of this.meta.sprint){
    const vao=gl.createVertexArray();gl.bindVertexArray(vao);
    gl.bindBuffer(gl.ARRAY_BUFFER,v);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,f);
    gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,4,gl.UNSIGNED_SHORT,false,8,preview.vo.get(vo)||0);
    gl.bindVertexArray(null);
    const pieces=compactMesh(gl,blob,[vo,nv,io,0,1,0,0,count]);
    if(pieces)for(const part of pieces){
     part.vao=gl.createVertexArray();gl.bindVertexArray(part.vao);
     gl.bindBuffer(gl.ARRAY_BUFFER,part.v);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,part.f);
     gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,4,gl.UNSIGNED_SHORT,false,8,0);
    }
    const c=add(mn,mul(span,.5)),radius=len(span)*.5;
    this.blocks.push({pieces,vao,count,mn,span,c,radius,limit,offset:preview.io.get(io)||0,type:nv>=65536?gl.UNSIGNED_INT:gl.UNSIGNED_SHORT});
   }
   gl.bindVertexArray(null);
  }
  this.stillGroups=this.draws.filter(it=>!actorType(it.number));
  this.motionGroups=this.draws.filter(it=>actorType(it.number));
  this.size=Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE),4096);
  this.nearSize=Math.min(this.size,window.innerWidth>730?3072:2048);
  this.blockerRead=gl.createSampler();
  for(const a of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.samplerParameteri(this.blockerRead,a,gl.NEAREST);
  for(const a of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.samplerParameteri(this.blockerRead,a,gl.CLAMP_TO_EDGE);
  gl.samplerParameteri(this.blockerRead,gl.TEXTURE_COMPARE_MODE,gl.NONE);
  this.middleSize=Math.min(this.size,window.innerWidth>730?2560:1536);
  this.intermediate=this.target(this.middleSize,this.middleSize,true);
  this.wide=this.target(this.size,this.size,true);this.close=this.target(this.nearSize,this.nearSize,true);
  this.roof=this.target(Math.min(this.size,3072),Math.min(this.size,3072),true);
  gl.bindTexture(gl.TEXTURE_2D,this.roof.depth);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.NONE);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
  this.ambientBuilt=false;this.ready=true;
 }
 tex(w,h,fmt,base,type,input=null,linear=false,repeat=false){
  const g=this.gl,t=g.createTexture(),T=g.TEXTURE_2D;
  g.bindTexture(T,t);g.texImage2D(T,0,fmt,w,h,0,base,type,input);
  for(const flag of [g.TEXTURE_MIN_FILTER,g.TEXTURE_MAG_FILTER])g.texParameteri(T,flag,linear?g.LINEAR:g.NEAREST);
  for(const flag of [g.TEXTURE_WRAP_S,g.TEXTURE_WRAP_T])g.texParameteri(T,flag,repeat?g.REPEAT:g.CLAMP_TO_EDGE);return t;
 }
 target(w,h,shadow=false){
  const g=this.gl,f=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,f);
  const depth=this.tex(w,h,g.DEPTH_COMPONENT24,g.DEPTH_COMPONENT,g.UNSIGNED_INT,null,shadow);
  g.framebufferTexture2D(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.TEXTURE_2D,depth,0);
  let rgb=null;
  if(shadow){
   g.texParameteri(g.TEXTURE_2D,g.TEXTURE_COMPARE_MODE,g.COMPARE_REF_TO_TEXTURE);
   g.texParameteri(g.TEXTURE_2D,g.TEXTURE_COMPARE_FUNC,g.LEQUAL);
   g.drawBuffers([g.NONE]);g.readBuffer(g.NONE);
  }else{
   rgb=this.tex(w,h,g.RGBA8,g.RGBA,g.UNSIGNED_BYTE,null,true);
   g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,rgb,0);
  }
  if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error('The graphics device ran out of render targets');
  g.bindFramebuffer(g.FRAMEBUFFER,null);return {w,h,f,depth,rgb};
 }
 destroy(t){if(!t)return;const g=this.gl;g.deleteFramebuffer(t.f);g.deleteTexture(t.depth);if(t.rgb)g.deleteTexture(t.rgb)}
 fit(boost){
  const size=canvasSize(this.canvas,boost?5.91e6:1.06e6,boost?2.:1.);
  const {w,h}=size;
  const bank=boost?'largeTarget':'smallTarget';
  if(!this[bank]||this[bank].w!=w||this[bank].h!=h){
   this.destroy(this[bank]);this[bank]=this.target(w,h);
  }
  if(!this.mirror||boost&&(this.mirror.w!==Math.max(1,Math.round(w*.6))||this.mirror.h!==Math.max(1,Math.round(h*.6)))){
   this.destroy(this.mirror);this.mirror=this.target(Math.max(1,Math.round(w*.6)),Math.max(1,Math.round(h*.6)));
  }
  this.drawn=this[bank];
  return size;
 }
 height(x,y){
  const [x0,y0,L]=this.meta.bounds,n=this.meta.n;
  const px=(x-x0)*(n-1)/L,py=(y-y0)*(n-1)/L;
  let i=Math.floor(px),j=Math.floor(py);
  if(i<0||j<0||i>=n-1||j>=n-1||!this.hmap)return 0;
  const a=px-i,b=py-j,k=i+n*j,T=this.hmap;
  return Math.max(0,(T[k]*(1-a)+a*T[k+1])*(1-b)+(T[k+n]*(1-a)+a*T[k+n+1])*b-36);
 }
 setCam(cam){this.cam=cam;this.detailKey=null}
 changeSun(k,az=0,lift=0){
  if(this.key===k&&this.sunOffset===az&&this.lift===lift)return;
  this.key=k;this.sunOffset=az;this.lift=lift;this.lastLighting=null;this.detailKey=null;this.shadowKey=null;this.draftKey=null}
 bind(t){
  const g=this.gl;g.bindFramebuffer(g.FRAMEBUFFER,t.f);g.viewport(0,0,t.w,t.h);
  g.clearColor(0.,0.,0.,0.);g.clearDepth(1);
  g.depthMask(true);g.enable(g.DEPTH_TEST);g.disable(g.BLEND);g.disable(g.CULL_FACE);
  g.clear(t.rgb?g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT:g.DEPTH_BUFFER_BIT);
 }
 select(view,lowQuality,shadow,center,sun){
  this.quick=lowQuality;
  this.planes=shadow?null:cameraPlanes(view);
  const {Fwd:F,Right:R,Up:U,Eye:E,Fr,Shift}=view,t=this.slab;
  // The original distance thresholds are a floor. Magnifying a landmark
  // now brings in finer layers as its projected pixel footprint grows.
  const zoom=shadow||lowQuality?1:clamp(.19/Fr[1],1,2.5);
  const limit0=Math.sqrt(Fr[0]*Fr[0]+1),limit1=Math.sqrt(Fr[1]*Fr[1]+1);
  for(const item of this.draws){
   const {ni,metric,base,mat,near,far,cat}=item;
   if((cat===8&&!lowQuality)||(cat===9&&lowQuality)||(lowQuality&&(cat===4||cat===10||cat===6||cat===7||cat===12||!item.quick))){item.a0=0;continue}
   let a0=0,a1=0,a2=0;
   const visibility=cat===14?52:cat===13?528:cat===10?148:cat===4?(lowQuality?0:105):(cat===3?(lowQuality?1750:5718):((cat===2||cat===11||cat===12)?(lowQuality?1620:3730):16800));
   const categories=item.list||(item.list=new Uint8Array(ni));
   categories.fill(0);
   for(let i=0;i<ni;i++){
    const j=i*4,ox=metric[j],oy=metric[j+1],oz=metric[j+2],r=metric[j+3];
    const x=ox-E[0],y=oy-E[1],z=oz-E[2];
    let dist;
    if(this.mirrorClip&&Math.hypot(x,y)>r+138.)continue;
    if(cat===11||cat===12){
     const fine=!(lowQuality||shadow&&center[3]>700)&&Math.sqrt(x*x+y*y+z*z)-r<Math.min(1970.,211.+r*87.);
     if((cat===12)!==fine)continue;
    }
    if(lowQuality&&(cat===5||cat===2||cat===3||cat===11)){
     const far2=x*x+y*y+z*z;
     if(r<9.2&&far2>1960000||r<8.2&&far2>774400&&(i%4)!==0||far2>201601&&r<8.2&&(i%3)!==0||r<3.8&&far2>170569)continue;
    }
    if(cat===10&&x*x+y*y+z*z>23000.)continue;
    if(cat===14&&(shadow||x*x+y*y+z*z>2916.))continue;
    if(cat===13&&shadow&&center[3]>550.)continue;
    if(cat>=5&&cat<=7){
     const out=Math.sqrt(x*x+y*y+z*z)-r;
     const proj=r/Math.max(.1,out*Fr[1]);
     const ridge=ox>-295&&ox<145&&oy>-150&&oy<160;
     const cypress=item.reach===618;
     const nearCanopy=cypress?out<49||out<125&&proj>.165:out<67||out<238&&proj>.105||ridge&&out<331&&proj>.083;
     const normalCanopy=out<item.reach||out<1480&&proj>.0203||ridge&&out<1760&&proj>.0094;
     const change=lowQuality||shadow&&center[3]>700?5:(nearCanopy?7:normalCanopy?6:5);
     if(cat!==change)continue;
    }
    if(shadow){
     // Test the caster in the sun's own coordinate system. At dawn a high
     // wall hundreds of meters away can still cover the court in shadow.
     const rx=ox-center[0],ry=oy-center[1],rz=oz-center[2],tolerance=center[3]*1.006+r;
     const u=sun.SR,v=sun.SU;
     if(Math.abs(rx*u[0]+ry*u[1]+rz*u[2])>tolerance||Math.abs(rx*v[0]+ry*v[1]+rz*v[2])>tolerance)continue;
     if(cat===4&&(center[3]>322||x*x+y*y+z*z>185*185))continue;
     dist=cat===4&&center[3]<65.?Math.sqrt(x*x+y*y+z*z):center[3]>720?844:clamp(center[3]*.925,55,277);
    }else{
     const p=x*F[0]+y*F[1]+z*F[2];
     if(p < -r||p-r>visibility)continue;
     if(Math.abs(x*R[0]+y*R[1]+z*R[2])>p*Fr[0]+r*limit0)continue;
     if(Math.abs(x*U[0]+y*U[1]+z*U[2]-p*Fr[1]*Shift)>p*Fr[1]+r*(limit1+Math.abs(Shift)))continue;
     dist=Math.max(0,Math.sqrt(x*x+y*y+z*z)-r);
     if(dist>visibility||r<dist*(lowQuality?.00238:.00067))continue;
    }

    let stage=1;
    if(!lowQuality&&dist<near*zoom){stage=3;a2++;a1++}
    else if(dist<(lowQuality?near*.59:far*zoom)){stage=2;a1++}
    categories[i]=stage;a0++;
   }
   item.a0=a0;item.a1=a1;item.a2=a2;
   let k0=a1*12+base,k1=a2*12+base,k2=base;
   for(let i=0;i<ni;i++){
    let group=categories[i];if(!group)continue;
    let k;
    if(group===1){k=k0;k0+=12}else if(group===2){k=k1;k1+=12}else{k=k2;k2+=12}
    for(let p=0;p<12;p++)t[k+p]=mat[i*12+p];
   }
  }
  const g=this.gl;
  g.bindBuffer(g.ARRAY_BUFFER,this.dyn);
  // Prevent a previous pass from stalling the CPU on the same instancing buffer.
  g.bufferData(g.ARRAY_BUFFER,this.slab,g.STREAM_DRAW);
 }
 closeStreet(view){
  const {Fwd:F,Right:R,Up:U,Eye:E,Fr,Shift}=view,t=this.shortSlab;
  const fx=Math.sqrt(1+Fr[0]*Fr[0]),fy=Math.sqrt(1+Fr[1]*Fr[1])+Math.abs(Shift);
  this.quick=false;this.planes=cameraPlanes(view);
  for(const item of this.foreground){
   const {ni,metric,base,mat,cat,cutoff}=item;
   if(item.dock){
    const active=E[1]<176&&E[2]<86&&E[0]>-1830;
    item.a0=item.a1=item.a2=active?1:0;
    if(active)t.set(mat,base);
    continue;
   }
   if(cat===9){
    const cell=item.number-551;
    const x=-3220+Math.floor(cell/3)*1024+512,y=-640+(cell%3)*1024+512;
    item.a0=item.a1=item.a2=0;
    if(this.feetGround&&Math.abs(x-E[0])<684&&Math.abs(y-E[1])<684){
     item.a0=item.a1=item.a2=1;
     t.set(mat,base);
    }
    continue;
   }
   const levels=item.list||(item.list=new Uint8Array(ni));
   let a0=0,a1=0,a2=0;levels.fill(0);
   for(let i=0;i<ni;i++){
    const j=i*4,x=metric[j]-E[0],y=metric[j+1]-E[1],z=metric[j+2]-E[2],r=metric[j+3];
    const d2=x*x+y*y+z*z;
    if(d2>(r+cutoff)*(r+cutoff))continue;
    const p=x*F[0]+y*F[1]+z*F[2];
    if(p< -r||Math.abs(x*R[0]+y*R[1]+z*R[2])>p*Fr[0]+r*fx||
       Math.abs(x*U[0]+y*U[1]+z*U[2]-p*Fr[1]*Shift)>p*Fr[1]+r*fy)continue;
    if(this.occlusion&&this.occlusion.hidden(metric[j],metric[j+1],metric[j+2],r,r,r))continue;
    const distance=Math.sqrt(d2)-r;
    const level=item.ship?(distance<317?3:2):cat===13?3:cat===1?(distance<21?3:2):cat===10?(distance<8?3:2):distance<9?3:distance<21?2:1;
    levels[i]=level;a0++;if(level>1)a1++;if(level>2)a2++;
   }
   item.a0=a0;item.a1=a1;item.a2=a2;
   if(!a0)continue;
   let k0=a1*12+base,k1=a2*12+base,k2=base;
   for(let i=0;i<ni;i++){
    let k,level=levels[i];if(!level)continue;
    if(level===3){k=k2;k2+=12}else if(level===2){k=k1;k1+=12}else{k=k0;k0+=12}
    for(let j=0;j<12;j++)t[k+j]=mat[i*12+j];
   }
  }
  const g=this.gl;g.bindBuffer(g.ARRAY_BUFFER,this.dyn);
  g.bufferData(g.ARRAY_BUFFER,t,g.STREAM_DRAW);
 }
 drawTiles(shader,view,walking){
  const g=this.gl,{Fwd:F,Right:R,Up:U,Eye:E,Fr,Shift}=view;
  const kx=Math.sqrt(1+Fr[0]*Fr[0]),ky=Math.sqrt(1+Fr[1]*Fr[1])+.41*Math.abs(Shift);
  let n=0,total=0;const planes=cameraPlanes(view);
  for(const t of this.blocks){
   const r=t.radius,d=sub(t.c,E),p=dot(d,F);
   // The 261 m blocks contain the old reduced crowds for aerial views.
   if(walking&&t.limit===261||t.limit&&p>t.limit+r)continue;
   if(p< -r||Math.abs(dot(d,R))>p*Fr[0]+r*kx||Math.abs(dot(d,U)-p*Fr[1]*Shift)>p*Fr[1]+r*ky)continue;
   if(outside(planes,...t.c,t.span[0]*.5,t.span[1]*.5,t.span[2]*.5))continue;
   shader.set('MinP',t.mn);shader.set('Span',t.span);
   if(t.pieces){
    for(const p of t.pieces){g.bindVertexArray(p.vao);g.drawElements(g.TRIANGLES,p.end-p.first,g.UNSIGNED_SHORT,0)}
   }else{g.bindVertexArray(t.vao);g.drawElements(g.TRIANGLES,t.count,t.type,t.offset)}
   n+=t.count;total++;
  }
  g.bindVertexArray(null);this.visibleCells=total;return n/3;
 }
 trim(now=performance.now()){
  const gl=this.gl;
  this.resident=this.resident.filter(item=>{
   if(now-item.used<20000)return true;
   for(const p of item.pieces){
    gl.deleteVertexArray(p.vao);gl.deleteBuffer(p.v);gl.deleteBuffer(p.f);
    if(p.profile)gl.deleteBuffer(p.profile);
   }
   item.pieces=null;
   return false;
  });
 }
 drawList(shader,list=this.draws,edges=null){
  const gl=this.gl;
  let n=0;
  for(const item of list){
   const {stage,io,type,a0,a1,a2,low,mid,high,mn,delta}=item;
   if(!a0)continue;
   shader.set('MinP',mn);shader.set('Span',delta);

   if(shader===this.actors)shader.set('Actor',actorType(item.number));
   if(item.load){
    if(!item.pieces){item.pieces=item.load();this.resident.push(item)}
    item.used=performance.now();
   }
   if(item.pieces){n+=drawCompact(gl,item,this.quick,edges);continue}
   gl.bindVertexArray(stage);
   if(this.quick){
    if(item.quick)gl.drawElementsInstanced(gl.TRIANGLES,item.quick,type,io,a0);
    n+=item.quick*a0;continue;
   }
   const step=type===gl.UNSIGNED_INT?4:2;
   if(edges){
    if(low)edgeDraw(gl,edges,type,low,io,a0);
    if(a1&&mid>low)edgeDraw(gl,edges,type,mid-low,io+low*step,a1);
    if(a2&&high>mid)edgeDraw(gl,edges,type,high-mid,io+mid*step,a2);
    continue;
   }
   if(item.sections&&this.planes&&(!this.draft||item.dock)){
    n+=item.dock&&this.occlusion?drawPier(this,item,this.occlusion):drawSections(gl,item,this.planes,step,this.occlusion);continue;
   }
   if(low)gl.drawElementsInstanced(gl.TRIANGLES,low,type,io,a0);
   if(a1&&mid>low)gl.drawElementsInstanced(gl.TRIANGLES,mid-low,type,io+low*step,a1);
   if(a2&&high>mid)gl.drawElementsInstanced(gl.TRIANGLES,high-mid,type,io+mid*step,a2);
   n+=low*a0+(mid-low)*a1+(high-mid)*a2;
  }
  gl.bindVertexArray(null);
  return n/3;
 }
 shadow(view,rig,pass,target,coarse=false){
  const gl=this.gl;this.bind(target);
  const s=this.depth;s.use();s.all(rig);s.set('Pass',pass);
  gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(pass[3]>700?1.06:pass[3]>112?.78:.723,1.42);
  this.select(view,coarse,true,pass,rig);this.drawList(s);gl.disable(gl.POLYGON_OFFSET_FILL);
 }
 setupCommon(s,view,rig,simple){
  const g=this.gl;
  s.use();s.all(view);s.all(rig);s.set('Simple',simple);s.set('ShadowTexel',1/this.size);
  s.tex('Grain',0,this.grain);
  if(s===this.main||s===this.actors){
   g.bindSampler(7,this.blockerRead);s.tex('Blockers',7,this.close.depth);s.tex('SunMiddle',8,this.intermediate.depth);s.tex('SurfaceData',9,this.reliefTex,g.TEXTURE_2D_ARRAY);
   s.tex('Lapping',6,this.grain);s.set('LocalWater',0);
  }else g.bindSampler(7,null);
  s.tex('Environment',1,this.sky[edition.hour===null?LIGHTS[this.key].sky:0]);
  s.tex('SunWide',2,this.wide.depth);s.tex('SunClose',3,this.close.depth);
  s.tex('Surface',4,this.texArray,g.TEXTURE_2D_ARRAY);s.tex('Palette',5,this.palette);
  s.tex('Elevations',11,this.roof.depth);s.tex('LightPoints',12,this.points);s.tex('LightCells',13,this.cells);
 }
 draw(draft=false){
  // Synchronous path for still exports, focus tools and direct rendering.
  const job=this.render(draft);
  while(!job.next().done){}
 }
 *render(draft=false){

  if(!this.ready||!this.cam||this.gl.isContextLost())return;
  const {w,h}=this.fit(!draft),cam=this.cam,aspect=w/h;
  const a=basis(cam.yaw,cam.pitch);
  const eye=sub(cam.focus,mul(a.f,cam.range));
  const tan=Math.tan(cam.fov*rad*.5),shift=(cam.shift||0)*2*aspect;
  const view={Fwd:a.f,Up:a.u,Right:a.r,Eye:eye,Fr:[tan*aspect,tan],Shift:shift,Planes:[Math.max(.073,Math.min(1.55,cam.range*.00141,Math.max(.088,(eye[2]-this.height(eye[0],eye[1]))*.026))),31000.]};
  this.draft=!!draft;
  if(dragon.scene)stopWings();
  this.playback=null;
  const lighting=studioLight(this);
  if(!draft&&edition.layer!=='lit'){studyPass(this,view,lighting);return}
  const moving=!draft&&edition.live&&edition.layer==='lit';
  if(!moving&&this.cleanScene){this.destroy(this.cleanScene);this.cleanScene=null}
  if(moving){
   this.actors??=compile(this.gl,studioVertex,cityFrag);
   if(this.cleanScene?.w!==w||this.cleanScene?.h!==h){
    this.destroy(this.cleanScene);this.cleanScene=this.target(w,h);
   }
  }
  const wide=[-740,487,45,1535],step=cam.range<105?7.:35.;
  if(!this.ambientBuilt){
   this.shadow(view,{Sun:[0.,0.,1.],SU:[0.,1.,0.],SR:[1.,0.,0.]},[-740,487,0,1184],this.roof);
   this.ambientBuilt=true;
  }
  const ground=eye[2]-this.height(...eye);
  const start=(ground<13.8||cam.range<142.)&&cam.range<492;
  const pivot=start?add(eye,mul(a.f,Math.min(cam.range*.55,27.))):cam.focus;
  // Three shadow scales share the sun orientation. The inner one resolves
  // carved balusters and hands, the next handles a whole street or headland.
  const half=start?clamp(Math.round(cam.range*.53),23,59):Math.round(clamp(cam.range*.286,68,369));
  const maritime=start&&eye[2]<15;
  const look=start?add(eye,mul(a.f,maritime?317:146)):cam.focus;
  const span=start?(maritime?287:197):Math.round(clamp(cam.range*.711,173,733));
  const section=[Math.round(look[0]/42)*42,Math.round(look[1]/42)*42,Math.round(look[2]/24)*24,span];
  const c=[Math.round(pivot[0]/step)*step,Math.round(pivot[1]/step)*step,Math.round(pivot[2]/step)*step,half];
  const detail=cam.range<2421.;
  lighting.Wide=wide;lighting.Close=c;lighting.Middle=section;
  const cache=[this.key,this.sunOffset,this.lift,edition.hour].join('/');
  if(this.shadowKey!==cache&&(!draft||this.draftKey!==cache)){
   this.shadow(view,lighting,wide,this.wide,draft);
   this.draftKey=cache;this.shadowKey=draft?null:cache;
   if(!draft)yield;
  }
  const district=cache+'/'+section.join('/');
  if(!draft&&detail&&district!==this.districtKey){this.shadow(view,lighting,section,this.intermediate);this.districtKey=district;this.keepMiddle=section;yield}
  const local=cache+'/'+c.join('/');
  if(!draft&&detail&&local!==this.detailKey){this.shadow(view,lighting,c,this.close);this.detailKey=local;this.keepClose=c;yield}
  if(!draft&&detail){this.lastLighting=cache;this.keepClose=c;this.keepMiddle=section}
  const rush=draft&&this.blocks.length>0;
  const gl=this.gl,s=rush?this.preview:draft?this.moving:this.main;
  const flip=v=>[v[0],v[1],-v[2]];
  const poolDistance=len(sub(eye,[-102.5914,13.9624,65.910]));
  const pool=!draft&&eye[2]>65.915&&poolDistance<75.&&dot(a.f,sub([-102.5914,13.9624,65.91],eye))>-6.2;
  const reflections=pool||eye[2]>0&&a.f[2]<tan*1.37&&eye[2]<1690;
  const reflect=()=>{
   const reversed={...view,Eye:flip(view.Eye),Fwd:flip(view.Fwd),Right:flip(view.Right),Up:flip(view.Up)};
   if(pool)reversed.Eye[2]+=2*65.91;
   this.bind(this.mirror);this.setupCommon(s,reversed,lighting,2);
   s.set('Reflect',pool?2:1);s.set('Detail',detail?.5:0);this.mirrorClip=pool;
   this.select(reversed,true,false);
   if(pool)this.quick=false;
   this.drawList(s);this.mirrorClip=false;
  }
  if(pool)reflect();
  this.bind(moving?this.cleanScene:this.drawn);this.setupCommon(s,view,lighting,draft?1:0);
  if(pool){
   s.tex('Lapping',6,this.mirror.rgb);s.set('LocalWater',1);s.set('ImageStep',[1/w,1/h]);
  }
  s.set('Reflect',0);s.set('Detail',this.detailKey===local&&detail?1:0);
  if(rush){
   const walking=cam.range<=24&&ground<46;
   this.feetGround=walking&&eye[0]>-2590&&eye[0]<88&&eye[1]>-200&&eye[1]<1260;
   const sunOK=this.lastLighting===cache&&walking;
   // Reproject cached, stationary world-space shadow maps while walking.
   // Fading near either border avoids dragging a cutoff across the ground.
   const prepare=prog=>{
    prog.set('NearStreet',walking?1:0);
    prog.set('RoadCut',this.feetGround&&prog===this.preview?1:0);
    prog.set('ReuseShadows',sunOK?1:0);
    if(sunOK){
     prog.set('Close',this.keepClose);prog.set('Middle',this.keepMiddle);
    }
    prog.tex('SunMiddle',8,this.intermediate.depth);
   };
   prepare(s);this.tris=this.drawTiles(s,view,walking);
   if(walking){
    if(eye[1]<176&&eye[2]<86&&eye[0]>-1830)this.occlusion=readDepthGrid(this,view);
    const near=this.moving;
    this.setupCommon(near,view,lighting,1);prepare(near);
    this.closeStreet(view);
    gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(-.55,-1.7);
    this.tris+=this.drawList(near,this.foreground);
    gl.disable(gl.POLYGON_OFFSET_FILL);this.occlusion=null;
   }
  }
  else{
   this.select(view,draft,false);this.tris=this.drawList(s,moving?this.stillGroups:this.draws);
   this.occlusion=null;
  }
  let seaMirror=reflections&&!draft&&!pool;
  if(seaMirror){
   yield;
   if(!moving&&ground<100&&eye[2]<170)seaMirror=readDepthGrid(this,view).sea;
   if(seaMirror)reflect();
  }
  if(!draft)this.trim();
  presentSize(this,view);
  if(moving&&seaMirror)this.select(view,false,false);
  const state={w,h,view,lighting,draft,seaMirror,moving,pool,detail};
  if(moving||!draft&&edition.weather==='rain')this.playback=state;
  this.present(state);
  if(this.playback)queueAtmosphere();
  if(!this.checked){
   const error=gl.getError();
   if(error!==gl.NO_ERROR)throw Error('WebGL error '+error);
   this.checked=true;
  }
 }
 present(state,restore=false){
  const {w,h,view,lighting,draft,seaMirror,moving,pool,detail}=state;
  const gl=this.gl,seconds=performance.now()*.001%3600;
  if(moving){
   // Copy the cached static colour and depth. Only moving meshes and the
   // sea/sky composite need drawing while the observer is standing still.
   gl.bindFramebuffer(gl.READ_FRAMEBUFFER,this.cleanScene.f);
   gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,this.drawn.f);
   gl.blitFramebuffer(0,0,w,h,0,0,w,h,gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT,gl.NEAREST);
   gl.bindFramebuffer(gl.FRAMEBUFFER,this.drawn.f);gl.viewport(0,0,w,h);
   gl.enable(gl.DEPTH_TEST);gl.depthMask(true);
   const a=this.actors;this.setupCommon(a,view,lighting,0);
   a.set('Reflect',0);a.set('Detail',detail?1:0);a.set('Seconds',seconds);
   this.drawList(a,this.motionGroups);
  }
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,w,h);
  gl.disable(gl.DEPTH_TEST);
  const atmosphere=moving||edition.weather==='rain';
  if(atmosphere)this.wetPost??=compile(gl,quadVtx,atmosphereFragment);
  const post=atmosphere?this.wetPost:this.post;this.setupCommon(post,view,lighting,draft?2:0);post.set('SeaMirror',seaMirror?1:0);
  if(atmosphere){
   post.set('Seconds',seconds);post.set('Rain',edition.weather==='rain'?1:0);
  }
  post.set('Pixel',[1/w,1/h]);
  post.tex('SceneBuffer',6,this.drawn.rgb);post.tex('Depth',7,this.drawn.depth);
  post.tex('Reflected',8,this.mirror.rgb);post.tex('RefDepth',9,this.mirror.depth);
  post.tex('Heights',10,this.heights);post.tex('Swell',14,this.swell);post.tex('Tracks',15,this.tracks);
  gl.drawArrays(gl.TRIANGLES,0,3);
  if(!restore&&dragon.enabled)compositeWings(this,state);
 }
 focusAt(u,v){
  const {Eye:eye,Fwd,Right,Up,Shift,Fr}=this.view;
  const dir=add(Fwd,add(mul(Right,(u*2-1)*Fr[0]),mul(Up,(1-v*2+Shift)*Fr[1])));
  const g=this.gl,s=this.pick;
  this.bind(this.single);g.disable(g.DITHER);g.disable(g.DEPTH_TEST);s.use();s.tex('Depth',0,this.drawn.depth);s.set('UV',[u,1-v]);
  g.drawArrays(g.TRIANGLES,0,3);
  const hit=new Uint8Array(4);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,hit);
  g.bindFramebuffer(g.FRAMEBUFFER,null);g.enable(g.DITHER);
  const dp=(hit[0]*65536+hit[1]*256+hit[2])/16777215;
  const [near,far]=this.view.Planes;
  const z=near/(1.-dp*(1.-near/far));
  const t=dir[2]<-.0002&&eye[2]>0?-eye[2]/dir[2]:1e9;
  const best=Math.min(t,z);
  if(best>.1&&best<9000)return add(eye,mul(dir,best));
  let d=0.,l=.6;
  for(let i=0;i<1600;++i){
   d+=l;const p=add(eye,mul(dir,d));
   if(p[2]<=this.height(...p)+3)return p;
   l=clamp((p[2]-this.height(...p))*.12,.64,17.);
   if(d>4400)break;
  }
  return null;
 }
}
