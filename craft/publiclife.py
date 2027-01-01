# Actor placement uses separate point sets to keep each location editable.
seed(17717)
carts=[simplecart(i)for i in range(5)]
shipments=[goods(i)for i in range(7)];horse_lamp=[wayside_lamp()]
workshops=[workshop(i)for i in range(7)]
canvasstalls=[roof_stall(i)for i in range(9)]
def attend(bucket,x,y,z,a,index=None,low=.91,high=1.067,n=36):
 size=U(low,high)
 bucket.append(((x,y,z),(size*U(.926,1.112),size*U(.964,1.075),size),a,index if index is not None else R.randrange(n)))
def statue(X,Y,Z,r,i,scale=2.681):
 box(stepStone,X,Y,Z,1.743,1.744,.325,r)
 box(marble,X,Y,Z+.288,1.483,1.482,.171,r)
 box(mortar,X,Y,Z+.456,1.206,1.251,1.416,r)
 box(marble,X,Y,Z+1.864,1.572,1.571,.199,r)
 cyl(verderame,X,Y,Z+2.006,.693,.21,14)
 instance(effigies[i%2],(X,Y,Z+2.216),scale,r,'The Seven • votive carving')
def sept_public():
 seed(9651)
 civilians=[];faith=[];guards=[]
 x=SEPT[0]
 for j in [-1,1]:
  # Statuary is placed on solid limestone pedestals, off the centre of the stair.
  statue(x+j*10.457,348.301,74.107,-j*.091,(j+1)//2,3.021)
  for k in [294.128,309.297]:
   statue(x+j*12.762,k,step_surface(k+1.315),-j*.21,(j+1)//2,1.823)
  for k in range(3):
   for t in [-1,1]:
    X=x+j*(14.417 if t==-1 else U(10.614,11.866))
    YY=259.4+k*7.936+(1.251 if t==-1 else -.286)
    a=j*t*HALF+U(-.139,.172)
    attend(civilians,X,YY,57.879,a,pick([1,4,6,7,11,13,16,17,19,22,23,24,26,28,31,33]))
    if t==1:
     attend(civilians,X+j*U(-.22,.19),YY+1.337,57.879,a+U(-.381,.523))
   if k%2==0:
    instance(shipments[2*k+1],(x+j*15.312,259.4+7.936*k+1.048,57.88),.928,U(-.17,.244),'Earthenware and boxes')
  for a,Y in enumerate([253.61,282.93]):
   for u in [7.411,9.203]:
    attend(guards,x+j*u,Y,57.89,-j*U(.28,.51)+(pi if a==0 else 0),n=4,low=1.006,high=1.087)
  for u in [3.912,5.851]:
   attend(guards,x+j*u,345.341,74.101,-j*.216,n=4,low=1.036,high=1.098)
  for t in [0,1]:
   attend(faith,x+j*(12.941+t*1.21),332+1.394*t,74.106,-.031*j-1.4*t,n=4)
  for k in range(6):
   X=x+j*(16.535+k*.994);Y=336.15+U(-4.37,6.26)
   if k%3!=0:attend(civilians,X,Y,74.099,U(0,tau))
   else:attend(faith,X,Y,74.091,U(0,tau),n=4)
  for i,(a,d,lo,hi,w) in enumerate(SFLIGHTS):
   if i==1 and j==1:continue
   for p in ([0] if i==2 else [0,1]):
    attend(civilians,x+j*(10.461+.942*p),d-3.234+U(.16,.696),hi+.013,U(-.622,.631))
   if i<2:
    X=x+j*U(3.899,6.319)
    for k in [0,1]:attend(civilians,X+j*k*.952,d+U(1.226,2.681),hi+.013,U(-.147,.352) if j<0 else U(2.813,3.281))
   # On the steps, place feet in the middle of treads and turn toward the bay.
   if i==0 or i==1 and j==1:
    for k in range(2):
     yy=a+(d-a)*((10 if i==2 else 15)+k*2+.5)/30
     attend(faith if i==2 else civilians,x+j*(4.191+k*.953),yy,step_surface(yy)+.004,U(-.062,.062)+(pi if j==1 else 0),n=4 if i==2 else 36)
 # People linger around trading stalls, shaded alleys and the star.
 occupied=[(v[0][0]-x,v[0][1])for v in civilians+faith+guards]
 for qx,qy,n in [(-5.13,266.816,3),(-8.7,264.55,3),(8.792,264.127,4),(-9.13,277.138,3),(8.436,278.176,4),
 (3.643,272.481,3),(1.18,280.041,2),(-4.447,275.71,2),(-4.736,280.061,3),(18.287,272.3,4),(18.16,282.172,4),
 (-17.866,277.6,3),(-18.,266.25,4),(6.37,254.707,2),(-3.2,255.1,4),(-10.414,256.013,5),(4.11,257.14,3),
 (-8.919,260.133,3),(9.467,256.707,4),(8.36,270.09,3),(.98,256.92,2),(-3.69,271.914,3),(5.41,275.36,2)]:
  shift0=U(0,tau)
  for k in range(n):
   a=tau*k/n+shift0;u,v=polar(qx,qy,U(.557,1.062),a)
   if hypot(u+1.68,v-261.73)<8.241 or hypot(u-1,v-269)<7.758 or min(hypot(u-p,v-q)for p,q in occupied)<.825:continue
   occupied.append((u,v))
   attend(civilians,x+u,v,57.89,a-HALF+U(-.42,.391))
 for j in range(3):
  Y=[265,270.156,278.525][j];X=x+[-18.393,18.448,6.944][j]
  instance(carts[j],(X,Y,57.91),U(.948,1.082),[.611,-.431,1.31][j],'The sept’s suppliers')
 for j in [-1,1]:
  # Near the portico, niches and votive hangings flank paired stone doors.
  hanging(x+j*8.674,349.762,99.431,0,1.232,9.457,indigo,braid,.169,False)
  for h in [83.02,100.98,112.86]:
   X=x+10.44*j
   box(marble,X,349.687,h,2.579,2.271,.481)
   box(stepStone,X,349.657,h+.426,2.392,2.107,.276)
  for k in range(7):
   XX=x+j*5.754
   box(marble,XX,349.143,76.685+k*1.16,.091,.189,.947)
 # Along the circular terrace against the low chapels.
 for k in range(37):
  a=U(-.999,pi+.88)
  xx,yy=polar(x,398,U(53.814,55.248),a)
  attend(faith if k%3==0 else civilians,xx,yy,74.064,U(0,tau),n=4 if k%3==0 else 36)
 flush('The Seven • votive monuments and door lintels')
 civilians=[q for q in civilians if not (abs(q[0][0]-x)<6.31 and q[0][1]<283) and hypot(q[0][0]-x+1.68,q[0][1]-261.73)>8.589]
 grove('Sept • visitors',residents,civilians)
 grove('Sept • the Faith',acolytes,faith)
 grove('Sept • the watch',guardians,guards)
 log('Sept population',len(guards)+len(faith)+len(civilians))
if 'marblestair'not in env.get('EXCLUDE',''):sept_public()
def castle_life():
 seed(436)
 court=[];guards=[];clergy=[]
 def person(x,y,z,a,choice=0):
  if z==65. and hypot(x+101,y-18)<8.32:
   x,y=polar(-101.,18.,8.462,atan2(y-18,x+101))
  X,Y=precinct(x,y)
  if choice==1:attend(guards,X,Y,z+.024,pi-.176-a,n=4,low=1.031,high=1.096)
  elif choice==2:attend(clergy,X,Y,z+.025,pi-.176-a,n=4)
  else:attend(court,X,Y,z+.025,pi-.176-a)
 for pair in [(-206.66,17.51,48.51),(-145.2,18,65.),(-64.34,-1.762,83),(-149.8,18,62.73)]:
  X,Y,Z=pair
  if X==-149.8:continue
  for i in [-1,1]:
   person(X,Y+3.38*i,Z,-HALF,1)
 for x1,y1,z1,a1 in [(-124,18,65,-.7),(-123,22,65,2.642),(-133,23,65,1.766),(-98,28.65,65,3.02),(-107,17.5,65,1.742),(-90,20.,65,.39),
 (-95,31,65,-.521),(-124.36,16.422,65,HALF),(-118.,25,65,-HALF),(-79.3,22.664,65,HALF),(-86,6.164,65,-HALF),(-98,-11.614,65,.042),
 (-93,43.23,65,HALF),(-104.6,44.7,65,-HALF),(-108.1,-5.2,65,.78),(-69.4,31.6,65,1.633),(-72,33.5,65,1.371),(-73.5,15.25,65,2.64),
 (-174,32.287,48.51,0),(-169.2,44.181,48.51,.18),(-180,49.644,48.51,2.347),(-173.614,47.843,48.51,3.079),
 (-178,2.67,48.51,.615),(-196,9.415,48.51,1.436),(-207,23.51,48.51,3.44),(-192,11,48.51,-.688),
 (-31,59.71,83,.03),(-33.652,60.472,83,.32),(-28.46,-43.361,83,2.671),(-22.371,-45.61,83,.01),(27.13,-42.146,83,.343)]:
  person(x1,y1,z1,a1,1 if chance()<.25 else 0)
  if chance()<.61:person(x1+1.132,y1-.943,z1,a1+pi,0)
 for i in range(13):
  xx=U(-204,-192);yy=U(-33.1,-17.86)
  person(xx,yy,44.9,U(0,tau),1 if i<5 else 0)
 for x0,y0 in [(-108,68),(-115,65.527),(-106.,78.4),(-102,67.7)]:person(x0,y0,65.,U(0,tau),2)
 for x0,y0 in [(-126,-4.35),(-139.,32.64),(-93.69,16),(-78.294,28.17)]:
  person(x0,y0,65.,.436,1);person(x0+1.795,y0,65.,-.374,1)
 for i in [-1,1]:
  for u in [0,1]:
   s=i*1.08;ax=18+2.171*i
   person(83.776+u*6.8,-18.071-u*1.328+s,169.516,2.916 if i<0 else .3,1)
 # Groups on the esplanade and a watch at both ends of the grand stair.
 seed(610234)
 for i in [-1,1]:
  for x,y in [(-278.84,17.92+i*7.533),(-281.371,17.451+i*7.622),(-297.5,16.493+i*8.13),(-292.5,16.93+i*8.08),(-319.9,14.926+i*8.164)]:
   person(x,y,18.99,-HALF if x>-283 else (.07 if i==1 else 3.13),1)
  for x in [-230.078,-228.097]:
   person(x,18+3.527*i,44.136,-HALF,1)
  for q in [-322.4,-313.4,-298.8,-290.1,-286.48]:
   y=15.46+i*U(5.447,7.34)
   for j in range(R.randrange(1,4)):
    person(q+1.032*j,y+j*.21,18.968,U(.7,2.1) if j<1 else U(3.53,5.08))
 for k in range(4):
  j=4+k*7
  u=1 if k%3 else -1
  x=-277.61+(47.194/3-1.612)*(j+.37)/41
  z=18.979+(44.151-18.979)/3*(j+1)/41
  person(x,18.+u*3.371,z-.012,-HALF if k%3 else HALF,1 if k==1 else 0)
 for k in range(13):
  x=U(-324.16,-282.41);y=U(12.21,17.536)
  if hypot(x+304,y-16.36)<4.56:continue
  person(x,y,18.967,U(.861,2.367) if k%2 else U(-2.111,-.776))
 grove('Red Keep • the watch',guardians,guards)
 grove('Red Keep • the court',residents,court)
 grove('Red Keep • clerics',acolytes,clergy)
 log('Court population',len(court)+len(guards)+len(clergy))
if 'keep' not in env.get('EXCLUDE',''):castle_life()
def population():
 seed(125801)
 stage('07.2  •  Streets and courts',crew_group)
 terrainob=b.data.objects['Cape • city slopes • hinterland']
 g=terrainob.evaluated_get(b.context.evaluated_depsgraph_get())
 def floor_z(x,y):
  ok,p,n,idx=g.ray_cast((x,y,540),(0,0,-1))
  return p[2] if ok else height(x,y)
 spots=json.loads((D/'craft'/'positions.json').read_text())
 wayfarers=[];traders=[]
 for x,y,r,i in spots['foot']:
  Z=floor_z(x,y)
  attend(wayfarers,x,y,Z-.009,r,i,low=.881,high=1.091)
 grove('Avenues • pedestrians',residents,wayfarers)
 for a,name,meshes,l,h,offset in [
  ('stand','Textile stalls',canvasstalls,.94,1.087,-.007),('lamp','Wayside lamps',horse_lamp,.96,1.129,-.058),
  ('cart','Mercers and drapers',carts,.963,1.068,.03),('crates','Barrels, crates and ceramics',shipments,.781,1.25,.033),
  ('tree','Shade trees',pines+olives+cypresses,7.4,14.59,-.523),('scrub','Junipers',thickets,1.94,3.897,-.273),('store','Workshops',workshops,.948,1.096,-.037)]:
  coords=[]
  for x,y,r,i in spots[a]:
   Z=floor_z(x,y)
   k=U(l,h)
   coords.append(((x,y,Z+offset),(k,k,k),r,i))
   if a=='stand':
    for j in [-1,1]:
     u,v=shift(x,y,U(-1.26,1.26),.11 if j>0 else -2.196,r)
     attend(traders,u,v,floor_z(u,v)-.004,r+(pi if j<0 else 0)+U(-.23,.21))
  grove(name,meshes,coords)
 grove('Provisioners • trade',residents,traders)
 # Washing and scraps of coloured cloth span lanes above head height.
 for x,y,X,Y in spots['washing']:
  a=height(x,y)+U(4.138,6.511);d=height(X,Y)+U(4.147,6.821)
  clothesline((x,y,a),(X,Y,d),U(.36,.84),1 if chance()<.886 else 0)
 flush('Rope and linen • between the eaves')
 log('City population',len(wayfarers),len(traders))
if 'terrain' not in env.get('EXCLUDE','') and 'urban'not in env.get('EXCLUDE',''):population()
