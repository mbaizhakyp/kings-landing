"""Per-frame physical camera matrices in display-pixel coordinates, positive Z forward."""
from pathlib import Path
from math import sin,cos,radians
import json,sys,numpy as np,random,math
def frame(cam,w,h):
    yaw,pitch,roll=[radians(cam[st])for st in ('yaw','pitch','roll')]
    X=np.array([cos(yaw),-sin(yaw),0]);Y=np.array([-sin(yaw)*sin(pitch),-cos(yaw)*sin(pitch),cos(pitch)])
    Z=np.array([sin(yaw)*cos(pitch),cos(yaw)*cos(pitch),sin(pitch)])
    T=np.array([cos(roll)*X+sin(roll)*Y,sin(roll)*X-cos(roll)*Y,Z])
    f=w*cam['lens']/36
    P=np.array([[f,0,w*.5],[0,f,h*.5+w*cam['shift']],[0,0,1.]])@T
    return np.r_[cam['eye'],P.flatten(),np.linalg.inv(P).flatten()]
def deck_camera(row,index):
    rng=random.Random(4556);ph=rng.uniform(0.,math.tau);w=rng.uniform(1.02,1.45)
    t=index/24
    pos=np.array([-339.,-244.,-.17632+.31*(.106*sin(w*t+ph)+.037*sin(2.02*w*t-ph))])
    a=.03147+.31*.024*cos(.856*w*t+ph)
    p=-.00897+.31*.0088*sin(1.258*w*t+ph)
    r=-.61+.31*.0022*sin(w*t*.7-ph)
    A=np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
    B=np.array([[cos(p),0,sin(p)],[0,1,0],[-sin(p),0,cos(p)]])
    C=np.array([[cos(r),-sin(r),0],[sin(r),cos(r),0],[0,0,1]])
    R=C@B@A
    P=row[3:12].reshape(3,3)@R
    return np.r_[R.T@(row[:3]-pos),P.flatten(),np.linalg.inv(P).flatten()]
def make(name):
    p=Path('film/cuts')/name
    d=json.loads((p/'camera.json').read_text())
    with (p/'optics').open('w')as f:
        print(d['width'],d['height'],d['count'],d['take'],file=f)
        for j,row in enumerate(d['rows']):
            m=frame(row,d['width'],d['height'])
            if d['take']=='deck':print(*m,*deck_camera(m,j),file=f)
            else:print(*m,*m,file=f)
    return d
if __name__=='__main__':
    for key in sys.argv[1:]:make(key)
