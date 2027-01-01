import bpy as b,sys,os,time,math
from pathlib import Path
from mathutils import Quaternion,Vector
from math import radians,pi
sys.path.insert(0,str(Path('film').resolve()))
from path import compose
from cycle import setup
def animate(s,cam,rows):
 cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36;cam.data.type='PERSP';cam.data.clip_start=.054;cam.data.clip_end=31000
 cam.rotation_mode='QUATERNION';cam.data.dof.use_dof=any(r['fstop'] for r in rows)
 last=None
 for fr,r in enumerate(rows,1):
  cam.location=r['eye'];cam.data.shift_y=r['shift'];cam.data.lens=r['lens']
  q=Quaternion((0,0,1),-radians(r['yaw']))@Quaternion((1,0,0),pi/2+radians(r['pitch']))@Quaternion((0,0,1),radians(r['roll']))
  if last and last.dot(q)<0:q.negate()
  cam.rotation_quaternion=q;last=q
  for attr in ['location','rotation_quaternion']:cam.keyframe_insert(data_path=attr,frame=fr)
  for attr in ['lens','shift_y']:cam.data.keyframe_insert(data_path=attr,frame=fr)
  if cam.data.dof.use_dof:
   cam.data.dof.aperture_fstop=r['fstop']or 256.;cam.data.dof.focus_distance=r['focus']
   for attr in ['dof.aperture_fstop','dof.focus_distance']:cam.data.keyframe_insert(data_path=attr,frame=fr)
 for block in (cam,cam.data):
  for fc in block.animation_data.action.fcurves:
   for p in fc.keyframe_points:p.interpolation='LINEAR'
 s.frame_start=1;s.frame_end=len(rows);s.frame_step=1
 s.camera=cam
def camera(s):
 cam=b.data.objects.new('Traversal',b.data.cameras.new('Prime • 36mm sensor'))
 s.collection.objects.link(cam);return cam
def shot(sid): return next(s for s in b.data.scenes if s.get('Lighting variant')==sid)
def test(args):
 d=Path('film/previews').resolve()
 name,light,w,num,add,probes,*parts=args
 s=shot(light);c,r=setup(s,int(w),int(num))
 s.view_settings.exposure+=float(add)
 if os.environ.get('SUN'):
  obj=next(o for o in s.objects if o.type=='LIGHT'and o.data.type=='SUN')
  az,el=map(float,os.environ.get('SUN').split(','))
  obj.rotation_euler=(radians(90-el),0,radians(az+90))
 labels=[(k,t) for k in parts for t in map(float,probes.split(','))]
 frames=[compose(k,t)for k,t in labels];animate(s,camera(s),frames)
 r.filepath=str(d/(name+'-'))
 t0=[time.time()]
 def status(scene):
  k,t=labels[scene.frame_current-1];now=time.time()
  print(f'TEST {name}-{scene.frame_current:04d} {k} {t} {now-t0[-1]:.2f}s',flush=True);t0.append(now)
 b.app.handlers.render_write.append(status)
 b.ops.render.render(animation=True,scene=s.name)
if __name__=='__main__':test(sys.argv[sys.argv.index('--')+1:])
