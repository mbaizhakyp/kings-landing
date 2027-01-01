def match_air():
 # Equilibrate the distant sea with the measured sky at grazing angles.
 nt=s.world.node_tree
 bg=next(n for n in nt.nodes if n.type=='BACKGROUND');bg.name='Sky exposure'
 key=bg.inputs['Color'].links[0].from_socket
 bg.location=(716,50);next(n for n in nt.nodes if n.type=='OUTPUT_WORLD').location=(944,50)
 v=node(nt,'SeparateXYZ',-616,-309,'Altitude');feed(nt,nt.nodes.get('Texture Coordinate').outputs['Generated'],v.inputs[0])
 h=mathnode(nt,'ABSOLUTE',v.outputs[2],1,-431,-324)
 tr=color_ramp(nt,h,[(0,(1.,1.,1.)),(.015,(.999,.999,.999)),(.059,(.407,.407,.407)),(.149,(0,0,0))],-206,-322)
 c=node(nt,'RGB',-109,281,'Sea horizon')
 c.outputs[0].default_value=tuple(float(v)*1.0/bg.inputs['Strength'].default_value for v in s.node_tree.nodes['Coastal haze'].inputs[2].default_value[:3])+(1.,)
 path=node(nt,'LightPath',-548,-648)
 factor=mathnode(nt,'MULTIPLY',path.outputs['Is Camera Ray'],tr,61,-325)
 corrected=blend(nt,'MIX',key,c.outputs[0],factor,377,76)
 feed(nt,corrected,bg.inputs[0])
match_air()
def castclouds():
 # Transmittance of a high, uneven cloud layer. Only shadow rays see this
 # surface. Other rays use the full HDR photograph or atmospheric fade.
 m=b.data.materials.new('10 • Cloud shadow density');m.use_nodes=True
 nt=m.node_tree;nt.nodes.clear()
 t=node(nt,'TexCoord',-1501,0)
 p=node(nt,'Mapping',-1298,0,'Cloud drift');feed(nt,t.outputs['Object'],p.inputs[0])
 p.inputs['Location'].default_value=(109.4,354.6,1.47)
 src=mulvec(nt,p.outputs[0],(.861,1.39,.41),-1080,0)
 a=noisetex(nt,src,.001166,-845,173,5,.568,.19)
 broad=noisetex(nt,src,.00033,-845,-254,4,.52,.35)
 co=blend(nt,'MIX',a,broad,.39,-561,48)
 val=color_ramp(nt,co,[(.2,(.194,.242,.284)),(.387,(.326,.361,.389)),(.482,(.711,.762,.79)),(.546,(.984,.988,.994)),(.686,(1,1,1))],-344,29)
 # Preserve direct illumination across the rocky promontory.
 pos=node(nt,'VectorMath',-883,-681);pos.operation='LENGTH';feed(nt,t.outputs['Object'],pos.inputs[0])
 v=mathnode(nt,'MULTIPLY',pos.outputs[1],.00186,-684,-643)
 soft=color_ramp(nt,v,[(0,(.072,.072,.072)),(.424,(.36,.36,.36)),(1.,(.948,.948,.948))],-396,-456)
 strength=mathnode(nt,'MULTIPLY',soft,float(env.get('CLOUDS','.94')),-161,-377)
 strength.node.name='Cloud strength'
 density=blend(nt,'MIX',(1,1,1,1),val,strength,6,22)
 transparent=node(nt,'BsdfTransparent',266,57);feed(nt,density,transparent.inputs[0])
 out=node(nt,'OutputMaterial',487,57);feed(nt,transparent.outputs[0],out.inputs[0])
 hh=1430.;L=(hh-85.)/tan(radians(el));cx,cy=polar(-19,-12,L,radians(az))
 obj=object_for(finish_mesh([(-21800,-21800,0),(21800,-21800,0),(21800,21800,0),(-21800,21800,0)],[(0,1,2,3)],'Cloud shadow layer',[m]),'Cloud shadows')
 obj.location=(cx,cy,hh);obj.visible_camera=False;obj.visible_diffuse=False;obj.visible_glossy=False;obj.visible_transmission=False;obj.visible_volume_scatter=False
 obj.display_type='WIRE';obj.hide_set(True)
if float(env.get('CLOUDS','.94'))>0:castclouds()
