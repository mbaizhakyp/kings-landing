"""Geological close-up. Preserve the location and footprint of every cliff instance."""
import os,time
from pathlib import Path
T0=time.time()
D=Path.cwd()
exec((D/'craft/core.py').read_text())
exec((D/'craft/materials.py').read_text().split('# Faces retain')[0])
s=b.context.scene
shelf=D/'tour/bedrock';shelf.mkdir(exist_ok=True)
# The last ring of each weathered stack originally rose to a single point.
# Rebuild it as rounded ledges which break down into smaller stone at the top.
def new_cap(me):
 n=int(me.name[-2:])
 assert len(me.vertices)==38*49+1 and len(me.polygons)==3687,(me.name,len(me.vertices),len(me.polygons))
 g=38
 old=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',old.ravel())
 raw=old[:-1].reshape(49,g,3)
 # Remove the sharpest cusps of the old contour without changing its profile.
 side=raw.copy()
 for k in range(1,49):
  ring=raw[k]
  prev=np.roll(ring,1,axis=0)
  post=np.roll(ring,-1,axis=0)
  L=np.maximum(1e-5,np.linalg.norm(ring-prev,axis=1))
  R=np.maximum(1e-5,np.linalg.norm(post-ring,axis=1))
  interpolate=(prev*R[:,None]+post*L[:,None])/(L+R)[:,None]
  side[k]+=((.188+.294*smooth(42,48,k))*(interpolate-ring))
 side[-1]=side[-1]*.82+side[-2]*.18
 co=side.reshape(-1,3).tolist()
 f=[tuple(face.vertices) for face in list(me.polygons)[:48*38*2]]
 # The cap follows a low, slightly inclined, quarry-like surface.
 rim=side[-1];center=rim.mean(axis=0)
 right=np.roll(rim,-1,axis=0)
 l=np.linalg.norm(rim-right,axis=1)
 arclength=np.r_[0.,np.cumsum(l)]/l.sum()
 center[2]+=.036
 mean=float(np.mean(rim[:,2]))
 coeff=np.linalg.lstsq(rim[:,:2]-center[:2],rim[:,2]-mean,rcond=None)[0]
 def coords(t,r):
  tc=t%1.
  outer=np.array([np.interp(tc,arclength,np.r_[rim[:,k],rim[0,k]])for k in range(3)])
  pt=center*(1-r)+outer*r
  x,y=pt[:2]
  h=center[2]+np.dot(pt[:2]-center[:2],coeff)
  z=mix(h,outer[2],smooth(.63,1,r))
  relief=.013*fnoise(x*4+n,y*4,2.475,5,.65)+.0057*fnoise(x*13,y*13,n,3,.73)
  pt[2]=z+relief*(1.-.47*r)
  return pt
 def strip(a,t,b,u):
  i=j=0
  while i<len(a) or j<len(b):
   i0=a[i%len(a)];j0=b[j%len(b)]
   if j==len(b)or i<len(a) and t[i+1]<=u[j+1]:
    f.append((i0,a[(i+1)%len(a)],j0));i+=1
   else:
    f.append((i0,b[(j+1)%len(b)],j0));j+=1
 a=list(range(48*g,49*g))
 t=arclength.tolist();t[-1]=1.
 for r,nv in ((.958,55),(.88,55),(.78,49),(.67,45),(.559,40),(.436,32),(.30,21),(.184,14),(.09,7)):
  b0=len(co)
  u=[i/nv for i in range(nv+1)]
  b1=list(range(b0,b0+nv))
  co.extend([coords(x,r).tolist()for x in u[:-1]])
  strip(a,t,b1,u);a,t=b1,u
 co.append(coords(0.,0.).tolist())
 for start,end in closed(a):f.append((start,end,len(co)-1))
 f.append(tuple(reversed(range(38))))
 # Collapse no faces, keep the 13 shared meshes and their existing instancing hierarchy.
 me.clear_geometry();me.from_pydata(co,[],f)
 assert len(me.materials)
 me.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
 me.update();me.calc_loop_triangles()
 assert not me.validate(verbose=False)
 # Raw geometry for the web version. Matrices, masses and source material IDs stay intact.
 I=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('vertices',I.ravel())
 pts=np.asarray(co,'f')
 np.savez(shelf/(me.name+'.npz'),v=pts,f=I)
 log(me.name,len(f),me.materials[0].name)
# Shader BOX projection combines object-space face weights with supplied texture coordinates.
# For rotated nonuniform instances use world-space weights and coordinates together.
def reproject(mat):
 nt=mat.node_tree
 old=[n for n in nt.nodes if n.type=='TEX_IMAGE'and n.projection=='BOX']
 assert len(old)==2,(mat.name,len(old))
 print('Reprojecting',mat.name,[n.image.name for n in old],flush=True)
 geo=node(nt,'NewGeometry',-3800,1050,'World bedding coordinates')
 p=geo.outputs['Position'];n=geo.outputs['Normal']
 sep=node(nt,'SeparateXYZ',-3550,888);feed(nt,p,sep.inputs[0])
 XYZ=list(sep.outputs)
 # Low bedding dip, plus millimeter- to decimeter-scale erosion across strata.
 z=mathnode(nt,'ADD',XYZ[2],mathnode(nt,'MULTIPLY',XYZ[0],.067,-3300,790),-3075,766)
 z=mathnode(nt,'ADD',z,mathnode(nt,'MULTIPLY',XYZ[1],.037,-3300,596),-2870,744)
 cracks=noisetex(nt,p,.183,-3500,365,4,.648,.4)
 z=mathnode(nt,'ADD',z,mathnode(nt,'MULTIPLY',cracks,.413,-3130,434),-2666,732)
 scaled=[mathnode(nt,'MULTIPLY',v,w,-2450,920-i*160) for i,(v,w)in enumerate(zip([XYZ[0],XYZ[1],z],[.1025,.1025,.1356]))]
 # Normalize the fourth power of each normal component. This keeps a continuous
 # transition without melting the block texture over the edges of ledges.
 n2=node(nt,'VectorMath',-3490,1460);n2.operation='MULTIPLY'
 for s0 in n2.inputs[:2]:feed(nt,n,s0)
 n4=node(nt,'VectorMath',-3280,1460);n4.operation='MULTIPLY'
 for s0 in n4.inputs[:2]:feed(nt,n2.outputs[0],s0)
 axes=node(nt,'SeparateXYZ',-3050,1480);feed(nt,n4.outputs[0],axes.inputs[0])
 x,y,z=list(axes.outputs)
 xy=mathnode(nt,'ADD',x,y,-2830,1570);xyz=mathnode(nt,'ADD',xy,z,-2630,1500)
 xyMix=mathnode(nt,'DIVIDE',y,mathnode(nt,'MAXIMUM',xy,.000001,-2600,1770),-2370,1700)
 zMix=mathnode(nt,'DIVIDE',z,xyz,-2360,1450)
 uv=[]
 for i,(l,r)in enumerate([(1,2),(0,2),(0,1)]):
  axes=node(nt,'CombineXYZ',-2220,811-i*258)
  feed(nt,scaled[l],axes.inputs[0]);feed(nt,scaled[r],axes.inputs[1]);uv.append(axes.outputs[0])
 for j,target in enumerate(old):
  channels=[]
  for i,value in enumerate(uv):
   attr=node(nt,'TexImage',-1960,2098-j*1190-i*374,'Bedrock • '+['YZ','XZ','XY'][i]+str(j))
   attr.image=target.image
   attr.interpolation='Linear';attr.projection='FLAT'
   feed(nt,value,attr.inputs['Vector']);channels.append(attr.outputs['Color'])
  rr=blend(nt,'MIX',channels[0],channels[1],xyMix,-1580,1870-j*1190)
  new=blend(nt,'MIX',rr,channels[2],zMix,-1410,1640-j*1190)
  prev_links=[c.to_socket for c in target.outputs[0].links]
  assert len(prev_links)
  for dest in prev_links:feed(nt,new,dest)
  nt.nodes.remove(target)
 # Retain the same tint and tidal line, let the wave-washed rock carry gentler specular.
 fac=mathnode(nt,'MULTIPLY',XYZ[2],.195,-963,-1077)
 mix0=color_ramp(nt,fac,[(0.,(.31,.31,.31)),(.51,(.605,.605,.605)),(.95,(.809,.809,.809))],-708,-1091)
 bs=next(node for node in nt.nodes if node.type=='BSDF_PRINCIPLED')
 feed(nt,mix0,bs.inputs['Roughness'])
def render_ready():
 meshes=[me for me in b.data.meshes if me.name.startswith('Limestone stack ')and me.users>0]
 assert len(meshes)==13,len(meshes)
 for me in meshes:new_cap(me)
 for name in ('03 • Exposed sandstone','03 • Weathered limestone'):reproject(b.data.materials[name])
 b.context.view_layer.update()
 assert len(b.data.libraries)==0
 assert all(i.packed_file for i in b.data.images if i.type not in ['RENDER_RESULT','COMPOSITING'])
 b.context.preferences.filepaths.save_version=0
 dest=Path(os.environ['TARGET']).resolve()
 assert dest!=Path(b.data.filepath)
 b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
 log('New master',dest)
render_ready()
