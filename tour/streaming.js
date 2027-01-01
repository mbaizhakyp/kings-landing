// Keep the offline bundle on the original single-file path. For HTTP the
// overview is available first, followed by shared data and nearby districts.
async function streamCity(){
 const tag=$('bin-mesh');
 if(tag.type!=='application/json')return decompress('mesh');
 const chunks=JSON.parse(tag.textContent),data=new Uint8Array(MODEL.raw);
 const total=chunks.reduce((n,c)=>n+c[3],0);
 let done=0;
 const priority=chunk=>{
  const key=chunk[0];
  if(key==='common')return -1;
  const focus=loadingPreview?.cam?.focus||S.drop&&[S.drop.x,S.drop.y]||MODEL.cams[modelBook[S.model].cam].eye;
  return Math.hypot((key[0]+.5)*640-focus[0],(key[1]+.5)*640-focus[1]);
 };
 async function receive([key,name,parts,bytes]){
  const url='media/'+name;
  let packed;
  for(let attempt=0;attempt<3;attempt++){
   try{
    const r=await fetch(url,{cache:attempt?'reload':'force-cache'});
    if(!r.ok)throw Error('HTTP '+r.status);
    packed=await new Response(r.body.pipeThrough(new DecompressionStream('deflate'))).arrayBuffer();
    if(packed.byteLength!==parts.reduce((n,p)=>n+p[1],0))throw Error('Incomplete geometry');
    break;
   }catch(e){
    if(attempt===2)throw Error('Could not load city geometry. Refresh to retry. '+e.message);
    await new Promise(resolve=>setTimeout(resolve,250*(attempt+1)));
   }
  }
  let offset=0;
  for(const [start,size] of parts){data.set(new Uint8Array(packed,offset,size),start);offset+=size}
  done+=bytes;
  if(S.mode==='model'&&S.loading)$('busyText').textContent=done===total?'Preparing lighting':'Loading the city · '+Math.floor(100*done/total)+'%';
 }
 await Promise.all(chunks.filter(c=>c[0]==='overview').map(receive));
 if(S.mode==='model'&&S.loading&&!S.drop){
  const id=S.sequence;
  startPreview(data,id).catch(()=>{if(loadingPreview?.sequence===id)stopPreview()});
 }
 const todo=chunks.filter(c=>c[0]!=='overview');
 async function worker(){
  while(todo.length){
   todo.sort((a,b)=>priority(a)-priority(b));
   await receive(todo.shift());
  }
 }
 await Promise.all(Array.from({length:4},worker));
 return data.buffer;
}

// WebGPU overview runs only while the high-detail WebGL assets are arriving.
// Both pipelines consume the exact same positions, indices and camera pose.
let loadingPreview=null;
function stopPreview(){
 const job=loadingPreview;
 if(!job)return;
 loadingPreview=null;
 job.canvas?.remove();job.device?.destroy();
}
const overviewShader=`
struct Camera{
 eye:vec4f, right:vec4f, up:vec4f, forward:vec4f,
 sun:vec4f, light:vec4f, ambient:vec4f, haze:vec4f
}
struct Bounds{lo:vec4f, span:vec4f}
@group(0) @binding(0) var<uniform> c:Camera;
@group(0) @binding(1) var<storage,read> boxes:array<Bounds>;
@group(0) @binding(2) var<storage,read> palette:array<u32>;
struct Varying{
 @builtin(position) clip:vec4f,
 @location(0) point:vec3f,
 @location(1) @interpolate(flat) id:u32
}
@vertex fn scene(@location(0) v:vec4u,@builtin(instance_index) id:u32)->Varying{
 let box=boxes[id];
 let p=box.lo.xyz+vec3f(v.xyz)*box.span.xyz/65535.;
 let ray=p-c.eye.xyz;
 let d=dot(ray,c.forward.xyz);
 return Varying(vec4f(dot(ray,c.right.xyz)/c.right.w,dot(ray,c.up.xyz)/c.up.w-c.forward.w*d,d-.08,d),p,v.w);
}
@fragment fn shade(v:Varying)->@location(0) vec4f{
 let ray=v.point-c.eye.xyz;
 let dist=length(ray);
 let n=normalize(cross(dpdx(v.point),dpdy(v.point)));
 let normal=select(n,-n,dot(n,ray)>0.);
 if(v.point.z<0.){discard;}
 let albedo=unpack4x8unorm(palette[v.id&255u]).rgb;
 let ao=.62+.38*min(1.,f32(v.id>>8u)/63.);
 let sun=max(.0,dot(normal,c.sun.xyz));
 let energy=c.ambient.xyz*(.95+.4*normal.z)+sun*c.light.xyz;
 let color=albedo*sqrt(energy)*ao;
 return vec4f(mix(color,c.haze.xyz,1.-exp(-dist*c.haze.w)),1.);
}
@vertex fn backdrop(@builtin(vertex_index) id:u32)->@builtin(position) vec4f{
 let xy=array<vec2f,3>(vec2f(-1.,-1.),vec2f(3.,-1.),vec2f(-1.,3.));
 return vec4f(xy[id],1.,1.);
}
@fragment fn sky(@builtin(position) p:vec4f)->@location(0) vec4f{
 let xy=vec2f(2.*p.x/c.eye.w-1.,1.-2.*p.y/c.sun.w);
 let d=normalize(c.forward.xyz+c.right.xyz*xy.x*c.right.w+c.up.xyz*(xy.y+c.forward.w)*c.up.w);
 let h=max(0.,d.z);
 let glow=pow(max(0.,dot(c.sun.xyz,d)),32.);
 var color=mix(c.haze.xyz,vec3f(.22,.43,.63),sqrt(h))+.4*glow*c.light.xyz;
 if(d.z<0.){
  let w=c.eye.xyz-d*c.eye.z/d.z;
  let ripples=.02*sin(dot(w.xy,vec2f(.33,2.31))+.83*sin(w.x));
  color=mix(c.haze.xyz,vec3f(.10,.28,.32)+ripples,smoothstep(.0,.12,-d.z));
 }
 return vec4f(color,1.);
}`;
async function startPreview(data,sequence){
 if(!navigator.gpu||!window.GPUBufferUsage)return;
 const cam=modelCamera(current().cam);
 const job=loadingPreview={cam,sequence};
 const currentJob=()=>loadingPreview===job&&S.sequence===sequence&&S.loading;
 const adapter=await navigator.gpu.requestAdapter();
 if(!currentJob())return;
 if(!adapter){stopPreview();return}
 const device=await adapter.requestDevice();
 if(!currentJob()){device.destroy();return}
 job.device=device;
 device.lost.then(()=>{if(loadingPreview===job)stopPreview()});
 const canvas=job.canvas=document.createElement('canvas');
 canvas.className='plane';canvas.id='overview';canvas.setAttribute('aria-label','3D preview while loading');
 const ratio=Math.min(1,Math.sqrt(1500000/(innerWidth*innerHeight)));
 const w=Math.round(innerWidth*ratio),h=Math.round(innerHeight*ratio);
 canvas.width=w;canvas.height=h;
 const context=canvas.getContext('webgpu'),format=navigator.gpu.getPreferredCanvasFormat();
 context.configure({device,format,alphaMode:'opaque'});
 const module=device.createShaderModule({code:overviewShader});
 const depth=device.createTexture({size:[w,h],format:'depth24plus',usage:GPUTextureUsage.RENDER_ATTACHMENT});
 const pipeline=(vertex,fragment,buffers=[])=>device.createRenderPipelineAsync({
  layout:'auto',vertex:{module,entryPoint:vertex,buffers},
  fragment:{module,entryPoint:fragment,targets:[{format}]},
  depthStencil:{format:'depth24plus',depthWriteEnabled:true,depthCompare:'less-equal'}
 });
 const [scene,sky]=await Promise.all([
  pipeline('scene','shade',[{arrayStride:8,attributes:[{shaderLocation:0,offset:0,format:'uint16x4'}]}]),
  pipeline('backdrop','sky')
 ]);
 if(!currentJob())return;
 function buffer(source,usage){
  const b=device.createBuffer({size:source.byteLength,usage:usage|GPUBufferUsage.COPY_DST});
  device.queue.writeBuffer(b,0,source);return b;
 }
 const [vo,io,end]=MODEL.streams[1],U=GPUBufferUsage;
 const vertices=buffer(data.subarray(vo,io),U.VERTEX),indices=buffer(data.subarray(io,end),U.INDEX);
 const blocks=buffer(new Float32Array(MODEL.sprint.flatMap(row=>[...row[4],0,...row[5],0])),U.STORAGE);
 const palette=buffer(data.subarray(0,1024),U.STORAGE),params=buffer(new Float32Array(32),U.UNIFORM);
 const bind=(p,buffers)=>device.createBindGroup({layout:p.getBindGroupLayout(0),entries:buffers.map((buffer,binding)=>({binding,resource:{buffer}}))});
 const skyBindings=bind(sky,[params]),sceneBindings=bind(scene,[params,blocks,palette]);
 function draw(){
  if(!currentJob())return;
  const {r,u,f}=basis(cam.yaw,cam.pitch),eye=sub(cam.focus,mul(f,cam.range));
  const t=Math.tan(cam.fov*rad*.5),aspect=w/h,light=rig(S.light,S.angle,S.lift);
  device.queue.writeBuffer(params,0,new Float32Array([...eye,w,...r,t*aspect,...u,t,...f,2*aspect*cam.shift,
   ...light.Sun,h,...light.Key,0,...light.Ambient,0,...light.Haze.map(Math.sqrt),light.Mood[0]]));
  const encoder=device.createCommandEncoder();
  const pass=encoder.beginRenderPass({
   colorAttachments:[{view:context.getCurrentTexture().createView(),loadOp:'clear',storeOp:'store'}],
   depthStencilAttachment:{view:depth.createView(),depthClearValue:1,depthLoadOp:'clear',depthStoreOp:'discard'}
  });
  pass.setPipeline(sky);pass.setBindGroup(0,skyBindings);pass.draw(3);
  pass.setPipeline(scene);pass.setBindGroup(0,sceneBindings);
  const planes=cameraPlanes({Fwd:f,Right:r,Up:u,Eye:eye,Fr:[t*aspect,t],Shift:cam.shift*2*aspect,Planes:[.08,31000]});
  MODEL.sprint.forEach(([v,n,i,count,mn,span,limit],id)=>{
   const radius=mul(span,.5),center=add(mn,radius);
   if(outside(planes,...center,...radius)||limit&&dot(sub(center,eye),f)>limit+len(radius))return;
   pass.setVertexBuffer(0,vertices,v-vo,n*8);
   pass.setIndexBuffer(indices,n>=65536?'uint32':'uint16',i-io);
   pass.drawIndexed(count,1,0,0,id);
  });
  pass.end();device.queue.submit([encoder.finish()]);
 }
 let pointer=null,frame=0;
 canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);pointer=[e.clientX,e.clientY]};
 canvas.onpointermove=e=>{
  if(!pointer||!canvas.hasPointerCapture(e.pointerId))return;
  const step=clamp(cam.fov*1.43,58,157)/innerHeight;
  const eye=sub(cam.focus,mul(basis(cam.yaw,cam.pitch).f,cam.range));
  cam.yaw-=(e.clientX-pointer[0])*step;
  cam.pitch=clamp(cam.pitch+(e.clientY-pointer[1])*step,-89,45);
  if(cam.range<160)cam.focus=add(eye,mul(basis(cam.yaw,cam.pitch).f,cam.range));
  pointer=[e.clientX,e.clientY];job.moved=true;
  if(!frame)frame=requestAnimationFrame(()=>{frame=0;draw()});
 };
 canvas.onlostpointercapture=()=>{pointer=null};
 draw();$('stage').append(canvas);
}
