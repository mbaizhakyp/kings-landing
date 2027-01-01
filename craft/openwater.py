# Increase absorption below the surface where the bay gets deeper. The offshore
# bias is applied to distant primary rays. The near water still reflects masonry
# and sails, and sunlight remains a true specular term in the surface shader.
if 'terrain' not in env.get('EXCLUDE',''):
 def blueshelf():
  sea=b.data.materials['03 • Blackwater Bay'];t=sea.node_tree
  p=t.nodes['Principled BSDF'];p.location=(662,420)
  out=t.nodes['Material Output']
  pos=node(t,'NewGeometry',-2158,-2698,'Open water');a=pos.outputs['Position']
  win=node(t,'CameraData',-2140,-2174)
  dist=mathnode(t,'MULTIPLY',win.outputs['View Distance'],.000327,-1889,-2121)
  depth=color_ramp(t,dist,[(.009,(0,0,0)),(.23,(.067,.067,.067)),(.41,(.291,.291,.291)),(.681,(.619,.619,.619)),(1.,(.938,.938,.938))],-1606,-2129)
  colour=node(t,'RGB',-1589,-2451,'Deep water tint');colour.outputs[0].default_value=(.048,.123,.187,1)
  influence=mathnode(t,'MULTIPLY',depth,.603,-1282,-2239)
  influence.node.name=influence.node.label='Open water absorption'
  low=mulvec(t,a,(.0031,.0054,.011),-1816,-2810)
  ripples=noisetex(t,low,1.769,-1551,-2813,5,.644,.258)
  bands=color_ramp(t,ripples,[(.195,(.524,.551,.636)),(.441,(.763,.884,.939)),(.591,(1.173,1.193,1.116)),(.811,(1.67,1.53,1.442))],-1296,-2714)
  hue=blend(t,'MULTIPLY',colour.outputs[0],bands,.923,-994,-2547)
  gloss=node(t,'BsdfPrincipled',272,-2486,'Seaward chop')
  feed(t,hue,gloss.inputs['Base Color']);gloss.inputs['Metallic'].default_value=.637
  gloss.inputs['IOR'].default_value=1.236
  gloss.inputs['Roughness'].default_value=.173
  feed(t,p.inputs['Normal'].links[0].from_socket,gloss.inputs['Normal'])
  visible=node(t,'LightPath',-1157,-1923);fac=mathnode(t,'MULTIPLY',influence,visible.outputs['Is Camera Ray'],-919,-2242)
  mix=node(t,'MixShader',1023,92,'Clear blue water');feed(t,fac,mix.inputs[0]);feed(t,p.outputs[0],mix.inputs[1]);feed(t,gloss.outputs[0],mix.inputs[2])
  feed(t,mix.outputs[0],out.inputs[0]);out.location=(1322,92)
 blueshelf()
