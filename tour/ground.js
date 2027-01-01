// Short-range, metric contact queries. Work in a small patch around the
// camera. The broad phase shares the survey's detailed placements and faces.
// Bins have an extra body radius on all four sides, so one lookup is enough.
class GroundPatch{
 constructor(mesh){this.mesh=mesh;this.anchor=null;this.bins=[]}
 gather(here){
  this.anchor=here.slice();
  this.x0=here[0]-4.8;this.y0=here[1]-4.8;
  this.bins=Array.from({length:256},()=>[]);
  const lx=here[0]-5,ly=here[1]-5,lz=here[2]-2.8,hx=here[0]+5,hy=here[1]+5,hz=here[2]+4.6;
  const mid=[here[0],here[1],here[2]+.9];
  for(const item of this.mesh.parts){
   const {boxes:bounds,index,v,f,m,inv,mn}=item;
   const kind=TABLE.tags[index][1];
   // Keep structural planks, rails and tables. Thumb-sized ornaments,
   // the threads of each shroud and individual jets have no solid volume here.
   if(kind==='canopy'||index>=287&&index<=294||index===606||index===608)continue;
   for(let j=0,k=0;j<bounds.length;j+=6,k+=12){
    if(bounds[j]>hx||bounds[j+1]>hy||bounds[j+2]>hz||
       bounds[j+3]<lx||bounds[j+4]<ly||bounds[j+5]<lz)continue;
    const local=this.mesh.local(item,k,mid,[1,0,0]);
    if(!local)continue;
    const [c,u]=local,w=this.mesh.local(item,k,mid,[0,1,0])[1],h=this.mesh.local(item,k,mid,[0,0,1])[1];
    const r=u.map((a,i)=>Math.abs(a)*5+Math.abs(w[i])*5+Math.abs(h[i])*3.7+.16);
    const [x0,y0,z0]=sub(c,r),[x1,y1,z1]=add(c,r),b=item.chunks||this.mesh.blocks(item);
    function point(n){
     const x=mn[0]+v[n]/inv[0],y=mn[1]+v[n+1]/inv[1],z=mn[2]+v[n+2]/inv[2];
     return [m[k]*x+m[k+1]*y+m[k+2]*z+m[k+3],m[k+4]*x+m[k+5]*y+m[k+6]*z+m[k+7],
      m[k+8]*x+m[k+9]*y+m[k+10]*z+m[k+11]];
    }
    for(let a=0,i=0;a<b.length;a+=6,i+=192){
     if(b[a]>x1||b[a+1]>y1||b[a+2]>z1||b[a+3]<x0||b[a+4]<y0||b[a+5]<z0)continue;
     for(let s=i,t=Math.min(i+192,f.length);s<t;s+=3){
      const x=f[s]*4,y=f[s+1]*4,z=f[s+2]*4,ma=v[z+3]&255;
      if((index===527&&ma!==15&&ma!==125)||(index===528&&ma!==15&&ma!==125&&ma!==17))continue;
      if(ma===56||ma===66||ma===67||ma===68)continue;
      if(Math.max(v[x],v[y],v[z])<x0||Math.min(v[x],v[y],v[z])>x1||
       Math.max(v[x+1],v[y+1],v[z+1])<y0||Math.min(v[x+1],v[y+1],v[z+1])>y1||
       Math.max(v[x+2],v[y+2],v[z+2])<z0||Math.min(v[x+2],v[y+2],v[z+2])>z1)continue;
      const A=point(x),B=point(y),C=point(z);
      const l=Math.min(A[2],B[2],C[2]),q=Math.max(A[2],B[2],C[2]);
      if(l>hz||q<lz)continue;
      const xMin=Math.min(A[0],B[0],C[0])-.185,xMax=Math.max(A[0],B[0],C[0])+.185;
      const yMin=Math.min(A[1],B[1],C[1])-.185,yMax=Math.max(A[1],B[1],C[1])+.185;
      const xL=Math.max(0,Math.floor((xMin-this.x0)/.6)),xH=Math.min(15,Math.floor((xMax-this.x0)/.6));
      const yL=Math.max(0,Math.floor((yMin-this.y0)/.6)),yH=Math.min(15,Math.floor((yMax-this.y0)/.6));
      if(xL>xH||yL>yH)continue;
      const e=sub(B,A),g=sub(C,A),n=cross(e,g);
      const walkable=n[2]*n[2]>.64*dot(n,n)&&kind!=='people'&&kind!=='trees'&&ma!==98;
      const T={A,B,C,e,g,n,xMin,xMax,yMin,yMax,l,q,index,ma,walkable};
      for(let row=yL;row<=yH;row++)for(let col=xL;col<=xH;col++)this.bins[row*16+col].push(T);
     }
    }
   }
  }
 }
 nearby(x,y,z){
  const a=this.anchor;
  if(!a||Math.abs(x-a[0])>4.25||Math.abs(y-a[1])>4.25||Math.abs(z-a[2])>2.09)this.gather([x,y,z]);
  return this.bins[Math.floor((x-this.x0)/.6)+16*Math.floor((y-this.y0)/.6)];
 }
 // Clip to the height of a standing observer. For a vertical face, its
 // projection can be a line segment or a point, still a real obstruction.
 cut(points,z,side){
  const out=[];
  let a=points[points.length-1],inA=(a[2]-z)*side>=0;
  for(const b of points){
   const inB=(b[2]-z)*side>=0;
   if(inA!==inB){
    const t=(z-a[2])/(b[2]-a[2]);
    out.push([a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,z]);
   }
   if(inB)out.push(b);
   inA=inB;a=b;
  }
  return out;
 }
 blocks(T,x,y,bottom,top){
  if(T.l>top||T.q<bottom||x<T.xMin||x>T.xMax||y<T.yMin||y>T.yMax)return false;
  let p=[T.A,T.B,T.C];
  if(T.l<bottom)p=this.cut(p,bottom,1);
  if(T.q>top&&p.length)p=this.cut(p,top,-1);
  if(!p.length)return false;
  let a=p[p.length-1],inside=false;
  for(const b of p){
   const dx=b[0]-a[0],dy=b[1]-a[1],px=x-a[0],py=y-a[1];
   const t=clamp((px*dx+py*dy)/(dx*dx+dy*dy||1),0,1);
   if((px-dx*t)**2+(py-dy*t)**2<.18**2)return true;
   if((a[1]>y)!==(b[1]>y)&&px<dx*py/dy)inside=!inside;
   a=b;
  }
  return inside;
 }
 position(x,y,z,up=.278,down=.41){
  const patch=this.nearby(x,y,z),low=z-down,high=z+up;
  let standing=-Infinity;
  for(const T of patch){
   if(!T.walkable||T.q<low||T.l>high||T.q<=standing||x<T.xMin||x>T.xMax||y<T.yMin||y>T.yMax)continue;
   const {A,e,g,n}=T,dx=x-A[0],dy=y-A[1];
   const u=(dx*g[1]-dy*g[0])/n[2],v=(dy*e[0]-dx*e[1])/n[2];
   if(u<-.000001||v<-.000001||u+v>1.000001)continue;
   const h=A[2]+u*e[2]+v*g[2];
   if(h>=low&&h<=high)standing=Math.max(h,standing);
  }
  if(standing<.012)return null;
  for(const T of patch)if(this.blocks(T,x,y,standing+.297,standing+1.815))return null;
  return [x,y,standing];
 }
 // Limit travel per query to a fraction of the clearance radius, even when
 // the screen takes a long time to refresh. Slide along diagonal boundaries.
 move(p,dx,dy){
  const count=Math.max(1,Math.ceil(Math.hypot(dx,dy)/.096)),u=dx/count,v=dy/count;
  for(let s=0;s<count;s++){
   const [x,y,z]=p;
   let next=this.position(x+u,y+v,z);
   if(!next&&Math.min(Math.abs(u),Math.abs(v))>.001){
    const tx=()=>this.position(x+u,y,z),ty=()=>this.position(x,y+v,z);
    next=Math.abs(u)>Math.abs(v)?tx()||ty():ty()||tx();
   }
   if(!next)break;
   p=next;
  }
  return p;
 }
}
