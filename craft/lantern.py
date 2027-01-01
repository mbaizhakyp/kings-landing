# The twin thin silhouettes on the sea elevation rise independently from
# the outer court. A single-span gallery catches a thin line of sky below it.
stage('03.16  •  The gallery of the sea watch',castle)
seed(44381)
def seaward_watch():
 a=(73.,36.);p=(96.916,48.881);q=(102.251,53.47)
 x,y=p;r=along(a,p)
 def leg(pos,w,H,n,cap):
  x,y=pos
  watch(x,y,43.8,w,H,redstone,cap,True,False,n)
  cornerstone(x,y,w,H,79.74,n,2,'batt')
  for i in range(n):
   t=tau*(i+.5)/n;X,Y=polar(x,y,w,t)
   box(red2,X,Y,81.02,.79,.74,H-85.01,t)
   for Z in [87.78,112.73,143.629,H-8.36]:
    box(rust,X,Y,Z,1.08,.976,.574,t)
   if i%2==0 and w>3.4:
    X,Y=polar(x,y,w*cos(pi/n)+.021,t-pi/n)
    double_lancet(X,Y,H-14.383,t-pi/n+HALF,1.461,4.224,rust)
  for Z in [87.541,143.442]:
   cyl(rust,x,y,Z,w+.293,.461,n,pi/n)
   cyl(red2,x,y,Z+.433,w+.394,.251,n,pi/n)
 leg(p,4.32,181.449,10,'batt')
 leg(q,2.674,160.914,9,'batt')
 # A connecting masonry spine, pierced with slit windows.
 t=along(p,q);x0,y0=midway(p,q)
 wallstrip(redstone,p,q,76.521,3.738,80.63)
 for k in range(8):
  for i in [-1,1]:
   X,Y=shift(x0,y0,0,i*1.927,t)
   vents(X,Y,88+8.886*k,t if i<0 else t+pi,.691,2.76,rust,False)
 viaduct(a,p,152.644,168.051,3.426,1,redstone)
 L=span(a,p)
 for side in [-1,1]:
  A=shift(*a,0,1.747*side,r);C=shift(*p,0,1.747*side,r)
  for i in range(15):
   X,Y=midway(A,C,(i+.5)/15)
   box(rust,X,Y,167.17,.476,.624,.921,r)
   box(red,X,Y,167.65,.541,.861,.448,r)
   if i%4==2:
    box(red2,X,Y,168.141,.854,.971,1.571,r)
    box(rust,X,Y,169.514,1.013,1.132,.251,r)
 # Buttress and sea stair at the corner below the upper curtain.
 X,Y=104.973,56.445
 slab(wall,rect(X,Y,12.065,12.036,.27),24.,49.462,rect(X,Y,9.139,9.032,.27))
 watch(X,Y,46.667,4.839,90.067,redstone,'batt',True,False,10)
 for i in range(10):
  xx,yy=polar(X,Y,4.967,tau*(i+.5)/10)
  box(rust,xx,yy,60.81,.691,.837,23.775,tau*(i+.5)/10)
  box(trim,xx,yy,84.25,1.187,1.021,.48,tau*(i+.5)/10)
 # Below the court a stepped, two-story sunlit wing catches the early light.
 keepwing(63.4,49.6,98.029,38.32,13.653,18.41,redstone,slate,0,3)
 loggia(61.53,59.378,98.121,pi,31.19,7.344,8,redstone,rust,3.763)
 for j in [-2,-1,0,1,2]:
  if j%2:oriel(61.169+j*6.611,56.523,108.751,pi,3.347,5.738,redstone,slate)
  else:hanging(61.169+j*6.611,56.821,114.331,pi,1.786,6.342,wine,braid,.152)
 # Two projecting oriels, balanced across the western face.
 for side in [-1,1]:
  Y=10+13.836*side
  for k in range(3):
   z=145.839+9.961*k
   double_lancet(23.621,Y,z,-HALF,2.491,5.347,rust)
  x=23.87
  hanging(x,Y,182.833,-HALF,1.371,7.163,wine,braid,.127)
seaward_watch()
flush('Crown, south spine and sky bridge')
stage('03.17  •  The upper terrace',castle)
def upper_walk():
 # A tiled belvedere. Low hatches and vent stacks are only visible when
 # orbiting above the roof. The stepped ridge stays below the corner towers.
 z=200.65
 box(paving,49,14,z-.28,43.9,41.78,.335)
 for X in [31.3,66.89]:
  for Y in [2.,26.]:
   box(redstone,X,Y,z,3.419,4.996,2.91)
   box(rust,X,Y,z+2.819,3.867,5.316,.258)
   hip(slate,X,Y,z+3.08,3.932,5.581,1.466)
   portal(wood,X,Y-2.541,z,1.177,2.464,0,.169,.098)
   for k in [-1,1]:
    vents(X+1.779*k,Y,z+.461,k*HALF,.729,1.711,rust)
  for Y in [9.1,12.371,15.432,18.71]:
   cyl(red2,X,Y,z-.139,.58,2.97,12)
   cyl(rust,X,Y,z+2.622,.714,.286,12)
   cyl(redstone,X,Y,z+2.791,.378,1.051,9)
   cyl(black,X,Y,z+3.821,.337,.033,11)
 box(redstone,49.,14.,z,18.01,17.24,3.952)
 cornice(rust,49,14,z+3.447,18,17.24,0,.519)
 for j,(A,C) in enumerate(closed(rect(49,14,18.149,17.356))):
  r=along(A,C)
  for i in range(5):double_lancet(*midway(A,C,(i+.5)/5),z+.39,r,1.969,2.512,rust)
 hip(slate,49,14,z+3.93,19.7,19.036,3.85)
 for a in rect(49,14,19.754,19.178):beam(lead,(*a,z+3.982),(49,14,z+7.794),.146)
 cyl(brass,49,14,z+7.549,.157,1.007,9)
 ellipsoid(gold,49,14,z+8.552,.251,.251,.368,10,7)
 for a in rect(49,14,31.21,33.78):
  lathe(red2,*a,[(z,.655),(z+.366,.653),(z+1.012,.391),(z+1.461,.679)],11)
  cyl(iron,*a,z+1.439,.791,.318,10)
upper_walk()
flush('Roof walks, chases and the tiled belvedere')
