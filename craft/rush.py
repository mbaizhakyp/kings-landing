# The opposite shore and low wooded hills under the western horizon.
if 'terrain' not in env.get('EXCLUDE','').split(','):
 stage('01.2  •  Blackwater Rush and the outer bay',col('01  |  Blackwater and the Crownlands'))
 def kingswood():
  seed(81743)
  X=np.r_[np.linspace(-14500,-4730,101,endpoint=False),np.linspace(-4730,-1174,273,endpoint=False),np.linspace(-1174,1690,131)].tolist()
  Y=np.r_[np.linspace(-11900,-4010,105,endpoint=False),np.linspace(-4010,-2110,82,endpoint=False),np.linspace(-2110,-632,218)].tolist()
  def bank(x):
   return (-1431-3530*smooth(-2643,1729,x)+336*exp(-((x+2038)/606)**2)+255*sin(x/531.-1.34)+82*sin(x/141)+42*cos(x/66))
  vs=[];idx=[];plants=[];outliers=[]
  for y in Y:
   for x in X:
    sea=bank(x)-y
    if sea<-100:vs.append((x,y,-50));idx.append(0);continue
    a=fnoise(x*.00287,y*.00287,3,4)
    g=fnoise(x*.0127,y*.0122,6,5)
    d=sea+g*56+21*a
    field=(28+101*gaussian(x,y,-2571,-1693,573,904)+88*gaussian(x,y,-4653,-1724,1214,640)+132*gaussian(x,y,-1931,-4697,1366,977)+
      168*gaussian(x,y,-4178,-4266,1919,600)+171*gaussian(x,y,-6903,-6820,2653,2352))
    h=field*(1+.267*a)+11*g+8*a+smooth(170,2540,sea)*(88+43*sin(x/860-y/490)+34*a)
    w=min(h,.94*d)
    z=w if d<0 else max(w,3+g*4+4*a)
    z*=.931-.32*smooth(-2175,-1323,x)
    z-=smooth(-1844,-294,x+101*fnoise(x*.0011,y*.0011,6,3))*(83+smooth(70,1540,sea)*193.)
    vs.append((x+g*4.5,y+5*a,max(-56,z)));idx.append(1 if d<h*.93 else 0)
    if z>5 and d>5 and x>-4500 and abs(y)<3330 and chance()<.613 and g>-1.21:
     for j in range(3):
      xx=x+U(-6,6);yy=y+U(-5,5)
      height=U(8.6,17.4);a0=height*U(1.1,1.82)
      if chance()<.078:outliers.append(((xx,yy,z-height*.32),(a0,a0,height*1.19),U(0,tau),R.randrange(9)))
      else:plants.append(((xx,yy,z-height*.38),(a0,a0,height),U(0,tau),R.randrange(9)))
  faces=gridfaces(len(X),len(Y))
  me=finish_mesh(vs,faces,'Kingswood • south bank',[wild,rock],[idx[p[0]]for p in faces],True);object_for(me,me.name)
  grove('Kingswood canopy',valley,plants)
  grove('Kingswood • umbrella pines',pines+olives,outliers)
  log('Kingswood trees',len(plants)+len(outliers))
 kingswood()
 def islet(name,x,y,z,a,d,rotation):
  N=93;M=36;v=[];f=[];idx=[]
  rx=U(2,13);ry=U(-7,0)
  for j in range(M):
   u=j/(M-1)
   for i in range(N):
    t=i*tau/N
    radius=(1-u**1.31)**.74
    co=radius*cos(t);si=radius*sin(t)
    b0=fnoise(4*co+rx,4*si+ry,2.2*u,5)
    h0=fnoise(1.64*co+rx,1.71*si+ry,1.2*u,4)
    X,Y=shift(x,y,(co*(1+.19*h0)+u*.15)*a,(si*(1+.31*h0)+.2*u)*d,rotation)
    Z=-5+u*z*(1+.184*h0)+z*(.092*b0+.14*h0*radius)
    v.append((X,Y,Z));q=i+N*j;r=(i+1)%N+N*j
    if j:f.append((q-N,r-N,r,q));idx.append(int(Z<(z*.38+5*b0)))
  me=finish_mesh(v,f,name,[wild,rock],idx,True);object_for(me,me.name)
 for entry in [('Blackwater • eastern isle',3075,-1780,61,269,157,-.53),('The Skerries • north',3567,-1479,36,166,121,-.79),('The Skerries • south',1250,-3159,57,213,119,.45),('Foam Rock',2256,419,36,131,76,-.13),('East Rock',2412,611,19,67,49,-.512)]:
  islet(*entry)
