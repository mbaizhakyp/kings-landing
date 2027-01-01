# Smoothed route data, parcel-edge proximity and crop assignments are stored in
# compact non-color rasters. They describe geometry, not premade imagery.
from pathlib import Path
import json,os,sys
os.chdir(Path(__file__).resolve().parents[1])
exec(Path('craft/parcels.py').read_text().split("lots=[]")[0])
plan=json.loads(Path('craft/plan.json').read_text())
seed0=18679
R.seed(seed0)
from scipy.spatial import cKDTree
from shapely.geometry import MultiLineString
from scipy.interpolate import CubicSpline
def worldroute(W,H,x0,y0,res):
 def line(plane,x,y,X,Y,rate):
  x=(x-x0)*res-.5;X=(X-x0)*res-.5;y=H-(y-y0)*res-.5;Y=H-(Y-y0)*res-.5
  w=rate*res
  xmin,xmax=max(0,floor(min(x,X)-w)),min(W,ceil(max(x,X)+w))
  ymin,ymax=max(0,floor(min(y,Y)-w)),min(H,ceil(max(y,Y)+w))
  if xmax<=xmin or ymax<=ymin:return
  yy,xx=np.ogrid[ymin:ymax,xmin:xmax];a=X-x;h=Y-y
  t=np.clip(((xx-x)*a+(yy-y)*h)/(a*a+h*h+1e-8),0,1)
  dd=np.sqrt((x+a*t-xx)**2+(y+h*t-yy)**2)
  data=np.rint(255-255*np.minimum(dd/w,1.0)).astype('u1')
  view=plane[ymin:ymax,xmin:xmax]
  np.maximum(data,view,out=view)
 def segment(plane,points,width):
  for A,C in zip(points,points[1:]):line(plane,*A,*C,width)
 def mark(plane,x,y,a,d,r,w):
  # Distance to the boundary of an oriented footprint.
  u=min(.5*hypot(a,d)+w,35.)
  ix,iy=(x-x0)*res-.5,H-(y-y0)*res-.5
  left,right=max(0,floor(ix-u*res)),min(W,ceil(ix+u*res));t,b=max(0,floor(iy-u*res)),min(H,ceil(iy+u*res))
  if right<=left or t>=b:return
  yy,xx=np.ogrid[t:b,left:right];xx=(xx-ix)/res;yy=(iy-yy)/res
  dx=np.maximum(0,np.abs(xx*cos(r)+yy*sin(r))-.5*a);dy=np.maximum(0,np.abs(yy*cos(r)-xx*sin(r))-.5*d)
  view=plane[t:b,left:right]
  np.maximum(view,np.rint(np.maximum(1-np.sqrt(dx*dx+dy*dy)/w,0.)*255).astype('u1'),out=view)
 def xy(x,y):return (round((x-x0)*res-.5),round(H-(y-y0)*res-.5))
 return segment,mark,xy
def cityfields():
 W,H=4608,3072
 segment,mark,xy=worldroute(W,H,-1920,-192,2)
 avenue=np.zeros((H,W),'u1');front=np.zeros_like(avenue);local=np.zeros_like(avenue)
 for k,points in enumerate(plan['roads']):
  segment(avenue,points,[8.799,7.875,7.984,8.279,8.039,7.597,7.647,7.693][k] if k<8 else 5.941)
 for x,y,a,d,r,j,k in plan['lots']:mark(front,x,y,a,d,r,4.251)
 for face in voronoi.geoms:
  if face.intersects(boundary):segment(local,list(face.exterior.coords),3.512)
 for p in plan['walls']:segment(front,p,6.)
 for x,y,r in plan['landmarks']:mark(avenue,x,y,r*1.074,r*1.144,.098,r*.621)
 # Selection masks fade into natural stone outside the council square.
 for j in range(2):
  mark(avenue,*precinct(-312.4+j*36.4,14.6),27.,32.,-.176,12.)
 for f,a in [('Avenues',avenue),('Facades',front),('Alleys',local)]:print(f,np.count_nonzero(a),flush=True)
 Image.fromarray(np.stack((avenue,front,local),axis=2)).save('assets/plan_centre.png',compress_level=5)
def catmull(P):
 q=np.array(P);ll=np.linalg.norm(np.diff(q,axis=0),axis=-1);t=np.r_[0,np.cumsum(ll)]
 return CubicSpline(t,q,bc_type='natural')(np.linspace(0,t[-1],max(round(t[-1]/13),3))).tolist()
def farmland():
 W,H=5632,3328;x0=-3840;y0=-512
 segment,mark,xy=worldroute(W,H,x0,y0,1.)
 main=np.zeros((H,W),'u1');boundaryfield=np.zeros_like(main)
 # Roads leave the five land gates and wind away to the uplands.
 traces=[
 [gates[2],(-1785,354),(-1878,296),(-2117,242),(-2264,128),(-2442,89),(-2741,64),(-3082,-117),(-3901,-159)],
 [gates[3],(-1697,753),(-1830,813),(-2073,797),(-2266,828),(-2476,1007),(-2751,1123),(-3144,1172),(-3564,1432),(-3983,1523)],
 [gates[4],(-1003,1211),(-1038,1346),(-1197,1503),(-1271,1676),(-1462,1795),(-1615,1887),(-1708,2024),(-2119,2252),(-2551,2434),(-3014,2998)],
 [gates[5],(-166,1094),(-189,1247),(-164,1347),(-35,1492),(14,1768),(-63,2043),(-192,2282),(-249,2582),(-196,2924)],
 [gates[6],(117,532),(134,558),(151,608),(224,718),(336,850),(401,1053),(399,1189),(419,1308),(503,1437),(798,1524),(1031,1752),(1452,1905),(1853,2165)],
 [(-1878,296),(-1855,478),(-1830,813),(-1791,935),(-1612,1093),(-1461,1228),(-1275,1314),(-1038,1346),(-761,1312),(-556,1242),(-189,1247),(104,1161),(266,1168),(401,1053)],
 [(-2073,797),(-2060,643),(-2081,399),(-2117,242),(-2165,102),(-2187,-68)],
 [(-1830,813),(-1952,1017),(-2035,1178),(-2217,1439),(-2221,1624),(-2458,1882),(-2716,2012)],
 [(-1461,1228),(-1505,1396),(-1489,1514),(-1462,1795)],
 [(-761,1312),(-676,1439),(-629,1648),(-701,1809),(-656,2118),(-489,2288),(-192,2282)],
 [(-164,1347),(-385,1447),(-676,1439),(-933,1476),(-1197,1503)],
 [(419,1308),(291,1394),(102,1416),(-35,1492)],
 [(-1271,1676),(-935,1711),(-701,1809),(-348,1821),(14,1768)],
 [(-2264,128),(-2358,321),(-2316,604),(-2266,828),(-2186,1041),(-2035,1178),(-1768,1255),(-1505,1396)]]
 traces=[catmull(P)for P in traces]
 for j,P in enumerate(traces):segment(main,P,8.5 if j in [0,1,2,3,4] else 5.886)
 passed=[]
 for P in traces:
  for (x,y) in P: 
   if x>-2851 and y<2098 and edge(x,y)<.5:passed.append((round(x),round(y)))
 print('Check trail cross-shore nodes',passed[:21],flush=True)
 # Parcel boundaries follow long strips of cultivated land outside the walls.
 routearea=unary_union([LineString(P).buffer(6.271 if j<5 else 4.891,quad_segs=3)for j,P in enumerate(traces)])
 farmstrip=boundary.buffer(822,quad_segs=8).difference(boundary.buffer(47,quad_segs=7))
 farmstrip=farmstrip.difference(routearea)
 crop=Image.new('L',(W,H),0);brush=ImageDraw.Draw(crop)
 fields=[];yardlist=[];trees=[];fences=[]
 roadseat=[Point(x,y)for x,y in gates[2:]]
 for X,Y in [(-1909,408),(-2047,736),(-1894,1014),(-1477,1154),(-1282,1357),(-949,1317),(-172,1183),(126,1081),(336,1259),(-1042,1503),(-2235,611),(-2208,172)]:
  if not farmstrip.contains(Point(X,Y)):continue
  R0=U(31,55);yardlist.append([X,Y,R0,U(-.28,.311)])
  farmstrip=farmstrip.difference(Point(X,Y).buffer(R0,quad_segs=5))
 # Anisotropically offset smallholdings with narrow furrows.
 count=0
 for j in range(-1,20):
  for i in range(-4,34):
   X=-2357+i*96+24*sin(j*.57)+23*cos(i*.23)+U(-8,8)
   Y=-12+j*107+38*cos(i*.511)+U(-17,17)
   if not farmstrip.intersects(Point(X,Y)):continue
   if X< -2453 or (X>-1576 and X<-734 and Y>1587 and R.random()<.691) or Y>1833 or X>576 or R.random()<.262:continue
   if edge(X,Y)<87 or X>343 and Y<917:continue
   yaw=U(-.267,.138)+.078*cos(j*.618)
   n=R.choice([1,2,2,3,4])
   dx=U(73.09,87.13);dy=U(73.22,89.74)
   src=R.choice([32,67,102,134,164,202,224,239])
   for k in range(n):
    x,y=shift(X,Y,dx*((k+.5)/n-.5),0,yaw)
    poly=rect(x,y,dx/n-U(.88,3.44),dy*U(.776,1.144),yaw+U(-.031,.03)).intersection(farmstrip)
    for p in pieces(poly):
     if p.area<120:continue
     P=list(p.exterior.coords);color=int(max(24,min(src+U(-16,14),248)))
     brush.polygon([xy(a,d) for a,d in P],color)
     segment(boundaryfield,P,3.677)
     fields.append([x,y,dx/n,dy,yaw,color])
     if color in range(131,180) or color>210:
      # Regular rows of fruit trees and darker cypress windbreaks.
      t0=U(6.4,11.56)
      for a in np.arange(-dx/n*.42,dx/n*.41,t0):
       for d in np.arange(-dy*.46,dy*.5,t0):
        X1,Y1=shift(x,y,a+U(-.487,.487),d+U(-.377,.377),yaw)
        if p.contains(Point(X1,Y1)) and R.random()<.868:
         trees.append([X1,Y1,U(3.16,7.717),U(0,tau),int(color>210)])
     if R.random()<.39:
      pairs=sorted(zip(P,P[1:]),key=lambda t:-dist(*t))
      if pairs and dist(*pairs[0])>23:fences.append(pairs[0])
     count+=1
 for x,y,r,t in yardlist:
  mark(main,x,y,r*1.539,r*1.063,t,9)
  # Access lanes should reach a public road.
  q=MultiLineString([l for l in traces]);v=q.interpolate(q.project(Point(x,y)))
  segment(main,[(x,y),v.coords[0]],4.818)
 field=np.asarray(crop)
 print('Rural plots',count,len(yardlist),'farms',len(trees),'orchard trees',len(fences),'boundaries',flush=True)
 img=np.stack([main,field,boundaryfield],axis=-1)
 Image.fromarray(img).save('assets/plan_valley.png',compress_level=4)
 Path('craft/fieldplan.json').write_text(json.dumps({'farms':yardlist,'trails':traces,'trees':trees,'fences':fences},separators=(',',':')))
cityfields()
farmland()
