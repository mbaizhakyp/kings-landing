import os,sys,math,time,random as R, gc,json
import bpy as b
import numpy as np
from math import *
from mathutils import Vector,Matrix,noise
from pathlib import Path
from collections import defaultdict
U=R.uniform; pick=R.choice; chance=R.random
R.seed(92173); noise.seed_set(476)
PI=pi; HALF=pi/2
def clamp(t,a=0,b=1):return min(max(t,a),b)
def mix(a,b,t):return a+(b-a)*t
def smooth(a,b,x):
 t=clamp((x-a)/(b-a));return t*t*(3-2*t)
def unit(t):return cos(t),sin(t)
def polar(x,y,r,t):return x+r*cos(t),y+r*sin(t)
def shift(x,y,a,d,r=0):return x+a*cos(r)-d*sin(r),y+a*sin(r)+d*cos(r)
def midway(A,C,t=.5):return tuple(mix(a,c,t) for a,c in zip(A,C))
def along(A,C):return atan2(C[1]-A[1],C[0]-A[0])
def span(A,C):return hypot(C[0]-A[0],C[1]-A[1])
def fnoise(x,y,z=0,octaves=4,h=.85):return noise.fractal(Vector((x,y,z)),h,2.04,octaves)
def log(*args):print('%.2fs'%(time.time()-T0),*args,flush=True)
def closed(P):return zip(P,P[1:]+P[:1])
def rings(x,y,r,n,angle=0):
 return [polar(x,y,r,i*tau/n+angle) for i in range(n)]
def col(name,parent=None):
 c=b.data.collections.get(name)
 if not c:c=b.data.collections.new(name);(parent or s.collection).children.link(c)
 return c
def stage(name,parent=None):
 global group
 group=col(name,parent);log(group.name)
def object_for(mesh,name,collection=None):
 ob=b.data.objects.new(name,mesh)
 if collection!=False:(collection or group).objects.link(ob)
 return ob
def instance(mesh,pos,scale=(1,1,1),angle=0,name=None,collection=None):
 ob=object_for(mesh,name or mesh.name,collection);ob.location=pos
 ob.scale=scale if type(scale) in (tuple,list,Vector) else (scale,)*3
 ob.rotation_euler=angle if type(angle) in (tuple,list,Vector) else (0,0,angle)
 return ob
def finish_mesh(v,f,name,mats=None,indices=None,smooth_shading=False):
 me=b.data.meshes.new(name)
 me.from_pydata(v,[],f)
 if mats:
  for m in mats:me.materials.append(m)
  if len(mats)>1:me.polygons.foreach_set('material_index',np.asarray(indices,dtype=np.int32))
 if smooth_shading:me.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
 me.update()
 return me
class Sculpt:
 def __init__(self):
  self.v=[];self.f=[];self.mi=[];self.mats={}
 def add(self,m,V,F):
  if not len(V) or not len(F):return
  i=len(self.v);self.v.extend(V)
  self.f.extend(tuple(i+j for j in face) for face in F)
  self.mi.extend([self.mats.setdefault(m,len(self.mats))]*len(F))
 def build(self,name,smooth_shading=False):
  return finish_mesh(self.v,self.f,name,list(self.mats),self.mi,smooth_shading)
B=Sculpt()
def add(m,v,f):B.add(m,v,f)
def flush(name,template=False,smooth_shading=False):
 global B
 if not B.v:return
 mesh=B.build(name,smooth_shading);B=Sculpt()
 if template:return mesh
 return object_for(mesh,name)
def gridfaces(n,m):
 return [(i,i+1,i+n+1,i+n) for i in range(n*(m-1)) if i%n!=n-1]
def grid(m,x,y,dx,dy,N,M,fn,name,smooth_shading=False):
 v=[fn(x+i*dx,y+j*dy) for j in range(M) for i in range(N)]
 me=finish_mesh(v,gridfaces(N,M),name,[m],smooth_shading=smooth_shading);return object_for(me,name)
def slab(m,P,z,h,top=None,cap=True):
 # Counterclockwise footprints viewed from the sky
 n=len(P);Q=top if top is not None else P
 v=[(x,y,z) for x,y in P]+[(x,y,z+h) for x,y in Q]
 f=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 if cap:f+=[tuple(reversed(range(n))),tuple(range(n,n*2))]
 add(m,v,f)
def rect(x,y,a,d,r=0):
 c=cos(r);q=sin(r);u=a*.5*c;v=a*.5*q;w=d*.5*c;l=d*.5*q
 return [(x-u+l,y-v-w),(x+u+l,y+v-w),(x+u-l,y+v+w),(x-u-l,y-v+w)]
def box(m,x,y,z,a,d,h,r=0,roof=False):
 if roof:return hip(m,x,y,z,a,d,h,r)
 P=rect(x,y,a,d,r)
 add(m,[(u,v,z)for u,v in P]+[(u,v,z+h)for u,v in P],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def hip(m,x,y,z,a,d,h,r=0,inset=None):
 if d>a:a,d,r=d,a,r+HALF
 ridge=max(.015,a/2-(min(a*.42,d*.39) if inset is None else inset))
 v=[(u,v,z)for u,v in rect(x,y,a,d,r)]+[(*polar(x,y,t,r),z+h)for t in (-ridge,ridge)]
 add(m,v,[(3,2,1,0),(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)])
def wallstrip(m,A,C,z,width,height):
 x,y=midway(A,C)[:2];box(m,x,y,z,span(A,C),width,height,along(A,C))
def ramp(m,A,C,z1,z2,width,thick):
 P=rect(*midway(A,C)[:2],span(A,C),width,along(A,C))
 add(m,[(x,y,k+(z1 if i in (0,3) else z2)) for k in (-thick,0) for i,(x,y) in enumerate(P)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def lathe(m,x,y,section,N=16,rnd=0,angle=0,cap=True):
 v=[];f=[];unitring=rings(0,0,1,N,angle)
 for j,(z,r) in enumerate(section):
  for i,(u,d) in enumerate(unitring):
   a=j*N+i;w=j*N+(i+1)%N
   radius=r*U(1-rnd,1+rnd) if rnd else r;v.append((x+u*radius,y+d*radius,z))
   if j:f.append((a-N,w-N,w,a))
 if cap:f+=[tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))]
 add(m,v,f)
def cyl(m,x,y,z,r,h,N=16,angle=0):lathe(m,x,y,[(z,r),(z+h,r)],N,angle=angle)
def beam(m,A,C,radius,r2=None,N=7):
 a=Vector(A);c=Vector(C);axis=(c-a)
 if axis.length<.0001:return
 axis.normalize();p=axis.orthogonal().normalized();q=axis.cross(p);v=[];f=[]
 for i in range(N):
  t=i*tau/N;d=p*cos(t)+q*sin(t);v.append(tuple(a+radius*d));v.append(tuple(c+(r2 if r2 is not None else radius)*d))
  k=2*i;g=(k+2)%(2*N);f.append((k,g,g+1,k+1))
 f+=[tuple(reversed(range(0,2*N,2))),tuple(range(1,2*N,2))];add(m,v,f)
def cable(m,P,t,N=5):
 for a,c in zip(P,P[1:]):beam(m,a,c,t,None,N)
def panel(m,x,y,z,a,h,r=0):
 # outward normal toward local negative Y
 p=polar(x,y,-a*.5,r);q=polar(x,y,a*.5,r);add(m,[(*p,z),(*q,z),(*q,z+h),(*p,z+h)],[(0,1,2,3)])
def shape(m,x,y,z,outline,r=0,d=.15):
 # vertical CCW outline (horizontal, elevation) extruded backwards
 n=len(outline);v=[(*shift(x,y,u,t,r),z+w) for t in [0,d] for u,w in outline]
 f=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
 for i in range(n):j=(i+1)%n;f.append((i,i+n,j+n,j))
 add(m,v,f)
def ellipsoid(m,x,y,z,rx,ry,rz,N=9,M=5,jitter=0,spin=0):
 v=[];f=[]
 for j in range(M+1):
  phi=(j/M-.5)*pi*.986
  for i in range(N):
   t=(i+.5*(j%2))*tau/N;rad=(1+U(-jitter,jitter)) if jitter else 1
   v.append((*shift(x,y,rx*cos(t)*cos(phi)*rad,ry*sin(t)*cos(phi)*rad,spin),z+rz*sin(phi)*rad))
   k=j*N+i;q=j*N+(i+1)%N
   if j:f.append((k-N,q-N,q,k))
 f+=[tuple(reversed(range(N))),tuple(range(N*M,N*M+N))];add(m,v,f)
def plane_ring(m,center,r1,r2,angle=0,n=32):
 # upright disc around a cutout
 x,y,z=center;v=[];f=[]
 for i in range(n):
  t=tau*i/n
  for r in (r1,r2):v.append((*polar(x,y,r*cos(t),angle),z+r*sin(t)))
  j=i*2;k=(j+2)%(n*2);f.append((j,j+1,k+1,k))
 add(m,v,f)
def archline(width,height,point=.4,n=12):
 radius=width/2
 spring=height-radius*(1+point*.9)
 arc=[]
 for j in range(n+1):
  t=pi*j/n
  arc.append((radius*cos(t),spring+(height-spring)*sin(t)*(1-point*.34*abs(cos(t)))))
 return [(radius,0)]+arc+[(-radius,0)]
def portal(m,x,y,z,width,height,r=0,d=.18,point=.38):
 shape(m,x,y,z,archline(width,height,point),r,d)
def archivolt(m,x,y,z,width,height,r=0,th=.25,d=.25,point=.38,n=12):
 w=archline(width,height,point,n);C=archline(width+2*th,height+th,point,n)
 v=[];f=[]
 for j,(P,Q) in enumerate(zip(w,C)):
  for u,a,h in [(P[0],0,P[1]),(Q[0],0,Q[1]),(Q[0],d,Q[1]),(P[0],d,P[1])]:
   v.append((*shift(x,y,u,a,r),z+h))
  if j:
   for i in range(4):
    k=j*4+i;l=j*4+(i+1)%4;f.append((k-4,l-4,l,k))
 add(m,v,f)
def segment_arch(m,x,y,z,width,height,r,d,point=.32):
 # a pierced wall with curved intrados up to a horizontal roof
 outline=archline(width,height-.6,point,18)[1:-1]
 shape(m,x,y,z,list(reversed(outline))+[(width/2,height),(-width/2,height)],r,d)
def column(m,x,y,z,h,rad,n=10):
 lathe(m,x,y,[(z,1.37*rad),(z+.16,1.37*rad),(z+.32,rad),(z+h-.48,.87*rad),(z+h-.27,1.35*rad),(z+h,1.35*rad)],n)
def risers(m,A,C,z,Z,width,N,foundation=None):
 L=span(A,C);r=along(A,C)
 for i in range(N):
  x,y=midway(A,C,(i+.5)/N);high=mix(z,Z,(i+1)/N);base=foundation if foundation!=None else high-abs(Z-z)/N-.26
  box(m,x,y,base,L/N+.018,width,high-base,r)
def seed(n):R.seed(n)
def load_lib():
 with b.data.libraries.load(str(D/'assets'/'library.blend'),link=False) as (src,dst):dst.objects=list(src.objects)
 return {ob.name:ob.data for ob in dst.objects if ob and ob.type=='MESH'}
# Point clouds retain editable positions while the render instantiates shared geometry.
def grove(name,models,places,collection=None):
 if not places:return
 cloud=b.data.meshes.new(name)
 cloud.from_pydata([p[0]for p in places],[],[]);cloud.update()
 for key,kind,values,dest in [('size','FLOAT_VECTOR',[p[1]for p in places],'vector'),('turn','FLOAT_VECTOR',[(0,0,p[2])for p in places],'vector'),('variant','INT',[p[3]for p in places],'value')]:
  at=cloud.attributes.new(key,kind,'POINT');at.data.foreach_set(dest,np.asarray(values,dtype=np.int32 if kind=='INT' else np.float32).ravel())
 root=object_for(cloud,name,collection)
 src=b.data.collections.new('Stock • '+name)
 for i,me in enumerate(models):object_for(me,'Variant %02d • '%i+me.name,src)
 nt=b.data.node_groups.new('Instances • '+name,'GeometryNodeTree')
 nt.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 nt.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 inp=nt.nodes.new('NodeGroupInput');inp.location=(-590,380);out=nt.nodes.new('NodeGroupOutput');out.location=(380,170)
 ref=nt.nodes.new('GeometryNodeCollectionInfo');ref.location=(-590,154)
 ref.inputs['Collection'].default_value=src;ref.inputs['Separate Children'].default_value=True
 ins=nt.nodes.new('GeometryNodeInstanceOnPoints');ins.location=(48,240);ins.inputs['Pick Instance'].default_value=True
 nt.links.new(inp.outputs[0],ins.inputs['Points']);nt.links.new(ref.outputs[0],ins.inputs['Instance'])
 for i,(key,kind,dst) in enumerate([('size','FLOAT_VECTOR','Scale'),('turn','FLOAT_VECTOR','Rotation'),('variant','INT','Instance Index')]):
  source=nt.nodes.new('GeometryNodeInputNamedAttribute');source.data_type=kind;source.inputs['Name'].default_value=key;source.location=(-310,-300+168*i)
  nt.links.new(source.outputs['Attribute'],ins.inputs[dst])
 nt.links.new(ins.outputs[0],out.inputs[0])
 root.modifiers.new(name,'NODES').node_group=nt
 return root
