from math import *
import os,sys,json,random as R
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
import shapely as shp
from shapely.geometry import Polygon,Point,LineString,MultiPoint,box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from shapely import affinity
from scipy.interpolate import splprep,splev
os.chdir(Path(__file__).resolve().parents[1])
def clamp(t,a=0,b=1):return min(max(t,a),b)
def smooth(a,b,x):
 t=clamp((x-a)/(b-a));return t*t*(3-2*t)
def mix(a,b,t):return a+(b-a)*t
def shift(x,y,a,d,r):return x+a*cos(r)-d*sin(r),y+a*sin(r)+d*cos(r)
def rect(x,y,a,d,r):
 return Polygon([shift(x,y,i*a/2,j*d/2,r) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
exec(Path('craft/setting.py').read_text())
R.seed(77163);U=R.uniform
# South wall, broken only at the castle. The north trace has a slight bow between gatehouses.
south=[(x,coast(x)+18) for x in range(-1145-EXTENSION,-229,46)]+[precinct(-206,78)]
eastwall=[precinct(63,-48),(131,87)]+[(cityeast(y),y) for y in range(135,949,43)]
north=[(x,citynorth(x)) for x in range(285,-1059-EXTENSION,-52)]
west=[(citywest(y),y) for y in range(890,-4,-53)]
outline=south+eastwall+north+west
boundary=Polygon(outline).buffer(0)
gates=[south[5],south[11],west[10],west[3],north[25],north[9],eastwall[11]]
routes=[
 [precinct(-275,18),(-347,89),(-442,151),(-562,191),(-636,225),(-635,267)],
 [gates[1],(-638,127),(-628,189),(-635,239)],
 [gates[2],(-1110,394),(-947,365),(-792,328),(-709,326),(-649,276)],
 [gates[4],(-581,860),(-578,700),(-644,594),(-642,493)],
 [gates[3],(-935,742),(-830,693),(-787,539),(-710,469)],
 [gates[0],(-886,124),(-802,214),(-792,328),(-773,431),(-706,478),(-639,492),(-553,450),(-542,357),(-575,271),(-636,225)],
 [gates[5],(-124,934),(-200,765),(-268,641),(-288,495),(-252,392),(-201,274),(-179,169),(-176,92)],
 [gates[6],(-55,493),(-138,392),(-243,381),(-390,345),(-542,357)],
 [(-1115,107),(-964,128),(-804,214),(-704,207),(-629,215)],
 [(-253,73),(-195,184),(-231,304),(-353,427),(-438,537),(-407,651),(-344,745)],
 [(-546,798),(-731,850),(-942,863),(-1000,875)],
 [(-708,484),(-709,566),(-629,613),(-446,634),(-307,655),(-127,625),(112,581),gates[6]],
 [(-763,131),(-970,151),(-1114,213),(-1221,300)],
 [(-1125,401),(-1030,475),(-997,601),(-833,698),(-695,718),(-569,699)],
 [(-85,109),(-24,192),(57,240),(-40,389),(-55,541),(43,695),(164,848),(276,857)]
]
def metric(p):
 if p in gates or p==precinct(-275,18):return p
 return (longway(p[0]),p[1])
routes=[[metric(p)for p in l]for l in routes]
routes.extend([
 [(-811,76),(-773,195),(-789,370),(-681,545),(-711,726),(-820,866),(-803,1094)],
 [(-387,68),(-551,128),(-735,123),(-924,181)],
 [(-321,931),(-654,999),(-968,951),(-1084,902)],
 [(-728,334),(-583,387),(-516,454),(-388,445),(-248,392)],
 [(-942,655),(-852,514),(-809,365),(-880,291),(-1049,239)]
])
def curve(pts):
 if len(pts)<3:return LineString(pts)
 tck,_=splprep(np.array(pts).T,k=min(2,len(pts)-1),s=25)
 return LineString(np.stack(splev(np.linspace(0,1,len(pts)*7),tck),axis=1))
roads=[curve(ps) for ps in routes]
reserves=[Point(SEPT).buffer(72),Point(PIT).buffer(90),affinity.scale(Point(-43,19).buffer(1),219,125),LineString([precinct(-283,18),precinct(-208,18)]).buffer(10),box(-694-EXTENSION,248,-575-EXTENSION,334),box(-658-EXTENSION,194,-610-EXTENSION,276),box(-681-EXTENSION,200,-596-EXTENSION,244)]
landmarks=[(-803,205,23),(-423,519,22),(-997,598,32),(-467,101,26),(-278,397,18),(-942,832,24),(55,576,24),(-105,246,23),(-866,480,26),(-199,905,21),(-197,183,32),(-284,650,25),(-512,215,26),(-699,707,24),(-1049,298,26),(-42,804,25),(-102,471,22),(-1036,176,19)]
landmarks=[(longway(x),y,r) for x,y,r in landmarks]
landmarks.extend([(-882,464,21),(-678,693,24),(-637,197,22),(-769,527,22),(-515,175,20),(-526,465,24),(-817,995,26),(-1099,791,28),(-1166,656,21),(-1436,348,25)])
for x,y,r in landmarks:reserves.append(Point(x,y).buffer(r))
roadbuf=unary_union([l.buffer(6.55 if j<8 else 4.6,quad_segs=3)for j,l in enumerate(roads)])
buildable=boundary.buffer(-11).difference(unary_union(reserves+[roadbuf]))
def pieces(g):
 if not g.is_empty and g.geom_type=='Polygon':yield g
 elif g.geom_type in ['MultiPolygon','GeometryCollection']:
  for q in g.geoms:yield from pieces(q)
centers=[]
for j in range(-3,21):
 for i in range(-11,23):
  a=-1310+76*i+U(-28,28)+18*sin(j/2.4)+11*sin(i/1.7+j/3.8)
  d=-40+74*j+U(-26,26)+17*cos(i/1.8)
  if (a>-495 and d>245 and d<705) or (a<-988 and d<452):
   if R.random()<.65:centers.append((a+U(24,58),d+U(-24,33)))
  centers.append((a,d))
voronoi=shp.voronoi_polygons(MultiPoint(centers))
lots=[];gardens=[];places=[]
def housing(block,ident):
 if block.is_empty or block.area<77:return
 block=orient(block.simplify(1.83),1)
 reservations=[];outer=block.buffer(.56,join_style=2);shp.prepare(outer)
 ctr=block.centroid
 for j in range(2):
  loops=[block] if j==0 else list(pieces(block.buffer(-14.9,join_style=2)))
  for loop in loops:
   sides=list(orient(loop.simplify(2.4),1).exterior.coords)
   for a,c in sorted(zip(sides,sides[1:]),key=lambda ac:-dist(*ac)):
    theta=atan2(c[1]-a[1],c[0]-a[0]);L=dist(a,c)
    if L<6.9:continue
    base=U(7.8,13.41) if j==0 else U(6.9,10.96)
    n=max(1,round(L/base));factors=[U(.79,1.19)for _ in range(n)];total=sum(factors);u=0
    for index,f in enumerate(factors):
     w=f/total*L
     label=R.random();h=U(8.22,12.35) if j==0 else U(6.61,10)
     offset=U(.07,.82);m=u+w/2;u+=w
     for cut in range(4):
      W=w-U(.33,.89)-.63*cut;H=h-1.09*cut
      if W<5.66 or H<5.68:break
      x,y=shift(*a,m+(0 if cut==0 else (1 if index==0 else -1)*cut*.61),offset+H/2,theta)
      new=rect(x,y,W,H,theta)
      if not outer.contains(new) and not outer.contains(new.buffer(-.61)):continue
      if any(shp.intersects(q,new)for q in reservations):continue
      reservations.append(new)
      if label<.032 or (label<.143 and j==1):
       gardens.append((x,y,W,H,theta))
      else:
       lots.append([round(v,3)for v in (x,y,W,H,theta,j,ident)])
      break
 if not reservations and block.area>148:
  el=block.minimum_rotated_rectangle
  a,c,d,_=list(el.exterior.coords)[:4];w=dist(a,c);h=dist(c,d)
  t=atan2(c[1]-a[1],c[0]-a[0])
  if min(w,h)>7:lots.append([ctr.x,ctr.y,min(13,w*.63),min(12,h*.63),t,1,ident])
  else:gardens.append((ctr.x,ctr.y,6,6,t))
 elif not reservations and block.area>28:gardens.append((ctr.x,ctr.y,5,6,0))
 elif block.area>1750:
  free=block.difference(unary_union(reservations)).buffer(-3.1)
  for v in pieces(free):
   if v.area>26:
    c=v.representative_point();gardens.append((c.x,c.y,5.,5.,0))
for j,region in enumerate(voronoi.geoms):
 if not region.intersects(buildable):continue
 for part in pieces(region.intersection(buildable).buffer(-U(1.29,2.315),join_style=2,mitre_limit=1.96)):
  housing(part,j)
data={'lots':lots,'gardens':gardens,'landmarks':landmarks,'roads':[list(l.coords)for l in roads],'walls':[south,eastwall+north+west+[south[0]]],'gates':gates}
print('area',round(boundary.area),len(lots),'houses',len(gardens),'gardens',round(sum(l[2]*l[3]for l in lots)/boundary.area*100,2),'% occupied',flush=True)
Path('craft/plan.json').write_text(json.dumps(data,separators=(',',':')))
image=Image.new('RGB',(2240,1480),'#b4c2c6');draw=ImageDraw.Draw(image)
def fits(p):return (round(p[0]+1810),round(1300-p[1]))
draw.polygon(list(map(fits,boundary.exterior.coords)),'#f1e5cb','#4c4741',5)
for p in reserves:draw.polygon(list(map(fits,p.exterior.coords)),'#bd7c51')
for l in roads:draw.line(list(map(fits,l.coords)),'#d6b290',7)
for x,y,w,d,r,j,k in lots:
 draw.polygon(list(map(fits,rect(x,y,w,d,r).exterior.coords)),'#93624a' if j==0 else '#b07954')
for x,y,w,d,r in gardens:draw.ellipse((x+1806,1296-y,x+1814,1304-y),'#759354')
image.save('tests/parcels.png')
