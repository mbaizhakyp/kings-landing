import bpy as b,numpy as np
from fall import Spray
from motion import xyz,deform,drift
def cascade(s,n,work):
    src=s.objects['The court • three cascades and impact pools'];mesh=src.data
    src.cycles.use_deform_motion=False
    edges=np.empty((len(mesh.edges),2),'i');mesh.edges.foreach_get('vertices',edges.ravel())
    sim=Spray(xyz(mesh),edges)
    for name,velocity in [('01 • Blue-green pool',(.103,-.095,.077)),('14 • Running water',(.137,.168,-1.693))]:
        tr=b.data.materials[name].node_tree
        v=next((nd for nd in tr.nodes if nd.type=='VECT_MATH' and nd.operation=='MULTIPLY' and nd.inputs[0].is_linked and nd.inputs[0].links[0].from_node.type=='NEW_GEOMETRY'),None)
        if v:drift(tr,v.name,velocity,n)
    def perform(t):deform(mesh,sim.solve(t))
    work.append(perform)
