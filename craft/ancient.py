# Irregular capping stone and pioneer plants at the breaks in the oval.
# Place on actual surfaces so that the upper course reads in silhouette.
from mathutils.bvhtree import BVHTree
def erode():
 import bpy as b
 global group
 root=next(o for o in b.data.objects if o.name.startswith('The Dragonpit •'))
 group=root.users_collection[0]
 R.seed(267180)
 me=root.data
 rim=[m for m in b.data.materials if m.name.startswith('13 •')and not 'Sand' in m.name]
 shrubs=[o for o in b.context.scene.objects if o.type=='MESH' and o.data.name.startswith('Macchia') and o.scale[2]>0]
 print('Ruin stone types',len(rim),'plant sources',len(shrubs),flush=True)
 def ruin_noise(x,y,z):
  return fnoise(x*.284,y*.284,z*.093,3,.913)
 for v in me.vertices:
  x,y,z=v.co
  if z<72.8:continue
  a=smooth(77.,93.,z);w=.016+.146*a
  v.co.x+=w*ruin_noise(x+33.417,y,z)
  v.co.y+=w*ruin_noise(x,y+37.89,z)
  v.co.z+=w*.784*ruin_noise(x,y,z+1)+a*(.488*ruin_noise(x,y,z+13.)+.327*sin(y*1.83+.636*x))
 me.update()
 bv=BVHTree.FromObject(root,b.context.evaluated_depsgraph_get())
 def rock(x,y,z,r,t,h0=1):
  n=R.randint(5,8)
  points=[];faces=[]
  az=r*U(.276,.947)*h0;axis=U(.567,1.643)
  off=[(U(.829,1.072),U(.871,1.167))for j in range(n)]
  for k in range(3):
   for j in range(n):
    a=tau*(j+U(-.066,.066))/n
    u=(.743,1.,U(.32,.87))[k]
    p,q=off[j]
    points.append((*shift(x,y,p*cos(a)*r*u,q*sin(a)*axis*r*u,t),z+az*((-.75,-.026,.89)[k]+U(-.249,.213))))
    if k:
     A=k*n+j;B=k*n+(j+1)%n
     faces.extend([(A-n,B-n,B),(B,A,A-n)])
  faces.extend([tuple(reversed(range(n))),tuple(range(n*2,n*3))])
  add(pick(rim),points,faces)
 def clump(x,y,z,v):
  if not shrubs:return
  plant=pick(shrubs).copy();plant.name='Dragonpit • wild thyme';group.objects.link(plant)
  plant.location=(x,y,z-.191*v);plant.scale=(1.541*v,1.61*v,v);plant.rotation_euler.z=U(0,tau)
 for n in range(2550):
  a=U(0,tau);d=U(28.,36.34)
  if n%4==0:d=U(24.1,31.56)
  x=-510.+(35.3+d)*cos(a);y=851.+(23.65+d*1.028)*sin(a)
  hit,normal,idx,dist=bv.ray_cast((x,y,125),(0,0,-1),68)
  if hit is None or normal[2]<.41:continue
  z=hit.z
  if z<74:continue
  a0=sin(3*a+1.436)*cos(5*a+.037)+.64
  v=(.31+.77*smooth(79,94,z))*(.45+.56*max(0,a0))
  if n%17==0:clump(x,y,z,U(.73,2.461)*max(.65,v))
  rock(x,y,z-.04,U(.163,.929)*v,a+U(-.7,.8),1.047)
  if chance()<.113:
   rock(x,y,z-.051,U(.413,1.047),a,.963)
 # Water collects in the crevices along the backs of broken seats.
 for k in range(44):
  a=U(0,tau)
  if abs(sin(a))<.148:continue
  drift=U(-.092,.113)
  for j in range(R.randint(8,36)):
   d=U(.44,25.876);t=a+U(-.06,.086)+drift*(d-7)/13.
   x=-510+(35.3+d)*cos(t);y=851+(23.65+d*1.028)*sin(t)
   hit,normal,idx,dist=bv.ray_cast((x,y,115),(0,0,-1),49)
   if hit is None or normal[2]<.41:continue
   if j%9==0:clump(x,y,hit.z,U(.491,1.712))
   else:rock(x,y,hit.z-.026,U(.089,.567),a)
 for k in range(1250):
  a=U(0,tau);d=U(.54,.995)**.38
  x=-510.+34.053*d*cos(a);y=851.+22.614*d*sin(a)
  if abs(y-851)<4:continue
  rock(x,y,70.102,U(.013,.134)**1.139,a)
 flush('Dragonpit • spalled stone and windblown debris')
erode()
