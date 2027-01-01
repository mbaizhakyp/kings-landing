import bpy as b,time,math,sys
from pathlib import Path
from mathutils import Vector
def setup(sc,width=1920,samps=12,clamp=4):
 b.context.window.scene=sc
 import os
 backend=os.getenv('KL_DEVICE','CPU').upper()
 gpu=False
 if backend!='CPU':
    p=b.context.preferences.addons['cycles'].preferences
    try:
        p.compute_device_type=backend
        p.refresh_devices()
        for dev in p.devices:dev.use=dev.type==backend
        gpu=any(dev.use for dev in p.devices)
    except (TypeError,ValueError):
        pass
    if not gpu: print('Unavailable Cycles backend',backend,'using CPU')
 r=sc.render;c=sc.cycles
 c.device='GPU' if gpu else 'CPU';r.use_persistent_data=True
 r.resolution_x=width;r.resolution_y=round(0.225*width)*2;r.resolution_percentage=100
 r.image_settings.file_format='PNG';r.image_settings.color_depth='8';r.image_settings.color_mode='RGB';r.image_settings.compression=11
 c.use_auto_tile=False;c.use_denoising=True;c.denoising_prefilter='FAST'
 c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_quality='HIGH'
 c.denoising_use_gpu=gpu
 c.samples=samps;c.use_adaptive_sampling=False;c.use_animated_seed=False;c.sample_clamp_indirect=clamp
 c.blur_glossy=1.35;c.diffuse_bounces=2;c.glossy_bounces=2;c.max_bounces=4
 r.fps=24;r.fps_base=1
 sc.render.use_file_extension=True
 s=sc
 return c,r
def perf():
 s=b.context.scene
 c,r=setup(s,1920,10)
 s.view_settings.exposure+=.28
 cam=s.objects['Hanging linen'];s.camera=cam;base=cam.location[:];q=cam.matrix_world.to_quaternion()
 for ob in s.objects:
  if ob.name in ['Outer woods','Ridge pines','Spurges','Kingswood canopy','Kingswood • umbrella pines','Windbreaks','Hedgerows','Fruit trees']: ob.hide_render=True
 for j in (0,9):
  cam.location=Vector(base)+q@Vector((0.,0.,-j*.0601))
  cam.keyframe_insert(data_path='location',frame=j+1)
 for fc in cam.animation_data.action.fcurves:
  for p in fc.keyframe_points:p.interpolation='LINEAR'
 s.frame_start=1;s.frame_end=8;s.frame_step=1
 r.filepath=str(Path('film/tests/tracking-').resolve())
 t=[time.time()]
 def status(sc):
  nt=time.time()
  print('SHOT',sc.frame_current,'in',round(nt-t[-1],4),'s',flush=True);t.append(nt)
 b.app.handlers.render_write.append(status)
 b.ops.render.render(animation=True,scene=s.name)
 print('MEAN',round((t[-1]-t[1])/(len(t)-2),4),flush=True)
if __name__=='__main__':perf()
