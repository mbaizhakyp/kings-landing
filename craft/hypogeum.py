"""Refine the Dragonpit using the measured arena and fossa of the location in Santiponce.
The damaged superstructure, capstones, and central apron are interpretations."""
from pathlib import Path
import time
T0=time.time()
D=Path.cwd()
exec((D/'craft/core.py').read_text())
from mathutils.bvhtree import BVHTree
R.seed(342921);noise.seed_set(4527)
s=b.context.scene
nadir=(-510.,851.)
# Numbering is constant in tour/extract. The new model reuses its material slots.
D0=D/'tour/extract';D1=D/'tour/arena'
D1.mkdir(exist_ok=True)
data=json.load((D0/'index.json').open())
def mat(i):return b.data.materials[data['mat'][i]['name']]
def tooth(i):
 t=data['geo'][str(i)]['name'];ob=next(q for q in s.objects if q.type=='MESH' and q.data.name==t)
 v=np.empty((len(ob.data.vertices),3),'f')
 ob.data.vertices.foreach_get('co',v.ravel())
 assert v.shape[0]==data['geo'][str(i)]['vertices']
 return ob,v
def commit(i,ob,v):
 np.save(D1/(str(i)+'_v.npy'),v)
 ob.data.vertices.foreach_set('co',np.ascontiguousarray(v.ravel()));ob.data.update()
stone,foot,coal,iron,sand,wall,arch,chalk,rock,timber,tar,brick,light,herb,leaf,dirt=map(mat,[16,4,14,8,104,105,106,107,108,6,125,71,64,69,18,54])
xc,yc=nadir
def pt(x,y):return (xc+x,yc+y)
def boxat(m,x,y,z,w,d,h,rot=0):return box(m,*pt(x,y),z,w,d,h,rot)
def rough(m,x,y,z,w,d,h,rot=0,ch=.035,relief=.031):
 # Broken slab with a lower course, chipped aris and weathered lip.
 p=rect(*pt(x,y),w,d,rot);u=[]
 c=min(ch,.21*w,.21*d,h*.475)
 for i,P in enumerate(p):
  for k in (-1,1):
   Q=p[(i+k)%4];L=span(P,Q)
   u.append(midway(P,Q,clamp(U(.47,1.821)*c/L,.008,.367)))
 v=[];F=[];cx,cy=pt(x,y)
 for j in range(3):
  for i,(vx,vy) in enumerate(u):
   dx,dy=vx-cx,vy-cy;dist=hypot(dx,dy)
   off=(U(-.047,.063)*c if j==0 else U(-.08,.092)*c if j==1 else -U(.41,1.28)*c)/dist
   z0=z if j==0 else z+h-U(.64,1.05)*c-relief*.3 if j==1 else z+h+U(-.437,.59)*relief
   v.append((vx+dx*off,vy+dy*off,z0))
   a=j*8+i;k=j*8+(i+1)%8
   if j:F.extend([(a-8,k-8,k),(a-8,k,a)])
 F+=[tuple(reversed(range(8))),tuple(range(16,24))]
 add(m,v,F)
def shard(x,y,z,r,rot=0,shade=None):
 m=shade or pick([rock,wall,arch,chalk,wall,light])
 p=R.randint(4,7)
 vals=[(i*tau/p+U(-.074,.08),r*U(.65,1.185))for i in range(p)]
 w=U(.34,.85);h=U(.44,1.32)*r
 v=[];f=[]
 for j in range(2):
  for i,(t,d) in enumerate(vals):
   sc=1 if j==0 else U(.276,.956)
   v.append((*shift(*pt(x,y),cos(t)*d*sc,sin(t)*d*sc*w,rot),z+U(.38,1.1)*h if j else z-.418*h))
   k=(i+1)%p
   if j:f.extend([(i,k,k+p),(i,k+p,i+p)])
 f.extend([tuple(reversed(range(p))),tuple(range(p,p*2))]);add(m,v,f)
def grass(x,y,z,h):
 # Bent leaves growing from mortar joints. Two-sided plant shader.
 for i in range(R.randrange(8,19)):
  u=U(0,tau);w=U(.015,.066)*h;d=U(.18,.88)*h
  x0,y0=polar(*pt(x,y),U(0,.17*h),u)
  off=U(.45,1.09)*h;v=[]
  for j,c in enumerate((0,.34,1)):
   for sx in (-1,1):v.append((*shift(x0,y0,d*c,sx*w*(1-.923*c),u),z+off*[-.046,.651,U(.64,1.16)][j]))
  add(pick([herb,leaf,herb,mat(1)]),v,[(0,2,3,1),(2,4,5,3)])
# Lower the two independent substrates. Retain the perimeter and the side gates.
root,p=tooth(3810);group=root.users_collection[0]
assert (abs(p[160:320,2]-70.1)<.002).all()
p[160:320,2]=63.401
commit(3810,root,p)
terrain,q=tooth(200)
dx,dy=abs(q[:,0]-xc),abs(q[:,1]-yc)
cut=((dx<34.91)&(dy<7.07))|((dx<15.72)&(dy<14.43))
q[cut,2]=np.minimum(63.031,q[cut,2]);commit(200,terrain,q)
log('Reshaped ground',int(cut.sum()))
# The sandy spread and the 21 by 17 metre underground chamber.
floorZ=70.10;wet=65.51;E=29.85;L=10.53;W=8.56;F=1.91
for side in (-1,1):
 pts=[(38.42*cos(j*pi/80),side*26.85736*sin(j*pi/80)) for j in range(81)]
 pts+=[(-E,0),(-E,side*F),(-L,side*F),(-L,side*W),(L,side*W),(L,side*F),(E,side*F),(E,0)]
 if side==-1:pts=pts[::-1]
 slab(sand,[pt(x,y) for x,y in pts],63.44,floorZ-63.44)
boxat(foot,0,0,64.8,2*L,2*W,.667)
boxat(dirt,0,0,wet-.27,2*E,2*F+.02,.24)
for i in range(15):
 for j in range(12):
  u=-L+(i+.5)*2*L/15;v=-W+(j+.5)*2*W/12
  boxat(pick([foot,wall,stone,foot,wall]),u,v,wet-.18,2*L/15-.009,2*W/12-.008,.184+U(-.016,.018))
# Exposed gallery lining and damaged coping.
for side in [-1,1]:
 boxat(foot,0,side*(W-.241),wet-.16,2*L,.517,4.712)
 for j in range(4):
  x=(j-1.5)*4.371
  boxat(brick,x,side*(W-.83),wet-.118,1.39,1.125,4.675)
  rough(arch,x,side*(W-.89),wet+4.18,1.677,1.235,.31)
 for t in (-1,1):
  boxat(wall,side*(L-.219),t*(F+W)*.5,wet-.17,.564,W-F+.03,4.776)
  boxat(foot,side*(L+E)*.5,t*(F-.161),wet-.191,E-L+.09,.365,4.717)
  # Irregular blocks down both long faces with headers exposed on the top.
  count=19;run=(E-L)/count
  for j in range(count):
   x=side*(L+(j+.5)*run)
   y=t*(F-.252);deep=(.241+.061*sin(j*2.31))
   boxat(pick([wall,arch,foot,foot]),x,y,wet-.07,run-.019,deep,4.384+U(-.122,.092))
   dz=.211+.096*cos(j*1.53)+U(-.108,.128)
   rough(pick([arch,wall,wall,chalk]),x,t*(F-.135),floorZ-.298,run-.014,U(.544,.778),.295+dz,.014*cos(j*3.49),.106,.081)
   if j%6 in (2,4):
    boxat(iron,x,t*(F-.044),floorZ+.042,.145,.12,dz+.136)
    if j%3==1:grass(x,t*(F+.334),floorZ+.007,U(.122,.387))
   for u in range(R.randint(4,17)):
    xx=x+U(-.43,.43);yy=y+t*U(.547,1.306)
    shard(xx,yy,floorZ+.003,U(.036,.296)**1.18,U(-pi,pi))
  # A rust-darkened stone channel below the top course.
  boxat(brick,side*(L+E)*.5,t*(F-.341),68.31,E-L,.128,.348)
  boxat(foot,side*(L+E)*.5,t*(F-.365),68.633,E-L,.148,.067)
 for x in [-6.58,-2.113,2.113,6.58]:
  y=side*2.67
  # Two rows, four piers each, with alternating brick bond.
  boxat(foot,x,y,wet-.105,1.756,1.958,.414)
  boxat(brick,x,y,wet+.21,1.282,1.63,3.855)
  for j in range(32):
   z=wet+.312+j*.1145
   width=1.402+.014*sin(.83*j)
   for k in [-1,1]:
    if j%2==1:u,v,w,d=x+k*.344,y,width*.5-.012,1.673
    else:u,v,w,d=x,y+k*.417,width,.829
    boxat(pick([brick,brick,wall,wall,foot]),u,v,z,w,d,.107)
  rough(arch,x,y,69.47,1.549,1.869,.308,.003,.073,.028)
  rough(foot,x,y,69.729,1.732,1.973,.234,-.012,.061,.034)
 # Access via sloping ramps at the ends and broad staircases to the apron.
 ramp(wall,pt(side*29.862,0),pt(side*22.,0),69.784,65.23,3.11,.4)
 boxat(foot,side*E,0,wet-.2,.251,3.8,4.725)
 for j in range(17):
  x=side*(29.803-(j+.5)*7.821/17)
  rough(pick([chalk,wall,foot,wall,arch]),x,0,70.1-(j+1)*4.562/17-.364,.463,3.103,.37,0,.025,.021)
 # The bottom stair drops to a flat landing. Access opens below the top flight.
 boxat(foot,side*19.808,0,wet-.327,4.47,3.442,.313)
 for j in range(24):
  x=side*(18.044-(j+.5)*7.554/24)
  z=wet+(j+1)*5.226/24
  if j<12:boxat(foot,x,0,wet-.12,.344,3.016,z-wet+.048)
  else:
   for t in (-1,1):boxat(foot,x,t*1.328,wet-.12,.344,.382,z-wet+.047)
   boxat(foot,x,0,z-.396,.342,3.011,.329)
  rough(pick([arch,chalk,arch,stone]),x,0,z-.092,.334,3.067,.102,0,.027,.009)
  if j%4==2:shard(x,pick([-1,1])*1.279,z+.007,U(.029,.082),U(0,pi))
 # Recessed grate below the stair head, visible from the fossa.
 for u in range(-5,6):
  boxat(iron,side*11.043,u*.208,wet,.049,.052,3.227)
 for dz in (.48,2.04,2.85):boxat(iron,side*11.069,0,wet+dz,.062,2.334,.063)
# Old timber lintels above the fossa. A portion has collapsed in the north-east.
for y in (-7.84,-2.67,2.67,7.84):
 end=10.682 if y<4 else 2.796
 boxat(tar,(end-10.68)/2,y,69.941,10.99+end,.665,.361)
for x in np.arange(-10.2,10.32,.915):
 lim=8.795 if x<2.43 else 3.017
 boxat(timber,x,(lim-8.8)/2,70.251,.216,lim+8.8,.188)
# Flat stone podium broken at the open corner. Stone joints are true depth.
edge=10.641;top=70.767
for j in range(12):
 y=(j-5.5)*1.518
 for i in range(14):
  x=(i-6.5)*1.52
  if j>7 and i>8 and (j>=9 or i>10):continue
  rough(pick([chalk,arch,arch,light,chalk,light]),x,y,70.399,1.507,1.504,.364+U(-.028,.024),.003*cos(i*3.141+j*.66),.055,.027)
  if j in [0,11] or i in [0,13] or (j>=7 and i>7):
   for k in range(R.randrange(12)):
    shard(x+U(-.719,.64),y+U(-.76,.644),top-.001,U(.023,.166)**1.176,U(0,tau))
for side in (-1,1):
 for step in range(3):
  z=floorZ+(.1653*(step+1))
  w=10.086-step*.274
  for t in range(14):
   x=(t-6.5)*1.52
   if side==1 and x>2.64 and t%4!=1:continue
   rough(pick([stone,arch,wall,chalk]),x,side*w,floorZ-.056,1.518,.44,z-floorZ+.059,0,.046,.017)
  for t in (-1,1):
   for k in range(5):
    y=t*(2.663+k*1.441)
    dx=11.432-step*.286
    if y>2 and side>0:continue
    rough(pick([stone,chalk,arch,wall]),side*dx,y,floorZ-.081,.396,1.421,z-floorZ+.081,0,.048,.017)
 for t in (-1,1):
  x=side*10.869;y=t*1.817
  rough(wall,x,y,floorZ-.18,1.208,.949,.845,0,.09,.046)
  rough(chalk,x,y,top-.157,1.25,1.031,.222,.01,.079,.031)
# Fallen facing stones, shattered beam ends and exposed bedding below the break.
for j in range(168):
 x=U(3.52,10.19);y=U(3.719,8.42)
 if y<5.967 and x<6.157:continue
 z=wet+.024
 if 5.83<x<7.44 and y<3.717:continue
 shard(x,y,z,U(.083,1.036)**1.7+.037,U(-pi,pi))
for i in range(31):
 x=U(3.19,10.36);y=U(8.693,10.71)
 shard(x,y,floorZ+.022,U(.096,.84),U(0,pi))
 if i%4==1:grass(x,y,floorZ+.048,U(.263,.924))
for k in range(6):
 x=U(4.,8.3);y=U(4.632,6.68)
 d=U(.694,1.814);angle=U(.726,2.208)
 A,C=[(*polar(*pt(x,y),r*d,angle),wet+dz)for r,dz in [(-1,.163),(1,.389)]]
 beam(tar,A,C,.153,.139,5)
for j in range(572):
 t=U(0,tau);a=U(.24,2.74)
 if abs(sin(t))<.192:continue
 k=U(.972,1.086)
 x=cos(t)*k*11.972;y=sin(t)*k*10.668
 if abs(x)<11.76 and abs(y)<10.27:continue
 shard(x,y,floorZ+.005,U(.015,.176)**1.241,t)
# The retaining wall has grated doors and small recesses between them.
for j in range(72):
 t=j*tau/72
 if abs(sin(t))<.137 or j%12 in (11,0,1):continue
 r=atan2(23.65*cos(t),-35.3*sin(t))+pi
 x,y=(35.3-.16)*cos(t),(23.65-.16)*sin(t)
 x0,y0=pt(x,y)
 if j%4==0 and j%12 in (4,8):
  portal(coal,*shift(x0,y0,0,-.069,r),floorZ-.009,1.312,2.033,r,.123,.028)
  archivolt(arch,*shift(x0,y0,0,-.146,r),floorZ,1.349,2.046,r,.144,.312,.016,9)
  for a in range(5):box(iron,*shift(x0,y0,(a-2)*.216,-.085,r),floorZ,.042,.061,1.814,r)
 else:
  if j%4 in (2,3) and j%3!=1:continue
  x1,y1=shift(x0,y0,0,-.021,r)
  portal(coal,x1,y1,71.158,.374,.873,r,.158,.018)
  archivolt(wall,*shift(x1,y1,0,-.069,r),71.121,.41,.896,r,.078,.28,.021,7)
  box(iron,*shift(x1,y1,0,-.036,r),71.151,.033,.041,.838,r)
  box(chalk,*shift(x1,y1,0,-.06,r),71.113,.67,.328,.074,r)
 for k in range(R.randrange(4)):
  dx,dy=shift(x,y,U(-1.261,1.49),-U(.214,1.173),r)
  grass(dx,dy,floorZ+.004,U(.123,.461))
hall=flush('The Dragonpit • hypogeum, keepers’ stairs and ruined apron')
hall['Arena length']=70.60;hall['Arena width']=47.30;hall['Depth below sand']=4.59;hall['Piers']=8
log('New detail',hall.name,len(hall.data.vertices),len(hall.data.polygons))
# Cypress and holm oak outside the surviving arcades. Use existing linked assets.
bv=BVHTree.FromObject(terrain,b.context.evaluated_depsgraph_get())
src=[o for o in s.objects if o.type=='MESH' and o.data.name.startswith('Cupressus 0') and not o.parent]
shrubs=[o for o in s.objects if o.type=='MESH' and o.data.name.startswith('Macchia') and not o.parent]
log('Plant sources',len(src),len(shrubs))
trans=defaultdict(list)
def sapling(sources,x,y,z,w,d,h,tag):
 if not sources:return
 ob=pick(sources).copy();ob.name=tag;group.objects.link(ob)
 ob.location=(x,y,z);ob.scale=(w,d,h);ob.rotation_euler=(0.,0.,U(-pi,pi))
 ob.animation_data_clear()
 name=ob.data.name
 trans[name].append(tuple(x for row in Matrix.LocRotScale(Vector(ob.location),ob.rotation_euler,Vector(ob.scale)) for x in row)[:12])
for k in [2,4,7,10,12,14,15,17,22,24,25,28,31,34,35,36,38]:
 for i in range(1+(k%4==0)):
  a=tau*(k+U(.089,.777))/40;d=U(38.473,43.849)
  x,y=pt((35.3+d)*cos(a),(23.65+d*1.03)*sin(a))
  hit,n,idx,dist=bv.ray_cast((x,y,120),(0,0,-1),86)
  if hit is None:continue
  v=U(9.81,15.37)
  sapling(src,x,y,hit.z-.33,v*U(.85,1.31),v*.962,v,'Cypress • outer arcade')
for x0,y0 in [(6.6,10.6),(-8.,10.58),(8.4,-10.63),(29.54,2.377),(-29.527,-2.318)]:
 for j in range(3):
  x,y=pt(x0+U(-.446,.881),y0+U(-.24,.16));d=U(.417,.791)
  sapling(shrubs,x,y,70.09,d*1.45,d*1.129,d,'Stone crop • Dragons’ Hill')
(D1/'new_plants.json').write_text(json.dumps(trans,ensure_ascii=False))
# Export just the new arena detail for the offline viewer.
def transfer(me,name):
 v=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',v.ravel())
 me.calc_loop_triangles();tri=me.loop_triangles
 f=np.empty((len(tri),3),'i');tri.foreach_get('vertices',f.ravel())
 mi=np.empty(len(tri),'i');tri.foreach_get('material_index',mi)
 ids=np.empty(len(tri),'i');tri.foreach_get('polygon_index',ids)
 a=np.empty(len(me.polygons),'f');me.polygons.foreach_get('area',a)
 lookup={m['name']:i for i,m in enumerate(data['mat'])}
 m=np.array([lookup[item.name] for item in me.materials],dtype='i')[mi]
 np.savez(D1/(name+'.npz'),v=v,f=f,m=m,area=a[ids])
transfer(hall.data,'vaults')
b.context.view_layer.update()
assert all(scene.objects.get(hall.name) for scene in b.data.scenes)
# Verify floor and trench rays in the final evaluated model.
landbv=BVHTree.FromObject(terrain,b.context.evaluated_depsgraph_get())
rbv=BVHTree.FromObject(root,b.context.evaluated_depsgraph_get())
hbv=BVHTree.FromObject(hall,b.context.evaluated_depsgraph_get())
for x,y in [(0,0),(-20,0),(19,0),(20,5),(-20,11),(7,6),(11.2,6)]:
 heights=[bv.ray_cast((*pt(x,y),115),(0,0,-1),80)[0]for bv in (landbv,rbv,hbv)]
 zs=[round(u.z,4)if u else -10 for u in heights]
 print('Arena heights',x,y,zs,flush=True)
 assert max(zs)>65.22
 if abs(x)==20 and y==0:assert 65.3<max(zs)<66.2
 if x==7 and y==6:assert max(zs)<68.39
assert len(src)>0 and len(shrubs)>0
b.context.preferences.filepaths.save_version=0
dest=Path(os.environ.get('TARGET','tests/arena.blend')).resolve()
assert dest != Path(b.data.filepath)
b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
log('Saved',dest)
