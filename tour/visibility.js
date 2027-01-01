// All tests are conservative. Positive padding covers float32 vertex decoding.
function cameraPlanes({Fwd:f,Right:r,Up:u,Fr:[x,y],Shift:s,Eye:e,Planes:[near,far]}){
 const rows=[f,mul(f,-1),add(mul(f,x),r),sub(mul(f,x),r),
             add(mul(f,y*(1-s)),u),sub(mul(f,y*(1+s)),u)];
 return rows.map((a,i)=>[...a,-dot(e,a)+(i===0?-near:i===1?far:0)+.025*len(a)]);
}
function outside(planes,x,y,z,rx,ry,rz){
 for(let i=0;i<planes.length;i++){
  const p=planes[i];
  if(p[0]*x+p[1]*y+p[2]*z+p[3]+Math.abs(p[0])*rx+Math.abs(p[1])*ry+Math.abs(p[2])*rz<0)return true;
 }
 return false;
}
// Keep index order, quantization and the original LOD boundaries. Build small
// bounds inside single-instance meshes rather than duplicating vertices.
function partition(blob,record){
 const [vo,nv,io,,ni,lo,mid,hi,mn,span,,,cat]=record;
 if(ni!==1||hi<24000||cat>=5&&cat<=7)return;
 const v=new Uint16Array(blob,vo,nv*4);
 const index=nv>=65536?new Uint32Array(blob,io,hi):new Uint16Array(blob,io,hi);
 const mat=new Float32Array(blob,record[3],12);
 if(![0,1,2,4,5,6,8,9,10].every(i=>mat[i]===(i%5===0?1:0)))return;
 const result=[];
 let first=0;
 for(const stop of [lo,mid,hi]){
  const level=[];
  for(let a=first;a<stop;a+=384){
   const end=Math.min(stop,a+384);
   let x=65535,y=x,z=x,X=0,Y=0,Z=0;
   for(let j=a;j<end;j++){
    const k=index[j]*4;
    x=Math.min(x,v[k]);X=Math.max(X,v[k]);
    y=Math.min(y,v[k+1]);Y=Math.max(Y,v[k+1]);
    z=Math.min(z,v[k+2]);Z=Math.max(Z,v[k+2]);
   }
   const bounds=[a,end-a];
   for(let d=0;d<3;d++){
    const min=[x,y,z][d],max=[X,Y,Z][d],scale=span[d]/131070;
    bounds[2+d]=mn[d]+mat[4*d+3]+(min+max)*scale;
    bounds[5+d]=(max-min)*scale+.001;
   }
   level.push(bounds);
  }
  result.push(new Float64Array(level.flat()));first=stop;
 }
 return result;
}
function drawSections(gl,item,planes,step,grid){
 let total=0;
 for(let l=0;l<3;l++){
  if(!(l===0?item.a0:l===1?item.a1:item.a2))continue;
  const a=item.sections[l];
  let first=-1,last=0;
  for(let j=0;j<a.length;j+=8){
   if(outside(planes,a[j+2],a[j+3],a[j+4],a[j+5],a[j+6],a[j+7]))continue;
   if(grid&&grid.hidden(a[j+2],a[j+3],a[j+4],a[j+5],a[j+6],a[j+7]))continue;
   if(first>=0&&last!==a[j]){
    gl.drawElementsInstanced(gl.TRIANGLES,last-first,item.type,item.io+first*step,1);
    first=-1;
   }
   if(first<0)first=a[j];
   last=a[j]+a[j+1];total+=a[j+1];
  }
  if(first>=0)gl.drawElementsInstanced(gl.TRIANGLES,last-first,item.type,item.io+first*step,1);
 }
 return total;
}

// Reduce the current frame's actual depth, including holes, to a conservative
// grid. A cell is an occluder only if its FARTHEST sample is close enough.
// The alpha channel independently checks the post shader's sea-plane test.
const reduceDepth=camGL+`
uniform highp sampler2D Z;
out vec4 color;
void main(){
 ivec2 p=ivec2(gl_FragCoord.xy)*8, size=textureSize(Z,0);
 float farZ=0.,sea=0.;
 for(int y=0;y<8;y++)for(int x=0;x<8;x++){
  ivec2 q=min(p+ivec2(x,y),size-1);
  float z=texelFetch(Z,q,0).r;
  farZ=max(farZ,z);
  vec3 d=direction((vec2(q)+.5)/vec2(size));
  if(d.z<-.00019 && Eye.z>0. && -Eye.z/d.z<min(rangeTo(z)*1.001+.1,24800.))sea=1.;
 }
 uint a=uint(round(farZ*16777215.));
 color=vec4(float(a>>16u),float((a>>8u)&255u),float(a&255u),sea*255.)/255.;
}`;
function readDepthGrid(city,view){
 const g=city.gl,src=city.drawn,w=Math.ceil(src.w/8),h=Math.ceil(src.h/8);
 if(!city.reduce)city.reduce=compile(g,quadVtx,reduceDepth);
 if(city.grid?.w!==w||city.grid.h!==h){
  city.destroy(city.grid);city.grid=city.target(w,h);
  city.samples=new Uint8Array(w*h*4);
 }
 const s=city.reduce,a=city.samples;
 city.bind(city.grid);g.disable(g.DITHER);g.disable(g.DEPTH_TEST);
 s.use();s.all(view);s.tex('Z',0,src.depth);
 g.drawArrays(g.TRIANGLES,0,3);
 g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,a);
 g.enable(g.DITHER);g.enable(g.DEPTH_TEST);
 g.bindFramebuffer(g.FRAMEBUFFER,src.f);g.viewport(0,0,src.w,src.h);
 const {Fwd:F,Right:R,Up:U,Eye:E,Fr,Shift,Planes:[near,far]}=view;
 let sea=false;
 for(let j=3;j<a.length;j+=4)if(a[j]){sea=true;break}
 function hidden(x,y,z,bx,by,bz){
  x-=E[0];y-=E[1];z-=E[2];
  const p=F[0]*x+F[1]*y+F[2]*z;
  const extent=Math.abs(F[0])*bx+Math.abs(F[1])*by+Math.abs(F[2])*bz+.05;
  const low=p-extent,high=p+extent;
  if(low<=near)return false;
  const u=R[0]*x+R[1]*y+R[2]*z,v=U[0]*x+U[1]*y+U[2]*z;
  const dx=Math.abs(R[0])*bx+Math.abs(R[1])*by+Math.abs(R[2])*bz+.05;
  const dy=Math.abs(U[0])*bx+Math.abs(U[1])*by+Math.abs(U[2])*bz+.05;
  const x0=Math.max(0,Math.floor((1+(u-dx)/(u<dx?low:high)/Fr[0])*src.w/16-.25));
  const x1=Math.min(w-1,Math.floor((1+(u+dx)/(u>-dx?low:high)/Fr[0])*src.w/16+.25));
  const y0=Math.max(0,Math.floor((1-Shift+(v-dy)/(v<dy?low:high)/Fr[1])*src.h/16-.25));
  const y1=Math.min(h-1,Math.floor((1-Shift+(v+dy)/(v>-dy?low:high)/Fr[1])*src.h/16+.25));
  const limit=(1-near/low)/(1-near/far)*16777215-12;
  for(let y=y0;y<=y1;y++)for(let j=(y*w+x0)*4;j<=(y*w+x1)*4;j+=4)
   if(a[j]*65536+a[j+1]*256+a[j+2]>=limit)return false;
  return true;
 }
 return {sea,hidden};
}

// Refine surviving dock clusters to individual faces. Repack their indices in
// the original order, so coplanar faces still use the same depth tie-break.
function drawPier(city,item,grid){
 const g=city.gl,record=city.meta.draw[item.number],blob=city.components.buffer;
 const [vo,nv,io,,,lo,mid,hi,mn,span]=record;
 const vertices=new Uint16Array(blob,vo,nv*4),idx=new Uint32Array(blob,io,hi);
 const output=city.pierIndices??=new Uint32Array(Math.max(hi,400000));
 const scale=span.map(d=>d/131070);
 let count=0;
 for(const level of item.sections){
  for(let j=0;j<level.length;j+=8){
   if(outside(city.planes,level[j+2],level[j+3],level[j+4],level[j+5],level[j+6],level[j+7]))continue;
   if(grid.hidden(level[j+2],level[j+3],level[j+4],level[j+5],level[j+6],level[j+7]))continue;
   const limit=level[j]+level[j+1];
   for(let k=level[j];k<limit;k+=3){
    const a=idx[k]*4,b=idx[k+1]*4,c=idx[k+2]*4;
    const x=Math.min(vertices[a],vertices[b],vertices[c]),X=Math.max(vertices[a],vertices[b],vertices[c]);
    const y=Math.min(vertices[a+1],vertices[b+1],vertices[c+1]),Y=Math.max(vertices[a+1],vertices[b+1],vertices[c+1]);
    const z=Math.min(vertices[a+2],vertices[b+2],vertices[c+2]),Z=Math.max(vertices[a+2],vertices[b+2],vertices[c+2]);
    const px=mn[0]+(x+X)*scale[0],py=mn[1]+(y+Y)*scale[1],pz=mn[2]+(z+Z)*scale[2];
    const rx=(X-x)*scale[0],ry=(Y-y)*scale[1],rz=(Z-z)*scale[2];
    if(outside(city.planes,px,py,pz,rx,ry,rz)||grid.hidden(px,py,pz,rx,ry,rz))continue;
    output[count++]=idx[k];output[count++]=idx[k+1];output[count++]=idx[k+2];
   }
  }
 }
 if(count){
  city.pierBuffer??=g.createBuffer();
  g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,city.pierBuffer);
  g.bufferData(g.ELEMENT_ARRAY_BUFFER,output.subarray(0,count),g.STREAM_DRAW);
  g.drawElementsInstanced(g.TRIANGLES,count,g.UNSIGNED_INT,0,1);
  g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,city.indexBuffer);
 }
 return count;
}

// Keep large draws on the native 16-bit index path. Each contiguous section
// references at most 65,535 vertices. Attribute bytes and face order are exact.
function compactMesh(g,blob,row,normalOffset){
 const [vo,nv,io,,,,,high]=row;
 if(nv<65536)return null;
 const faces=new Uint32Array(blob,io,high),src=new Uint32Array(blob,vo,nv*2);
 const map=new Int32Array(nv),indices=new Uint16Array(high),vertices=new Uint32Array(65535*2);
 const normal=normalOffset===undefined?null:new Uint32Array(blob,normalOffset,nv);
 const normals=normal?new Uint32Array(65535):null;
 const pieces=[];
 for(let first=0;first<high;){
  let count=0,end=first;
  map.fill(-1);
  while(end<high&&count<=65532){
   for(let k=0;k<3;k++){
    const i=faces[end];
    if(map[i]<0){
     vertices[count*2]=src[i*2];vertices[count*2+1]=src[i*2+1];
     if(normal)normals[count]=normal[i];
     map[i]=count++;
    }
    indices[end++]=map[i];
   }
  }
  const v=g.createBuffer(),f=g.createBuffer();
  g.bindBuffer(g.ARRAY_BUFFER,v);g.bufferData(g.ARRAY_BUFFER,vertices.subarray(0,count*2),g.STATIC_DRAW);
  g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,f);g.bufferData(g.ELEMENT_ARRAY_BUFFER,indices.subarray(first,end),g.STATIC_DRAW);
  let profile;
  if(normal){
   profile=g.createBuffer();
   g.bindBuffer(g.ARRAY_BUFFER,profile);g.bufferData(g.ARRAY_BUFFER,normals.subarray(0,count),g.STATIC_DRAW);
  }
  pieces.push({first,end,v,f,profile});
  first=end;
 }
 return pieces;
}
function drawCompact(g,item,quick,edges){
 const limits=quick?[item.quick]:[item.low,item.mid,item.high],instances=[item.a0,item.a1,item.a2];
 let n=0;
 for(const piece of item.pieces){
  g.bindVertexArray(piece.vao);
  for(let i=0;i<limits.length;i++){
   if(!instances[i])break;
   const a=Math.max(piece.first,i?limits[i-1]:0),b=Math.min(piece.end,limits[i]);
   if(b<=a)continue;
   if(edges)edgeDraw(g,edges,g.UNSIGNED_SHORT,b-a,2*(a-piece.first),instances[i]);
   else g.drawElementsInstanced(g.TRIANGLES,b-a,g.UNSIGNED_SHORT,2*(a-piece.first),instances[i]);
   n+=(b-a)*instances[i];
  }
 }
 return n;
}

// Upload only the shared small meshes here. Larger meshes are resident in
// their compact sections, except for the vertex streams used by drawPier.
function packSmall(g,blob,rows,preview){
 const vo=new Map(),io=new Map(),source=new Uint8Array(blob);
 let vertices=0,indices=0;
 rows.forEach(([v,n,i,count,,,,high],id)=>{
  if(n>=65536&&(preview||id!==382&&id!==517))return;
  vo.set(v,vertices);vertices+=n*8;
  if(n>=65536)return;
  io.set(i,indices);indices+=2*(preview?count:high);
 });
 const a=new Uint8Array(vertices),b=new Uint8Array(indices);
 for(const [v,n,i,count,,,,high] of rows){
  if(vo.has(v))a.set(source.subarray(v,v+n*8),vo.get(v));
  if(io.has(i))b.set(source.subarray(i,i+2*(preview?count:high)),io.get(i));
 }
 const vbo=g.createBuffer(),ibo=g.createBuffer();
 g.bindBuffer(g.ARRAY_BUFFER,vbo);g.bufferData(g.ARRAY_BUFFER,a,g.STATIC_DRAW);
 g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,ibo);g.bufferData(g.ELEMENT_ARRAY_BUFFER,b,g.STATIC_DRAW);
 return {vbo,ibo,vo,io};
}
