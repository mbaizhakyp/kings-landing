import bpy as b,sys,os,time
from math import *
from mathutils import Vector
from pathlib import Path
D=Path.cwd();env=os.environ
s=b.context.scene
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.refresh_devices()
for dev in p.devices:dev.use=dev.type=='METAL'
s.cycles.device='GPU'
sv=s.view_settings
envs={'Amber':('evening_road_01_puresky',-34.8,9.93),'Azure':('qwantani_late_afternoon_puresky',-36.,19.07),'Dawn':('citrus_orchard_puresky',-72.3,7.65)}
def world(look):
 skykey,az,el,power,energy,lighttint,exp,fog,fogcolor,skycolor,cloud,offset,sat=presets[look]
 nt=s.world.node_tree
 hdr=nt.nodes['Photographic sky'];rot=nt.nodes['Horizon'];back=next(n for n in nt.nodes if n.type=='BACKGROUND')
 lamp=b.data.objects['Afternoon sun'];layer=b.data.objects.get('Cloud shadows')
 name,deg,theta=envs[skykey]
 hdr.image=b.data.images.get(name+'_4k.hdr') or b.data.images.load(str(D/'assets'/(name+'_4k.hdr')),check_existing=True)
 rot.inputs['Rotation'].default_value=(0,0,radians(deg-az+offset))
 port=nt.nodes['Sea horizon'];port.outputs[0].default_value=tuple(v*1.0/power for v in fogcolor)+(1.,)
 ca=next(n for n in nt.nodes if n.type=='VALTORGB')
 ramp=ca.color_ramp
 for e,(w,v)in zip(ramp.elements,[(0,1.),(.015,.999),(.059,.407),(.149,0)]):
  e.position=w;e.color=(v,v,v,1)
 sharp=back.inputs['Color'].links[0].from_node
 clamp=nt.nodes.get('Clamp sky')
 if not clamp:
  clamp=nt.nodes.new('ShaderNodeVectorMath');clamp.operation='MINIMUM';clamp.name='Clamp sky';clamp.location=(-383,30)
  nt.links.new(hdr.outputs[0],clamp.inputs[0])
  tint=nt.nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.name='Sky color';tint.inputs[0].default_value=1;tint.location=(-154,77)
  nt.links.new(clamp.outputs[0],tint.inputs[1])
  color=nt.nodes.new('ShaderNodeHueSaturation');color.name='Saturation';color.location=(60,117)
  nt.links.new(tint.outputs[0],color.inputs['Color']);nt.links.new(color.outputs[0],sharp.inputs[1])
 if skykey=='Azure':clamp.inputs[1].default_value=(19.5,17.5,14.5)
 else:clamp.inputs[1].default_value=(245,185,130)
 nt.nodes['Sky color'].inputs[2].default_value=(*skycolor,1.)
 nt.nodes['Saturation'].inputs['Saturation'].default_value=sat
 back.inputs['Strength'].default_value=power
 lamp.data.energy=energy;lamp.data.color=lighttint;lamp.data.angle=radians(.68 if el>16 else .931)
 lamp.rotation_euler=Vector((cos(radians(az)),sin(radians(az)),tan(radians(el)))).to_track_quat('Z','Y').to_euler()
 if layer:
  layer.hide_render=cloud<.001
  length=1345/tan(radians(el))
  layer.location=(-31+length*cos(radians(az)),-21+length*sin(radians(az)),1430)
  layer.data.materials[0].node_tree.nodes['Cloud strength'].inputs[1].default_value=cloud
 sv.exposure=exp;s.node_tree.nodes['Coastal haze'].inputs[2].default_value=(*fogcolor,1)
 for mat in b.data.materials:
  if not mat.node_tree:continue
  if mat.node_tree.nodes.get('Atmospheric limit'):
   mat.node_tree.nodes['Atmospheric limit'].inputs['Color'].default_value=(*fogcolor,1.)
  for n in mat.node_tree.nodes:
   if n.type=='MATH' and n.location.x==-1030 and n.location.y==-970:
    multiplier=1.
    n.inputs[1].default_value=-fog*multiplier
 if env.get('LOOK'):sv.look=env['LOOK']
normal=(1,.824,.641)
white=(1,.899,.791);rose=(1,.615,.327);warm=(1,.731,.465)
air=(.431,.49,.57);haze=(.55,.595,.678);dust=(.72,.56,.437);marine=(.265,.363,.469)
cold=(.279,.371,.542);sand=(.661,.509,.357)
neutral=(1,1,1);cool=(.915,1,1.104);peach=(1.54,.956,.635);golden=(1.3,.998,.751)
presets={
 'A':('Amber',238,25,.413,9.1,normal,-.31,.000091,air,neutral,.84,-16,1.09),
 'B':('Azure',242,28,.715,7.7,white,-.25,.000094,cold,cool,.61,-6,1.12),
 'C':('Dawn',207,12,.385,9.5,rose,-.13,.000113,dust,peach,.683,-2,1.03),
 'D':('Amber',192,11,.435,8.,rose,-.188,.000123,dust,peach,.32,-2,.93),
 'E':('Dawn',268,33,.423,9.7,white,-.37,.000071,marine,neutral,.895,9,1.241),
 'F':('Azure',322,21,.713,8.22,normal,-.15,.000097,air,neutral,.831,1,1.07),
 'G':('Amber',153,10,.436,8.86,rose,-.08,.000169,dust,golden,.77,7,1.06),
 'H':('Dawn',224,15,.469,8.7,warm,-.264,.000128,air,neutral,.85,-5,1.14),
 'I':('Amber',219,18,.51,7.47,normal,-.31,.000109,air,neutral,.898,-19,1.19),
 'J':('Azure',267,36,.946,9.44,white,-.21,.000099,marine,neutral,.92,-22,1.09),
 'K':('Amber',201,9,.579,8.81,rose,-.24,.000092,dust,peach,.773,-1,1.033),
 'L':('Azure',201,18,.86,7.56,warm,-.106,.000103,(.55,.482,.4),golden,.72,1,1),
 'M':('Amber',97,13,.525,9.94,warm,-.18,.000122,(.508,.491,.45),neutral,.84,8,1.08),
 'N':('Dawn',344,12,.496,10.43,rose,-.275,.000143,sand,golden,.63,-1,1.04),
 'O':('Amber',356,14,.427,9.11,warm,-.189,.000122,(.489,.458,.443),golden,.77,5,1.08),
 'P':('Azure',79,23,.704,8.451,normal,-.244,.000122,haze,neutral,.64,4,1.126),
 'Q':('Dawn',31,8,.491,7.63,rose,-.289,.00014,(.62,.481,.36),peach,.81,-2,1.1),
 'R':('Amber',308,19,.497,8.364,normal,-.254,.000083,air,neutral,.84,0,1.176)
}
