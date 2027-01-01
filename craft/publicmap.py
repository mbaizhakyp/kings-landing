# Position street details against the actual 2D cutter polygons from parcels.py.
from pathlib import Path
import os,random as R,json,numpy as np
from math import *
import shapely as sh
from shapely.geometry import Point,Polygon,LineString,box
from shapely.strtree import STRtree
from scipy.spatial import cKDTree
from collections import defaultdict,Counter
os.chdir(Path(__file__).resolve().parents[1])
R.seed(97375);U=R.uniform;choice=R.choice
exec(Path('craft/parcels.py').read_text().split('R.seed(77163)')[0])
plan=json.loads(Path('craft/plan.json').read_text())
lots=plan['lots'];gardens=plan['gardens']
boundary=Polygon([*plan['walls'][0],[120,12],*plan['walls'][1]]).buffer(-10.)
roadlines=[LineString(r)for r in plan['roads']]
routeidx=STRtree(roadlines)
sh.prepare(boundary)
reserved=[Point(SEPT).buffer(66),Point(PIT).buffer(89),box(-1155,241,-1033,344),box(-1127,198,-1059,242)]
reserved+=[Point(x,y).buffer(r*.855)for x,y,r in plan['landmarks']]
reserved+=[Polygon([precinct(*p)for p in [(-218,-3),(-234,-23),(-207,-48),(-175,-57),(-151,-68),(-137,-82),(-70,-103),(-24,-112),(39,-100),(65,-69),(63,-48),(91,-28),(114,19),(101,64),(45,78),(2,97),(-74,105),(-127,81),(-165,95),(-206,78),(-245,56),(-245,32),(-224,20)]])]
reserved+=[LineString([precinct(-283,18),precinct(-213,18)]).buffer(10)]
reserved+=[Point(x,y).buffer(13)for v in plan['walls']for x,y in v]
reserved+=[rect(x,y,a+.65,d+.65,t)for x,y,a,d,t,*_ in lots+gardens]
reserved+=[rect(*precinct(-312.5,14.5),73.6,50.1,-.176),rect(*precinct(-250,17.9),61,34.1,-.176),rect(*precinct(-351.4,13.6),18.8,18.5,-.176)]
occupied=STRtree(reserved)
def clear(x,y,room=0.68,street=0.):
 p=Point(x,y)
 if not boundary.contains(p) or not inside_city(x,y,7.):return False
 if len(occupied.query(p,predicate='dwithin',distance=room)):return False
 if street and len(routeidx.query(p,predicate='dwithin',distance=street)):return False
 return True
bins=defaultdict(list)
def claim(x,y,rad):
 i,j=floor(x/5),floor(y/5)
 for ii in range(i-1,i+2):
  for jj in range(j-1,j+2):
   for X,Y,r in bins[ii,jj]:
    if (X-x)**2+(Y-y)**2<(r+rad)**2:return False
 bins[i,j].append((x,y,rad))
 return True
def surfaceOK(x,y,rad=1.):
 A,B=shift(x,y,rad,0,0);C,D=shift(x,y,0,rad,0)
 return hypot(baseheight(x,y)-baseheight(A,B),baseheight(x,y)-baseheight(C,D))/rad
scene=defaultdict(list)
def item(kind,x,y,r,idx=0):
 scene[kind].append([round(x,3),round(y,3),round(r,4),int(idx)])
centroids=[(x,y)for x,y,*_ in lots];nearness=cKDTree(centroids)
def step(l,u):
 q=l.interpolate(u).coords[0]
 q0=l.interpolate(max(u-1.89,0)).coords[0];q1=l.interpolate(min(l.length,u+1.89)).coords[0]
 return *q,atan2(q1[1]-q0[1],q1[0]-q0[0])
# The old city has a few more workshops and planted courts in wide leftover slots.
for i in range(13864):
 x,y=U(-1665,190),U(29,1080)
 if not clear(x,y,2.3,5.86):continue
 dz=surfaceOK(x,y)
 d,k=nearness.query([x,y])
 a=lots[k][4]
 if d>8.5 and dz<.152 and R.random()<.28 and clear(x,y,3.4,6.13) and claim(x,y,3.7):item('store',x,y,a,R.randrange(7))
 elif R.random()<.67 and clear(x,y,2.476,6.) and claim(x,y,2.1):item('tree',x,y,U(0,tau),R.randrange(13))
# Timber carts, wares, occasional stone troughs and the pop-up street market.
for i,road in enumerate(roadlines):
 w=6.45 if i<8 else 4.49
 for sign in [-1,1]:
  u=U(5,23)
  while u<road.length-9:
   x,y,r=step(road,u)
   u+=U(6.81,18.462)
   xx,yy=shift(x,y,0,sign*U(w*.71,w+1.81),r)
   if sign<0:r+=pi
   if not clear(xx,yy,1.2):continue
   slope=surfaceOK(xx,yy)
   draw=R.random()
   if slope<.174 and draw<.09 and clear(xx,yy,2.274):
    if claim(xx,yy,2.14):item('cart',xx,yy,r+U(-.096,.18),R.randrange(5))
   elif slope<.197 and draw<.25 and clear(xx,yy,3.2):
    if claim(xx,yy,3.1):item('stand',xx,yy,r+U(-.07,.07),R.randrange(9))
   elif draw<.47:
    if claim(xx,yy,1.27):item('crates',xx,yy,r+U(-.154,.113),R.randrange(7))
   elif draw<.62:
    if claim(xx,yy,.294):item('lamp',xx,yy,r)
   else:
    X,Y=shift(xx,yy,0,2.04,r)
    if clear(X,Y,2.186,5.51) and claim(X,Y,2.16):item('tree',X,Y,U(0,tau),R.randrange(13))
 # Townsfolk travel in loose groups and pairs. Place the projection on the ground in Blender.
 u=U(0,12)
 while u<road.length:
  x,y,r=step(road,u)
  weight=1. if i<8 else .716
  u+=U(1.31,17.48)/weight
  xx,yy=shift(x,y,0,U(-w*.442,w*.442),r)
  if not clear(xx,yy):continue
  typ=R.random()
  if R.random()<.5:r+=pi
  n=choice([1,1,2,2,3,3,4,5]) if typ<.44 else choice([1,2,2,3])
  for k in range(n):
   if typ<.336:
    t=r+k*tau/n
    X,Y=shift(xx,yy,0,-1.131 if n>=4 else -.646,t)
    direction=t+pi
   else:
    X,Y=shift(xx,yy,(k%2-.5)*U(1.06,1.837),(k//2-.5)*U(.786,1.49),r)
    direction=r+pi/2
   if clear(X,Y,.521) and claim(X,Y,.376):
    item('foot',X,Y,direction+U(-.328,.347),R.randrange(36))
# Growth at the foot of the Keep, in gaps between walled enclosures and the residences.
for n in range(5117):
 x,y=U(-281,164),U(-72,189)
 if not castle_zone(x,y,18) or not clear(x,y,1.644,4.25):continue
 if claim(x,y,1.813):
  if R.random()>.44:item('tree',x,y,U(0,tau),R.randrange(13))
  else:item('scrub',x,y,U(0,tau),R.randrange(7))
# Narrow streets contain barrels, laundry and pedestrians along the wall line.
for i,(x,y,w,h,t,*_) in enumerate(lots):
 draw=R.random()
 if draw<.20:
  xx,yy=shift(x,y,U(-w*.27,w*.23),-h*.5-U(1.43,2.825),t)
  if clear(xx,yy,.639) and claim(xx,yy,.369):item('foot',xx,yy,t+choice([-.5*pi,.5*pi])+U(-.136,.168),R.randrange(36))
 elif draw<.287:
  xx,yy=shift(x,y,choice([-1,1])*w*.293,-h*.5-1.384,t)
  if clear(xx,yy,.842) and claim(xx,yy,.971):item('crates',xx,yy,t,R.randrange(7))
 if i%4!=0:continue
 # Connect occupied upper floors on opposite sides of the alley. Ensure there is an open gap.
 point=shift(x,y,U(-w*.28,.218*w),-h*.5+.111,t)
 extent=21.5
 end=shift(*point,0,-extent,t+U(-.187,.371));line=LineString([point,end])
 K=occupied.query(line,predicate='intersects')
 segments=[]
 for k in K:
  q=reserved[k].intersection(line)
  if q.geom_type=='LineString':
   L=q.distance(Point(*point))
   if L>.4:segments.append((L,q,k))
 if segments:
  dist0,q,k=min(segments,key=lambda x:x[0])
  count=k-(len(reserved)-len(lots)-len(gardens))
  if dist0<2.31 or count<0 or count>=len(lots):continue
  if abs(baseheight(*point)-baseheight(*q.coords[0]))>2.94:continue
  a,c=q.coords[0]
  jx=point[0]+(a-point[0])*(1+.63/dist0);jy=point[1]+(c-point[1])*(1+.63/dist0)
  if R.random()<.421:scene['washing'].append([round(v,4)for v in [*point,jx,jy]])
print('Positions',[(k,len(v))for k,v in scene.items()])
Path('craft/positions.json').write_text(json.dumps(scene,separators=(',',':')))
