# A public loggia in relief alongside the turn of the covered garden stair.
# Roof edging catches the low sun even when the north wall is in shadow.
stage('03.15  •  The fountain stair and carved loggia',castle)
seed(658831)
def compass_rose(x,y,z,r,rad,tracer=agate):
 def pt(u,d,h):return (*shift(x,y,u,d,r),z+h)
 def disk(m,q,f,w,n=21):
  beam(m,pt(0,f,0),pt(0,f-w,0),q,q,n)
 disk(trim,rad*1.12,.143,.169);disk(tracer,rad,.01,.103);disk(mosswall,rad*.897,-.096,.074)
 for i in range(8):
  t=i*tau/8
  def bud(a,v,d):return pt(rad*(a*cos(t)-v*sin(t)),d,rad*(a*sin(t)+v*cos(t)))
  add(agate if i%2 else porphyry,[bud(.106,0,-.183),bud(.535,-.182,-.172),bud(.834,0,-.214),bud(.535,.191,-.182),bud(.555,0,-.303)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
  ellipsoid(brass,*bud(.945,0,-.119),rad*.043,rad*.043,rad*.043,8,4)
 disk(gold,rad*.184,-.169,.091,13)
 ellipsoid(brass,*pt(0,-.229,0),rad*.144,rad*.153,rad*.144,11,7)
def tendril(x,y,z,r,h,amp=.9,flowers=0):
 n=max(13,round(h/.099))
 def p(u,d,off):return (*shift(x,y,u,d,r),z+off)
 seed0=U(-3.74,.713);k=U(-.466,.456)
 v=[];tint=pick([1,1,1,3,4])
 for j in range(n+1):
  a=j/n
  u=amp*(a*k+.109*sin(3.991*a+seed0)+.059*sin(14.373*a+seed0))
  d=-.086-.019*sin(a*7.32+seed0);v.append(p(u,d,h*a))
  for i in range(5):
   du=i%2*2-1;size=U(.053,.158)*(.68+.32*smooth(0,.42,a))
   angle=U(-.39,1.063);th=sin(angle);xu=cos(angle)
   P=p(u,d,h*a)
   X,Y,Z=p(u+du*size*xu,d-.083,h*a+size*th)
   Q=[]
   for t0,q0 in [(0,0),(-.74,.12),(-.42,.481),(-.49,.809),(0,1.45),(.593,.781),(.622,.436),(.77,.088)]:
    f=size*q0;c=size*t0
    Q.append(p(u+du*(size*xu*.39+f*xu-c*th),d-.081-f*.247+U(-.038,.041),h*a+size*th*.33+f*th+c*xu))
   add(leafmats[tint if chance()<.61 else pick([0,1,3,4,5])],Q+[(X,Y-.031,Z)],[(l,(l+1)%8,8)for l in range(8)])
   if flowers and chance()<.084:
    ellipsoid(crimson_petals if i%2 else light_petals,X,Y-.059,Z,size*.374,size*.469,size*.398,7,4,.324,r)
  if j>1 and j<n-3 and n>18 and j%(n//3)==0:
   t0=j%2*2-1
   cable(timber,[v[-1],p(u+.409*t0,d,h*a+.176),p(u+.511*t0,d,h*a+.316)],.014)
 cable(timber,v,.019,4)
def loggia_wall(x,y,z,r,w,h):
 def q(u,d=0):return shift(x,y,u,d,r)
 portal(mosswall,*q(0,-.017),z,w,h,r,.298,.133)
 portal(porphyry,*q(0,-.036),z+.121,w-.204,h-.211,r,.16,.13)
 portal(agate,*q(0,-.057),z+.19,w-.366,h-.371,r,.097,.125)
 archivolt(mortar,*q(0,-.171),z-.031,w,h,r,.146,.323,.133,16)
 archivolt(trim,*q(0,-.217),z,w+.282,h+.131,r,.095,.211,.133)
 if h>2.55:
  for side in [-1,1]:
   column(cream,*q(side*(w/2+.131),-.173),z-.044,h-w*.561,.118)
  compass_rose(*q(0,-.052),z+h-.839,r,min(.549,w*.291))
  if h>3.2:
   box(porphyry,*q(0,-.093),z+.126,w*.59,.184,h-1.846,r)
   box(mortar,*q(0,-.144),z+.238,w*.456,.189,h-2.087,r)
 box(trim,*q(0,-.149),z-.159,w+.709,.563,.194,r)
def promenade():
 z=65.019
 A=(-124.6,-1.1);C=(-106.86,5.24);r=along(A,C)
 cap=7.31*.5+.091
 for j in range(1,6):
  X,Y=shift(*midway(A,C,j*.2),0,cap,r)
  H=.42+j*.964
  # The pier reaches the ground and its joints thicken at the foot.
  box(trim,X,Y,z,.796,.488,H+.024,r)
  box(porphyry,X,Y,z,1.157,.833,.324,r)
  box(mortar,X,Y,z+.274,1.01,.666,.208,r)
  for level in range(floor((H-.66)/.554)):
   box(cream,X,Y,z+.588+.554*level,.839,.612,.473,r)
  box(cream,X,Y,z+H-.184,1.076,.659,.262,r)
  if j>=2:
   xx,yy=shift(*midway(A,C,j*.2-.1),0,cap,r)
   loggia_wall(xx,yy,z+.481,pi+r,2.064,1.199+.922*(j-2))
   if j>3:tendril(*shift(X,Y,.153,.354,r),z+.057,r+pi,H-.31,.96,j%2)
  if j>=3:
   X1,Y1=shift(X,Y,0,.326,r)
   box(trim,X1,Y1,z+H+.096,.586,.148,1.217,r)
   compass_rose(X1,Y1,z+H+.777,r+pi,.221,porphyry)
 for i in range(3):
  X=-103.207+(i-1)*2.846
  loggia_wall(X,10.349,z+.56,pi,2.061,3.522)
  if i%2==0:tendril(X+.916,10.727,z+.106,pi,U(3.52,4.01),2.01,1)
 # A channel of aromatic plants skirts the landing without crossing the basin.
 box(porphyry,-103.353,10.78,z,9.348,1.015,.649)
 box(trim,-103.353,10.781,z+.226,9.449,1.113,.232)
 box(agate,-103.353,10.763,z+.552,9.589,1.157,.188)
 box(grass,-103.353,10.763,z+.682,9.314,.901,.134)
 for j in range(28):
  X=-107.713+j*.325
  plant(antique['periwinkle_plant.'+str(j%6)],X,10.81+U(-.311,.283),z+.794,U(.335,.819),1.394,1.257)
 for i in [-1,1]:
  X=-103.319+i*3.963
  suspend(X,10.377,z+4.403,pi,.785)
 A=(-99.3,5.3);C=(-82.6,-1.7);r=along(A,C)
 for j in range(5):
  t=(j+.5)/5
  X,Y=shift(*midway(A,C,t),0,3.74,r)
  H=4.39+t*5.18
  loggia_wall(X,Y,z+.503,r+pi,2.671,H)
  if j%2==1:
   X,Y=shift(*midway(A,C,t-.095),0,3.874,r)
   tendril(X,Y,z+.042,r+pi,H-.287,1.149,1)
  if j>0:
   X,Y=shift(*midway(A,C,j*.2),0,3.812,r)
   h1=4.68+j*1.032
   box(mortar,X,Y,z,.553,.638,h1,r)
   column(trim,*shift(X,Y,0,.234,r),z,h1,.26)
   box(porphyry,X,Y,z+h1-.054,.886,.837,.233,r)
 for j in range(2):
  X=-80+(j-.5)*3.44
  loggia_wall(X,2.429,z+.442,pi,2.39,8.341)
  if j==0:suspend(X,2.646,z+6.049,pi,1.104)
crimson_petals=surface('11 • Garden rose',(.521,.031,.059),rough=.642)
light_petals=surface('11 • White garden rose',(.77,.669,.456),rough=.771)
promenade()
flush('Petals, arcades and stone roundels')
