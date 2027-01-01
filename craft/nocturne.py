# Window groups are attached to the actual masonry. Faces share a light level
# inside one pane. In linked scenes the scene property controls all of them.
import bpy as b, numpy as np, math, os, random
from mathutils import Vector
from pathlib import Path
from math import *
def shader_attr(t,key,u,v,kind='VIEW_LAYER'):
 a=t.nodes.new('ShaderNodeAttribute');a.attribute_type=kind;a.name=a.label=key;a.attribute_name=key
 a.location=(u,v)
 return a
def scalar(t,op,left,right,x,y):
 n=t.nodes.new('ShaderNodeMath');n.operation=op;n.location=(x,y)
 for i,p in enumerate((left,right)):
  if isinstance(p,b.types.NodeSocket):t.links.new(p,n.inputs[i])
  else:n.inputs[i].default_value=p
 return n.outputs[0]
def view_atmosphere():
 count=0
 for m in b.data.materials:
  t=m.node_tree
  if not t:continue
  for n in list(t.nodes):
   if n.type=='MATH' and n.location.x==-1030 and n.location.y==-970:
    air=shader_attr(t,'Haze density',-1921,-1018)
    k=scalar(t,'MULTIPLY',air.outputs['Fac'],-.0001,-1668,-1011)
    t.links.new(k,n.inputs[1]);count+=1
   elif n.name=='Atmospheric limit':
    air=shader_attr(t,'Horizon color',-233,-1937)
    t.links.new(air.outputs['Color'],n.inputs['Color'])
   elif n.name=='Open water absorption':
    air=shader_attr(t,'Offshore contrast',-1654,-1824)
    t.links.new(air.outputs['Fac'],n.inputs[1])
   elif n.name=='Deep water tint':
    air=shader_attr(t,'Open sea color',-1579,-2473)
    for l in list(n.outputs[0].links):t.links.new(air.outputs['Color'],l.to_socket)
    t.nodes.remove(n)
 print('Scalar fog lookup count',count,flush=True)
def lamp_field(scene):
 # Apertures are polygonal, including Gothic arches. The attribute stores
 # brightness, not a baked-in time of day. It remains editable in Blender.
 gen=np.random.default_rng(857)
 col='Lit panes'
 recipes={
 '06 • Hearth':(1.,2.86,(1.,.386,.102)),
 '06 • Lamplight':(1.,6.27,(1.,.423,.108)),
 '06 • Beacon flame':(1.,7.1,(1.,.491,.232)),
 '04 • Smoked glass':(.294,1.818,(1.,.459,.159)),
 '04 • Deep recess':(.166,1.983,(1.,.381,.073)),
 '04 • Oak under shadow':(.162,1.26,(1.,.373,.112)),
 '04 • Cathedral glass I':(.667,.641,(1.,.391,.123)),
 '04 • Cathedral glass II':(.826,.72,(.486,.672,1.)),
 '04 • Cathedral glass III':(.841,.99,(1.,.397,.102))}
 count=0
 for me in b.data.meshes:
  if len(me.polygons)==0 or me.name.startswith('Preview •'):continue
  slots=[(i,m.name)for i,m in enumerate(me.materials)if m and m.name in recipes]
  if not slots:continue
  n=len(me.polygons)
  ix=np.empty(n,'i');me.polygons.foreach_get('material_index',ix)
  normal=np.empty((n,3),'f');me.polygons.foreach_get('normal',normal.ravel())
  centers=np.empty((n,3),'f');me.polygons.foreach_get('center',centers.ravel())
  area=np.empty(n,'f');me.polygons.foreach_get('area',area)
  values=np.zeros(n,'f')
  colnames=me.name.lower()
  maison=me.name.startswith('Merchant house')
  keep=any(v in colnames for v in ['court','lantern','throne','high keep','lower terraces','privy','high bridges','galler','upper','lancets','chapel','tower','belfry','solar','apse','corbel','sunlit','apartments','finial','royal','ward','carillon','gilded','arches','hoods','entrances','watch','crown'])
  if any(key in colnames for key in ['ruins','dragonpit','ship','cauldron','barrel','tunnel','gull','cleric','courtier','civilian','guard','sailor','crew','cloak','scrub','antique','market stock','flower','cart','pilot','well','effigy','boat','carrack']):continue
  for i,name in slots:
   chance,strength,tint=recipes[name]
   idx=np.flatnonzero(ix==i)
   if not len(idx):continue
   light=gen.uniform(.416,1.15,len(idx))**1.613
   key=normal[idx];areas=area[idx]
   if name.startswith('06'):
    mask=np.ones(len(idx),bool)
   elif 'Cathedral' in name:
    mask=(np.abs(key[:,2])<.2)
    if 'lantern' in colnames:light[:]=6.496
    elif 'throne' in colnames or 'apse' in colnames or 'dome'in colnames:
     light=.46+.29*np.sin(centers[idx,2]*.174+2.13)**2
    else:light*=.681
   else:
    if keep:chance=.409 if 'Smoked' in name else .28
    if maison:chance=.19 if 'Smoked' in name else .054
    if 'Deep' in name and ('gate' in colnames or 'terrace' in colnames or 'foundation' in colnames):chance=.098
    if 'dome' in colnames:chance=.284
    mask=(np.abs(key[:,2])<.167)&(areas>.517)&(areas<(10.8 if keep else 5.1))&(gen.uniform(0,1,len(idx))<chance)
    if not maison:
     mask&=centers[idx,2]>2.814
   values[idx[mask]]=light[mask]
  if values.max()<.0001:continue
  att=me.attributes.get(col) or me.attributes.new(col,'FLOAT','FACE');att.data.foreach_set('value',values)
  count+=np.count_nonzero(values)
 print('Face lights',count,flush=True)
 for name,(rate,strength,tint) in recipes.items():
  m=b.data.materials.get(name)
  if not m:continue
  t=m.node_tree;p=t.nodes.get('Principled BSDF')
  if not p:continue
  m.cycles.emission_sampling='NONE'
  idx=shader_attr(t,col,-1822,-3322,'GEOMETRY')
  lamp=shader_attr(t,'Candlelight',-1822,-3057)
  q=t.nodes.new('ShaderNodeObjectInfo');q.location=(-1821,-3621)
  ob=scalar(t,'MULTIPLY_ADD',q.outputs['Random'],.961,-1557,-3597)
  ob.node.inputs[2].default_value=.553
  q=scalar(t,'MULTIPLY',lamp.outputs['Fac'],idx.outputs['Fac'],-1538,-3120)
  q=scalar(t,'MULTIPLY',q,ob,-1271,-3192)
  q=scalar(t,'MULTIPLY',q,strength,-1032,-3283)
  # The glow varies on the scale of rooms and on small pieces of glass.
  world=t.nodes.new('ShaderNodeNewGeometry');world.location=(-2016,-3906)
  glass=t.nodes.new('ShaderNodeTexNoise');glass.label='Ripples in the glass'
  glass.location=(-1816,-3924)
  glass.inputs['Scale'].default_value=.419 if 'Cathedral' in name else .682
  glass.inputs['Detail'].default_value=4.12;glass.inputs['Roughness'].default_value=.654
  t.links.new(world.outputs['Position'],glass.inputs['Vector'])
  cm=t.nodes.new('ShaderNodeValToRGB');cm.location=(-1536,-3911);cm.label='Uneven interior light'
  lut=cm.color_ramp
  lut.elements[0].position=.213;lut.elements[0].color=(.09,.035,.014,1.)
  lut.elements[1].position=.796;lut.elements[1].color=(1.713,1.906,2.699,1.)
  mid=lut.elements.new(.514);mid.color=(1.067,.904,.799,1.)
  t.links.new(glass.outputs['Fac'],cm.inputs['Fac'])
  pane=t.nodes.new('ShaderNodeMixRGB');pane.blend_type='MULTIPLY';pane.inputs[0].default_value=.218 if name.startswith('06')else .818
  pane.inputs[1].default_value=(*tint,1.);pane.location=(-1046,-3877)
  t.links.new(cm.outputs[0],pane.inputs[2]);t.links.new(pane.outputs[0],p.inputs['Emission Color'])
  t.links.new(q,p.inputs['Emission Strength'])
def luminaries(scene,collection,key=1.,dim=False):
 rng=random.Random(32401)
 def point(name,x,y,z,watts,radius=.34,limit=19.,color=(1.,.301,.061)):
  tag=name+' • firelight'
  light=b.data.lights.new(tag,'POINT');light.color=color;light.energy=key*watts
  light.shadow_soft_size=radius;light.use_custom_distance=True;light.cutoff_distance=limit
  ob=b.data.objects.new(tag,light);ob.location=(x,y,z)
  collection.objects.link(ob);return ob
 def keep(x,y):
  a=-.176;return x*cos(a)+y*sin(a),14+x*sin(a)-y*cos(a)
 # Pools of firelight at suspended brackets on the palace approach.
 for ob in list(scene.objects):
  if ob.type!='MESH' or not (ob.name.startswith('Hanging lantern') or 'wooden_lantern' in ob.data.name):continue
  x,y,z=ob.location;k=ob.scale.z
  point('Lantern',x,y,z+k*.128,76.+63.*k,.367,12.)
 # Lights on a selection of the avenues. The actual lantern glass is emissive.
 obj=scene.objects.get('Wayside lamps')
 if obj:
  me=obj.data
  for i,vert in enumerate(me.vertices):
   if rng.random()<.368:continue
   x,y,z=vert.co;k=me.attributes['size'].data[i].vector[0];r=me.attributes['turn'].data[i].vector[2]
   point('Street',x+.646*k*cos(r),y+.646*k*sin(r),z+2.813*k,121.,.265,12.5)
 # Shielded lights cast an upward fan over the hall and entrance towers.
 torches=[
  (-278,7,27,116),(-278,29,27,116),(-228.61,13,49.5,241),(-228.61,22.21,49.5,241),
  (-151.8,12.09,66.61,227),(-151.8,23.8,66.61,227),(-141.19,13.39,67.19,123),(-141.23,22.71,67.19,123),
  (-102.,8.47,73.6,81),(-73.63,-5.44,83.38,431),(-73.34,2.04,83.38,431),
  (-48.,-54.,142.51,1051),(-48.,-54.,146.327,563),
  (-48.,-16.,88.44,372),(-48.,36.4,90.76,513),(-3.12,48.61,116.012,866),
  (9.21,-2.21,163.,973),(86.72,13.317,149.1,761),(76.,33.,123.03,846),
  (89.8,-19.27,168.6,184),(82.71,40.27,170.,259)]
 # Small bowls on the roof walk and light shining up at the vaulted bridge.
 torches += [(84.616,42.831,167.983,379.),(90.57,49.7,166.7,286.),(88.,24.71,138.6,514.),
 (70.07,-19.147,174.2,637.),(66.81,-19.34,147.36,824.),
 (49.,-19.5,127.41,638.),(49.,-19.5,166.11,732.),(48.,44.812,169.64,725.)]
 for dx in [-1.,1.]:
  for dy in [-1.,1.]:
   torches.append((49.+15.605*dx,14.+16.89*dy,202.877,204.))
 for x,y,z,energy in torches:point('Castle',*keep(x,y),z,energy,.417 if energy<493 else 1.67,29.)
 for sx in [-1,1]:
  for dx,y,z,w in [(6.33,285.884,60.58,198),(7.089,302.7,65.481,168),(9.22,317.9,70.721,264),(8.1,333.7,77.,218),(8.1,345.7,77.1,332),(16.6,343.37,81.41,461),(24.61,293.4,69.,235)]:
   point('Pilgrims',-1095+sx*dx,y,z,w,.359,19.5)
 for j in range(14):
  t=j*tau/14
  point('Lantern tower',-1095+38.04*cos(t),398+38.04*sin(t),123.5,471.,.569,29.)
 for x,y in [(-1171.37,245.9),(-1179.11,422.51),(-533.8,275.1)]:
  z=61.418 if x>-800 else 76.12 if x>-1175 else 106.447
  point('Belfry',x,y,z,178,.24,23.)
 print('Light pools',len(collection.objects),flush=True)
def afterglow(sc,strength=.213):
 t=sc.node_tree;out=t.nodes.get('Composite') or next(q for q in t.nodes if q.type=='COMPOSITE')
 n=t.nodes.new('CompositorNodeGlare');n.location=(217,147);n.glare_type='FOG_GLOW'
 n.quality='HIGH'
 n.inputs['Threshold'].default_value=.567;n.inputs['Smoothness'].default_value=.491
 n.inputs['Size'].default_value=.214;n.inputs['Strength'].default_value=strength
 n.inputs['Saturation'].default_value=.97
 t.links.new(t.nodes['Coastal haze'].outputs[0],n.inputs['Image'])
 out.location=(539,167);t.links.new(n.outputs['Image'],out.inputs['Image'])
