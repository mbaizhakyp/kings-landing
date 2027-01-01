# Project roof texture along the fall of each facet. Quoins and roof ridges
# use their own materials. This remains editable in the UV workspace.
def pitched_roofs():
 pitches={k.name:(4.54,4.31) for k in roofs}
 pitches[terracotta.name]=(3.34,3.45)
 pitches[oldtile.name]=(4.09,4.97)
 pitches[salmon.name]=(4.12,4.57)
 pitches[slate.name]=(3.47,3.68)
 for key in pitches:
  m=b.data.materials[key]
  nt=m.node_tree;uv=node(nt,'UVMap',-1260,-160,'Slope coordinates');uv.uv_map='Waterfall'
  for n in nt.nodes:
   if n.type=='TEX_IMAGE':
    n.projection='FLAT';feed(nt,uv.outputs[0],n.inputs['Vector'])
 for me in b.data.meshes:
  ids={i:pitches[m.name] for i,m in enumerate(me.materials) if m and m.name in pitches}
  if not ids:continue
  n=len(me.polygons);l=len(me.loops)
  uv=me.uv_layers.new(name='Waterfall',do_init=False)
  co=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',co.ravel())
  vert=np.empty(l,'i');me.loops.foreach_get('vertex_index',vert)
  sv=np.empty((l,2),'f');sv.fill(0)
  mi=np.empty(n,'i');me.polygons.foreach_get('material_index',mi)
  count=np.empty(n,'i');me.polygons.foreach_get('loop_total',count)
  norm=np.empty((n,3),'f');me.polygons.foreach_get('normal',norm.ravel())
  slope=np.repeat(np.arange(n),count)
  for slot,(u_size,v_size) in ids.items():
   mask=mi[slope]==slot
   if not mask.any():continue
   normal=norm[slope[mask]]
   across=np.stack((-normal[:,1],normal[:,0],normal[:,0]*0),axis=1)
   length=np.linalg.norm(across,axis=1)
   across[length<.001]=(1,0,0);across/=np.linalg.norm(across,axis=1)[:,None]
   along=np.cross(normal,across)
   coord=co[vert[mask]]
   sv[mask,0]=np.sum(coord*across,1)/u_size
   sv[mask,1]=np.sum(coord*along,1)/v_size
  uv.data.foreach_set('uv',sv.ravel())
  me.update()
pitched_roofs()

# Rain and wind leave different traces on sun-facing masonry and on the
# sheltered faces of the towers. These are local stone colors in linear light.
def runoff(m,amount,age=.7,scale=1.):
 nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
 if not p or not p.inputs[0].is_linked:return
 original=p.inputs[0].links[0].from_socket
 a=node(nt,'NewGeometry',-1740,1570,'Weathering')
 pos=a.outputs['Position']
 coord=mulvec(nt,pos,(1.35*scale,1.35*scale,.174*scale),-1520,1650)
 t=noisetex(nt,coord,.673,-1290,1630,4,.594,.204)
 stains=color_ramp(nt,t,[(.218,(.21,.205,.167)),(.389,(.548,.567,.519)),(.454,(.881,.89,.864)),(.578,(1.078,1.075,1.071)),(.8,(1.24,1.21,1.147))],-1050,1664)
 var=blend(nt,'MULTIPLY',original,stains,amount,25,744)
 # Damp pockets have softened edges; perspective is entirely independent.
 q=noisetex(nt,pos,.063*scale,-1290,1231,6,.633,.64)
 lichen=color_ramp(nt,q,[(.216,(.231,.295,.289)),(.398,(.606,.612,.54)),(.488,(.861,.897,.871)),(.572,(1.117,1.118,1.103)),(.781,(1.34,1.31,1.26))],-1010,1275)
 patina=blend(nt,'MULTIPLY',var,lichen,age,282,721)
 p.location=(556,280);nt.nodes['Material Output'].location=(895,280)
 feed(nt,patina,p.inputs[0])
for m in [red,red2,redstone,rust,wall,mosswall,cream,trim,marble,septwhite,mortar]:
 runoff(m,.682,.652,.8 if m==mosswall or m==wall else 1.)
for m in homes+[oldplaster,limeplaster,darkplaster,ochrewash]:runoff(m,.63,.46,1.32)
for m in [lead,copper,brass]:runoff(m,.41,.48,1.63)
