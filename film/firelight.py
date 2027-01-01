"""Light the moored ships, the two beacons and the working harbor in the last shot."""
import bpy as b, math, random, numpy as np
from math import cos,sin,tau,pi,exp,radians
from mathutils import Vector
from path import compose
from motion import linked
def illuminate(s,n,strength):
    rng=random.Random(4042)
    def ramp(dest,attr,level,f):
        for dt,factor in [(-21,0.),(-11,.105),(-3,.55),(4,.915),(11,1.)]:
            setattr(dest,attr,level*factor)
            dest.keyframe_insert(data_path=attr,frame=f+dt)
    def point(title,p,energy,radius,f,host=None):
        light=b.data.lights.new(title,'POINT')
        light.color=(1.,rng.uniform(.28,.37),.069)
        lamp=linked(s,light,title)
        if host:lamp.parent=host
        lamp.location=p
        light.shadow_soft_size=radius;light.use_custom_distance=True
        light.cutoff_distance=32 if radius>.9 else 19
        ramp(light,'energy',energy*strength,f)
        return lamp
    def glass(p,a,height,watts,frame,scale=1.,host=None,drop=0.):
        # Faceted amber glass with an iron cap and foot. Light is emitted from its real position.
        mat=b.data.materials.new('Horn lantern');mat.use_nodes=True
        nd=mat.node_tree.nodes.get('Principled BSDF')
        nd.inputs['Base Color'].default_value=(.196,.104,.043,1.)
        nd.inputs['Emission Color'].default_value=(1.,.322,.059,1.)
        nd.inputs['Roughness'].default_value=.26
        mat.cycles.emission_sampling='NONE'
        ramp(nd.inputs['Emission Strength'],'default_value',scale*9.8*strength,frame)
        metal=b.data.materials['04 • Ironwork']
        verts=[];faces=[];slots=[]
        def profile(points,k):
            prev=None
            for z,r in points:
                off=len(verts)
                verts.extend([(r*cos(i*tau/8),r*sin(i*tau/8),z)for i in range(8)])
                if prev is not None:
                    for j in range(8):
                        faces.append((prev+j,prev+(j+1)%8,off+(j+1)%8,off+j));slots.append(k)
                prev=off
        profile([(-height*.5,a*.86),(height*.46,a)],0)
        profile([(-height*.64,.002),(-height*.56,a),(-height*.49,a*1.16),(-height*.46,.01)],1)
        profile([(height*.444,.001),(height*.45,a*1.12),(height*.557,a*1.11),(height*.76,a*.22),(height*.79,.001)],1)
        if drop:profile([(-drop,.048),(-height*.6,.052)],1)
        mesh=b.data.meshes.new('Brass and horn');mesh.from_pydata(verts,[],faces)
        mesh.materials.append(mat);mesh.materials.append(metal)
        mesh.polygons.foreach_set('material_index',np.array(slots,'i'))
        mesh.update();ob=linked(s,mesh,'Anchorage')
        ob.visible_shadow=False
        if host:ob.parent=host
        ob.location=p
        if watts>0:point('Lamplight',p,watts,a*1.66,frame,host)
    # Choose only vessels inside the actual moving frustum. Attach each lamp to the rail stanchion.
    def projects(v):
        for u in [0.,.6,1.]:
            c=compose('bay',u,n);a=radians(c['yaw']);h=radians(c['pitch'])
            dx,dy,dz=[v[i]-c['eye'][i] for i in range(3)]
            across=dx*cos(a)-dy*sin(a);forward=dx*sin(a)+dy*cos(a)
            z=forward*cos(h)+dz*sin(h)
            if z<1:continue
            if abs(across/z)<.461 and abs((dz*cos(h)-forward*sin(h))/z)<.221:return True
        return False
    count=0
    for ob in list(s.objects):
        if not ob.name.startswith('Trading ship') or not projects(ob.location):continue
        a=ob.rotation_euler.z;select=1 if -sin(a)*(511-ob.location.x)+cos(a)*(-893-ob.location.y)>0 else -1
        if rng.random()<.169:continue
        glass((-13.139,select*2.793,5.238),.17,.52,rng.uniform(52.,129.),rng.uniform(69,96),rng.uniform(.72,1.39),ob)
        count+=1
    for x,y in [(-1269.,-155.),(-1021.,-137.)]:
        glass((x,y,24.122),.825,1.888,1541.,rng.uniform(64,74),1.05,None,2.2)
    def smooth(a,b,x):
        u=max(0.,min(1.,(x-a)/(b-a)));return u*u*(3.-2.*u)
    def coast(u):
        x=u+460*smooth(-251,-1018,u)
        return 18*sin((u+650)/117)*smooth(-265,-488,u)*smooth(-1020,-751,u)+16+17*sin(x/108)+10*sin(x/57)+9*cos(x/192)-166*exp(-(x/202)**2)+39*exp(-((x+688)/185)**2)-87*exp(-((x+1200)/212)**2)
    # The stone quays and the two long loading fronts have known finished-floor heights.
    for x in [-1550,-1238,-934,-812,-695,-548,-453,-261]:
        p=(x+5.88,coast(x)-20.7,5.87)
        if projects(p):glass(p,.242,.623,163.,rng.uniform(69,99),.702,None,3.1)
    for center in [-1375,-1099]:
        for j in (-2,0,2):
            x=center+j*24
            p=(x+4.02,coast(x)-37.12,5.644)
            if projects(p):glass(p,.225,.55,132.,rng.uniform(72,101),.744,None,2.81)
    # Use the model's light positions in the high windows and along the bridge.
    dusk=next(sc for sc in b.data.scenes if sc.get('Lighting variant')=='X')
    count2=0
    for ob in dusk.objects:
        if ob.type!='LIGHT' or ob.data.type!='POINT':continue
        is_tower=ob.name.startswith('Lantern tower') and ob.location.y<401
        if not is_tower and not (ob.name.startswith('Castle') and ob.location.z>86 and ob.location.x>-64):continue
        if not projects(ob.location):continue
        point('Window spill',ob.location,ob.data.energy*(.733 if is_tower else .956),max(1.22,ob.data.shadow_soft_size),rng.uniform(73,100))
        count2+=1
    print('ANCHORAGE',count,'ships,',count2,'palace and Sept lights',flush=True)
