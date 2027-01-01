import bpy as b
import numpy as np,sys,os
from pathlib import Path
from mathutils import Vector
from math import *
os.chdir(Path(__file__).resolve().parents[1])
b.ops.wm.read_factory_settings(use_empty=True)
for path in []:
 im=b.data.images.load(str(path.resolve()))
 m,n=im.size[:]
 arr=np.empty(m*n*4,'f');im.pixels.foreach_get(arr);arr=arr.reshape((n,m,4))[:,:,:3]
 lum=arr.mean(axis=-1);j,i=np.unravel_index(np.argmax(lum[n//2:]),lum[n//2:].shape);j+=n//2
 # Radiance, weighted over solid angle
 EL=(np.arange(n)/n-.5)*pi
 print('sky',path,'peak',arr[j,i],'elevation',EL[j]*180/pi,'azimuth',(0.5-i/m)*360,'horizon',arr[n//2:n//2+100].mean((0,1)),'average',np.mean(np.minimum(arr,8),axis=(0,1)),'energy',((lum*np.cos(EL[:,None]))[n//2:].sum()*tau*pi/(m*n)),flush=True)
 b.data.images.remove(im)
for name in ['rock_face_02','shrub_02','coast_land_rocks_03','coast_land_rocks_02','rock_moss_set_02']:
 path=Path('assets')/name/(name+'.gltf')
 b.ops.object.select_all(action='DESELECT')
 b.ops.import_scene.gltf(filepath=str(path.resolve()))
 objects=[ob for ob in b.context.selected_objects if ob.type=='MESH']
 for j,ob in enumerate(objects):
  print('Imported',ob.name,ob.dimensions[:],ob.location[:],len(ob.data.vertices),flush=True)
  ob.name=name+'.'+str(j)
  if len(ob.data.vertices)>27000:
   mod=ob.modifiers.new('Limestone chips','DECIMATE');mod.ratio=17000/len(ob.data.vertices)
   with b.context.temp_override(object=ob):b.ops.object.modifier_apply(modifier=mod.name)
  mesh=ob.data
  vertices=np.empty(len(mesh.vertices)*3,'f');mesh.vertices.foreach_get('co',vertices)
  xyz=vertices.reshape((-1,3))
  size=xyz.max(0)-xyz.min(0); xyz[:,:2]-=(xyz.max(0)[:2]+xyz.min(0)[:2])/2
  xyz[:,2]-=xyz.min(0)[2];xyz/=size
  mesh.vertices.foreach_set('co',vertices);mesh.update()
  ob.location=(0,0,0)
  print('Adjusted',ob.name,len(mesh.vertices),flush=True)
b.ops.file.pack_all()
b.ops.wm.save_as_mainfile(filepath=str(Path('assets/library.blend').resolve()),compress=True)
