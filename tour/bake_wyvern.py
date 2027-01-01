"""Blender 4.5.3 • import the CC BY Wyvern, build three LODs and bake its Fly skin matrices."""
import bpy
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
import zlib

source = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
raw = source.read_bytes()
assert hashlib.sha256(raw).hexdigest() == 'dcacdbfb727c6cc6125014ac98dab1a2d2fce942485edbf753b772424981ad43'
n = struct.unpack_from('<I',raw,12)[0]
gltf = json.loads(raw[20:20+n])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source),merge_vertices=True)
arm = bpy.data.objects['Armature']
body = bpy.data.objects['Wyvern_Body']
arm.animation_data.use_nla = False
arm.animation_data.action = bpy.data.actions['Fly']
bones = list(arm.pose.bones)
assert len(bones)==47
out = bytearray()

def add(data):
    out.extend(struct.pack('<I',len(data)))
    out.extend(data)
    out.extend(bytes(-len(data)%4))

add(gltf['asset']['copyright'].encode())
for img in gltf['images'][:8]:
    view = gltf['bufferViews'][img['bufferView']]
    start = n+28+view.get('byteOffset',0)
    add(raw[start:start+view['byteLength']])

# Sample the evaluated rig at 40 Hz. Playback interpolates the adjacent poses.
for i in range(48):
    t = i * 28.8/48
    bpy.context.scene.frame_set(1+int(t),subframe=t%1)
    for b in bones:
        m = b.matrix @ b.bone.matrix_local.inverted()
        out.extend(struct.pack('<16f',*(v for col in m.col for v in col)))
for mod in list(body.modifiers):
    body.modifiers.remove(mod)
groups = {g.index:bones.index(arm.pose.bones[g.name]) for g in body.vertex_groups if g.name in arm.pose.bones}
# Add swept keratin ridges with skin weights from the nearest point on
# the original anatomy, so the taper follows the same bending tail.
from mathutils import Vector
from mathutils.kdtree import KDTree
tree = KDTree(len(body.data.vertices))
for v in body.data.vertices:
    tree.insert(v.co, v.index)
tree.balance()

def sculpt(verts, faces, level):
    def horn(root, arc, radius, sweep, family=4, sides=8, rows=5):
        root,arc,sweep = map(Vector,(root,arc,sweep))
        near = body.data.vertices[tree.find(root)[1]]
        weights = sorted([(g.weight,groups[g.group]) for g in near.groups if g.group in groups],reverse=True)[:4]
        weights += [(0,0)]*(4-len(weights))
        q=[round(x*255/sum(v for v,_ in weights)) for x,_ in weights]
        q[0]+=255-sum(q)
        sides=max(4,sides-level*2)
        rows=max(2,rows-level)
        first=len(verts)//24
        for row in range(rows+1):
            t=row/rows
            mid=root+arc*t+sweep*t*t
            along=(arc+2*t*sweep).normalized()
            side=along.cross(Vector((1,0,0))).normalized()
            up=along.cross(side)
            for k in range(sides):
                a=k*math.tau/sides
                radial=side*math.cos(a)+up*math.sin(a)
                normal=(radial+along*(radius/arc.length)).normalized()
                pos=mid+radial*(radius*(1-.996*t)**.86*(.94+.06*math.cos(row*2.35)))
                verts.extend(struct.pack('<3h3bB2e4B4B2x',*(round(x*4096) for x in pos),
                                         *(round(x*127) for x in normal),family,
                                         k/sides,t,*(b for _,b in weights),*q))
                if row:
                    i=first+(row-1)*sides+k
                    j=first+(row-1)*sides+(k+1)%sides
                    faces.extend(struct.pack('<6H',i,j,j+sides,i,j+sides,i+sides))
    for s in (-1,1):
        horn((s*.085,-1.976,3.344),(s*.21,.36,.4),.086,(s*.055,.18,-.14),3,12,9)
        horn((s*.096,-1.97,3.26),(s*.23,.25,.075),.063,(s*-.032,.15,.048),4)
        horn((s*.1,-2.024,3.18),(s*.17,.17,-.075),.046,(s*.01,.1,.06),3)
        horn((s*.053,-2.165,3.296),(s*.075,.18,.115),.051,(s*.038,.065,-.027),3)
        horn((s*.068,-2.37,3.21),(s*.042,.043,.126),.035,(0,.044,-.02),3)
    # Sample the dorsal envelope without the existing small spikes.
    scales={v for p in body.data.polygons if p.material_index==0 for v in p.vertices}
    line=[v.co for v in body.data.vertices if v.index in scales and abs(v.co.x)<.24]
    for j in range(54):
        y=-1.76+j*.119
        band=[p for p in line if abs(p.y-y)<.085]
        if not band: continue
        high=max(band,key=lambda p:p.z)
        close=[p.x for p in band if p.z>high.z-.05]
        x=sum(close)/len(close) if y>1.3 else 0
        h=(.28 if y<.64 else .24-(y-.64)*.041)*(.83+.17*math.cos(j*2.5))
        if -1.42<y<-.63:h*=1.25
        thick=max(.024,h*.30)
        horn((x,y,high.z-thick*1.75),(0,h*.45,h*1.16),thick,(0,h*.48,-h*.28))
        if level<2 and j%2==0 and y<1.35:
            for s in [-1,1]:
                horn((x+s*.092,y+.042,high.z-thick*2.35),(s*h*.38,h*.55,h*.71),thick*.63,(0,h*.13,-.025),3,6,3)


def pack(mesh,level=0):
    mesh.calc_loop_triangles()
    verts=bytearray()
    faces=bytearray()
    ids={}
    uv=mesh.uv_layers.active.data
    for tri in mesh.loop_triangles:
        for loop in tri.loops:
            k=mesh.loops[loop].vertex_index
            v=mesh.vertices[k]
            u,w=uv[loop].uv
            key=(k,tri.material_index,round(u,5),round(w,5))
            if key not in ids:
                ids[key]=len(ids)
                weights=sorted([(g.weight,groups[g.group]) for g in v.groups if g.group in groups],reverse=True)[:4]
                if not weights: weights=[(1,0)]
                weights += [(0,0)]*(4-len(weights))
                total=sum(x for x,_ in weights)
                q=[round(x*255/total) for x,_ in weights]
                q[0]+=255-sum(q)
                verts.extend(struct.pack('<3h3bB2e4B4B2x',*(round(x*4096) for x in v.co),
                                         *(round(x*127) for x in v.normal),tri.material_index,
                                         u,1-w,*(b for _,b in weights),*q))
            faces.extend(struct.pack('<H',ids[key]))
    sculpt(verts,faces,level)
    print('Wyvern LOD',len(verts)//24,len(faces)//6)
    add(verts)
    add(faces)
pack(body.data)
for level,ratio in enumerate((.265,.072),1):
    mod=body.modifiers.new('Distance','DECIMATE')
    mod.ratio=ratio
    mod.use_collapse_triangulate=True
    obj=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    pack(obj.to_mesh(),level)
    obj.to_mesh_clear()
    body.modifiers.remove(mod)
target=Path('portfolio/dragon/wyvern.bin')
target.write_bytes(zlib.compress(out,9))
print('Packed bytes',target.stat().st_size)
