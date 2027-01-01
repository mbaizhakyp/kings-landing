// The gallery and panoramas use the same camera rays as Blender. The survey uses
// the most detailed embedded mesh for a location, even if its current screen LOD
// is low. It can run without reserving a 3D frame buffer for a static image.
let meshWork=null,surveyMesh=null;
function sceneMesh(){
 if(!meshWork)meshWork=decompress('mesh').catch(err=>{meshWork=null;throw err});
 return meshWork;
}
class SurveyMesh {
 constructor(model,bytes){
  if(bytes.byteLength!==model.raw)throw Error('Incomplete city geometry');
  this.parts=[];
  model.draw.forEach(([vo,nv,io,mo,ni,low,mid,high,mn,delta,near,far,cat],index)=>{
   // Coarse alternatives to the same detailed plants, source rock and terrain.
   if(cat===5||cat===6||cat===8||cat===11)return;
   const v=new Uint16Array(bytes,vo,nv*4);
   const f=nv>=65536?new Uint32Array(bytes,io,high):new Uint16Array(bytes,io,high);
   const m=new Float32Array(bytes,mo,12*ni),boxes=new Float32Array(6*ni);
   const center=add(mn,mul(delta,.5));
   for(let i=0;i<ni;i++)for(let d=0;d<3;d++){
    const x=i*12+4*d;
    const q=m[x+3]+m[x]*center[0]+m[x+1]*center[1]+m[x+2]*center[2];
    const r=.5*(Math.abs(m[x])*delta[0]+Math.abs(m[x+1])*delta[1]+Math.abs(m[x+2])*delta[2])+.002;
    boxes[i*6+d]=q-r;boxes[i*6+d+3]=q+r;
   }
   this.parts.push({v,f,m,mn,delta,boxes,index,inv:delta.map(a=>65535/Math.max(a,.000001))});
  });
 }
 // Per-instance inverse transform converts the ray into 16-bit vertex units
 // without normalizing its direction. Distances therefore stay in meters.
 local(item,k,eye,dir){
  const m=item.m;
  let x=[m[k],m[k+4],m[k+8]],y=[m[k+1],m[k+5],m[k+9]],z=[m[k+2],m[k+6],m[k+10]];
  const a=cross(y,z),b=cross(z,x),c=cross(x,y),det=dot(x,a);
  if(Math.abs(det)<1e-14)return null;
  const offset=[eye[0]-m[k+3],eye[1]-m[k+7],eye[2]-m[k+11]];
  const p=[],d=[];
  for(const [i,v] of [a,b,c].entries()){
   p.push((dot(v,offset)/det-item.mn[i])*item.inv[i]);
   d.push(dot(v,dir)/det*item.inv[i]);
  }
  return [p,d];
 }
 blocks(item){
  // Small contiguous face runs retain the spatial coherence of roofs, walls
  // and window tracery. This is lazy, so the rest of the mesh is untouched.
  const {f,v}=item,a=new Uint16Array(6*Math.ceil(f.length/192));
  let k=0;
  for(let i=0;i<f.length;i+=192){
   let x0=65535,y0=x0,z0=x0,x1=0,y1=0,z1=0;
   for(let t=i,n=Math.min(i+192,f.length);t<n;t++){
    const h=f[t]*4,x=v[h],y=v[h+1],z=v[h+2];
    x0=Math.min(x,x0);y0=Math.min(y,y0);z0=Math.min(z,z0);
    x1=Math.max(x,x1);y1=Math.max(y,y1);z1=Math.max(z,z1);
   }
   a[k++]=x0;a[k++]=y0;a[k++]=z0;a[k++]=x1;a[k++]=y1;a[k++]=z1;
  }
  item.chunks=a;return a;
 }
 trace(eye,direction){
  const dir=unit(direction),[dx,dy,dz]=dir,[x,y,z]=eye;
  const inv=n=>Math.abs(n)>1e-20?1/n:1e20;
  const ix=inv(dx),iy=inv(dy),iz=inv(dz);
  let water=dz<0&&z>0?-z/dz:Infinity;
  let closest=Math.min(27000,water),selected=null;
  const active=[];
  for(const item of this.parts){
   const b=item.boxes;
   for(let i=0;i<b.length;i+=6){
    const x0=(b[i]-x)*ix,x1=(b[i+3]-x)*ix;
    const y0=(b[i+1]-y)*iy,y1=(b[i+4]-y)*iy;
    const z0=(b[i+2]-z)*iz,z1=(b[i+5]-z)*iz;
    const a=Math.max(.053,Math.min(x0,x1),Math.min(y0,y1),Math.min(z0,z1));
    if(a<=Math.min(closest,Math.max(x0,x1),Math.max(y0,y1),Math.max(z0,z1)))active.push({a,item,k:i*2});
   }
  }
  active.sort((a,b)=>a.a-b.a);
  for(const hit of active){
   if(hit.a>closest)break;
   const {item,k}=hit;
   const local=this.local(item,k,eye,dir);
   if(!local)continue;
   const [[px,py,pz],[vx,vy,vz]]=local,lx=inv(vx),ly=inv(vy),lz=inv(vz);
   const {v,f}=item,b=item.chunks||this.blocks(item);
   let tag=-1,triangle=-1;
   for(let j=0,i=0;j<b.length;j+=6,i+=192){
    const x0=(b[j]-.05-px)*lx,x1=(b[j+3]+.05-px)*lx;
    const y0=(b[j+1]-.05-py)*ly,y1=(b[j+4]+.05-py)*ly;
    const z0=(b[j+2]-.05-pz)*lz,z1=(b[j+5]+.05-pz)*lz;
    if(Math.max(.053,Math.min(x0,x1),Math.min(y0,y1),Math.min(z0,z1))>
       Math.min(closest,Math.max(x0,x1),Math.max(y0,y1),Math.max(z0,z1)))continue;
    for(let t=i,end=Math.min(f.length,i+192);t<end;t+=3){
     const a=f[t]*4,e=f[t+1]*4,r=f[t+2]*4;
     const ox=v[a],oy=v[a+1],oz=v[a+2];
     const sx=v[e]-ox,sy=v[e+1]-oy,sz=v[e+2]-oz,tx=v[r]-ox,ty=v[r+1]-oy,tz=v[r+2]-oz;
     const hx=vy*tz-vz*ty,hy=vz*tx-vx*tz,hz=vx*ty-vy*tx;
     const det=sx*hx+sy*hy+sz*hz;
     if(Math.abs(det)<1e-10)continue;
     const ax=px-ox,ay=py-oy,az=pz-oz;
     const u=(ax*hx+ay*hy+az*hz)/det;
     if(u<0||u>1)continue;
     const qx=ay*sz-az*sy,qy=az*sx-ax*sz,qz=ax*sy-ay*sx;
     const w=(vx*qx+vy*qy+vz*qz)/det;
     if(w<0||u+w>1)continue;
     const d=(tx*qx+ty*qy+tz*qz)/det;
     if(d>.053&&d<closest){closest=d;tag=v[r+3]&255;triangle=t}
    }
   }
   if(tag>=0){
    const matrix=item.m.subarray(k,k+12);
    const edge=n=>{
     const a=4*f[triangle],b=4*f[triangle+n];
     const x=(v[b]-v[a])/item.inv[0],y=(v[b+1]-v[a+1])/item.inv[1],z=(v[b+2]-v[a+2])/item.inv[2];
     return [0,4,8].map(i=>matrix[i]*x+matrix[i+1]*y+matrix[i+2]*z);
    };
    const slope=Math.abs(unit(cross(edge(1),edge(2)))[2]);
    selected={index:item.index,m:tag,item,matrix,slope,origin:[matrix[3],matrix[7],matrix[11]]};
   }
  }
  if(!selected&&water<27000)selected={index:-1,m:56};
  if(!selected)return null;
  selected.pos=add(eye,mul(dir,closest));
  if(selected.index===-1)selected.pos[2]=0;
  return selected;
 }
}
