import numpy as np,json
from pathlib import Path
from math import pi,tau,sin,cos,atan2,radians,dist,hypot
from path import compose,C
from edit import EDIT,FPS
from camdata import frame
a=json.load(open('film/actors.json'))
def project(p,cam):
 m=frame(cam,2560,1152)
 rv=m[3:].reshape(2,3,3)[0]@(np.array(p)-m[:3])
 return np.array([rv[0]/rv[2]/2560,rv[1]/rv[2]/1152,rv[2]])
def project_actor(name,id,t,yaw,phase,rate,step,start=None):
 p=a[name][id]
 origin=np.array(start if start else p[:3])
 stair=name.startswith('Sept')
 stride=(t*rate+(phase-.5 if stair else 0))*step
 up=stride*(.18/.365 if stair else -.192 if name.startswith('Avenues')else 0)
 out=origin+[sin(yaw)*stride,-cos(yaw)*stride,up]
 return out,out+[0.,0.,1.735*p[-1]]
def audit():
 for key,(n,*_) in EDIT.items():
  path=[compose(key,j/(n-1),n)for j in range(n)]
  p=np.array([r['eye']for r in path])
  v=np.linalg.norm(np.diff(p,axis=0),axis=1)*FPS
  length=v.sum()/FPS
  print(key,'path length',round(length,2),'speed',round(v.min(),2),'-',round(v.max(),2),'m/s')
  if key=='garden':
    cx,cy=-101*cos(-.176)+18*sin(-.176),14-101*sin(-.176)-18*cos(-.176)
    print('  basin clearance',round((np.hypot(p[:,0]-cx,p[:,1]-cy)-6.82).min(),2))
  if key=='stairs':
    axis=(p[:,1]-284.32)/.365
    print('  eye heights',np.round(np.percentile(p[:,2]-57.88-.18*(np.floor(axis)+1),[0,50,100]),2))
  if key=='linen':
    h=np.array([row[4][1]for row in json.load(open('film/ground.json'))['Hanging linen']])
    dx,dy=C['Hanging linen']['aim'][:2];d=atan2(dx,-dy)
    start=C['Hanging linen']['eye'];travel=(p[:,0]-start[0])*sin(d)-(p[:,1]-start[1])*cos(d)
    print('  eye heights',np.round(np.percentile(p[:,2]-np.interp(travel,np.arange(-18,56)*.25,h),[0,50,100]),2))
  plans={'garden':('Red Keep • the court',[(4,1.832,.37,1.76,.571,(-104.41,3.547,65.023))]),
  'stairs':('Sept • visitors',[(17,pi,.69,1.58,.365),(18,pi,.342,1.74,.365),(41,pi,.256,1.867,.365),(42,pi,.797,1.77,.365)]),
  'linen':('Avenues • pedestrians',[(1635,-1.114+.054,.274,1.732,.569),(1633,-1.114-.051,1.391,1.637,.653),(3966,-1.114+pi+.067,.25,1.61,.451)])}
  if key not in plans:continue
  name,walks=plans[key]
  for actor in walks:
    q=[]
    for i,cam in enumerate(path):
     a0,b=project_actor(name,actor[0],i/FPS,*actor[1:])
     q.append(np.r_[project(a0,cam),project(b,cam)[1]])
    print('   actor',actor[0],'first/mid/last [x,foot,depth,head]',*[np.round(q[i],2)for i in (0,len(path)//2,-1)])
if __name__=='__main__':audit()
