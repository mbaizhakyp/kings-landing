def rgb(c):return (*c,1.) if len(c)==3 else c
def node(nt,kind,x,y,name=None):
 a=nt.nodes.new('ShaderNode'+kind);a.location=(x,y)
 if name:a.label=a.name=name
 return a
def feed(nt,src,dst):
 if isinstance(src,b.types.NodeSocket):nt.links.new(src,dst)
 else:dst.default_value=src
def mathnode(nt,op,left,right,x,y):
 m=node(nt,'Math',x,y);m.operation=op;feed(nt,left,m.inputs[0]);feed(nt,right,m.inputs[1]);return m.outputs[0]
def blend(nt,op,a,d,t,x,y):
 v=node(nt,'MixRGB',x,y);v.blend_type=op
 for i,p in enumerate((t,a,d)):feed(nt,p,v.inputs[i])
 return v.outputs[0]
def color_ramp(nt,source,stops,x,y):
 c=node(nt,'ValToRGB',x,y);cr=c.color_ramp
 for i,(pos,color) in enumerate(stops):
  point=cr.elements[i] if i<2 else cr.elements.new(pos)
  point.position=pos;point.color=rgb(color)
 feed(nt,source,c.inputs[0]);return c.outputs[0]
def mulvec(nt,src,scale,x,y):
 v=node(nt,'VectorMath',x,y);v.operation='MULTIPLY'
 feed(nt,src,v.inputs[0]);feed(nt,scale,v.inputs[1]);return v.outputs[0]
def noisetex(nt,src,scale,x,y,D=4,rough=.59,dist=0):
 t=node(nt,'TexNoise',x,y);t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=D;t.inputs['Roughness'].default_value=rough;t.inputs['Distortion'].default_value=dist;feed(nt,src,t.inputs[0]);return t.outputs[0]
def stone_image(name,kind):
 p=D/'assets'/(name+kind+'.jpg')
 if not p.is_file():p=D/(name+kind+'.jpg')
 img=b.data.images.load(str(p),check_existing=True)
 if kind!='Diffuse':img.colorspace_settings.name='Non-Color'
 return img
def boxtex(nt,source,tex,chan,x,y):
 v=node(nt,'TexImage',x,y);v.projection='BOX';v.projection_blend=.12
 v.image=stone_image(tex,chan);nt.links.new(source,v.inputs[0]);return v.outputs[0]
def normal(nt,P,heights,amp,x,y,strength=.72,base=None):
 q=node(nt,'Bump',x,y);q.inputs['Strength'].default_value=strength;q.inputs['Distance'].default_value=amp
 feed(nt,heights,q.inputs['Height'])
 if base:feed(nt,base,q.inputs['Normal'])
 if P:nt.links.new(q.outputs[0],P.inputs['Normal'])
 return q.outputs[0]
def surface(name,c,t=None,size=6,bump=.036,rough=.76,weather=0,metal=0,object_color=None,flat=False):
 m=b.data.materials.new(name);m.diffuse_color=rgb(object_color or tuple(min(1,q*(.43 if t else 1)) for q in c));m.use_nodes=True
 nt=m.node_tree;p=nt.nodes['Principled BSDF'];p.location=(280,140);nt.nodes['Material Output'].location=(620,150)
 p.inputs['Base Color'].default_value=rgb(c);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if not t and not weather:return m
 pos=node(nt,'TexCoord',-1480,20).outputs['Object']
 base=rgb(c)
 if t:
  v=mulvec(nt,pos,tuple(1/a for a in size) if isinstance(size,tuple) else (1/size,)*3,-1280,130)
  tex=boxtex(nt,v,t,'Diffuse',-970,180)
  base=blend(nt,'MULTIPLY',tex,rgb(c),1,-585,130)
  if bump>0:
   dis=boxtex(nt,v,t,'Displacement',-970,-200);normal(nt,p,dis,bump,-350,-280,.66)
  if not flat and (D/'assets'/(t+'Rough.jpg')).exists():
   waterline=boxtex(nt,v,t,'Rough',-960,-520);feed(nt,blend(nt,'MIX',(rough,rough,rough,1),waterline,.5,-640,-560),p.inputs['Roughness'])
 if weather:
  coord=mulvec(nt,pos,(1,1,.3),-1220,630)
  soot=noisetex(nt,coord,weather,-993,637,5,.6,.18)
  damp=color_ramp(nt,soot,[(.15,(.24,.224,.205)),(.54,(.92,.934,.93)),(.82,(1.16,1.14,1.06))],-663,550)
  base=blend(nt,'MULTIPLY',base,damp,1,-125,238)
 feed(nt,base,p.inputs['Base Color']);return m
# Faces retain world-scale masonry and independent roughness.
red=surface('01 • Red sandstone',(1.13,.58,.39),'medieval_blocks_03',4.8,.038,.73,.165,object_color=(.47,.21,.125))
red2=surface('01 • Fired brick',(.96,.94,.85),'medieval_red_brick',4.5,.027,.77,.14,object_color=(.28,.126,.077))
redstone=surface('01 • Rose ashlar',(1.16,.7,.54),'worn_brick_wall',6,.044,.72,.136,object_color=(.44,.25,.157))
rust=surface('01 • Vermilion moulding',(.385,.175,.094),weather=.5)
cream=surface('02 • Bright limestone',(1,.949,.871),'medieval_blocks_06',4.8,.027,.76,.12,object_color=(.68,.586,.451))
trim=surface('02 • Cut limestone',(.63,.536,.413),weather=.42)
light=surface('02 • Polished stone',(.7,.62,.495),weather=.16,rough=.47)
wall=surface('02 • Curtain wall',(1,.985,.94),'worn_brick_wall',6.7,.066,.79,.082,object_color=(.35,.31,.237))
mosswall=surface('02 • Damp foundations',(.87,.874,.79),'byzantine_stone_wall',6.4,.093,.8,.124,object_color=(.21,.195,.159))
rock=surface('03 • Coastal limestone',(.88,.9,.92),'rock_face_03',15,.21,.9,.104,object_color=(.228,.201,.155))
paving=surface('03 • Flagstones',(1.36,1.34,1.27),'cobblestone_floor_05',4,.045,.88,.155,object_color=(.345,.286,.213))
earth=surface('03 • Streets',(.94,.835,.73),'cobblestone_floor_05',6,.038,.86,.116,object_color=(.26,.206,.155),flat=True)
grass=surface('03 • Scrub',(.43,.54,.38),'aerial_grass_rock',25,.15,.91,.061,object_color=(.13,.16,.07))
black=surface('04 • Deep recess',(.006,.0048,.004))
dark=surface('04 • Oak under shadow',(.026,.017,.012))
glass=surface('04 • Smoked glass',(.025,.039,.04),rough=.24,metal=.35)
lead=surface('04 • Lead flashing',(.14,.15,.153),rough=.42,metal=.52,weather=.4)
slate=surface('04 • Blue slate',(.778,.821,.854),'roof_slates_03',3.65,.034,.63,.22,object_color=(.078,.101,.123))
copper=surface('04 • Oxidized lead',(.11,.155,.153),weather=.37,rough=.43,metal=.38)
gold=surface('04 • Hammered gold',(.85,.5,.146),rough=.31,metal=.81,weather=.83)
brass=surface('04 • Aged brass',(.36,.213,.069),rough=.47,metal=.62)
iron=surface('04 • Ironwork',(.047,.044,.042),rough=.48,metal=.63)
wood=surface('04 • Oak decking',(1,.798,.64),'medieval_wood',3.2,.023,.75,.6,object_color=(.17,.088,.047))
timber=surface('04 • Timbers',(.123,.073,.039),weather=.61)
rope=surface('04 • Hemp',(.22,.163,.095))
flag=surface('05 • Deep madder',(.332,.012,.015),weather=.4)
linen=surface('05 • Linen',(.758,.64,.497),weather=.42)
sail=surface('05 • Flax',(.68,.562,.405),weather=.62)
ochre=surface('05 • Saffron',(.66,.299,.065))
blue=surface('05 • Indigo',(.05,.109,.145))
leather=surface('05 • Hide',(.208,.09,.046))
roofs=[surface('06 • Clay %02d'%j,(v[0]*1.72,v[1]*2.39,v[2]*3.18),'clay_roof_tiles',3.55,.024,.82,.17,object_color=colr,flat=True)for j,(v,colr)in enumerate([
 ((1.25,1.17,1.05),(.408,.173,.09)),((.91,.85,.77),(.332,.129,.058)),((1.31,1.59,1.65),(.474,.236,.122)),((1.48,1.65,1.43),(.49,.242,.135)),((.96,1.22,1.38),(.38,.212,.116)),((.655,.751,.75),(.219,.135,.082))])]
homes=[surface('06 • Limewash %02d'%j,(v[0]*1.32,v[1]*1.61,v[2]*1.99),'medieval_blocks_06' if j%2==0 else 'plaster_stone_wall_02',4,.023,.83,.217,object_color=colr,flat=True)for j,(v,colr)in enumerate([
 ((.89,.805,.72),(.53,.43,.338)),((1.42,1.45,1.4),(.462,.418,.346)),((.74,.586,.445),(.424,.28,.17)),((1.2,1.05,.85),(.404,.331,.23)),((.91,.91,.84),(.63,.594,.488)),((1.44,1.06,.73),(.58,.37,.271)),((.62,.462,.392),(.35,.244,.199))])]
leafmats=[surface('07 • Leaf %02d'%i,c,rough=.86) for i,c in enumerate([(.021,.043,.012),(.048,.081,.02),(.073,.109,.043),(.114,.146,.044),(.168,.195,.076),(.078,.115,.067),(.15,.189,.118),(.064,.085,.017),(.04,.068,.038),(.036,.061,.016)])]
green=leafmats[3];leaf=leafmats[1]
