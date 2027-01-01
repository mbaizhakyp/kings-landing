# Subordinate seaward apartments, cloisters and covered walks.
seed(32500)
stage('03.8  •  The privy chambers',castle)
def highcourt():
 for j,(A,C) in enumerate(closed(rect(49,14,46.8,44))):
  r=along(A,C);L=span(A,C)
  p=lambda u,d=0:shift(*midway(A,C),u,d,r)
  # The upper solar is set back from a line of stone corbels.
  if j in [1,2]:
   for k in range(-3,4):
    q=k*4.58
    if k in [-3,3]:oriel(*p(q,-.071),189.86,r,3.06,6.69)
    else:double_lancet(*p(q,-.059),190.81,r,1.92,4.68,rust)
   for h,t,d in [(190.41,.24,.454),(196.07,.216,.378),(198.61,.41,.769)]:
    box(rust,*p(0,-.097),h,L-2,d,t,r)
   for k in range(9):
    scupper(*p((k-4)*4.58,-.084),198.43,r,red2,k%2==0)
    if abs(k-4)<=2:box(black,*p((k-4)*4.58,-.07),196.87,.44,.253,1.11,r)
   for side in [-1,1]:
    hanging(*p(side*6.86,-.04),196.46,r,1.19,6.12,wine,braid,.14)
  if j==3:
   for k in [-12.,0,12.]:
    scupper(*p(k,-.089),198.36,r)
  if j==0:
   for k in [-7.85,7.85]:
    oriel(*p(k,-.035),188.64,r,4.1,7.3)
 # Deep shadows across the upper eastern face.
 for k in [-1,1]:
  for z in [113.43,134.31,154.12,171.41]:
   x=73.547;y=10+k*9.71
   if k==1 and z==154.12:oriel(x,y,z,HALF,4.56,8.53)
   else:double_lancet(x,y,z,HALF,2.09,4.72,rust)
  for z in [127.45,156.67]:
   scupper(73.681,10+k*12.3,z,HALF)
  hanging(74.305,10+k*13.173,181.22,HALF,1.62,10.25,wine,braid,.124)
 # Stepped waterside gallery.
 for i,x in enumerate([33.18,45.96,52.,58.27,64.86]):
  for j,z in enumerate([119.47,132.3,145.5,160.74,171.71,178.82]):
   if i in [0,4]: 
    if j in [0,3,5]:vents(x,36.963,z,pi,.674,2.23,rust,True)
   elif i==3 and j in [1,4]:
    oriel(x,36.053,z,pi,4.87,7.41)
   elif j==5:continue
   else:double_lancet(x,36.071,z,pi,2.21,4.19 if j<2 else 5.59,rust)
 for x in [52.,58.27]:
  gallery_bay(x,36.57,144.85,pi,5.49,1.35)
 hanging(55.47,37.44,182.78,pi,1.95,15.49)
 # The western and landward walls keep shadowed galleries near the throne hall.
 for y in [-1.24,19.525]:
  for z in [169.1,145.31]:
   oriel(24.49,y,z,-HALF,4.33,7.21)
  for z in [130.87,159.74,179.22]:
   vents(24.35,y,z,-HALF,1.21,3.14,rust)
 for x in [43.73,54.29]:
  hanging(x,-28.78,156.99,0,2.29,16.41)
 # Flying bridges between defence towers.
 for A,C,z,w in [((73,-16),(99,-21),169.27,3.51),((73,-16),(91,-32),138.0,3.11)]:
  r=along(A,C)
  for sign in [-1,1]:
   for k in range(9):
    P=shift(*midway(A,C,.186+.078*k),0,sign*(w/2-.032),r)
    box(red2,*P,z-.74,.45,.74,2.51,r)
    box(rust,*P,z+1.68,.66,.88,.21,r)
  for u in [.33,.693]:
   X,Y=shift(*midway(A,C,u),0,.5*w,r)
   hanging(X,Y,z+1.44,r+pi,.96,3.51,wine,braid,royal=False)
 # Secondary finial caps and wind vanes.
 for x,y,z in [(25,36,214.51),(73,-16,220.04),(99,-21,181.88),(-48,-54,153.3)]:
  cyl(brass,x,y,z-.221,.089,2.68,8);ellipsoid(gold,x,y,z+1.61,.266,.266,.342,12,8)
  if x==99:banner(x,y,z+3.51,3.72,1.61,2.93,wine)
 for x,y,h in [(91,-32,153.1),(79,11,183),(42,41,179),(25,-16,207),(73,36,204)]:
  cyl(slate,x,y,h+.491,3.46 if x!=91 else 2.61,.042,12)
highcourt()
flush('East solar • bays and tracery')
stage('03.9  •  The sea galleries',castle)
# Shaded south side of the throne hall with a covered connection to the apartments.
keepwing(-18.71,46.23,83.034,56.27,10.98,13.79,redstone,slate,0,2)
loggia(-18.94,55.282,83.151,pi,50.41,7.64,12,redstone,rust,3.816)
for x in [-39.89,-27.37,-10.51,1.96]:
 hanging(x,55.81,91.68,pi,1.337,4.597,wine,braid,.147,True)
for x in [-36.8,-20.58,-2.84]:
 oriel(x,51.76,92.233,pi,3.12,4.72,redstone,slate)
# Midway down the cliff facade are two raised walks, linked into side turrets.
for j in [4,5,6,7,8]:
 A=upper[j];C=upper[j+1];r=along(A,C);L=span(A,C)
 def p(u,d=0):return shift(*midway(A,C),u,d,r)
 if L>38:
  for i in range(round(L/7.1)):
   u=((i+.5)/round(L/7.1)-.5)*L
   if abs(u)>L*.5-6:continue
   for k in (-1,1):vents(*p(u+k*.676,-.06),76.491,r,.735,2.22,trim)
   if i%2==1:
    box(mortar,*p(u,-.006),70.08,1.793,1.582,4.22,r)
    box(trim,*p(u,-.06),73.961,2.087,1.907,.51,r)
  for k in [-1,1]:
   hanging(*p(k*(L*.5-9.4),-1.941),87.54,r,1.85,11.47,wine,braid)
  if j in [5,6]:
   gallery_bay(*p(0,-.073),70.18,r,12.23,1.06,mortar)
   for u in [-4.31,0,4.31]:
    double_lancet(*p(u,-.101),71.104,r,1.812,3.44,trim)
    scupper(*p(u,-.05),69.91,r,trim)
 if j==6:
  for u in [-24.,25.39]:oriel(*p(u,-.146),69.51,r,4.41,8.722,wall)
# A ceremonial garden colonnade on the southern approach.
for x in [-46,-32,-14,3,20,36,50,69]:
 tree(x,70.15,83.04,U(8.43,12.26))
 for t in [-1,1]:
  a=x+t*1.474
  cyl(mortar,a,70.28,83.006,.711,.401,10)
  plant(pick(shrubbery),a,70.28,83.363,U(1.11,1.77),.88,.88)
# Glass windows on the apse, raised over blind relieving arches.
for i in range(4,13):
 t=i*tau/16;r=t+HALF
 x,y=polar(-49,22,14.274,t)
 traceries(x,y,116.95,r,3.14,18.92,rust,(glass,raven),2)
 if i in [5,7,9,11]:
  traceries(x,y,88.47,r,2.55,16.337,trim,(raven,glass),2)
 else:
  hanging(x,y,105.14,r,1.512,10.172,wine,braid)
 for z in [106.51,140.58]:
  scupper(x,y,z,r,trim)
flush('The sea walk and apsidal windows')
