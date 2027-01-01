seed(51581)
castle=col('03  |  The Red Keep')
stage('03.1  •  Outer ward and barbican',castle)
outer=[(-218,-3),(-179,-30),(-139,-52),(-97,-39),(-94,73),(-165,95),(-206,78),(-220,39)]
middle=[(-146,-42),(-115,-67),(-68,-85),(-17,-97),(38,-78),(55,68),(2,97),(-74,105),(-127,81),(-146,52)]
upper=[(-65,-46),(-22,-69),(26,-67),(63,-48),(91,-28),(114,19),(101,64),(45,78),(-35,78),(-68,58)]
crown=[(12,-36),(65,-37),(89,-14),(94,49),(75,63),(18,62),(7,37)]
outerZ=48.5;midZ=65.;highZ=83.;royalZ=98.
enclosure(outer,11,outerZ,wall,3.1,True,paving,3.3,{0:(5,10),1:(4.6,10.5),2:(6,13),5:(6,11),6:(5.8,13),7:(5,11)})
def keepwing(x,y,z,a,d,h,m=wall,roof=slate,r=0,k=2):
 def pt(u,v):return shift(x,y,u,v,r)
 box(m,x,y,z-.21,a,d,h+.21,r)
 cornice(trim,x,y,z+h-.71,a,d,r,.52)
 hip(roof,x,y,z+h-.2,a+1.41,d+1.41,d*.31,r)
 box(lead,x,y,z+h-.27+d*.31,a-d*.74,.32,.31,r)
 for sign in [-1,1]:
  for j in range(max(2,int(a/4.3))):
   u=a*((j+.5)/max(2,int(a/4.3))-.5)
   for f in range(k):
    Z=z+h-4.52-f*4.29
    if Z<z:break
    vents(*pt(u,sign*(d*.5+.047)),Z,r+(pi if sign>0 else 0),1.07,2.78,trim,True)
  for j in range(max(2,int(d/4.6))):
   u=d*((j+.5)/max(2,int(d/4.6))-.5)
   vents(*pt(sign*(a*.5+.047),u),z+h-4.52,r+HALF*sign,1.14,2.68,trim,True)
 for u in [-a*.29,a*.33]:
  box(m,*pt(u,d*.09),z+h,1.21,1.43,d*.34+1.51,r)
  box(trim,*pt(u,d*.09),z+h+d*.34+1.37,1.52,1.84,.28,r)
 box(wood,*pt(0,-d*.5),z,2.43,.27,3.14,r)
def keepwalk(A,C,z,Z,w,steps):
 r=along(A,C)
 ramp(wall,A,C,z-.116,Z-.116,w,Z-z+1.67);risers(mortar,A,C,z,Z,w,steps)
 for sign in [-1,1]:
  X=shift(*A,0,sign*(w*.5-.25),r);Y=shift(*C,0,sign*(w*.5-.25),r)
  ramp(wall,X,Y,z+1.25,Z+1.25,.67,2.26);ramp(trim,X,Y,z+1.35,Z+1.35,.83,.19)
  for j in range(6):
   P=midway(X,Y,j/5);h=mix(z,Z,j/5)
   box(trim,*P,h-.46,1,1,2.11,r);box(cream,*P,h+1.62,1.2,1.2,.23,r)
# Main city gate facing west and its causeway.
box(wall,-217.3,18,20,12,25,40)
for y in [7.5,28.5]:watch(-222.5,y,19,4.6,65.8,wall,'batt',True,y>20)
cornice(trim,-217.3,18,59.6,12,25);block_battlement(wall,-217.3,18,60.2,12,25)
frame_gate(-223.4,18,44.09,-HALF,7.6,10.3)
for side in [-1,1]:
 X=-223.45;Y=18+side*2.9;vents(X,Y,56,-HALF,.95,2.3)
## Gatehouse steps are built separately around the centre pier.
keepwing(-181,63,outerZ,42,15,12,r=-.14)
keepwing(-179,-11,outerZ,35,12,9.2,r=-.44,k=1)
keepwing(-203,42,outerZ,17,8.5,8,r=1.38,k=1)
for j in range(8):
 x=-201+6.9*j;y=32
 tree(x,y,outerZ-.08,U(7.7,11.6))
for j in range(5):
 x=-198+7*j;box(wood,x,5,outerZ,3,2,1.9)
 for k in range(3):cyl(wood,x+k*1.21,7,outerZ,.57,1.45,11)
flush('Gate of the Red Keep • stables and ordnance')
stage('03.2  •  The royal gardens',castle)
enclosure(middle,24,midZ,wall,3.4,True,paving,3.81,{0:(6,10),1:(4.3,12),2:(6.4,14),3:(5.2,10),4:(5,13),6:(5,10),7:(5.1,11),8:(5.2,10.4)})
for j in [1,2,3,6,7]:
 A=middle[j];C=middle[j+1];r=along(A,C)
 for k in range(3):
  P=midway(A,C,(k+1)/4);X,Y=shift(*P,0,-.17,r)
  box(wall,X,Y,29,2.95,2.44,32.2,r);box(trim,X,Y,61.15,3.21,2.68,.33,r)
  for i in [-1,1]:box(dark,*shift(*P,i*.52,-1.4,r),56,.31,.14,2.62,r)
gateX=-147.77
for y in [11.,25.]:watch(gateX,y,outerZ-.3,3.6,80.6,redstone,'slate',True)
box(redstone,-145.8,18,56,6.7,15.1,19.2);cornice(rust,-145.8,18,74.8,6.7,15.1)
merlons(redstone,(-149.06,10),(-149.06,26),75.4)
frame_gate(-149.26,18,62.7,-HALF,5.8,8.6)
keepwalk((-187.9,18),(-149.15,18),outerZ+.035,62.74,9.6,72)
fountain=garden_fountain
def hedge(A,C,z,w,h):
 wallstrip(leafmats[1],A,C,z,w*.83,h*.803)
 n=max(1,round(span(A,C)/1.28))
 for j in range(n):
  X,Y=midway(A,C,(j+.5)/n)
  plant(pick(shrubbery),X,Y,z+h*.288,h*U(.827,1.131),1.37,w*.97,along(A,C))
# Quadrants and shadowed paths between clipped hedges
fountain(-101,18,midZ,6.65)
for x in [-120,-82]:
 for y in [-23.5,43.5]:
  box(trim,x,y,midZ,24.48,26,.37);box(grass,x,y,midZ+.37,23.8,25.36,.06)
  for A,C in closed(rect(x,y,22.4,24)):
   hedge(A,C,midZ+.42,1.02,1.12)
  cyl(trim,x,y,midZ+.44,4.56,.18,20)
  plant(lib['island_tree_02.0'],x,y,midZ+.48,U(9.58,11.61),1.328,1.32)
  for i in [-1,1]:
   for j in [-1,1]:
    lowbush(x+6*i,y+7*j,midZ+.58,2.4)
for j in range(16):
 x=-119+j*9.1;y=-53-(min(j,8)*2.25)
 tree(x,y,midZ,U(7.11,14.4))
 if j%3==0:tree(x,y+5.1,midZ,U(8.25,10.8),'pine')
for x in range(-114,-40,9):
 tree(x,73,midZ,U(8.1,13.6))
keepwing(-98,86,midZ,34,11,9.2,cream,roofs[5],.21,1)
flush('Terrace II • parterre and stair')
stage('03.3  •  The inner bailey',castle)
enclosure(upper,18,highZ,wall,4.3,True,paving,3.45,{0:(5.4,17,'batt'),1:(4.8,12),2:(4.7,16,'slate'),3:(4.2,18,'batt'),5:(6,18),6:(5,12),7:(5.6,14),8:(4.2,15),9:(4.3,12)})
# Recesses cut visually into the thick foundation of the long hall.
for k in range(6):
 X=-66.1;Y=-37+k*15.6
 portal(mosswall,X-2.07,Y,66,7.58,13.8,-HALF,.28,.51)
 archivolt(trim,X-2.32,Y,66,7.58,13.8,-HALF,.367,.91,.51)
for y in [-9,5.4]:watch(-68,y,64.8,4.22,99.1,redstone,'batt',True)
box(redstone,-66,-1.7,76,7,17,18.4);frame_gate(-69.61,-1.7,79,-HALF,5.97,10,trim)
cornice(trim,-66,-1.7,94.1,7,17);merlons(redstone,(-69.25,-9),(-69.25,5.6),94.64)
# A dogleg stair turns on a landing between the two raised courts.
keepwalk((-124.6,-1.1),(-106.86,5.24),midZ+.079,69.87,7.31,25)
box(wall,-103.3,5.32,midZ,9.1,10,4.74);box(paving,-103.3,5.32,69.71,9.32,10.05,.178)
keepwalk((-99.3,5.3),(-82.6,-1.7),69.88,75.08,7.32,26)
box(wall,-80.,-1.7,midZ,7.73,8.23,9.96);box(paving,-80.,-1.7,74.95,7.77,8.3,.17)
keepwalk((-76.22,-1.7),(-69.58,-1.7),75.11,79.1,7.36,19)
for y in [10.12,.58]:rail((-107.3,y),(-98.94,y),69.9,trim,.688,1.29)
for y in [-5.55,2.15]:rail((-83.65,y),(-76.3,y),75.11,trim,.638,1.19)
for x in range(-55,59,9):
 y=-53+max(0,-x-24)*.42+max(0,x-27)*.45
 tree(x,y,highZ-.15,U(9.3,16.3))
for x in range(-54,85,10):tree(x,64,highZ-.09,U(8,14.2))
keepwing(-16,-24,highZ,69,19.4,19.4,redstone,slate,0,3)
for i in range(15):
 x=-48+i*4.62;column(rust,x,-38.4,highZ,9.17,.377)
 if i<14:segment_arch(redstone,x+2.31,-38.89,highZ+1.8,4.75,7.34,0,1.12,.1)
box(redstone,-15.63,-36,highZ+9,66.2,6.8,.98)
rail((-48,-39.16),(16.8,-39.16),highZ+9.87)
fountain(-47,-44,highZ,2.9)
enclosure(crown,65,royalZ,redstone,2.3,True,paving,3.1,{0:(4,13),1:(5,9),2:(4.4,13),3:(5.2,15),4:(5,10),5:(4.3,10)})
flush('Upper baileys and the covered walk')
# Slender tower carrying a golden lantern, separate from the mass of the keep.
def beacon(x,y,z,top):
 watch(x,y,z,4.47,top-9.5,redstone,'flat',True,False,10)
 for k in range(10):
  t=(k+.5)*tau/10;X,Y=polar(x,y,4.41,t);column(rust,X,Y,top-9.12,9.28,.406)
  box(rust,X,Y,z,1.1,1,top-z-14.37,t)
  beam(gold,(*polar(x,y,5.34,t),top+.38),(x,y,top+4.64),.096,.05)
 lathe(gold,x,y,[(top,5.47),(top+.38,5.32),(top+4.28,.54)],10,angle=pi/10)
 cyl(brass,x,y,top+4,.13,3.15)
 ellipsoid(gold,x,y,top+6.1,.43,.43,.72)
beacon(-48,-54,64,148.7)
watch(0,-42,78,5.3,119,redstone,'slate',True,True)
watch(-55,54,65,5.27,113.5,redstone,'batt',True)
flush('The beacon and lesser towers')
stage('03.4  •  Maegor’s Holdfast',castle)
def giant():
 # Main shaft steps down into the south stair house. The windows grow smaller toward the crown.
 x=49;y=10;z=royalZ
 box(red,x,y,z-.3,49,52,89.3)
 box(redstone,x,y+4,z+88,46.8,44,14.6)
 for H,W,T in [(z+.35,1.4,1.3),(z+8,.78,.8),(z+31,.99,.62),(z+59,.81,.65),(z+87,1.22,.77)]:
  box(rust,x,y,H,49+W,52+W,T)
 cornice(redstone,x,y,z+87.63,49,52,0,1.18)
 cornice(trim,x,y+4,z+101.39,46.8,44,0,.95)
 block_battlement(redstone,x,y+4,z+102.31,47,44)
 box(slate,x,y+4,z+102.42,39.7,37.7,.18)
 for j,(A,C) in enumerate(closed(rect(x,y,49,52))):
  angle=along(A,C);length=span(A,C)
  for index,u in enumerate([-.33,-.255,0,.255,.33]):
   X,Y=shift(*midway(A,C),u*length,-.04,angle)
   if index!=2:
    box(redstone,X,Y,z,1.71,1.56,87.63,angle);box(rust,X,Y,z+56,2.12,2,1,angle)
   for k in range(6):
    if index in (1,3) or k==1 and j==1:continue
    H=z+9.5+k*13.29
    if index==2:
     for delta in [-2.49,0,2.49]:
      vents(*polar(X,Y,delta,angle),H,angle,1.18,4.01 if k in [1,3,4] else 2.5,rust)
    elif k in [2,4]:vents(*shift(X,Y,0,-.78,angle),H,angle,.69,1.84,rust,False)
  X,Y=midway(A,C)
  for i in range(19):
   X,Y=shift(*midway(A,C),(i-9)*2.37,-.44,angle)
   box(rust,X,Y,z+85.27,.74,1.35,2.66,angle)
  for u in [-5.8,0,5.8]:
   X,Y=shift(*midway(A,C),u,-.6,angle)
   if j!=0:box(redstone,X,Y,z,1.15,1.55,62,angle)
 # The four high angle towers have shallow slate cones, projecting machicolations, and a few open crowns.
 for i,(X,Y,H,R0,cap) in enumerate([(25,-16,207,5.96,'batt'),(73,-16,217,6.1,'slate'),(73,36,204,5.61,'batt'),(25,36,211,6.21,'slate')]):
  watch(X,Y,z-5,R0,H,redstone,cap,True,i==1,10)
  for t in range(5):
   a=(.5+t*2)*tau/10
   xx,yy=polar(X,Y,R0,a);box(redstone,xx,yy,z,.98,1.01,H-z-6.63,a)
 # Southern projecting chapels, narrow crenellated wing and secondary towers
 box(redstone,49,-20,royalZ-.6,29,17,61.3)
 for H in [royalZ+.3,royalZ+31.36,royalZ+54.8,royalZ+59.1]:
  box(rust,49,-20,H,30.1,18.1,.71)
 cornice(redstone,49,-20,royalZ+59.7,29,17,0,1.1)
 block_battlement(redstone,49,-20,royalZ+60.8,29,17)
 for i in range(5):
  for k in range(4):
   X=38.2+i*5.38;vents(X,-28.55,royalZ+9+k*13.38,0,1.39,5.7,rust)
 for X,Y,H,rad in [(34,-28,175,4.42),(64,-28,165,4.3),(79,11,183,5.17),(15,8,156,5.38),(42,41,179,4.27)]:
  watch(X,Y,94,rad,H,redstone,'batt',True)
 # Stacked band of narrow windows high in the main west-facing shaft.
 for j in range(9):
  Y=-3.3+j*4.31;vents(25.55,Y,189.1,-HALF,1.34,4.51,rust)
 for X in [38,49,60]:
  vents(X,-8.06,191.42,0,1.124,2.86,rust)
 for Y in [-28,48]:
  keepwing(44,Y,z,41.6,9.8,15.3,redstone,slate,0,2)
giant()
flush('High keep • royal apartments')
# A slim, independent seaward watchtower, tied to the main keep by a sky bridge.
watch(99,-21,36,4.92,179,red,'slate',True,False,10)
watch(91,-32,32,3.38,153.1,redstone,'batt',True,False,10)
viaduct((73,-16),(99,-21),157.23,169.27,3.51,1,redstone)
viaduct((73,-16),(91,-32),124,138,3.11,1,redstone)
flush('The high bridges')
stage('03.5  •  The Throne Hall',castle)
def holyhall():
 # Apsidal, triple-height hall with eight great glazed bays and metal ridge.
 X=-14;Y=22;start=-49;end=21;a=70;d=28;base=highZ
 box(wall,X,Y,base-.42,a,d,29.5)
 box(red2,X,Y,base+28.8,a,d,30.4)
 for z,m,breadth,h in [(84,trim,.75,1.1),(97,trim,.54,.6),(110.5,trim,1,1.6),(112.1,rust,.8,.74),(115.6,trim,.43,.47),(138,rust,.76,.74),(141,trim,.91,.67)]:
  box(m,X,Y,z,a+breadth*2,d+breadth*2,h)
 cornice(trim,X,Y,141.21,a,d,0,1.12)
 hip(slate,X,Y,142,a+2.1,d+2.53,8.72,0,.16)
 box(lead,X,Y,150.48,a+2.45,.99,.67)
 for side in [-1,1]:
  angle=pi if side>0 else 0
  for j in range(9):
   x=start+8.75*j;y=Y+side*(d/2+.8)
   box(redstone,x,y,base,2.21,3.11,63.23)
   box(trim,x,y+side*1.31,base,1.11,1.17,65)
   for z in [89,107.4,111.8,116.9,136.85,141.45,145.38,149.17]:
    box(rust,x,y,z,2.64,4.12,.57)
   beam(lead,(x,y+side*.22,142.6),(x,Y,151.2),.216,.18)
   lathe(redstone,x,y,[(144.6,1.2),(149.3,.95),(150,.78),(154.7,.59),(155.9,.66)],8)
   cyl(brass,x,y,155.6,.18,2.31,7)
   ellipsoid(gold,x,y,157.9,.29,.29,.341,7,4)
   if j==8:continue
   x+=4.375;yy=Y+side*(d/2+.092)
   portal(mosswall,x,yy,84,5.36,22.9,angle,.34,.58)
   archivolt(trim,x,yy+side*.28,84,5.36,22.9,angle,.488,.68,.58)
   portal(dark,x,yy,115.98,5.57,21.12,angle,.29,.73)
   archivolt(rust,x,yy+side*.23,115.98,5.57,21.12,angle,.519,.61,.73)
   for i in [-1,0,1]:
    xx=x+i*1.68;h=18.9-abs(i)*.8
    portal(glass,xx,yy+side*.072,116.4,1.45,h,angle,.17,.64)
    archivolt(trim,xx,yy+side*.25,116.4,1.45,h,angle,.137,.35,.64)
    for k in range(1,5):box(lead,xx,yy+side*.3,116.4+3.74*k,1.58,.17,.128)
   for sign in [-1,1]:column(rust,x+sign*2.89,yy+side*.257,115.84,18.54,.31)
 # Curved western termination with clerestory lights in the facets.
 cyl(wall,start,Y,base,14.44,28,16,pi/16)
 cyl(red2,start,Y,111,14.44,31.28,16,pi/16)
 for h in [86,108,111,115.6,138,141.5]:cyl(trim,start,Y,h,14.99,.67,16,pi/16)
 lathe(slate,start,Y,[(142.11,15.32),(150.73,.38)],16,angle=pi/16)
 for i in range(4,13):
  t=i*tau/16;r=t+HALF
  xx,yy=polar(start,Y,14.24,t)

  X0,Y0=polar(start,Y,14.62,t+pi/16)
  box(redstone,X0,Y0,base,1.72,1.49,62.1,r+pi/16)
  beam(lead,(X0,Y0,142.69),(start,Y,150.9),.168,.147)
  cyl(brass,X0,Y0,145,.16,3.3,8);ellipsoid(gold,X0,Y0,148,.29,.29,.46)
holyhall()
flush('The Throne Hall • pinnacles and apse')
