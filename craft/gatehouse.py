# The esplanade is cut through a ridge whose south side ends at the city wall.
# Local axes match the main gate. The last module reflects the whole citadel.
stage('03.10  •  The processional gate',castle)
seed(49109)
peach=surface('01 • Sienna cut stone',(1.281,.858,.642),'medieval_blocks_03',3.73,.038,.752,.263,object_color=(.456,.217,.133))
agate=surface('01 • Esplanade limestone',(1.625,1.661,1.492),'seaworn_stone_tiles',5.09,.035,.69,.223,object_color=(.412,.353,.288))
flowstone=surface('01 • Spring marble',(.787,.771,.716),'marble_rock_02',4.16,.021,.341,.105,object_color=(.53,.49,.437))
threshold=18.979
def coat(x,y,z,r,R0,outer,inner,accent):
 # Inlaid sunburst on a worn roundel. Faces out along -Y.
 def p(u,h,d):return (*shift(x,y,u,d,r),z+h)
 for d,a,q,m in [(.003,-.01,.98,inner),(-.017,.84,.963,outer),(-.056,.794,.827,accent),(-.09,.258,.311,outer),(-.086,.153,.241,accent)]:
  plane_ring(m,p(0,0,d),max(.002,R0*a),R0*q,r,40)
 for j in range(16):
  t=2*pi*j/16
  g=[p(cos(t+da)*R0*w,sin(t+da)*R0*w,-.066)for da,w in [(-.117,.345),(0,.756 if j%2 else .608),(.117,.345)]]
  add(accent if j%2 else outer,g,[(0,1,2)])
 ellipsoid(accent,*p(0,0,-.103),.146*R0,.09*R0,.146*R0,12,6,0,r)
def streetlamp(x,y,z,r,sign):
 # Small brazier, supported from a stone bracket.
 box(mortar,x,y,z,1.618,1.782,1.276,r)
 box(trim,x,y,z+1.219,1.857,1.93,.211,r)
 lathe(iron,x,y,[(z+1.43,.361),(z+1.67,.292),(z+1.924,.55),(z+2.14,.86),(z+2.3,.884)],14)
 for i in range(8):
  ut=2*pi*i/8;X,Y=polar(x,y,.8,ut)
  beam(iron,(X,Y,z+2.29),(*polar(x,y,.964,ut),z+2.925),.036,.04,5)
 cyl(iron,x,y,z+2.83,.977,.102,14)
 cyl(black,x,y,z+2.922,.904,.033,13)
def castle_steps():
 A=-277.61;E=-230.416;h=threshold;H=44.151
 # Two independent flights, a chamfered spine, facing walls and a guard platform.
 z0=h
 segments=[]
 for i in range(3):
  a=A+(E-A)*i/3.
  e=A+(E-A)*(i+1)/3. - (1.612 if i<2 else 0.)
  z1=h+(H-h)*(i+1)/3.
  segments.append((a,e,z0,z1))
  if i<2:segments.append((e,e+1.612,z1,z1))
  z0=z1
 for a,e,z0,z1 in segments:
  ramp(wall,(a,18),(e,18),z0-.161,z1-.161,20.14,z1-13.16)
  for sign in [-1,1]:
   y=18+4.935*sign
   if z0==z1:box(agate,(a+e)/2,y,z1-.598,e-a+.011,9.32,.601)
   else:
    risers(agate,(a,y),(e,y),z0,z1,9.28,41)
    for i in range(41):
     x=mix(a,e,i/41);f=mix(z0,z1,(i+1)/41)
     box(mortar,x-.012,y,f-.082,.069,9.301,.084)
  for y,w,t in [(8.53,1.457,1.376),(18,1.826,.745),(27.47,1.457,1.376)]:
   for zoffset,width,thick,m in [(t-.129,w-.27,2.54,peach),(t+.049,w,.254,trim),(t+.121,w-.094,.124,mortar)]:
    ramp(m,(a,y),(e,y),z0+zoffset,z1+zoffset,width,thick)
   if z0!=z1:
    for i in range(5):
     tt=(i+.15)/5.;x=mix(a,e,tt);z=mix(z0,z1,tt)
     if i==0 and y!=18:streetlamp(x,y,z+.96,0,1)
     elif i==0 or y!=18:
      box(peach,x,y,z-.238,1.11,w,t+.821)
      box(trim,x,y,z+t+.544,1.27,w+.123,.143)
      box(mortar,x,y,z+t+.661,1.329,w+.187,.15)
 box(mortar,-226.39,18,19.,8.18,20.33,H-19.1)
 box(agate,-226.39,18,H-.159,8.16,20.43,.162)
 for i in [-1,1]:
  y=18+14.96*i
  # Projecting bastions, blind reliefs and red standards.
  box(redstone,-226.25,y,15.5,10.33,9.79,39.3)
  cornice(peach,-226.25,y,54.28,10.33,9.79,0,.92)
  block_battlement(redstone,-226.25,y,55.11,10.52,10.09)
  portal(red,-231.519,y,37.71,6.67,14.41,-HALF,.281,.02)
  archivolt(peach,-231.814,y,37.69,6.63,14.45,-HALF,.467,.704,.02)
  archivolt(trim,-231.871,y,37.83,6.218,14.041,-HALF,.136,.693,.02)
  coat(-231.646,y,48.628,-HALF,2.407,peach,red2,brass)
  for j in [-1,1]:
   box(peach,-231.323,y+4.66*j,21,1.48,1.235,33.267)
   box(mortar,-231.342,y+4.66*j,36.83,1.959,1.583,.755)
  hanging(-231.74,y,45.812,-HALF,2.57,12.573,incense,braid,.194,True)
  box(redstone,-226.622,y,31.14,11.108,10.422,1.087)
  for k in range(5):
   u=4*(k/2-1);box(rust,-231.447,y+u,53.45,1.32,.579,.978)
  # Corbelled parapets guarding the lower steps.
  xmid=(-271.24-231.38)/2;yside=18+11.742*i
  box(wall,xmid,yside,12.,39.95,2.63,20.35)
  # Adjust the flank to expose the lower run of steps.
  for k in range(4):
   x=-266.31+k*9.97;zt=32.87+k*2.44
   box(mortar,x,yside,30.01,10.,2.29,zt-30.01)
   parapet((x-4.967,yside),(x+4.967,yside),zt,peach,1.648,False)
   box(trim,x-4.64,yside,31.1,1.14,2.745,zt-30.16)
   if k%2:banner(x-4.63,yside,zt+7.91,3.03,1.414,2.833,wine)
  for offs in (.0,.9):
   x=-271.397-offs*.226
   box(peach,x,yside,17.86+offs,1.43-offs*.501,3.17-offs*.545,15.77-offs*1.011)
  cornice(trim,-271.41,yside,33.47,1.563,3.151,0,.458)
  hanging(-272.543,yside,33.33,-HALF,1.72,8.844,wine,braid,.163)
  banner(-227.185,y,62.41,4.496,2.048,2.9)
 # Dark, deeply projecting pointed archivolt formed of four concentric reveals.
 for i in [-1,1]:
  y=18+i*5.25
  box(redstone,-225.813,y,44.079,4.926,2.887,15.16)
  column(peach,-228.447,y-.632*i,44.143,9.43,.489)
  column(rust,-228.524,y+.589*i,44.143,9.322,.448)
  for k in [0.,1.27,8.667,9.044]:
   box(mortar,-228.31,y,44.162+k,1.709,2.85,.346)
  x,y2=-228.665,y+i*.029
  hanging(x,y2,52.604,-HALF,.874,4.146,incense,braid,.191)
 # Pierced shell leaves a line of sight through to the rear grille.
 segment_arch(redstone,-228.51,18,44.1,8.23,15.791,-HALF,5.32,1.13)
 for j in range(4):
  x=-228.66-j*.117
  archivolt([red,rust,peach,mortar][j],x,18,44.145,7.676+j*.765,14.314+j*.383,-HALF,.39,.55+j*.122,1.12,22)
 box(redstone,-226.2,18,59.273,5.286,12.75,1.044)
 cornice(peach,-226.241,18,60.15,5.36,12.731,0,.69)
 merlons(redstone,(-228.719,11.816),(-228.719,24.32),60.78,.788,2.078,1.256,peach)
 for k in range(11):
  y=18+(k-5)*1.135
  box(peach,-228.612,y,59.367,1.31,.357,.962)
castle_steps()
flush('The gate of the Red Keep • twin stair and raised threshold')
stage('03.11  •  The esplanade',castle)
def plaza():
 h=threshold
 box(wall,-311.43,14.2,11.4,68.93,47.49,h-11.47)
 box(agate,-311.453,14.2,h-.186,68.946,47.52,.186)
 for side in [-1,1]:
  x=-311;Y=14.64+side*19.427;r=0 if side>0 else pi
  for k,(u,L,H) in enumerate([(-22.18,18.67,13.746),(0.,22.15,17.32),(21.83,19.73,14.814)]):
   X=x+u
   keepwing(X,Y,h,L,8.712,H,cream if k==1 else mortar,salmon if (k+side)%3 else slate,r,2)
   loggia(X,Y-side*7.773,h+.068,r,L+.579,6.283,5 if k==1 else 4,wall,mortar,3.55)
   if k==1:
    for i in [-1,1]:
     oriel(X+7.353*i,Y-side*4.37,h+9.117,r,3.118,4.892,wall,slate)
    hanging(X,Y-side*4.42,h+14.37,r,1.525,5.89,cloth_dark if side<0 else wine,braid,.152)
   else:
    canopy(X+1.08,Y-side*8.98,h+.082,r,8.491,2.971,3.92,incense if side<0 else cloth_dark,wool)
   for i in [-1,1]:
    xx=X+i*(L*.5-2.316)
    for yy in [Y-side*7.999,Y+side*3.87]:
     box(mortar,xx,yy,h,.569,.79,6.815)
  for i in range(5):
   X=-340.03+i*13.451;YY=14.65+side*10.266
   if i in (1,3):
    cyl(flowstone,X,YY,h,1.235,.459,15)
    lathe(peach,X,YY,[(h+.391,.719),(h+.837,.906),(h+1.14,.977),(h+1.382,.877)],17)
    plant(lib['shrub_03.1'],X,YY,h+1.193,1.672,1.173,1.31)
   elif i%2==0:
    lathe(mortar,X,YY,[(h,1.197),(h+.387,1.237),(h+.67,1.152)],18)
    tree(X,YY,h+.563,U(8.79,12.64))
  # Long strips of different stone indicate the approach to the stair.
  for dy,width,m in [(6.012,.367,peach),(6.332,.147,trim),(7.68,.215,mortar),(9.62,.342,trim)]:
   for A,C in [((-345.8,13.633+side*dy),(-304.2,16.306+side*dy)),((-304.2,16.306+side*dy),(-277.5,18.+side*dy))]:
    wallstrip(m,A,C,h+.001,width,.028)
 # Colored radial pavement ornament.
 for x,y,rad in [(-304.,16.35,5.902),(-329.421,14.677,3.793)]:
  for k in range(40):
   u=k*tau/40;v=(k+1)*tau/40
   for rr,w,m in [(1.,.199,peach),(.948,.098,trim),(.363,.241,mortar)]:
    wallstrip(m,polar(x,y,rad*rr,u),polar(x,y,rad*rr,v),h+.011,w,.024)
   if not k%2:
    tri=[(*polar(x,y,rad*d,a),h+.05)for d,a in [(.407,u-.074),(.861,u+.074),(.407,u+.206)]]
    add(peach if k%4 else mortar,tri,[(0,1,2)])
 # A shallow approach ramp and capstones stitch the raised court into the street.
 ramp(agate,(-355.58,13.11),(-345.8,13.65),13.248,h+.022,13.28,2.33)
 risers(mortar,(-355.65,13.11),(-345.78,13.65),13.248,h+.028,13.42,28)
 for side in [-1,1]:
  y=13.78+6.98*side
  ramp(wall,(-355.78,y-.416),(-345.354,y),14.213,h+1.151,1.045,4.34)
  ramp(trim,(-355.78,y-.416),(-345.354,y),14.346,h+1.239,1.238,.213)
  box(mortar,-346.32,y,h-.78,1.394,1.368,2.339)
  ellipsoid(flowstone,-346.32,y,h+2.11,.684,.684,.684,18,13)
 # Narrow clock tower at the entrance to the colonnade.
 watch(-342.918,-4.241,16.6,4.063,48.81,redstone,'slate',True,True,8)
plaza()
flush('Two council loggias • inlaid stone court')
