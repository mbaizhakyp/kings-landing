seed(685)
dockyard=col('06  |  Blackwater Bay')
stage('06.1  •  Quays and harbor defenses',dockyard)
tar=surface('09 • Tarred planks',(.355,.292,.233),'medieval_wood',2.41,.019,.67,.24,object_color=(.052,.034,.019))
ropeDark=surface('09 • Dark rigging',(.06,.041,.024))
canvas=surface('09 • Sailcloth',(.766,.717,.588),rough=.93,weather=.84)
foam=surface('09 • Breaking water',(.52,.61,.64),rough=.42)
QUAYS=[];JETTIES=[];MOLES=[];DOCKGOODS=[];FISHERY=[];SHIPS=[]
def pier(A,C,w,z=1.63):
 JETTIES.append((A,C,w,z))
 r=along(A,C);L=span(A,C);n=round(L/5.8)
 wallstrip(timber,A,C,z-.653,w*.934,.448)
 for i in range(n+1):
  X,Y=midway(A,C,i/n)
  for sign in [-1,1]:
   xx,yy=shift(X,Y,0,sign*(w/2-.147),r)
   cyl(tar,xx,yy,-2.57,.314,z+3.11,9)
   for j in range(2):cyl(rope,xx,yy,z+.036+.172*j,.342,.109,9)
  box(timber,X,Y,z-.98,.42,w+.376,.52,r)
 for j in range(round(L/.466)):
  x,y=midway(A,C,(j+.5)/round(L/.466));box(wood,x,y,z-.23,L/round(L/.466)-.011,w+U(-.058,.071),.23,r)
 for j in range(7):
  x,y=midway(A,C,U(.133,.95));x,y=shift(x,y,0,U(-w*.29,w*.29),r)
  DOCKGOODS.append((x,y,.92))
  if j%2==0:cask(x,y,z,U(.29,.58))
  else:packing(x,y,z,U(.73,1.39),r+U(-.19,.17))
def davit(x,y,z,r):
 def p(u,d,h):return (*shift(x,y,u,d,r),z+h)
 cyl(wood,x,y,z,1.36,.72,11);cyl(timber,x,y,z,.397,8.93,9)
 beam(wood,p(-2,0,5.7),p(6.84,0,8.63),.238)
 beam(timber,p(0,0,1.58),p(5.53,0,8.06),.23)
 beam(ropeDark,p(0,0,8.79),p(6.75,0,8.73),.047);beam(ropeDark,p(6.68,0,8.62),p(6.68,0,3.65),.045)
 for i in range(10):
  t=tau*i/10
  beam(timber,p(0,.62,3),p(1.5*cos(t),.62,3+1.5*sin(t)),.058)
  beam(timber,p(1.5*cos(t),.62,3+1.5*sin(t)),p(1.5*cos(t+tau/10),.62,3+1.5*sin(t+tau/10)),.108)
def waterfront():
 for i,(x,y) in enumerate(plan['gates'][:2]):
  y-=37
  for j in range(-3,4):
   X=x+j*24;Y=coast(X)-18
   QUAYS.append((X,Y))
   box(mosswall,X,Y,-6,24.2,45,8.86);box(paving,X,Y,2.83,24.2,45,.167)
   for k in range(4):
    ax=X+U(-10,10);ay=Y+U(-20,4);w=U(.73,2.16)
    packing(ax,ay,3,w,U(-.43,.42));DOCKGOODS.append((ax,ay,w*1.04))
   if j:
    keepwing(X,Y+6.45,2.99,19,10.85,U(5.2,10.12),pick(homes),pick(roofs),0,1)
    kiosk(X+3,Y-4.25,3,7.5,.09,pick(awningcloth),False)
   if j%2==0:
    davit(X+6.73,Y-19.6,3,-1.17)
    pier((X,Y-21.94),(X+U(-9,12),Y-U(56,97)),U(5.13,8.79))
   else:
    for k in range(7):
     ax=X+U(-10,10);ay=Y+U(-20,-11);w=U(.345,.59)
     cask(ax,ay,3,w);DOCKGOODS.append((ax,ay,w+.5))
 for x in [-1550,-1238,-934,-812,-695,-548,-453,-261]:
  y=coast(x)
  box(wall,x,y-8,-2,28,30,4.75);box(paving,x,y-8,2.66,28,29.8,.18)
  pier((x,y-22),(x+10,y-U(53,92)),U(4.92,6.61))
  if x!=-1238:
   davit(x-7,y-18,2.82,-HALF)
   keepwing(x,y-8,2.81,18.2,7.4,6.3,cream,slate,.1,1)
 # Curved moles protect the loading basins. The entrance stays open to the south.
 for P in [[(-1060,-29),(-1067,-95),(-1022,-152),(-920,-167),(-809,-155)],[(-367,14),(-388,-58),(-411,-103),(-493,-138),(-561,-137)]]:
  P=[(x-EXTENSION,y)for x,y in P]
  for index,(A,C) in enumerate(zip(P,P[1:])):
   wallstrip(mosswall,A,C,-5,10.41,8.47);wallstrip(wall,A,C,3.18,10.91,.55);wallstrip(paving,A,C,3.705,10.76,.26)
   T=along(A,C)
   MOLES.append((A,C,T))
   for n in range(int(span(A,C)/4)):
    x,y=midway(A,C,U(0,1))
    for sign in [-1,1]:
     X,Y=shift(x,y,0,sign*U(4.1,6.76),T)
     ellipsoid(mosswall,X,Y,.23,2.16,U(1.27,2.17),U(.79,2.21),7,3,.42,T)
   cyl(wall,*A,-2,6.82,5.86,11)
  x,y=P[-1]
  cyl(mosswall,x,y,-5,11,9.17,16);cyl(trim,x,y,4.1,11.53,.38,16)
  watch(x,y,3.84,5.982,21.84,wall,'flat',True)
  for i in range(8):column(cream,*polar(x,y,4.29,tau*i/8),22.1,5.13,.33)
  lathe(lead,x,y,[(27.13,5.24),(27.42,5.28),(30.3,.184)],8)
  cyl(brass,x,y,30,.12,3.84,8)
  banner(x,y,34,5.47,1.85,2.89)
waterfront();flush('The moles, dockyards, cranes and beacons')
stage('06.2  •  Ships at anchor',dockyard)
def squarecloth(x,z,height,width,r,m,bow=1.74):
 # The wind draws the belly out from the yard. Curved hems, luff lines, reinforcing seams and reef bands are separate geometry.
 def pos(u,v):
  a=width*(1+u*.094)*(v-.5)
  X,Y=shift(x,0,bow*(.14+.94*sin(pi*u)*(.69+.31*sin(pi*v)))+.15*u+.07*sin(tau*3*v+u),a,r)
  return X,Y,z-height*u+u**4*height*.105*sin(pi*v)
 n=14;k=12
 v=[pos(i/k,j/n) for i in range(k+1)for j in range(n+1)]
 add(m,v,gridfaces(n+1,k+1))
 beam(timber,(*shift(x,0,.19,-width*.574,r),z+.052),(*shift(x,0,.19,width*.574,r),z+.052),.157,.117)
 for j in [0,1]:
  cable(ropeDark,[pos(i/k,j)for i in range(k+1)],.043)
  P=pos(1,j)
  beam(ropeDark,P,(x-3.907,(j-.5)*6,2.7),.035,None,4)
 for j in range(1,n,2):cable(faded,[pos(i/k,j/n)for i in range(k+1)],.024,4)
 for j in [.44,.81,1]:cable(rope,[pos(j,i/n)for i in range(n+1)],.034,5)
def hull(m,length=27,width=7.54,free=.93):
 V=[];F=[];decks=[]
 for i in range(26):
  t=i/25;X=(t-.5)*length
  Y=width*.5*(sin(pi*(.089+min(.91,t*.909)))**.548)*(.959+.084*sin(1.7*pi*t))
  h=free*(1.84+5.3*(t-.52)**2)
  frame=[(-.97*Y,h),(-Y,h-.29*free),(-.921*Y,h*.27),(-.708*Y,-.51*free),(0,-1.45*free),(.708*Y,-.51*free),(.921*Y,h*.27),(Y,h-.29*free),(.97*Y,h)]
  V.extend([(X,u,v)for u,v in frame]);decks.append((X,Y,h))
  if i:
   for j in range(8):
    a=i*9+j;F.append((a-9,a,a+1,a-8))
   a=i*9;F.append((a-9,a-1,a+8,a))
 F.append(tuple(reversed(range(9))));F.append(tuple(range(25*9,26*9)))
 add(m,V,F)
 for sign in [-1,1]:
  cable(timber,[(x,y*.97*sign,h+.032)for x,y,h in decks],.107*free,5)
  cable(wood,[(x,y*sign,h-.46*free)for x,y,h in decks],.117*free,5)
  cable(tar,[(x,y*.962*sign,h*.623)for x,y,h in decks],.085*free,5)
 return decks
def carrack(i):
 painted=pick([tar,wood,timber]);v=hull(painted)
 box(timber,-10.21,0,2.02,6.36,5.5,1.81);box(wood,-10.21,0,3.81,6.84,5.74,.214)
 box(wood,10.55,0,1.76,4.17,3.53,1.412)
 beam(timber,(9,0,2.41),(18.24,0,7.78),.221,.093)
 for side in [-1,1]:
  for j in range(6):
   X=-13+.968*j;box(iron,X,side*2.769,3.14,.432,.121,.471)
  for j in range(25):
   x,y,h=v[j]
   if j%2==0:beam(timber,(x,side*y*.953,h),(x,side*y*.953,h+.78),.082)
  cable(wood,[(x,side*y*.953,h+.78)for x,y,h in v],.087)
 # Deck planks and lengths of standing rigging.
 for n in range(19):
  y=(n-9)*.304
  box(wood,-2.178,y,1.815,12.749,.293,.134)
 for sign in [-1,1]:
  for x in [-5.8,-4.9,-3.8,-2.7]:
   cask(x,sign*1.517,1.947,U(.319,.454))
  for j in range(4):
   beam(rope,(-6.71+j*.267,sign*2.679,2.778),(.91,0,16.43),.035,.029)
  for j in range(5):
   beam(timber,(-13.139+j*1.527,sign*2.793,3.97),(-13.139+j*1.527,sign*2.793,4.93),.069,None,6)
  beam(wood,(-13.2,sign*2.793,4.88),(-6.9,sign*2.793,4.88),.089)
  for j in [0,1]:beam(ropeDark,(-12.86+j*.516,sign*2.754,4.12),(-7.081,sign*2.754,4.12+j*.421),.041)
 for j in range(5):
  box(wood,-6.542+j*.541,0,3.697-j*.369,1.41,1.673,.241)
 for z0 in [2.327,2.646]:
  for sign in [-1,1]:beam(ropeDark,(-6.76,3.091*sign,z0+.27),(4.287,3.051*sign,z0),.032)
 wind=U(-.37,.37);mat=pick([sail,canvas,canvas,faded])
 colors=flag if i in [1,6] else mat
 for j,(X,H,W) in enumerate([(1,27.7,14.86),(8.37,19.66,9.91),(-8.37,18.39,8.6)]):
  beam(timber,(X,0,1.747),(X,0,H),.218,.122,10)
  if j==0:
   lathe(wood,X,0,[(H*.644,.28),(H*.684,1.27),(H*.718,1.28)],11)
   banner(X,0,H+1.26,4.27,1.115,pi+.07)
  for sign in [-1,1]:
   for k in range(3):
    beam(ropeDark,(X,0,H*.72),(X-(k+1)*.844,sign*2.49,2.79),.032,None,4)
  beam(ropeDark,(X,0,H-.554),(X+5.81,0,3.02),.034,None,5)
  if j==0:
   beam(ropeDark,(X,0,H-.73),(18.24,0,7.78),.042)
   beam(ropeDark,(X,0,H-.73),(-8.37,0,18.18),.042)
  if i in [2,4] or i==5 and j!=0:
   beam(timber,(X,-W/2,H*.621),(X,W/2,H*.621),.136,None)
   beam(sail,(X,-W*.48,H*.61),(X,W*.48,H*.61),.31,.27,7)
  elif j==2:
   beam(timber,(X-5,0,H+1),(X+3.68,0,6.81),.117)
   verts=[(X-5,0,H+.92),(X+3.68,0,6.89),(X-5.88,0,5.01),(X-2.64,1.26,9.47)]
   add(mat,verts,[(0,1,3),(1,2,3),(2,0,3)])
  else:
   squarecloth(X,H*.63,H*.401,W,wind,colors,1.713 if not j else 1.12)
   squarecloth(X,H*.901,H*.219,W*.676,wind,mat,.933)
 return flush('Carrack • %02d'%i,True)
def dinghy(i):
 v=hull(timber,7.3,2.3,.31)
 for j in range(4):box(wood,-2.13+1.27*j,0,.624,.471,1.969,.097)
 for sign in [-1,1]:
  beam(wood,(-.82,sign*.281,.993),(.19,sign*2.392,.216),.036,.053)
  blade=[(-.061,2.117,.216),(.18,2.266,.167),(.633,2.88,-.094),(.36,2.796,-.02)]
  add(timber,[(x,y*sign,z)for x,y,z in blade],[(0,1,2,3)])
 if i%2:
  beam(timber,(-.5,0,.53),(-.5,0,8.77),.097,.057)
  beam(timber,(-3,0,9.18),(2.14,0,2.12),.067)
  add(linen,[(-3,0,9.18),(2.14,0,2.12),(-3.29,0,1.44),(-1.22,.59,4.2)],[(0,1,3),(1,2,3),(2,0,3)])
  for sign in [-1,1]:beam(ropeDark,(-.5,0,8.23),(2.2,sign*.81,.92),.019)
 return flush('Fishing boat • %02d'%i,True)
carracks=[carrack(i) for i in range(7)]
dinghies=[dinghy(i) for i in range(2)]
def fleet():
 spots=[(-751,-83,2.23,.79,2),(-629,-57,1.58,.67,4),(-689,-86,.76,.74,3),(-742,-135,1.42,.904,4),(-512,-77,2.48,.621,2),(-910,-117,-.43,.694,5),(-856,-76,1.23,.89,2),(-1042,-121,1.2,.63,4),
        (-865,-234,-.14,1.23,0),(-613,-207,-.48,1.06,3),(-429,-191,.91,.84,4),(-339,-244,-.61,1.16,1),(-673,-299,1.03,.92,0),(-231,-181,.108,.674,0),(-529,-365,-.48,.731,3),(-1074,-278,.29,.77,2),(-321,-431,.762,1.02,0),(-168,-348,.05,1.01,0),(-58,-243,.428,.721,2),(228,293,.316,1.072,5),(330,92,-.81,.9,3),(370,-205,-.81,.84,4)]
 spots=[(x-EXTENSION if x < -410 else x,y,r,k,i)for x,y,r,k,i in spots]
 spots.extend([(-429,-188,.51,.84,4),(-489,-121,.77,.91,5),(-614,-208,-.11,1.22,0),(-741,-266,.698,1.13,1),(-972,-91,1.33,.71,4),(-1035,-251,1.43,.97,3)])
 for x,y,r,k,i in spots:
  if edge(x,y)>-21:continue
  if any(hypot(x-v.location.x,y-v.location.y)<27.2 for v in SHIPS):continue
  if any(span(midway(A,C,q/8),(x,y))<19.13 for A,C,_ in MOLES for q in range(9)):continue
  if any(span(midway(A,C,q/6),(x,y))<14.148 for A,C,*_ in JETTIES for q in range(7)):continue
  SHIPS.append(instance(carracks[i],(x,y,-.152*k),k,(U(-.021,.046),U(-.027,.021),r),'Trading ship'))
 for i in range(65):
  X=U(-1682,422);Y=U(-563,-24)
  if edge(X,Y)>-47 or -1552<X<-291 and Y>-181:continue
  if min(hypot(X-x,Y-y) for x,y,*_ in spots)<26:continue
  if any(hypot(X-v.location.x,Y-v.location.y)<36 for v in FISHERY):continue
  FISHERY.append(instance(pick([dinghies[0],dinghies[1],dinghies[1]]),(X,Y,-.11),U(.874,1.265),(U(-.073,.075),U(-.046,.046),U(0,tau)),'Felucca'))
 for j in range(12):
  x=U(606,1872);y=U(-1815,753)
  instance(pick(carracks),(x,y,-.21),U(.48,1.2),U(0,tau),'On the horizon')
fleet()
# Scattered fishing boats lie off the east wall. Keep the channel to the town
# open and leave room for ships in the inner basin to turn in the wind.
seed(18886)
for x,y,t,i,k in [(188.,169.,-.241,1,1.12),(247,211,2.673,0,1.),(191,338,.737,0,.864),
 (279,414,1.62,1,1.061),(388,477,-.43,0,1.23),(340,264,-.614,1,1.23),
 (442,370,.052,0,1.132),(518,442,.834,0,1.324),(589,337,2.179,1,1.158),
 (613,691,1.57,1,1.177),(729,491,-.132,0,1.158),(833,717,.268,1,1.38),
 (765,533,.142,1,1.14),(856,497,1.886,0,1.149),(898,774,-.64,0,1.251),
 (219,-351,-.392,1,1.154),(192,-404,-.25,0,1.064),(139,-533,1.388,0,1.054)]:
 if edge(x,y)>-38 or any(hypot(x-v.location.x,y-v.location.y)<27.2 for v in SHIPS+FISHERY):continue
 FISHERY.append(instance(dinghies[i],(x,y,-.066),k,(U(-.069,.068),U(-.027,.023),t),'East watch • fishing boat'))
