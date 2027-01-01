import bpy as b
import numpy as np,sys,os
from pathlib import Path
from mathutils import Vector
from math import *
os.chdir(Path(__file__).resolve().parents[1])
b.ops.wm.read_factory_settings(use_empty=True)
models=['periwinkle_plant','gothic_statue','horse_statue_01','ceramic_pot','wooden_crate_02','wine_barrel_01','wicker_basket_01','flower_heliophila','wooden_lantern_01']
for name in models:
 path=Path('assets')/name/(name+'.gltf')
 b.ops.object.select_all(action='DESELECT')
 b.ops.import_scene.gltf(filepath=str(path.resolve()))
 objects=sorted([ob for ob in b.context.selected_objects if ob.type=='MESH'],key=lambda a:a.name)
 for ob in objects:print('Raw',ob.name,tuple(round(i,3)for i in ob.dimensions),tuple(round(i,3)for i in ob.location))
 if name not in ('periwinkle_plant','flower_heliophila') and len(objects)>1:
  b.context.view_layer.objects.active=objects[0]
  b.ops.object.join()
  objects=[objects[0]]
 for j,ob in enumerate(objects):
  ob.name=name+'.'+str(j);ob.data.name='Study • '+ob.name
  b.context.view_layer.objects.active=ob
  b.ops.object.select_all(action='DESELECT');ob.select_set(True)
  b.ops.object.transform_apply(location=False,rotation=True,scale=True)
  mesh=ob.data
  vertices=np.empty(len(mesh.vertices)*3,'f');mesh.vertices.foreach_get('co',vertices)
  xyz=vertices.reshape((-1,3))
  size=xyz.max(0)-xyz.min(0);xyz[:,:2]-=(xyz.max(0)[:2]+xyz.min(0)[:2])/2
  xyz[:,2]-=xyz.min(0)[2];xyz/=size[2]
  mesh.vertices.foreach_set('co',vertices);mesh.update()
  ob.location=(0,0,0)
  print('dimensions',ob.name,tuple(round(float(u/size[2]),3)for u in size),len(mesh.vertices),flush=True)
b.ops.file.pack_all()
b.ops.wm.save_as_mainfile(filepath=str(Path('assets/collection.blend').resolve()),compress=True)
s=b.context.scene
s.render.engine='CYCLES';s.cycles.device='GPU'
s.cycles.samples=15;s.cycles.max_bounces=4;s.cycles.use_denoising=True
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.refresh_devices()
for d in p.devices:d.use=d.type=='METAL'
s.render.resolution_x=1512;s.render.resolution_y=768;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.world=b.data.worlds.new('Backdrop');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.391,.42,.45,1.)
ca=b.data.cameras.new("Survey");cam=b.data.objects.new("Camera",ca);s.collection.objects.link(cam);s.camera=cam
ca.type='ORTHO';ca.ortho_scale=14.6;cam.location=(0,-25.,6.12)
cam.rotation_euler=(Vector((0,0,3.57))-cam.location).to_track_quat('-Z','Y').to_euler()
l=b.data.lights.new('Key','SUN');ob=b.data.objects.new('Key',l);s.collection.objects.link(ob);l.energy=3;l.angle=.237
ob.rotation_euler=Vector((-.57,-.69,.68)).to_track_quat('Z','Y').to_euler()
for i,key in enumerate(models):
 ob=b.data.objects[key+'.0'];w,h=ob.dimensions[:2];dim=1.57/max(1,w,h)
 for j in range(2):
  t=ob.copy();s.collection.objects.link(t);t.scale=(dim,)*3;t.location=((i%3-1)*4.72+1.085*(-1 if j==0 else 1),0,5.06-i//3*2.272)
  t.rotation_euler.z=j*1.751+.321
for ob in s.objects:
 if ob.type=='MESH' and ob.location.z==0.:ob.hide_render=True
s.render.filepath=str(Path('tests/cabinets.png').resolve());b.ops.render.render(write_still=True)
