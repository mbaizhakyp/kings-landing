# Solid viewport substitutes. All are local Blender data. No script, network
# access or add-on is needed to switch quality when rendering a camera.
import bpy as b, numpy as np, math, os,time
from collections import Counter
from math import *
from pathlib import Path
def wire_loft(rings,n=6,angular=0):
 pts=[];polys=[]
 for k,row in enumerate(rings):
  h,rx,ry,cx,cy=row
  for j in range(n):
   t=j*tau/n+angular
   pts.append((cx+rx*cos(t),cy+ry*sin(t),h));i=k*n+j;q=k*n+(j+1)%n
   if k:polys.append((i-n,q-n,q,i))
 polys+=[tuple(reversed(range(n))),tuple(range(n*(len(rings)-1),n*len(rings)))]
 return pts,polys
def boughs(key,box,faces=5):
 lo,hi=box
 x,y,z=(lo+hi)/2.;a,d,h=(hi-lo)/2
 L=lo[2]
 if key.startswith('Cupressus'):
  profile=[(0,.05),(.32,.82),(.494,1),(.643,.824),(1,.09)]
 elif key.startswith('Pinus pinea'):
  profile=[(.0,.061),(.59,.044),(.71,.894),(.9,.981),(1,.377)]
 elif key.startswith('Holm oak') or key.startswith('mesh'):
  profile=[(.0,.081),(.304,.064),(.49,.837),(.777,.965),(1,.29)]
 elif key.startswith('Holm woodland'):
  profile=[(.041,.466),(.563,1.024),(.986,.437)];faces=4
 else:
  profile=[(.0,.589),(.617,.95),(.958,.356)]
 rings=[(L+2*h*q,a*w,d*w,x,y)for q,w in profile]
 return wire_loft(rings,faces,.229)
def cropped(me,limit):
 # Preserve the tall roof planes, foundations and actual windows. Smaller
 # fittings and shutters are available in Edit Mode or the production render.
 areas=np.empty(len(me.polygons),'f');me.polygons.foreach_get('area',areas)
 idx=np.flatnonzero(areas>limit)
 if len(idx)<5:return None
 pick=[me.polygons[i]for i in idx]
 ids=np.unique(np.fromiter((v for q in pick for v in q.vertices),int))
 remap={v:i for i,v in enumerate(ids)}
 pts=[me.vertices[i].co[:]for i in ids]
 faces=[tuple(remap[v]for v in q.vertices) for q in pick]
 mat=[q.material_index for q in pick]
 return pts,faces,mat
def reduce_rock(me,box,depth=9):
 # Grid clustering retains the original outline of the scanned meshes.
 co=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',co.ravel())
 nv=np.maximum(box[1]-box[0],.0002);quant=np.rint((co-box[0])/nv*depth).astype('i')
 flat=(quant[:,0]*(depth+1)+quant[:,1])*(depth+1)+quant[:,2]
 values,inv=np.unique(flat,return_inverse=True);inv=inv.ravel()
 weight=np.bincount(inv)
 out=np.stack([np.bincount(inv,weights=c)/weight for c in co.T],axis=-1)
 tris=me.loop_triangles;me.calc_loop_triangles()
 ids=np.empty((len(me.loop_triangles),3),'i')
 me.loop_triangles.foreach_get('vertices',ids.ravel())
 pts=inv[ids];a,b0,c=pts.T
 pts=pts[(a!=b0)&(a!=c)&(b0!=c)]
 dedup,uniq=np.unique(np.sort(pts,axis=1),axis=0,return_index=True)
 return out.tolist(),pts[uniq].tolist()
def prepare_workbench():
 mats=b.data.materials;scene=b.context.scene
 material=lambda name:next((m for m in mats if name in m.name),None)
 moss=material('Leaf 01');leaf=material('Leaf 03');oak=material('Leaf 05');trunk=material('Oak decking');stone=material('Weathered limestone') or material('Coastal limestone')
 cache={}
 def proxy(me,kind=''):
  if me in cache:return cache[me]
  name=me.name;mat=me.materials[0] if len(me.materials) else None
  co=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',co.ravel())
  if not len(co):return me
  box=(co.min(0),co.max(0));lo,hi=box;mid=(hi+lo)/2
  a,d,h=(hi-lo)/2
  x,y,z=mid
  inds=None
  if name.startswith(('Merchant house',)):
   pts,faces,inds=cropped(me,.769)
  elif name.startswith(('Civilian','Guard •','Cleric','Crew •')):
   # Compact figures in foreground squares.
   profile=[(0,.117),(.819,.189),(1.335,.249),(1.472,.109),(1.641,.105),(1.735,.062)]
   pts,faces=wire_loft([(Z0,w,w*.781,0,0)for Z0,w in profile],5,.153)
   mat=material('Deep madder') if name.startswith('Guard') else next((q for q in me.materials if 'Dyed cloth' in q.name),trunk)
  elif name.startswith(('Plane.00','drone_rock','coastal_cliff','low.','moss rock','Plane')) and (kind=='stone' or name.startswith(('drone_rock','coastal_cliff','moss rock'))):
   pts,faces=reduce_rock(me,box,16 if len(me.polygons)>72000 else 7)
   mat=stone
  elif name.startswith('Study •') and any(q in name for q in ['wine_barrel','crate','pot','basket','lantern']):
   pts,faces=wire_loft([(lo[2],a*.94,d*.94,x,y),(z,a,d,x,y),(hi[2],a*.863,d*.863,x,y)],6 if 'barrel' in name else 4,.78)
   mat=trunk
  elif name.startswith(('Cupressus','Holm ','Pinus','Macchia','Plane','mesh','Study • flower','Study • periwinkle','low.')):
   pts,faces=boughs(name,box);mat=oak if name.startswith('mesh') else moss if name.startswith(('Cupressus','Macchia','Pinus')) else leaf
  else:
   return me
  if len(faces)<4:return me
  new=b.data.meshes.new('Preview • '+name);new.from_pydata(pts,[],faces)
  if inds is not None:
   for m in me.materials:new.materials.append(m)
   new.polygons.foreach_set('material_index',np.asarray(inds,'i'))
  elif mat:new.materials.append(mat)
  new.update()
  cache[me]=new;return new
 # Directly placed repeated detail gets a shared display-only modifier.
 # The original geometry is available while editing the source object.
 source={}
 counts=Counter(o.data for o in scene.objects if o.type=='MESH')
 for ob in list(scene.objects):
  if ob.type!='MESH' or ob.modifiers or len(ob.data.polygons)<512:continue
  me=ob.data
  if len(me.polygons)*counts[me]<22058:continue
  stoneAsset=any('rock' in m.name.lower() or 'cliff' in m.name.lower() for m in me.materials if m)
  matname=me.materials[0].name if me.materials and me.materials[0]else ''
  # Rock strips have long, dense boundary edges even where the UV name is generic.
  kind='stone' if stoneAsset or (ob.users_collection and ob.users_collection[0].name.startswith('01') and me.name.startswith(('Plane','low')))else ''
  small=proxy(me,kind)
  if small==me:continue
  if me not in source:
   template=b.data.objects.new(small.name,small)
   group=b.data.node_groups.new('Draft • '+me.name,'GeometryNodeTree')
   group.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
   group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
   ii=group.nodes.new('NodeGroupInput');ii.location=(-470,380)
   info=group.nodes.new('GeometryNodeObjectInfo');info.location=(-373,198)
   info.inputs['Object'].default_value=template;info.transform_space='ORIGINAL'
   out=group.nodes.new('NodeGroupOutput');out.location=(13,175)
   group.links.new(info.outputs['Geometry'],out.inputs[0])
   source[me]=group
  md=ob.modifiers.new('Preview only • disable for full mesh','NODES');md.show_render=False;md.show_in_editmode=False;md.node_group=source[me]
 # A second Collection Info node supplies cheaper objects to instanced fields.
 # Is Viewport selects them in Solid and rendered interactive previews.
 kit={}
 for ob in scene.objects:
  if ob.type!='MESH' or not ob.modifiers or len(ob.data.polygons):continue
  nt=ob.modifiers[0].node_group
  lib=next((v for v in nt.nodes if v.type=='COLLECTION_INFO'),None)
  if not lib:continue
  pool=lib.inputs['Collection'].default_value
  inf=next(v for v in nt.nodes if v.type=='INSTANCE_ON_POINTS')
  keys=tuple(child.data for child in sorted(pool.objects,key=lambda x:x.name))
  models=tuple(proxy(m)for m in keys)
  if keys==models:continue
  if models not in kit:
   col=b.data.collections.new('Draft • '+ob.name)
   for j,me in enumerate(models):
    to=b.data.objects.new('%03d • '%j+me.name,me);col.objects.link(to)
   kit[models]=col
  lib.location=(-1018,238);lib.label='Final render'
  draft=nt.nodes.new('GeometryNodeCollectionInfo');draft.inputs['Collection'].default_value=kit[models]
  draft.inputs['Separate Children'].default_value=True;draft.location=(-1018,-121);draft.label='Viewport'
  test=nt.nodes.new('GeometryNodeIsViewport');test.location=(-1280,773)
  c=nt.interface.new_socket(name='Full detail in viewport',in_out='INPUT',socket_type='NodeSocketBool');c.default_value=False
  gi=next(v for v in nt.nodes if v.type=='GROUP_INPUT');gi.location=(-1278,562)
  gate=nt.nodes.new('FunctionNodeBooleanMath');gate.operation='NIMPLY';gate.location=(-962,657)
  nt.links.new(test.outputs[0],gate.inputs[0]);nt.links.new(gi.outputs['Full detail in viewport'],gate.inputs[1])
  choice=nt.nodes.new('GeometryNodeSwitch');choice.input_type='GEOMETRY';choice.location=(-664,188);choice.label='Draft in viewport'
  nt.links.new(gate.outputs[0],choice.inputs[0]);nt.links.new(lib.outputs[0],choice.inputs[1]);nt.links.new(draft.outputs[0],choice.inputs[2]);nt.links.new(choice.outputs[0],inf.inputs['Instance'])
  if len(ob.data.vertices)>13000:
   # Thin the farthest woodland masses in the interactive draft.
   idx=nt.nodes.new('GeometryNodeInputIndex');idx.location=(-914,985)
   testid=nt.nodes.new('ShaderNodeMath');testid.operation='MODULO';testid.location=(-663,997);testid.inputs[1].default_value=5
   cull=nt.nodes.new('GeometryNodeDeleteGeometry');cull.domain='POINT';cull.location=(-412,839)
   nt.links.new(idx.outputs[0],testid.inputs[0]);nt.links.new(testid.outputs[0],cull.inputs['Selection'])
   nt.links.new(gi.outputs[0],cull.inputs['Geometry'])
   keep=nt.nodes.new('GeometryNodeSwitch');keep.input_type='GEOMETRY';keep.location=(-199,611)
   nt.links.new(gate.outputs[0],keep.inputs[0]);nt.links.new(gi.outputs[0],keep.inputs[1]);nt.links.new(cull.outputs[0],keep.inputs[2]);nt.links.new(keep.outputs[0],inf.inputs['Points'])
 print('Viewport stand-ins',len(cache),sum(len(m.polygons) for m in cache.values()),'display groups',len(source),'instance groups',len(kit),flush=True)
 scene.world.color=(.342,.415,.501)
 cloud=b.data.objects.get('Cloud shadows')
 if cloud:cloud.hide_set(True);cloud.hide_viewport=True
 # The volume envelopes are only useful in the render.
 for ob in scene.objects:
  if ob.name.startswith('Kitchens') or ob.name.startswith('Plumes') or ob.name.startswith('Hearth smoke') or 'smoke' in ob.name.lower():ob.hide_viewport=True
 for area in b.context.screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active;v.shading.background_type='WORLD';v.shading.color_type='MATERIAL';v.shading.cavity_type='SCREEN'
   v.shading.show_cavity=True;v.shading.show_shadows=False;v.shading.show_specular_highlight=True
   v.shading.curvature_ridge_factor=.546;v.shading.curvature_valley_factor=1.196
prepare_workbench()
if os.environ.get('SAVEPROXY'):
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(Path(os.environ['SAVEPROXY']).resolve()),compress=True)
