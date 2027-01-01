# Fibre-scale highlights, variance and softened edges. Multiply against the
# local dye, retaining the distinct color of each bolt.
def tactile(m,tex,neutral,extent,amt,relief,sheen=0):
 if not m or not m.use_nodes:return
 nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
 if not p:return
 g=node(nt,'TexCoord',-1984,-609)
 q=mulvec(nt,g.outputs['Object'],tuple(1/i for i in extent),-1734,-708)
 a=boxtex(nt,q,tex,'Diffuse',-1442,-567)
 field=blend(nt,'MULTIPLY',a,tuple(1/i for i in neutral)+(1.,),1,-1115,-553)
 c=p.inputs[0].links[0].from_socket if p.inputs[0].is_linked else tuple(p.inputs[0].default_value)
 color=blend(nt,'MULTIPLY',c,field,amt,69,-238);feed(nt,color,p.inputs[0])
 if relief:
  bumps=boxtex(nt,q,tex,'Displacement',-1082,-916)
  normal(nt,p,bumps,relief,-519,-778,.571)
 if sheen and 'Sheen Weight' in p.inputs:
  p.inputs['Sheen Weight'].default_value=sheen;p.inputs['Sheen Roughness'].default_value=.579
for m in [flag,linen,incense,wine,wool,braid,cloth_dark,ochre,blue,faded,crimson,indigo,sail]+[b.data.materials.get('09 • Sailcloth')]:
 tactile(m,'rough_linen',(.301,.418,.623),(1.461,1.46,1.31),.693,.0026,.087)
for m in dyedwools+[hessian]:
 tactile(m,'poly_wool_herringbone',(.191,.185,.167),(.433,.433,.581),.477,.0012,.077)
for m in [rust,trim,light]:
 tactile(m,'medieval_blocks_03',(.204,.156,.105),(2.14,2.21,1.924),.393,.014)
for m in shutters+[timber,umber]:
 tactile(m,'medieval_wood',(.191,.152,.113),(1.731,1.73,2.99),.677,.0081)
for m in [bronze_skin,leadblue,domeedge,stepStone,gneiss,peach,agate,porphyry,alabaster,redstone,wall]:
 p=m.node_tree.nodes.get('Principled BSDF')
 # Low-roughness interstices on veined marble and hammered lead.
 if p and 'Coat Weight' in p.inputs:
  p.inputs['Coat Weight'].default_value=.106 if m not in [redstone,wall,peach]else .043
  p.inputs['Coat Roughness'].default_value=.369
