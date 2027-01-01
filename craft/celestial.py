# Lighting study and production rig. The scene is duplicated by reference.
# All structures, districts, people, vegetation and ships remain shared.
import bpy as b,sys,os,time,math
from pathlib import Path
from mathutils import Vector
from math import *
D=Path.cwd()
env=os.environ
exec((D/'craft/golden.py').read_text())
exec((D/'craft/nocturne.py').read_text())
presets.update({
 'S':('Azure',290,34,.546,9.42,(1.,.892,.732),-.24,.000069,(.332,.472,.655),(.733,1.051,1.406),.833,-18,1.23),
 'T':('Dawn',299,21,.395,11.,(1.,.797,.582),-.311,.000074,(.337,.409,.514),(.889,1.,1.177),.649,12,1.28),
 'U':('Dawn',159,11,.434,8.75,(1,.664,.396),-.206,.000113,(.756,.572,.433),(1.392,.959,.643),.821,-34,1.13),
 'V':('Amber',156,17,.528,10.09,(1.,.691,.411),-.19,.000098,(.633,.522,.411),(1.277,.947,.676),.874,-49,1.159),
 'W':('Dawn',145,13,.448,10.43,(1.,.678,.397),-.141,.000099,(.579,.469,.403),(1.58,1.077,.827),.607,-66,1.103),
 'X':('Amber',243,21,.083,.866,(.464,.623,1.),.341,.000096,(.043,.086,.172),(.416,.684,1.481),.66,-49,.86),
 'Y':('Dawn',184,8,.107,1.048,(1.,.437,.177),.051,.000114,(.117,.137,.179),(.558,.689,1.383),.573,-23,1.29),
 'Z':('Azure',324,32,.077,.687,(.444,.596,1.),.173,.000088,(.028,.058,.102),(.387,.526,1.062),.751,-22,.85)
})
def lights(scene,look,sun,cloud):
 skykey,az,el,power,energy,lighttint,exp,fog,fogcolor,skycolor,weight,offset,sat=presets[look]
 nt=scene.world.node_tree;hdr=nt.nodes['Photographic sky'];rot=nt.nodes['Horizon'];back=next(n for n in nt.nodes if n.type=='BACKGROUND')
 name,deg,theta=envs[skykey]
 im=b.data.images.get(name+'_4k.hdr') or b.data.images.load(str(D/'assets'/(name+'_4k.hdr')),check_existing=True)
 hdr.image=im
 rot.inputs['Rotation'].default_value=(0,0,radians(deg-az+offset))
 nt.nodes['Sea horizon'].outputs[0].default_value=tuple(v/power for v in fogcolor)+(1.,)
 ramp=next(n.color_ramp for n in nt.nodes if n.type=='VALTORGB')
 q=.755 if look in 'EST'else 1.544 if look in 'UY'else 1.
 for e,(w,v)in zip(ramp.elements,[(0,1.),(.015*q,.999),(.059*q,.407),(.149*q,0)]):
  e.position=w;e.color=(v,v,v,1)
 sharp=back.inputs['Color'].links[0].from_node
 crop=nt.nodes.get('Clamp sky')
 if not crop:
  crop=nt.nodes.new('ShaderNodeVectorMath');crop.operation='MINIMUM';crop.name='Clamp sky';crop.label='Solar disc clipping';crop.location=(-401,153)
  nt.links.new(hdr.outputs[0],crop.inputs[0])
  tint=nt.nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.name='Sky color';tint.inputs[0].default_value=1;tint.location=(-166,157)
  nt.links.new(crop.outputs[0],tint.inputs[1])
  hue=nt.nodes.new('ShaderNodeHueSaturation');hue.name='Saturation';hue.location=(62,142)
  nt.links.new(tint.outputs[0],hue.inputs['Color']);nt.links.new(hue.outputs[0],sharp.inputs[1])
 crop.inputs[1].default_value=(5.51,4.61,3.12) if look in 'WUV'else (17.56,16.,11.46)if skykey=='Azure' else (10.9,8.661,4.651)if look in 'XYZ'else (231,183,135)
 nt.nodes['Sky color'].inputs[2].default_value=(*skycolor,1.)
 nt.nodes['Saturation'].inputs['Saturation'].default_value=sat
 back.inputs['Strength'].default_value=power
 sun.data.energy=energy;sun.data.color=lighttint;sun.data.angle=radians(.686 if el>16 else .948)
 sun.rotation_euler=Vector((cos(radians(az)),sin(radians(az)),tan(radians(el)))).to_track_quat('Z','Y').to_euler()
 if cloud:
  cloud.hide_render=weight<.001;cloud.hide_viewport=True
  length=1345/tan(radians(el))
  cloud.location=(-31+length*cos(radians(az)),-21+length*sin(radians(az)),1430)
  cloud.data.materials[0].node_tree.nodes['Cloud strength'].inputs[1].default_value=weight
 scene.view_settings.exposure=exp
 scene.node_tree.nodes['Coastal haze'].inputs[2].default_value=(*fogcolor,1)
 def property_(name,value,low=0.,high=4.,text=''):
  scene[name]=value
  ui=scene.id_properties_ui(name)
  if type(value)==list:ui.update(min=0.,max=1.,subtype='COLOR',description=text)
  else:ui.update(min=low,max=high,soft_min=low,soft_max=high,description=text,precision=3)
 absorption,watertint={
  'S':(.967,(.024,.137,.271)), 'T':(.931,(.024,.084,.173)),
  'E':(.877,(.027,.111,.216)), 'M':(.658,(.037,.113,.144)),
  'U':(.356,(.06,.091,.127)), 'V':(.478,(.039,.123,.161)), 'W':(.313,(.086,.127,.163)),
  'X':(.774,(.021,.067,.184)), 'Y':(.563,(.036,.037,.11)), 'Z':(.647,(.024,.087,.196))
 }.get(look,(.663,(.034,.128,.19)))
 property_('Haze density',fog*1e4,0.,3.,'Marine extinction per ten kilometres. Higher values soften the distant hills.')
 property_('Horizon color',list(fogcolor),text='Linear light at the outer limit of the water, matched to the atmosphere.')
 property_('Offshore contrast',absorption,0.,1.,'Weight of the deep-water shader in the far distance.')
 property_('Open sea color',list(watertint),text='The color of the deep-water lobe.')
 strength={'X':.726,'Y':.783,'Z':.349}.get(look,0.)
 property_('Candlelight',float(strength),0.,3.,'Window brightness. Square and street lights are grouped under Light and atmosphere.')
 scene['Lighting variant']=look
 if look in 'XYZ':
  afterglow(scene,.214 if look=='X' else .275 if look=='Z' else .171)
def make_scenes(variants,main):
 view_atmosphere()
 lamp_field(main)
 origin=b.data.objects['Afternoon sun'];cover=b.data.objects['Cloud shadows']
 lighting=origin.users_collection[0]
 print('Lighting collection',lighting.name,'members',len(lighting.objects),flush=True)
 ctx={};srcname=main.name
 main.name='01   •   Blackwater'
 for j,(look,title,view)in enumerate(variants):
  if j==0:
   sc=main;sol=origin;sky=cover
  else:
   sc=main.copy();sc.collection.children.unlink(lighting)
   lampgroup=b.data.collections.new('09  |  Light and atmosphere   •   '+title);sc.collection.children.link(lampgroup)
   sol=origin.copy();sol.data=origin.data.copy();sol.name=title+' • sun';lampgroup.objects.link(sol)
   sky=cover.copy();sky.data=cover.data.copy();sky.data.materials[0]=cover.data.materials[0].copy();sky.name=title+' • cloud layer';lampgroup.objects.link(sky)
   sc.world=main.world.copy();sc.world.name=title+' • sky'
  sc.name='%02d   •   %s'%(j+1,title);sc.camera=b.data.objects[view]
  sc.render.filepath='//'+view;sc.cycles.device='CPU'
  sc.render.use_persistent_data=False
  sc.cycles.adaptive_threshold=.011
  sc.render.resolution_x=3840;sc.render.resolution_y=2160
  sc.cycles.samples=144;sc.cycles.use_adaptive_sampling=True
  sc.render.image_settings.compression=18
  for n in sc.node_tree.nodes:
   if n.type=='R_LAYERS':n.scene=sc
  if look in 'XYZ':
   group=b.data.collections.new('09.1  •  Lanterns in the streets   •   '+title);sc.collection.children.link(group)
   luminaries(sc,group,{'X':.768,'Y':.866,'Z':.426}[look])
  ctx[look]=(sc,sol,sky)
 # Apply lighting after copying so each starts with a clean compositor.
 for key,(sc,sun,cld) in ctx.items():lights(sc,key,sun,cld)
 return {k:row[0]for k,row in ctx.items()}
names={'A':('Blackwater','Blackwater'),'E':('High sun','Bells'),'S':('The northern wind','Bells'),'T':('Cobalt','Bells'),'M':('First light','Aegon'),'V':('Golden hour','Straits'),'W':('Golden hour','Breakwater'),'U':('Evening','Breakwater'),'X':('Blue hour','Bells'),'Y':('Embers','Highcourt'),'Z':('Nightfall','Bells')}
if __name__=='__main__':
 if env.get("EDITION"):exec((D/'craft/finalcorners.py').read_text())
 series=[x.split(':')for x in (env.get('SERIES') or 'A:Blackwater').split('/')]
 variants=list(dict.fromkeys(env.get('KEYS',''.join(k for k,_ in series))))
 scene_set=make_scenes([(key,*names[key]) for key in variants],s)
 if env.get('WRITE'):
  b.context.preferences.filepaths.save_version=0
  b.ops.file.pack_all()
  b.ops.wm.save_as_mainfile(filepath=str((D/env['WRITE']).resolve()),compress=True)
 if env.get('SERIES'):
  for keys,views in series:
   for key in keys:
    sc=scene_set[key]
    W=int(env.get('W','980'));sc.render.resolution_x=W;sc.render.resolution_y=int(W*9//16);sc.cycles.samples=int(env.get('N','8'));sc.render.use_persistent_data=False
    sc.cycles.device='GPU';sc.cycles.use_adaptive_sampling=False
    for view in views.split(','):
     sc.camera=b.data.objects[view]
     sc.render.filepath=str(D/'tests'/(env['TAG']+'-'+view+'-'+key+'.png'))
     b.ops.render.render(write_still=True,scene=sc.name)
