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
for name in ['coastal_cliff_01','coastal_cliff_02','namaqualand_cliff_01','namaqualand_cliff_02','shrub_03','shrub_04','wild_rooibos_bush','island_tree_02']:
 path=Path('assets')/name/(name+'.gltf')
 b.ops.object.select_all(action='DESELECT')
 b.ops.import_scene.gltf(filepath=str(path.resolve()))
 objects=[ob for ob in b.context.selected_objects if ob.type=='MESH']
 for j,ob in enumerate(objects):
  print('Imported',ob.name,ob.dimensions[:],ob.location[:],len(ob.data.vertices),flush=True)
  ob.name=name+'.'+str(j)
  limit=(56000 if 'cliff' in name else (168000 if 'tree' in name else 26000))
  if len(ob.data.vertices)>limit*1.37:
   mod=ob.modifiers.new('Limestone chips','DECIMATE');mod.ratio=limit/len(ob.data.vertices)
   with b.context.temp_override(object=ob):b.ops.object.modifier_apply(modifier=mod.name)
  print('Local rotation',ob.rotation_euler[:],ob.scale[:],flush=True)
  b.context.view_layer.objects.active=ob
  b.ops.object.select_all(action='DESELECT');ob.select_set(True)
  b.ops.object.transform_apply(location=False,rotation=True,scale=True)
  mesh=ob.data
  vertices=np.empty(len(mesh.vertices)*3,'f');mesh.vertices.foreach_get('co',vertices)
  xyz=vertices.reshape((-1,3))
  size=xyz.max(0)-xyz.min(0); xyz[:,:2]-=(xyz.max(0)[:2]+xyz.min(0)[:2])/2
  xyz[:,2]-=xyz.min(0)[2];xyz/=size
  area=np.array([p.area for p in mesh.polygons]);normals=np.array([p.normal[:] for p in mesh.polygons]);print('Normals',np.average(normals,axis=0,weights=area), 'centroid', xyz.mean(0),flush=True)
  mesh.vertices.foreach_set('co',vertices);mesh.update()
  ob.location=(0,0,0)
  print('Adjusted',ob.name,len(mesh.vertices),flush=True)
b.ops.file.pack_all()
b.ops.wm.save_as_mainfile(filepath=str(Path('assets/strata.blend').resolve()),compress=True)
