# Sandstone work based on the exposed high tower and the undercroft,
# with a corbel table, octagonal belfry and stepped relieving arches.
stage('03.12  •  The signal belfry',castle)
seed(82390)
def cornerstone(x,y,rad,z,low,n,kind=0,mode='batt'):
 # Reverse-tapered ribs. Two steps under the gallery carry miniature round archlets.
 u=max(.7,min(1.45,rad/5));a=pi/n
 f=z-5.92*u
 material=red if kind==1 else redstone
 facing=peach if kind else rust
 for i in range(n):
  t=i*tau/n;r=t+HALF
  X,Y=polar(x,y,rad*cos(a),t)
  def p(dx=0,dy=0):return shift(X,Y,dx,dy,r)
  # Project a string of small blind round arches with pendant springers.
  L=2*rad*sin(a);w=L/3
  for j in range(3):
   v=(-1+j)*w
   X1,Y1=p(v,-.34*u)
   segment_arch(facing,X1,Y1,f-1.02*u,w+.02,1.423*u,r,.55*u,.0)
   archivolt(material,*p(v,-.423*u),f-.989*u,w*.855,.867*u,r,.081*u,.63*u,0,7)
   xx,yy=p(v-w*.5,-.143*u)
   box(material,xx,yy,f-1.714*u,.239*u,.547*u,1.679*u,r)
   box(facing,xx,yy,f-1.437*u,.316*u,.589*u,.242*u,r)
   box(facing,xx,yy,f-1.855*u,.211*u,.297*u,.174*u,r)
  if kind==1 or kind==3 or i%2:
   # Vertical arrises, stepped at long intervals to avoid a perfect cylinder.
   xx,yy=polar(x,y,rad+.081*u,t+a)
   r0=r+a
   for al,depth,w0,m in [(-.122,.618,.797,material),(-.368,.179,.363,facing)]:
    box(m,*shift(xx,yy,0,al*u,r0),low,.918*w0*u,depth*u,f-low-.56*u,r0)
   for h1 in np.arange(f-5.03*u,low+2.43,-21.084*u):
    box(facing,*shift(xx,yy,0,-.124*u,r0),h1,.87*u,.801*u,.41*u,r0)
   for h1,t0 in [(f-2.015*u,.917),(f-1.681*u,1.033),(f-.823*u,1.078)]:
    box(facing,*shift(xx,yy,0,-.124*u,r0),h1,t0*u,.739*u,.297*u,r0)
  if i%2==0 and z-low>24.5:
   # Pairs of tall, narrow lights over leaded sills.
   for h1 in [f-8.521*u,f-23.835*u]:
    if h1<low+2.1 or kind==1 and i in [4,6,8]:continue
    for sign in [-1,1]:
     xx,yy=p(sign*.383*u,-.063*u)
     portal(glass,xx,yy,h1,.504*u,2.907*u,r,.114*u,.21)
     archivolt(facing,*p(sign*.383*u,-.138*u),h1,.527*u,2.924*u,r,.122*u,.257*u,.214,9)
     box(facing,*p(sign*.383*u,-.164*u),h1-.091*u,.829*u,.391*u,.116*u,r)
  # Slender mullions under the slate caps give three arched openings per facet.
  if mode=='slate':
   base=z-4.491*u;w0=min(.889,L*.227)
   for j in [-1,0,1]:
    dx=w0*j*1.146
    portal(black,*p(dx,-1.037*u),base,w0,2.469*u,r,.571*u,.12)
    archivolt(material,*p(dx,-1.172*u),base,w0,2.469*u,r,.087*u,.588*u,.121,9)
   for j in [-1.5,-.5,.5,1.5]:
    column(facing,*p(j*w0*1.146,-1.137*u),base-.084*u,2.295*u,.091*u,7)
   box(facing,*p(0,-.904*u),base-.24*u,3.834*w0,1.052*u,.253*u,r)
   box(facing,*p(0,-.88*u),base+2.747*u,3.964*w0,.786*u,.154*u,r)
   # Vertical quatrefoil band in the spandrel.
   for j in [-1,1]:
    XX,YY=p(.754*j*u,-1.017*u)
    plane_ring(facing,(XX,YY,z-1.468*u),.131*u,.216*u,r,14)
   if i%2:
    t0=t+a;rr=rad+1.047*u
    xq,yq=polar(x,y,rr,t0)
    column(facing,xq,yq,z-5.097*u,4.326*u,.184*u)
  elif i%2==0:
   for sign in [-1,1]:column(facing,*p(sign*.678*u,-.828*u),z-4.736*u,3.049*u,.133*u,7)
  if kind==1 and i in [8,6,1]:
   hanging(*p(0,-.114),f-4.236*u,r,1.171*u,8.43*u,wine,braid,.195)
 # Collar and narrow drip edge below the dormer ring.
 for h,rr,d,m in [(f+.085*u,.211,.22,facing),(f+.369*u,.516,.099,material),(f+.79*u,.838,.249,facing)]:
  cyl(m,x,y,h,rad+rr*u,d*u,n,a)
for x,y,rad,z,low,n,kind,mode in [
 (99,-21,4.92,179,81,10,1,'slate'),(91,-32,3.38,153.1,81,10,2,'batt'),
 (25,-16,5.96,207,101,10,0,'batt'),(73,-16,6.1,217,100,10,3,'slate'),
 (73,36,5.61,204,99,10,0,'batt'),(25,36,6.21,211,99,10,3,'slate'),
 (34,-28,4.42,175,108,12,0,'batt'),(64,-28,4.3,165,109,12,0,'batt'),
 (79,11,5.17,183,102,12,2,'batt'),(15,8,5.38,156,105,12,0,'batt'),
 (42,41,4.27,179,110,12,2,'batt'),(-55,54,5.27,113.5,84,12,2,'batt'),
 (-68,-9,4.22,99.1,72.5,12,2,'batt'),(-68,5.4,4.22,99.1,72.5,12,2,'batt'),
 (-147.77,11,3.6,80.6,66,12,2,'slate'),(-147.77,25,3.6,80.6,66,12,2,'slate')]:
 cornerstone(x,y,rad,z,low,n,kind,mode)
# Bartizans hang from the two free sides of the seaward belfry.
for i,h in [(1,172.4),(7,161.6)]:
 a=(i+.5)*tau/10;r=a+HALF;X,Y=polar(99,-21,5.061,a)
 lathe(redstone,X,Y,[(h-13.46,.247),(h-12.84,.569),(h-12.39,.598),(h-11.624,.882),(h-11.436,1.131),(h-10.344,1.366),(h-10.14,1.578),(h-.563,1.578),(h-.413,1.772),(h,1.797)],8,angle=a+pi/8)
 for f,rad,th in [(h-10.46,1.411,.294),(h-9.638,1.696,.235),(h-4.611,1.676,.204),(h-.32,1.847,.25)]:
  cyl(peach,X,Y,f,rad,th,8,a+pi/8)
 for j in [-2,-1,0,1,2]:
  t=a+j*pi/4;xt,yt=polar(X,Y,1.517,t)
  vents(xt,yt,h-3.698,t+HALF,.62,2.381,rust,True)
  if j%2==0:vents(xt,yt,h-8.67,t+HALF,.489,1.821,rust,False)
 lathe(slate,X,Y,[(h-.14,1.936),(h+.219,1.979),(h+2.281,.125)],8,angle=a+pi/8)
 cyl(brass,X,Y,h+2.178,.089,1.146,8)
 ellipsoid(gold,X,Y,h+3.14,.158,.158,.21,10,6)
# The raised arcade under the crown has a repeating circular stone screen.
for j,(A,C) in enumerate(closed(rect(49,10,49.,52.))):
 r=along(A,C);L=span(A,C)
 for i in range(3,16):
  P=shift(*midway(A,C),(i-9)*2.37,-.994,r)
  plane_ring(rust,(*P,184.73),.482,.635,r,22)
  X,Y=shift(*P,0,-.035,r)
  for k in range(4):
   u=k*HALF
   x,y=polar(X,Y,.265*cos(u),r)
   plane_ring(peach,(x,y,184.73+.265*sin(u)),.151,.212,r,13)
  for k in [-1,1]:
   X,Y=shift(*P,k*.757,-.127,r)
   column(peach,X,Y,183.386,2.232,.128,7)
  archivolt(peach,*shift(*P,0,-.19,r),183.245,1.655,2.413,r,.114,.641,.043,10)
 for Y in [0]:
  for k in [-1,1]:
   X,Y=shift(*midway(A,C),k*10.34,-.211,r)
   if j==3:hanging(X,Y,179.878,r,1.636,10.511,incense,braid,.193)
flush('The belfry • corbels, tracery and fluted turrets')
stage('03.13  •  The undercroft',castle)
def foundation(P,inds,lo,high,side,accent,fill,narrow=.74):
 for j in inds:
  A=P[j];C=P[(j+1)%len(P)];r=along(A,C);L=span(A,C)
  n=max(1,int((L-8)/8.91));stride=(L-8)/n
  def p(u=0,d=0):return shift(*midway(A,C),u,d,r)
  z=lo;h=high-lo-1.37;dr=.36
  for i in range(n):
   u=(i+.5-n*.5)*stride;w=stride*narrow
   portal(fill,*p(u,-.087),z,w,h,r,.22,.358)
   archivolt(side,*p(u,-.41),z,w,h,r,.44,.632,.358,15)
   archivolt(accent,*p(u,-.65),z+.057,w-.27,h-.168,r,.144,.709,.358,15)
   if i%3!=1:
    for sign in [-1,1]:
     vents(*p(u+sign*.536,-.157),high-7.221,r,.379,1.944,side,False)
   for k in range(2):
    xx=u+(k*2-1)*w*.546
    box(side,*p(xx,-.381),lo,1.043,1.348,h-w*.475,r)
    box(accent,*p(xx,-.446),lo+h-w*.58,1.352,1.598,.324,r)
  for i in range(n+1):
   u=(i-n*.5)*stride
   x,y=p(u,-.323)
   box(side,x,y,z-2.83,1.944,1.963,high-z+2.9,r)
   # Wider foot at ground level.
   for k in range(3):
    box(side,*p(u,-.74+k*.121),lo+k*1.164,2.441-k*.215,2.132,1.269,r)
    box(accent,*p(u,-.728+k*.121),lo+k*1.164+1.186,2.52-k*.223,2.233,.16,r)
   box(accent,x,y,high-1.01,2.113,2.187,.438,r)
  box(side,*p(0,-.382),high-.38,L,1.318,1.081,r)
  box(accent,*p(0,-.477),high-.425,L,1.476,.21,r)
foundation(upper,[4,5,6],43.46,68.16,wall,trim,mortar)
foundation(middle,[5,6,7],29.,61.64,wall,trim,mortar)
foundation(gardenwall,[1,2,3,4],38.7,56.29,wall,trim,mortar)
foundation(outer,[5,6],19.1,45.33,mortar,trim,wall)
foundation(yard,[1,2],22.5,41.1,wall,trim,mortar)
# Back gates for approaches seen from the inner courts.
def court_gate(x,y,z,h,w,H,d):
 r=HALF
 frame_gate(x,y,z,r,w,h,peach,wood,False)
 portal(dark,x+.29,y,z,w-.113,h-.071,r,.106,.256)
 for i in [-1,1]:
  for j in range(8):
   u=(j+.61)*w/16;t=i*u
   zmax=h-.21-w*.62*(1.-sqrt(max(.0,1.-(u*2/w)**2)))
   box(wood,x+.364,y+t,z+.03,.066,w*.06,zmax)
  for f in [.311,.68]:
   box(iron,x+.423,y+i*w*.248,z+h*f,.066,w*.456,.112)
  colY=y+i*w*.431
  box(iron,x+.44,colY,z+.047,.074,.109,h*.661)
  P=(x+.523,y+i*.373,z+1.447)
  plane_ring(brass,P,.091,.144,r,15)
  for k in [-1,1]:
   Y=y+i*(w*.5+1.63)+k*.373
   column(mortar,x+.465,Y,z,h*.781,.199,9)
  hanging(x+.249,y+i*(w*.5+1.73),z+H-.829,r,1.131,4.721,wine,braid,.156)
  streetlamp(x+1.14,y+i*(w*.5+1.615),z,r,i)
 box(peach,x+.176,y,z+H-1.08,.548,d,.21)
 for i in range(7):
  Y=y+(i-3)*1.64
  box(peach,x+.191,Y,z+H-1.927,.634,.428,.916)
 for i in [-1,0,1]:
  vents(x+.166,y+i*1.816,z+h+1.141,r,.637,1.461,peach,True)
court_gate(-142.39,18,65.026,5.847,4.892,9.828,14.194)
court_gate(-211.17,18,48.524,6.141,5.82,10.641,21.147)
# The upper dogleg stair has closed stone spandrels.
ramp(wall,(-99.3,5.3),(-82.6,-1.7),69.31,74.47,7.224,13.3)
ramp(wall,(-76.22,-1.7),(-69.58,-1.7),74.67,78.673,7.346,15.4)
# Lined planters. Low, rounded leaf clusters break up straight hedge runs.
for x in [-120.,-82.]:
 for y in [-23.5,43.5]:
  for A,C in closed(rect(x,y,22.4,24)):
   r=along(A,C);N=round(span(A,C)*1.096)
   wallstrip(mortar,shift(*A,0,-.564,r),shift(*C,0,-.564,r),65.324,.197,.427)
   for i in range(N):
    X,Y=shift(*midway(A,C,(i+.5)/N),0,U(-.387,-.114),r)
    plant(lib['shrub_03.'+str(i%4)],X,Y,65.746,U(.477,.922),1.04,1.17)
  # Nested flowering quarters, linked by a narrow gravel cross.
  for k in range(4):
   a=k*HALF
   for sign in [-1,1]:
    A=shift(x,y,4.91,sign*1.21,a);C=shift(x,y,10.17,sign*1.21,a)
    wallstrip(mortar,A,C,65.424,.234,.066)
   wallstrip(agate,shift(x,y,4.54,0,a),shift(x,y,10.54,0,a),65.421,2.274,.037)
flush('Stepped foundation piers and shaded garden entrances')
