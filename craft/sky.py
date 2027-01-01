stage('09  |  Light and atmosphere')
s.render.engine='CYCLES'
s.cycles.samples=128;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3;s.cycles.transmission_bounces=4;s.cycles.transparent_max_bounces=6
s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False
s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.014
s.cycles.sample_clamp_indirect=6
s.render.resolution_x=3200;s.render.resolution_y=1800;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
s.render.filepath='//Blackwater'
s.render.film_transparent=False
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=float(env.get('EXP','-.21'))
w=s.world=b.data.worlds.new('Late afternoon  •  Blackwater Bay');w.use_nodes=True
nt=w.node_tree;nt.nodes.clear()
bg=node(nt,'Background',-70,50);out=node(nt,'OutputWorld',200,50)
nt.links.new(bg.outputs[0],out.inputs[0])
coord=node(nt,'TexCoord',-1110,50);rot=node(nt,'Mapping',-890,50,'Horizon')
nt.links.new(coord.outputs['Generated'],rot.inputs[0])
sky=node(nt,'TexEnvironment',-650,50,'Photographic sky')
worlds={'Amber':('evening_road_01_puresky',-34.8, .457),'Azure':('qwantani_late_afternoon_puresky',-36,.64),'Dawn':('citrus_orchard_puresky',-72.3,.36)}
which=env.get('SKY','Amber')
key,deg,power=worlds[which]
az=float(env.get('AZ','226'));el=float(env.get('EL','22'))
rot.inputs['Rotation'].default_value[2]=radians(deg-az-18)
sky.image=b.data.images.load(str(D/'assets'/(key+'_4k.hdr')),check_existing=True)
nt.links.new(rot.outputs[0],sky.inputs[0])
bg.inputs['Strength'].default_value=power
c=sky.outputs[0]
if which=='Azure':
 clampRGB=node(nt,'VectorMath',-310,80);clampRGB.operation='MINIMUM';clampRGB.inputs[1].default_value=(18,17,13);nt.links.new(c,clampRGB.inputs[0]);c=clampRGB.outputs[0]
nt.links.new(c,bg.inputs[0])
sun=b.data.lights.new('Sunlight','SUN');sun.energy=float(env.get('SUN','8.36'));sun.angle=radians(.867);sun.color=(1,.822,.653)
sunob=object_for(sun,'Afternoon sun');sunob.location=(-360,-125,260)
sunob.rotation_euler=Vector((cos(radians(az)),sin(radians(az)),tan(radians(el)))).to_track_quat('Z','Y').to_euler()
# Accumulate extinction at each hit before filtering so spires have clean silhouettes.
aov=s.view_layers[0].aovs.add();aov.name='Coastal air';aov.type='VALUE'
for mat in list(b.data.materials):
 if not mat.use_nodes:continue
 t=mat.node_tree
 cam=node(t,'CameraData',-1260,-970);dist=cam.outputs['View Distance']
 # Clearer foreground, additional attenuation through long sightlines.
 if 'Blackwater Bay' in mat.name:
  rangeN=mathnode(t,'MULTIPLY',dist,.000121,-1260,-1260)
  lin=mathnode(t,'MINIMUM',rangeN,.472,-1050,-1260)
  attenuation=mathnode(t,'ADD',lin,.29,-856,-1260)
 else:
  rangeN=mathnode(t,'MULTIPLY',dist,.00043,-1260,-1260)
  lin=mathnode(t,'MINIMUM',rangeN,1.,-1050,-1260)
  attenuation=mathnode(t,'ADD',lin,.565,-856,-1260)
 val=mathnode(t,'MULTIPLY',dist,-float(env.get('FOG','.000096')),-1030,-970)
 val=mathnode(t,'MULTIPLY',val,attenuation,-641,-1260)
 strength=mathnode(t,'POWER',math.e,val,-842,-970)
 f=mathnode(t,'SUBTRACT',1,strength,-652,-970)
 if 'Blackwater Bay' in mat.name:
  v=mathnode(t,'MULTIPLY',dist,.00005,-605,-1485)
  w0=color_ramp(t,v,[(0.,(0,0,0)),(.653,(0,0,0)),(.915,(.83,.83,.83)),(1.,(1,1,1))],-323,-1444)
  f=blend(t,'MIX',f,(1.,1.,1.,1),w0,-42,-1136)
  mat.cycles.emission_sampling='NONE'
  # Converge both the surface and the atmosphere at the geometric horizon,
  # before the denoiser filters the very last rows of the sea.
  out0=t.nodes.get('Material Output');src=out0.inputs['Surface'].links[0].from_socket
  limit=node(t,'LightPath',-522,-1950)
  vis=mathnode(t,'MULTIPLY',w0,limit.outputs['Is Camera Ray'],-132,-1595)
  rim=node(t,'Emission',135,-922,'Atmospheric limit')
  rim.inputs['Color'].default_value=(.421,.491,.571,1.)
  op=node(t,'MixShader',886,136);feed(t,vis,op.inputs[0]);feed(t,src,op.inputs[1]);feed(t,rim.outputs[0],op.inputs[2])
  out0.location=(1141,126);feed(t,op.outputs[0],out0.inputs['Surface'])
 a=node(t,'OutputAOV',-420,-970);a.name='Coastal air';a.aov_name='Coastal air';feed(t,f,a.inputs['Value'])
s.use_nodes=True;nt=s.node_tree;nt.nodes.clear()
rl=nt.nodes.new('CompositorNodeRLayers');rl.location=(-475,130)
mx=nt.nodes.new('CompositorNodeMixRGB');mx.location=(-50,140);mx.name='Coastal haze';mx.label=mx.name
mx.inputs[2].default_value=(.421,.491,.571,1)
nt.links.new(rl.outputs['Coastal air'],mx.inputs[0]);nt.links.new(rl.outputs['Image'],mx.inputs[1])
out=nt.nodes.new('CompositorNodeComposite');out.location=(290,150)
nt.links.new(mx.outputs[0],out.inputs[0])
