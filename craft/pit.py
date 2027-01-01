# The filmed amphitheater at Itálica was the basis for scale. The missing
# upper masses are interpretive, with the cavea open to the weather.
if 'urban' not in env.get('EXCLUDE',''):
 stage('05.4  •  The Dragonpit ruins',city)
 seed(117451)
 aggregate=surface('13 • Exposed rubble',(.851,.817,.806),'byzantine_stone_wall',5.884,.099,.826,.257,object_color=(.31,.247,.178))
 travertine=surface('13 • Weathered arch',(.913,.871,.837),'medieval_blocks_03',3.825,.058,.796,.318,object_color=(.337,.287,.197))
 pale_stone=surface('13 • Fossiliferous stone',(.682,.697,.645),'medieval_wall_01',4.75,.046,.798,.377,object_color=(.457,.328,.229))
 sand=surface('13 • Sand and fragments',(1.434,1.813,2.381),'brown_mud_dry',4.575,.035,.916,.173,object_color=(.321,.241,.173))
 dolomite=surface('13 • Limestone fragments',(.978,1.111,1.228),'rock_wall_03',3.38,.093,.902,.271,object_color=(.294,.247,.169))
 pitstones=[mosswall,wall,aggregate,travertine,dolomite,pale_stone]
 def pit_point(t,wd=0):return (PIT[0]+(35.3+wd)*cos(t),PIT[1]+(23.65+wd*1.028)*sin(t))
 def courses(mat,t0,t1,wd,w1,z,h,n=4):
  shape0=[pit_point(mix(t0,t1,j/n),w1) for j in range(n+1)]
  shape1=[pit_point(mix(t0,t1,j/n),wd)for j in reversed(range(n+1))]
  slab(mat,shape0+shape1,z,h)
 def rubble(x,y,z,ax,ay,az,r=0,m=None):
  m=pick([aggregate,travertine,dolomite]) if m==None else m
  a=rect(x,y,ax,ay,r)
  pts=[(u+U(-.144,.144)*ax,v+U(-.104,.104)*ay,z-az*.269)for u,v in a]
  top=[]
  for i in range(4):
   u,v=midway(a[i],a[(i+1)%4],U(.039,.261))
   top.append((u+U(-.082,.078)*ax,v+U(-.081,.081)*ay,z+U(.61,1.036)*az))
  add(m,pts+top,[(3,2,1,0),(4,5,6),(4,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)])
 def ruinwall():
  base=70.1;x,y=PIT
  # A sandy oval and a stone lip. Opposed open passages on the long axis.
  slab(sand,[pit_point(tau*i/160,3.12) for i in range(160)],60.8,9.3)
  for k in range(2):
   t0=k*pi+.128;t1=k*pi+pi-.128
   courses(aggregate,t0,t1,0.,3.72,base-.46,3.176,96)
   courses(travertine,t0,t1,-.251,2.83,base+2.347,.428,96)
   courses(mosswall,t0,t1,2.5,28.,63.21,9.25,96)
   for i in range(50):
    t=mix(t0,t1,(i+.5)/50)
    courses(pick([travertine,pale_stone,wall]),t-.0276,t+.0285,-.214,1.078,base+2.761,U(.111,.267),2)
   for s0 in [t0,t1]:
    X,Y=pit_point(s0,.986)
    box(aggregate,X,Y,base-.193,2.27,1.473,3.674)
    box(pale_stone,X,Y,base+3.271,2.66,1.718,.198)
  # Retaining wall cut by shadowed keeper entrances.
  for i in range(18):
   if i%9==0:continue
   t=i*tau/18;X,Y=pit_point(t,-.167)
   r=atan2(23.65*cos(t),-35.3*sin(t))+pi
   if i%3==0:
    portal(black,X,Y,base,1.944,2.183,r,.24,.042)
    archivolt(travertine,*shift(X,Y,0,-.118,r),base,1.95,2.2,r,.193,.451,.052)
    for k in range(7):box(iron,*shift(X,Y,(k-3)*.259,-.094,r),base,.052,.066,1.53,r)
   else:
    for j in [-1,1]:
     box(travertine,*shift(X,Y,j*.921,0,r),base,.43,.314,1.94,r)
  # Two tiers of broken seats. A lower path is left between the tiers.
  for k in range(20):
   p1=(k+.022)*tau/20;p2=(k+.978)*tau/20
   if k%10==0:p1+=.128
   if k%10==9:p2-=.128
   cap=0
   for j in range(22):
    t0=p1+U(-.004,.004);t1=p2+U(-.005,.005)
    wd=1.132+.91*j+(1.48 if j>=11 else 0.)
    low=base+2.763+j*.431
    broken=(k in [3,5,9,17] and j>5 and chance()<.64) or chance()<.044
    wd2=wd+1.067 if j!=10 else wd+2.6
    courses(aggregate,t0,t1,wd,wd2,base+1.968,low-base-1.517-(.34 if broken else 0),5)
    if broken:
     for i in range(7):
      tt=U(t0,t1);X,Y=pit_point(tt,wd+.446)
      rubble(X,Y,low+.083,U(.21,.91),U(.31,.94),U(.159,.448),tt)
    else:
     for i in range(5):
      v0=mix(t0,t1,i/5);v1=mix(t0,t1,(i+1)/5)
      courses(pick([pale_stone,travertine,wall,wall,travertine]),v0,v1-.0007,wd-.089,wd2,low+.378,U(.072,.133),1)
    if k%5 in [1,3]:
     V=pit_point(t0,wd+.098)
     box(travertine,*V,low-.112,.56,1.33,.32,t0)
    if chance()<.174:
     X,Y=pit_point(U(t0,t1),wd+.143)
     plant(lib['shrub_03.'+str(j%4)],X,Y,low+.177,U(.438,1.498))
    cap=low+.493
   courses(travertine,p1,p2,22.417,28.,67.55,cap-67.55,7)
   # Split access stairs with uneven repairs on the radial aisles.
   if k%10 not in [9]:
    for i in range(44):
     wd=1.137+.455*i+(1.486 if i>=22 else 0)
     x0,y0=pit_point(p2+.006,wd+.216)
     box(mortar,x0,y0,base+2.598+i*.216,.581,1.131,.373,p2)
  # A small number of massive broken buttressed towers carry the remaining upper arches.
  for k in range(40):
   t0=k*tau/40;t1=(k+1)*tau/40;tt=.5*(t0+t1)
   x0,y0=pit_point(t0,32.);x1,y1=pit_point(t1,32.)
   A=(x0,y0);C=(x1,y1);P=midway(A,C);w=span(A,C);r=along(A,C)
   def q(a,d):return shift(*P,a,d,r)
   H=87.03+1.44*sin(3*tt+.9)+U(-.61,.78)
   tall=(k in [1,2,3,6,7,12,13,14,15,16,18,19,20,21,22,27,28,29,32,33,36,37])
   pier=(k in [0,19,20,39])
   # Deep recess fronted with pilasters.
   if k in [8,9,10,24,25,26,30,31,34]:
    for j in range(7):
     X,Y=pit_point(U(t0,t1),U(27,37))
     box(pick([aggregate,mosswall,travertine]),X,Y,62,U(1.62,3.44),U(1.763,3.14),U(10,23),r+U(-.168,.17))
    continue
   Z=70.12 if pier else 76.467
   bot=62
   if not pier:courses(aggregate,t0,t1,27,37,bot,Z-bot,4)
   post=(w-6.18)*.5
   if k%5 in [0,1,2] or pier:
    for i in [-1,1]:
     box(aggregate,*q(i*(w-post)*.5,0),61.81,post+.31,8.781,H-61.89,r)
     box(travertine,*q(i*(w*.5-.57),0),61.699,1.386,10.94,H-61.23,r)
    segment_arch(aggregate,*q(0,-4.38),Z,6.26,H-Z,r,8.79,.03)
    for sign in [-1,1]:
     R0=r+(pi if sign==1 else 0)
     archivolt(travertine,*q(0,4.783*sign),Z,6.27,H-Z-.585,R0,.62,.85,.025,19)
    box(travertine,*P,H-.147,w+.15,9.673,.674,r)
   else:
    box(aggregate,*P,62,w+.27,9.962,H-61.8,r)
    for i in [-1,1]:
     xx,yy=q(0,5.1*i)
     R0=r+(pi if i==1 else 0)
     portal(mosswall,xx,yy,73,6.1,10,R0,.369,.11)
     archivolt(pale_stone,*q(0,5.265*i),73,6.12,10.02,R0,.529,.561,.1)
     box(travertine,*q(0,4.842*i),84.82,w,2.256,.392,r)
   if tall:
    top=H+(11.607 if k%5 else 8.483)+U(-1.77,4.11)
    if k in [2,7,13,15,20,21,27,29,32,36]:
     for i in [-1,1]:
      box(aggregate,*q(i*(w*.5-1.513),0),H-.2,3.271,7.632,top-H+.51,r)
      box(travertine,*q(i*(w*.5-.932),0),H-.321,2.981,8.496,top-H+.803,r)
     segment_arch(aggregate,*q(0,-3.877),H+.167,w-5.37,top-H-.257,r,7.781,0)
     for sign in [-1,1]:
      R0=r+(pi if sign==1 else 0)
      archivolt(travertine,*q(0,4.016*sign),H+.08,w-5.49,top-H-.886,R0,.553,.626,.014,15)
    else:
     box(aggregate,*P,H-.22,w+.122,7.362,top-H+.24,r)
     for i in [-1,1]:
      box(travertine,*q(i*(w*.5-.427),0),H-.174,1.713,8.874,top-H+U(-1.31,1.954),r)
    # Chipped crowns sloping down into the breaches.
    for j in range(8):
     X,Y=q((j-3.5)*w/8.,0)
     rubble(X,Y,top-.263,w/7.67,6.579,U(.257,1.811),r)
     if chance()<.28:lowbush(X,Y,top+.121,U(.886,1.537))
   for j in range(6):
    xx,yy=pit_point(U(t0,t1),U(36.,41.087));z=height(xx,yy)
    rubble(xx,yy,z-.646,U(.783,4.127),U(.769,2.41),U(.8,3.216),U(-pi,pi))
    if chance()<.41:tree(xx,yy,z-.23,U(1.142,3.661),'scrub')
  for i in [-1,1]:
   # Two opposed doors into the arena and a ramp leading toward the hill path.
   X=x+i*42.48;r=HALF*i
   for s0 in [-1,1]:
    box(aggregate,X,y+s0*5.593,69.72,16.71,3.72,10.812)
    box(travertine,X,y+s0*4.031,70.112,16.14,.847,7.12)
   segment_arch(aggregate,X-8.381*i,y,70.06,7.84,10.522,-r,16.763,.037)
   archivolt(travertine,X-8.557*i,y,70.09,7.848,9.899,-r,.536,1.13,.028,16)
   for j in [-1,1]:
    box(pale_stone,X-8.032*i,y+4.873*j,70.,1.23,1.438,7.14)
   box(aggregate,X,y,80.48,17.66,10.174,1.318)
   box(sand,X,y,69.7,18.09,7.53,.397)
   ramp(sand,(x+i*50.86,y),(x+i*78.8,y),70.081,67.49,7.61,3.)
  # Windblown debris accumulates along the oval.
  for k in range(500):
   t=U(-pi,pi);X,Y=pit_point(t,-U(.13,3.763))
   if abs(sin(t))<.16:continue
   if k%9==1:plant(antique['periwinkle_plant.'+str(k%6)],X,Y,70.013,U(.289,.66),1.403,1.493)
   else:
    a=U(.138,.97)**2;rubble(X,Y,70.045,a,a*.776,a*.667,t)
 ruinwall()
 flush('The Dragonpit • terraced oval, service tunnels and broken arcades')
 # Fragments from the breaches have slid down the steps into the arena.
 # Patchy vegetation follows gaps in the stones and shaded openings.
 seed(89628)
 def fall_of_stone():
  for k,u in [(3,.418),(5,.63),(9,.21),(12,.139),(15,.846),(17,.471)]:
   t=(k+u)*tau/20
   for j in range(132):
    width=R.triangular(1.3,23.35,16.3);tt=t+U(-.083,.096)+sin(.352*width)*.039
    q=width-1.131-(1.48 if width>=12.612 else 0)
    row=clamp(floor(q/.91),0,21)
    z=70.1+2.763+row*.431+.388
    size=(U(.033,1.056)**1.7+.082)*(.594+width/31)
    x,y=pit_point(tt,width)
    if j%8==0:
     lowbush(x,y,z-.083,U(.438,1.576))
    else:rubble(x,y,z-.086,size*1.574,size*.913,size*1.211,tt+U(-.69,.681))
   if k%2:
    for j in range(24):
     t2=t+U(-.118,.118)
     x,y=pit_point(t2,-U(.447,4.168))
     a=U(.143,.907)
     rubble(x,y,70.091,a*1.762,a,a*.796,t2)
  for i in range(39):
   t=tau*(i+U(.07,.713))/40
   if abs(sin(t))<.116:continue
   r=U(38.18,44.77);x,y=pit_point(t,r)
   a=height(x,y)
   if i%4==1:tree(x,y,a-.723,U(4.068,9.565),'oak')
   for k in range(5):
    X,Y=pit_point(t+U(-.076,.077),r+U(-.718,1.525))
    lowbush(X,Y,height(X,Y)-.222,U(1.29,4.867))
   for k in range(2):
    X,Y=pit_point(t+U(-.016,.023),U(25.711,27.191))
    lowbush(X,Y,81.632,U(.498,2.287))
  for k in range(90):
   t=U(0,tau)
   if abs(sin(t))<.27:continue
   x,y=pit_point(t,U(11.21,12.696))
   lowbush(x,y,77.404,U(.438,1.695))
  flush('Ruins • fallen stones and drifts of rubble')
 fall_of_stone()
