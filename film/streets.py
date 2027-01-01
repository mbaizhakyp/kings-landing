from pathlib import Path
import json,math
from math import pi,cos,sin,atan2,tau
import bpy as b
import numpy as np
from mathutils import Vector
from motion import xyz,deform,linked,frames,keep,linear
from gait import Model
from path import C
from edit import FPS
occupants=json.loads(Path('film/actors.json').read_text())
civ='Avenues • pedestrians';dev='Sept • visitors';court='Red Keep • the court'
def retire(s,name,j):
    mesh=s.objects[name].data;v=mesh.vertices[j];v.co.z=-220;mesh.update()
def custom(s,name,j):
    x,y,z,i,angle,sx,sy,h=occupants[name][j]
    retire(s,name,j)
    mesh=b.data.meshes['Tailor • Civilian • '+str(i)].copy()
    ob=linked(s,mesh,'Walk • '+str(i));ob.location=x,y,z
    ob.rotation_euler=(0,0,angle);ob.scale=(sx,sy,h)
    edges=np.empty((len(mesh.edges),2),'i');mesh.edges.foreach_get('vertices',edges.ravel())
    form=Model(i,xyz(mesh),edges)
    ob.cycles.use_deform_motion=False
    return ob,mesh,form

def breathe(s,name,j,work,gain=.84):
    ob,mesh,form=custom(s,name,j);ph=2.7*j+4.62*form.i
    ob.location.z+=.01
    def part(t):
        deform(mesh,form.rest(t,ph,0,gain))
    work.append(part)
def walk(s,name,j,work,n,*,yaw=None,phase=.53,rate=1.72,step=.564,pos=None,look=0.0):
    ob,mesh,form=custom(s,name,j)
    x,y,z=ob.location[:];scale=float(ob.scale.z)
    ob.scale=(scale,)*3
    if pos:x,y,z=pos
    if yaw is None:yaw=ob.rotation_euler.z
    facing=Vector((sin(yaw),-cos(yaw),0));right=Vector((cos(yaw),sin(yaw),0))
    stair=name==dev
    underfoot=name==civ
    if stair:
        step=.365
        # Separate the two pairs in the projection, without changing their treads.
        x+={41:-1.36,18:-.72}.get(j,0.)
    if underfoot:
        # Evaluate the same ground used by the camera, including changes in crossfall.
        hill=s.objects['Cape • city slopes • hinterland']
        view=b.context.evaluated_depsgraph_get();floor=hill.evaluated_get(view)
        dist=np.arange(-1.0,step*rate*n/FPS+1.25,.127)
        origin=Vector((x,y,211.))
        def down(a,lateral):
            hit,q,c,i=floor.ray_cast(origin+facing*a+right*lateral,(0,0,-1))
            if not hit:raise ValueError('Missing terrain beneath actor')
            return float(q.z)
        sweep=np.array([[down(a,j*scale)for a in dist]for j in (0.,-.092,.092)])
        print('GROUND',j,round(z,4),round(float(np.interp(0.,dist,sweep[0])),4),flush=True)
    def position(t):
        ticks=t*rate+phase
        u=(ticks-.5)*step if stair else t*rate*step
        g=(.18/.365 if stair else 0.)
        floorz=z+u*g-.003
        left=rightheight=0.
        if underfoot:
            floorz=float(np.interp(u,dist,sweep[0]))
            g=(np.interp(u+.25,dist,sweep[0])-np.interp(u-.25,dist,sweep[0]))*2.
            left=(np.interp(u,dist,sweep[1])-floorz)/scale
            rightheight=(np.interp(u,dist,sweep[2])-floorz)/scale
            floorz+=.011
        else:
            if not stair:floorz=65.008
        coord=Vector((x,y,floorz))+facing*u
        return coord,ticks,g,(left,rightheight)
    for f,t in frames(n,2):
        p,*_=position(t);keep(ob,f,p,(0,0,yaw))
    linear(ob)
    def update(t):
        _,ticks,g,dh=position(t)
        pts,_=form.solve(ticks,step/scale,g,stair,t,dh,scale,look)
        deform(mesh,pts)
    work.append(update)
def action(s,key,n,rows,opts,work):
    if key=='linen':
        from fabric import wash
        wash(s,n,work)
        fw=C['Hanging linen']['aim'];a=atan2(fw[0],-fw[1])
        retire(s,civ,1634)
        # One basket carrier and one man in a windblown cloak follow the grade of River Row.
        walk(s,civ,1635,work,n,yaw=a+.054,phase=.274,rate=1.732,step=.569,look=-.173)
        walk(s,civ,1633,work,n,yaw=a-.051,phase=1.391,rate=1.637,step=.653,look=.213)
        walk(s,civ,3966,work,n,yaw=a+pi+.067,phase=.25,rate=1.61,step=.451,look=.199)
        walk(s,civ,1632,work,n,yaw=a+pi-.098,phase=.7,rate=1.81,step=.583)
        walk(s,civ,1631,work,n,yaw=a+pi+.119,phase=.05,rate=1.73,step=.487)
    elif key=='stairs':
        from fabric import garlands
        garlands(s,work)
        # The treads are 365 mm deep and the rise is exactly 180 mm per tread.
        walk(s,dev,17,work,n,yaw=pi,phase=.69,rate=1.58,look=.097)
        walk(s,dev,18,work,n,yaw=pi,phase=.342,rate=1.74,look=-.226)
        walk(s,dev,41,work,n,yaw=pi,phase=.256,rate=1.867,look=.125)
        walk(s,dev,42,work,n,yaw=pi,phase=.797,rate=1.77,look=-.149)
        for i in [13,14,15,16,19,20,21,22,39,40]:breathe(s,dev,i,work,1.05)
    elif key=='garden':
        from waterworks import cascade
        cascade(s,n,work)
        from fabric import standards
        standards(s,work)
        walk(s,court,4,work,n,yaw=1.832,pos=(-104.41,3.547,65.023),phase=.37,rate=1.76,step=.571,look=.097)
        for i in (5,6,7,8,9,10,12,19,20):breathe(s,court,i,work)
