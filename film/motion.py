"""Wind, small craft, crews, flight and cloth in the 3D scene."""
import bpy as b,sys,math,random
from math import cos,sin,tau,pi,hypot,radians,atan2,exp,sqrt
from pathlib import Path
from mathutils import Vector, Euler
import numpy as np
from path import compose,mix
from edit import FPS

def xyz(mesh):
    x=np.empty((len(mesh.vertices),3),np.float32)
    mesh.vertices.foreach_get('co',x.ravel());return x
def deform(mesh,x):
    mesh.vertices.foreach_set('co',np.ascontiguousarray(x,dtype=np.float32).ravel());mesh.update()
def linked(s,mesh,title):
    ob=b.data.objects.new(title,mesh);s.collection.objects.link(ob);return ob
def linear(block):
    if block.animation_data and block.animation_data.action:
        for fc in block.animation_data.action.fcurves:
            for pt in fc.keyframe_points:pt.interpolation='LINEAR'
def keep(ob,f,pos,rot=None):
    ob.location=pos;ob.keyframe_insert(data_path='location',frame=f)
    if rot is not None:
        ob.rotation_euler=rot;ob.keyframe_insert(data_path='rotation_euler',frame=f)
def frames(n,step=1):
    for i in range(0,n,step):yield (i+1,i/FPS)
    if (n-1)%step:yield (n,(n-1)/FPS)
def drift(tree,node,velocity,n):
    # Offset incoming world coordinates so each frequency of waves keeps its own phase velocity.
    m=tree.nodes[node];input=m.inputs[0];src=input.links[0].from_socket
    ad=tree.nodes.new('ShaderNodeVectorMath');ad.operation='ADD';ad.label='Wind drift'
    tree.links.new(src,ad.inputs[0]);tree.links.new(ad.outputs[0],input)
    for f in (1,n):
        ad.inputs[1].default_value=[-d*(f-1)/FPS for d in velocity];ad.inputs[1].keyframe_insert(data_path='default_value',frame=f)
    linear(tree)
def water(n):
    t=b.data.materials['03 • Blackwater Bay'].node_tree
    drift(t,'Vector Math.002',(.47,-1.38,.151),n)
    drift(t,'Vector Math',(.38,-.585,-.118),n)
    drift(t,'Vector Math.001',(-.094,-.193,.075),n)
def ships(s,key,n,work):
    # Transform men and the deck beneath their feet together.
    crew=s.objects.get('Deck crews');src=xyz(crew.data)
    poses=src.copy();bindings=[];rng=random.Random(4556)
    for ob in [o for o in s.objects if o.name.startswith('Trading ship')]:
        x,y,z=ob.location[:];a,p,r=ob.rotation_euler[:];tel=ob.name=='Trading ship.009'
        if key=='deck' and not (tel or (x>-350 and y>-257 and y<150)):continue
        close=np.where((src[:,0]-x)**2+(src[:,1]-y)**2<(14.2*ob.scale.x)**2)[0]
        phase=rng.uniform(0,tau);freq=rng.uniform(1.02,1.45)
        travel=.496 if ob.name=='Trading ship.011' else 0.
        if key=='bay':travel=rng.uniform(.125,1.15)
        def matrix(t,x=x,y=y,z=z,a=a,p=p,r=r,ph=phase,w=freq,tel=tel,travel=travel):
            d=.31 if tel else 1.0
            return ((x+t*travel*cos(r),y+t*travel*sin(r),z+d*(.106*sin(w*t+ph)+.037*sin(2.02*w*t-ph))),
                    (a+d*.024*cos(.856*w*t+ph),p+d*.0088*sin(1.258*w*t+ph),r+d*.0022*sin(w*t*.7-ph)))
        if len(close):
            local=(src[close]-np.array([x,y,z]))@np.array(Euler((a,p,r)).to_matrix())
            bindings.append((close,local,matrix))
        for f,t in frames(n,4):keep(ob,f,*matrix(t))
    def ride(t):
        for idx,local,fn in bindings:
            pos,rot=fn(t)
            poses[idx]=local@np.array(Euler(rot).to_matrix()).T+np.array(pos)
        deform(crew.data,poses)
    if bindings:work.append(ride)
def wingbeat(ob,ph):
    mesh=ob.data
    orig=xyz(mesh);y=np.abs(orig[:,1]);sign=np.sign(orig[:,1])
    fore=np.clip(y-.055,0,.354);prime=np.clip(y-.409,0,.411)
    weights=(y>.105).astype('f')
    def pose(t):
        # Wrist trails the elbow in each power stroke. A few strokes followed by a glide.
        env=max(0.,min(1.,.47+1.36*cos(1.933*t+ph)))
        phase=tau*t*(2.87+.082*sin(ph))+ph
        hum=.40*env*sin(phase)+.038*cos(3.8*t+ph)
        tip=.727*env*sin(phase-.92)+.04*cos(3.8*t-1.2+ph)
        x=orig.copy()
        x[:,1]+=sign*weights*(fore*(cos(hum)-1)+prime*(cos(tip)-1))
        x[:,2]+=weights*(fore*sin(hum)+prime*sin(tip))
        x[:,0]-=prime*.087*env*cos(phase)
        deform(mesh,x)
    return pose
def gulls(s,key,n,work):
    rng=random.Random(831);rand=rng.uniform
    for o in [q for q in s.objects if q.name.startswith('Sea gull')]:
        X,Y,Z=o.location[:];roll,pitch,yaw=o.rotation_euler[:]
        rate=rand(-.196,.196);speed=rand(6.8,10.5);ph=rand(0,tau)
        for f,t in frames(n,10):
            a=t*rate
            pos=(X+t*speed*cos(yaw+a*.5),Y+t*speed*sin(yaw+a*.5),Z+.65*sin(1.32*t+ph)+t*.197)
            keep(o,f,pos,(roll*.691+.255*cos(2.25*t+ph),pitch*.84+.057*sin(2.1*t+ph),yaw+a))
    # Distance, right offset, height above eye, rates in the forward, lateral, vertical axes,
    # time of blocking, wingspan multiplier and angle of bank. Independent arcs in world space.
    plans={
    'deck':[(32,-10,10.3,7.9,7.2,.58,3.68,1.18,-.23),(47,-24,19.5,7.3,6.2,.71,3.71,1.03,.21),(63,-11,24.7,6.4,7.15,.34,4.05,1.27,.13),
            (32,-24,8.6,7.25,6.48,1.19,4.15,1.08,.41),(55,-33,20.2,6.4,7.27,-.53,3.19,.97,-.35)],
    'stairs':[(82,-54,58,-3.31,8,.94,2,1.09,-.27),(88,-42,64,2.13,7.48,1.01,2.3,1,.12),(91,33,83,4.8,-8.23,1.27,2.4,.9,.16)],
    'bells':[(48,8,-5.,8.28,-4.29,.63,2.28,1.152,.24),(57,3,-3.1,8.64,-3.61,.38,2.66,.95,.15),
             (64,22,-9.9,7.58,-4.89,.58,3,1.05,.45),(79,28,-3.67,7.96,-3.21,-.28,2.79,.98,-.15)],
    'bay':[(225,12,9.7,6.96,6.16,.31,1.75,1.,.39),(240,36,10,7.45,5.7,.69,1.22,1.23,.18),(204,13,7,6.8,5.,.35,1.32,1.12,.33)]
    }
    for j,(d,u,h,fd,fu,fh,anchor,size,bank)in enumerate(plans.get(key,[])):
        look=compose(key,anchor*FPS/(n-1),n)
        yaw=radians(look['yaw'])
        F=Vector((sin(yaw),cos(yaw),0));R=Vector((cos(yaw),-sin(yaw),0))
        loc=Vector(look['eye'])+F*d+R*u+Vector((0,0,h))
        vel=F*fd+R*fu+Vector((0,0,fh))
        o=linked(s,b.data.meshes['Gull '+str([0,2,0,2,0][j%5])].copy(),'On the wing')
        o.scale=(size,)*3;ph=j*4.1+2.31
        work.append(wingbeat(o,ph));angle=atan2(vel.y,vel.x)
        for f,t in frames(n,2):
            dt=t-anchor
            curv=.37*cos(ph)
            x=loc+vel*dt+R*curv*(dt*dt)
            x.z+=.21*sin(t*2+ph)+.051*max(.0,min(1.,.47+1.36*cos(1.933*t+ph)))*cos(t*tau*2.87+ph)
            keep(o,f,x,(bank+.23*cos(t*2+ph),-.073-.043*sin(t*2+ph),angle-.074*dt))
def banners(s,key,work):
    # Identify the original 19 by 8 cloth grids separately from the towers, and detach only these faces.
    fs=[];mis=[];base=[];mats=[];groups=[]
    for o in list(s.objects):
        if o.type!='MESH' or o.modifiers:continue
        if key in ('stairs','bells') and not o.name.startswith('Pennants'):continue
        mesh=o.data
        if len(mesh.polygons)<126 or not (o.name.startswith('Pennants')or any(m and 'Deep madder' in m.name for m in mesh.materials)):continue
        if not any(word in o.name.lower()for word in ('gate','wall','pennant','beacon','tower','keep','bridge','baile','stable','throne','terrace','bastion','marker','carillon','curtain','battl','bailey')):continue
        a=np.empty(len(mesh.loops),'i');mesh.loops.foreach_get('vertex_index',a)
        counts=np.empty(len(mesh.polygons),'i');mesh.polygons.foreach_get('loop_start',counts)
        ids=np.where(np.diff(counts)==4)[0];q=counts[ids]
        valid=ids[(a[q+1]==a[q]+1)&(a[q+2]==a[q]+20)&(a[q+3]==a[q]+19)]
        if not len(valid):continue
        runs=np.split(valid,np.where(np.diff(valid)!=1)[0]+1)
        seed=xyz(mesh);changed=False
        for seq in runs:
            if len(seq)%126:continue
            for j in range(0,len(seq),126):
                i=seq[j];v=int(a[counts[i]])
                pts=seed[v:v+152].copy()
                if len(pts)!=152:continue
                length=np.linalg.norm(pts[18]-pts[0])
                if not(1.6<length<9.5 and np.linalg.norm(pts[0,:2]-pts[133,:2])<.055):continue
                mat=mesh.materials[mesh.polygons[i].material_index]
                if mat not in mats:mats.append(mat)
                w=len(base);base.extend(pts);groups.append((w,length))
                fs.extend([(u+w,u+w+1,u+w+20,u+w+19)for u in range(133) if u%19<18]);mis.extend([mats.index(mat)]*126)
                seed[v:v+152]=pts[0];changed=True
        if changed:deform(mesh,seed)
    if not groups:return
    m=b.data.meshes.new('Banners • fabric');m.from_pydata(base,[],fs)
    for mat in mats:m.materials.append(mat)
    m.polygons.foreach_set('material_index',np.array(mis,dtype='i'))
    m.polygons.foreach_set('use_smooth',np.ones(len(fs),bool))
    m.update();linked(s,m,'Banners • moving')
    print('BANNERS',key,len(groups),flush=True)
    src=np.array(base);U=np.arange(len(src))%19/18;V=np.arange(len(src))%152//19/7
    L=np.repeat(np.array([g[1]for g in groups]),152)
    ph=np.repeat(src[::152,0]*.75+src[::152,1]*.28,152)
    def billow(t):
        pts=src.copy()
        pts[:,1]+=L*U*(.098*np.sin(8.15*U-8.93*t+1.26*V+ph)+.048*np.sin(U*13.84+ph-12.33*t-2.41*V))
        pts[:,2]+=L*U*(.036*np.sin(6.94*U-t*6.5+ph)+.016*np.sin(12*U-7*t+V))
        pts[:,0]+=L*.04*np.sin(U*5.51-t*7.12+ph+.51*V)*U
        deform(m,pts)
    work.append(billow)
def stage(s,key,n,rows,opts):
    work=[]
    if key in ('deck','bay','bells'):water(n)
    if key in ('deck','bay'):ships(s,key,n,work)
    if key in ('deck','bay','stairs','bells'):gulls(s,key,n,work);banners(s,key,work)
    if key in ('stairs','linen','garden'):
        from streets import action
        action(s,key,n,rows,opts,work)
    if key in ('bells','bay'):
        from skyline import skies
        skies(s,key,n,rows,opts,work)
    def perform(scene,graph=None):
        if scene.name!=s.name:return
        t=(scene.frame_current_final-1)/FPS
        for task in work:task(t)
    b.app.handlers.frame_change_pre.append(perform)
    perform(s)
