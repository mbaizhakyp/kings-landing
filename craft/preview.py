import bpy as b,os,sys,time
from pathlib import Path
from mathutils import Vector
s=b.context.scene;env=os.environ;D=Path.cwd()
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.refresh_devices()
for d in p.devices:d.use=d.type=='METAL'
s.cycles.device='GPU'
s.render.resolution_x=int(env.get('W','1024'));s.render.resolution_y=int(env.get('H',str(s.render.resolution_x*9//16)))
s.cycles.samples=int(env.get('N','5'))
if env.get('NODENOISE'):s.cycles.use_denoising=False
s.cycles.use_adaptive_sampling=False if s.cycles.samples<=24 else True
if env.get('CUT'):
 x,y,w,h=map(float,env['CUT'].split(','));s.render.use_border=True;s.render.use_crop_to_border=True;s.render.border_min_x=x;s.render.border_max_x=x+w;s.render.border_min_y=y;s.render.border_max_y=y+h
for cam in env.get('CAM','Blackwater').split(','):
 s.camera=b.data.objects[cam]
 if env.get('POS'):
  x,y,z,a,bx,c,f=map(float,env['POS'].split(','));s.camera.location=(x,y,z);s.camera.rotation_euler=(Vector((a,bx,c))-Vector((x,y,z))).to_track_quat('-Z','Y').to_euler();s.camera.data.lens=f
 if env.get('PANO'):
  s.camera.data.type='PANO';s.camera.data.panorama_type='EQUIRECTANGULAR';s.render.resolution_y=s.render.resolution_x//2
 s.render.filepath=str((D/'tests'/(env.get('TAG','tmp')+'-'+cam+'.png')).resolve())
 b.ops.render.render(write_still=True)
