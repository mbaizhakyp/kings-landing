# A second, soft boundary layer around the city wall. The two real terrain
# shaders are reused verbatim on both sides of the narrow strip.
def feather():
 if 'terrain' in env.get('EXCLUDE',''):return
 target=earth.copy();target.name='03 • Field edge';t=target.node_tree
 # Copy a Principled surface tree into the mesh's transition material.
 def clone(src,offset):
  lookup={}
  for n in src.nodes:
   if n.type=='OUTPUT_MATERIAL':continue
   u=t.nodes.new(n.bl_idname);u.location=n.location+offset;lookup[n]=u
   u.name='Field • '+n.name
   for prop in ['operation','data_type','projection','projection_blend','extension','interpolation','image','attribute_name','blend_type','noise_dimensions','space','vector_type','invert']:
    if hasattr(n,prop):
     try:setattr(u,prop,getattr(n,prop))
     except:pass
   if n.type=='VALTORGB':
    m=u.color_ramp;m.interpolation=n.color_ramp.interpolation
    for j,q in enumerate(n.color_ramp.elements):
     v=m.elements[j] if j<2 else m.elements.new(q.position)
     v.position=q.position;v.color=q.color
   for old0,new0 in zip(n.inputs,u.inputs):
    if hasattr(old0,'default_value'):
     try:new0.default_value=old0.default_value
     except:pass
  for wire in src.links:
   a=wire.from_node;d=wire.to_node
   if d in lookup and a in lookup:
    source=lookup[a].outputs[list(a.outputs).index(wire.from_socket)]
    dest=lookup[d].inputs[list(d.inputs).index(wire.to_socket)]
    t.links.new(source,dest)
  return lookup[src.nodes['Principled BSDF']].outputs[0]
 land=clone(wild.node_tree,Vector((71,-4176)))
 coord=node(t,'NewGeometry',683,-1246)
 a=node(t,'Attribute',716,-667);a.attribute_name='urban'
 v=noisetex(t,coord.outputs[0],.337,966,-1113,4,.671,.37)
 f=mathnode(t,'ADD',a.outputs['Fac'],mathnode(t,'MULTIPLY',v,.217,1208,-1060),1347,-759)
 factor=greyramp(t,f,[(.671,0),(.842,.11),(.923,.516),(1.,1.)],1571,-821)
 p=t.nodes['Principled BSDF'];op=node(t,'MixShader',1918,-237)
 feed(t,factor,op.inputs[0]);feed(t,land,op.inputs[1]);feed(t,p.outputs[0],op.inputs[2])
 out=t.nodes['Material Output'];out.location=(2168,-225);feed(t,op.outputs[0],out.inputs['Surface'])
 me=b.data.objects['Cape • city slopes • hinterland'].data
 me.materials[3]=target
feather()
