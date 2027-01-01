seed(17442)
city=col('05  |  Districts inside the walls')
stage('05.1  •  Homes, shops and lodging houses',city)
plan=json.loads((D/'craft'/'plan.json').read_text())
def house_template(idx):
 a=11.;d=9.8;stories=[2,2,3,3,3,4,4,5,3,4,2,3][idx%12]
 h=stories*3.25+U(.32,.96);wallmat=pick(homes+[wall,homes[4],homes[0],oldplaster,oldplaster,limeplaster,limeplaster,darkplaster,ochrewash])
 roofmat=pick(roofs+[roofs[2],roofs[4],roofs[0],roofs[1],roofs[3],slate,terracotta,oldtile,oldtile,terracotta,salmon]);trim0=pick([trim,wallmat,trim,wall])
 wmat=pick(shutters+[timber,timber])
 mode=pick(['gable','gable','gable','hip','hip','hip','hip','cut','gable','cross'])
 roofH=d*U(.201,.379)
 box(mosswall,0,0,-4.35,a+.13,d+.13,5.11)
 box(wallmat,0,0,.69,a,d,h-.69)
 if idx%3:
  box(trim0,0,0,h-.454,a+.226,d+.251,.238)
  for i in [-1,1]:
   for j in [-1,1]:box(trim0,i*(a/2-.136),j*(d/2-.136),.13,.368,.368,h-.51)
 box(timber,0,0,h-.155,a+.653,d+.726,.198)
 cornerwood(a,d,h,stories,idx,trim0,wallmat)
 roofcourse(a,d,h,roofH,mode,roofmat,idx)
 if mode=='cross':
  eaves=rect(0,0,d+.782,a+.793,HALF)
  v=[(*p,h)for p in eaves]+[(*polar(0,0,j*(d*.5-.839),HALF),h+roofH)for j in [-1,1]]
  add(roofmat,v,[(3,2,1,0),(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)])
  box(claypot,0,0,h+roofH-.04,.218,d-1.68,.16,pi)
 elif mode=='gable':
  for side in [-1,1]:
   shape(wallmat,side*(a/2+.014),0,h-.155,[(-d*.5,0),(d*.5,0),(d*.5,.278),(0,roofH+.094),(-d*.5,.278)],HALF*side,.34)
   # The pitches have eaves, a dark under-board and a projecting lip of curved tile.
   fall=side*(d*.5+.44)
   ramp(paint,(0,fall),(0,0),h+.033,h+roofH+.04,a+.724,.139)
   ramp(roofmat,(0,fall),(0,0),h+.096,h+roofH+.088,a+.811,.102)
   if roofmat!=slate:eave_tiles(0,fall,h+.031,a+.801,0 if side<0 else pi,roofH/(d*.5+.44),idx)
   for k in [-1,1]:
    beam(paint,(k*(a/2+.083),fall,h-.044),(k*(a/2+.083),0,h+roofH-.041),.102,.088,5)
   box(timber,side*(a*.5+.032),0,h-.05,.136,d,.159)
  box(claypot,0,0,h+roofH-.06,a+.85,.24,.212)
 else:
  corner=d*.362 if mode=='hip' else d*.19
  hip(roofmat,0,0,h,a+.79,d+.88,roofH,0,corner)
  if roofmat!=slate and idx%3:
   for side in [-1,1]:
    eave_tiles(0,side*(d*.5+.432),h-.018,a+.684,0 if side<0 else pi,roofH/(d*.5+.44),idx)
  box(claypot,0,0,h+roofH-.04,a+.684-2*corner,.21,.176)
  for i in [-1,1]:
   for j in [-1,1]:beam(claypot,(i*(a/2+.365),j*(d/2+.447),h+.034),(i*(a/2+.37-corner),0,h+roofH+.05),.084,None,5)
 if chance()<.957:
  hearth(idx,U(-3.24,3.8),U(-1.82,2.8),h-.02,U(.69,1.36),roofH+U(.47,1.9),pick([wallmat,wall,cream]))
 if stories>=3 and chance()<.53:hearth(idx,-3.62,-1.3,h-.02,.81,roofH+.87,wallmat)
 if mode!='cross' and chance()<.714:
  for j in ([-2.57,2.57] if mode=='gable' and idx%2 else [0]):
   X=j;Y=-2.63;dormer=pick([wallmat,timber])
   box(dormer,X,Y+.56,h+.31,1.75,2.06,roofH*.61)
   panel(glass if idx%3 else kitchenlight,X,Y-.49,h+roofH*.44,1.15,roofH*.216)
   box(timber,X,Y-.553,h+roofH*.41,.089,.149,roofH*.226)
   box(paint,X,Y-.539,h+roofH*.423,1.369,.191,.102)
   for k in [-1,1]:
    box(wmat,X+.704*k,Y-.531,h+roofH*.438,.287,.182,roofH*.218)
   beam(ridges,(X,Y-.592,h+roofH*.61+1.021),(X,Y+1.63,h+roofH*.61+1.021),.088,None,5)
   zh=h+.31+roofH*.61
   shape(dormer,X,Y-.476,zh-.026,[(-.877,0),(.877,0),(0,.668)],0,2.048)
   for k in (-1,1):
    ramp(roofmat,(X+k*1.082,Y+.56),(X,Y+.56),zh+.027,zh+.676,2.31,.113)
    beam(paint,(X+k*1.062,Y-.542,zh-.041),(X,Y-.542,zh+.596),.067,None,5)
 rowN=pick([3,3,4]);kind=chance();rich=kind<.29
 for side,(A,C) in enumerate(closed(rect(0,0,a,d))):
  angle=along(A,C);length=span(A,C);n=rowN if side%2==0 else 2
  arched=(side==0 and idx%3==1)
  for j in range(n):
   X,Y=shift(*midway(A,C),((j+.5)/n-.5)*length,-.05,angle)
   def xy(u,off):return shift(X,Y,u,off,angle)
   for f in range(stories):
    Z=f*3.25+1.01
    if f==0 and side==0 and (j==0 or arched):
     w=1.67 if not arched else 2.08
     portal(wood,X,Y,-.33,w,3.386,angle,.17,.05)
     archivolt(trim0,*xy(0,-.086),-.16,w,3.21,angle,.168,.26,.05,7)
     box(timber,*xy(0,-.037),1.22,w,.097,.143,angle)
     box(mortar,*xy(0,-.29),-.694,w+.53,.78,.769,angle)
     for sign in [-1,1]:
      box(iron,*xy(w*.318*sign,-.056),.73,.587,.056,.092,angle)
      box(iron,*xy(w*.318*sign,-.056),1.918,.587,.056,.092,angle)
     if idx%3==2 and j==0:
      g,p1=xy(w*.87,-.314)
      box(timber,g,p1,2.308,.347,.378,.117,angle)
      cyl(firelamp,g,p1,2.426,.138,.382,7)
      lathe(copper,g,p1,[(2.786,.219),(2.897,.193),(3.042,.049)],7)
     continue
    if side==1 and f==0 and idx%4==0:continue
    if side%2 and chance()<.144:continue
    h0=(1.72 if f else 1.39);width=(1.146 if n==3 else .955)
    if rich and side==0 and f==stories-1:
     vents(X,Y,Z,angle,width,h0+.389,trim0)
    else:
     shutterglass(X,Y,Z,angle,width,h0,idx,side,f,j)
     if not side%2:
      box(trim0,X,Y,Z-.129,width+.345,.37,.171,angle)
      if chance()<.644:
       for sign in [-1,1]:
        closedblind=chance()<.179
        lateral=sign*width*(.231 if closedblind else .752)
        box(wmat,*xy(lateral,-.114),Z,width*.472,.107,h0,angle)
        if chance()<.47:
         for y0 in [.147,h0-.258]:
          box(timber,*xy(lateral,-.171),Z+y0,width*.434,.049,.069,angle)
   if arched and j%2==0:
    box(trim0,*xy(length/n*.482,0),0,.38,.574,3.55,angle)
  if side==0 and stories>2:
   if idx%4==1:balcony(0,-d/2,3.41,a*.715,timber,True)
   elif idx%7==2:balcony(-a*.243,-d/2,6.6,a*.412,trim,False)
   if idx%8==1 or idx%9==3:awning(0,-d/2,3.51,8.2,0,pick(awningcloth),1.51,False)
 if chance()<.42:
  for side in [-1,1]:
   for j in range(11):box(timber,-5+j,side*(d/2+.14),h-.36,.113,.54,.204)
 return flush('Merchant house %02d  •  %d storeys'%(idx,stories),True)
houses=[house_template(i)for i in range(96)]
lots_3d=[]
seed(380716)
def citybuild():
 rows=defaultdict(list)
 for x,y,a,d,t,j,ward in plan['lots']:
  z=height(x,y)
  if j==1:idx=pick([0,1,2,3,4,10,11])
  elif y<coast(x)+220:idx=pick([1,2,2,3,4,5,6,8,9,11])
  elif y>785:idx=pick([0,1,2,3,4,8,9,10])
  else:idx=R.randrange(12)
  idx+=R.randrange(8)*12
  zz=U(.943,1.104)
  ward=('The Hooks' if x>-300 else 'River Row') if y<214 else ('Visenya’s Hill' if x<-810 else 'Flea Bottom') if y<660 else ('Rhaenys’s Hill' if x>-890 else 'Gate quarter')
  # Concentrate higher multistory timber lodgings on the lower alleys.
  if ward=='Flea Bottom' and chance()<.411:idx=pick([4,13,26,39,65,52,78,91])
  if ward=='The Hooks' and chance()<.409:idx=pick([31,45,91,53,33,21,77])
  rows[ward].append(((x,y,z),(a/11,d/9.8,zz),t,idx))
  lots_3d.append((x,y,z,a,d,zz,t,idx,ward))
 for ward,values in rows.items():grove(ward,houses,values)
 log('Houses',sum(len(row)for row in rows.values()),'wards',len(rows))
 # Shade is clustered in the spaces between blocks.
 specimens=[];bushes=[]
 for x,y,a,d,r in plan['gardens']:
  z=height(x,y)-.18
  k=R.randrange(13);h=U(7.8,16.8);h=h*.86 if a<6 else h
  specimens.append(((x,y,z-.31),(h,h,h),U(0,tau),k))
  for i in range(3):
   X,Y=polar(x,y,U(.94,3.5),U(0,tau));b=U(1.3,3.45)
   bushes.append(((X,Y,height(X,Y)-.29*b),(b*1.54,b*1.38,b),U(0,tau),R.randrange(7)))
 grove('Orchards and walled gardens',pines+olives+cypresses,specimens)
 grove('Kitchen gardens',thickets,bushes)
citybuild()
stage('05.2  •  Defensive walls and the seven gates',city)
def timber_walk(x,y,z,r,l,d):
 def q(u,v):return shift(x,y,u,v,r)
 def p(u,v,H):return (*q(u,v),z+H)
 # Hoardings stand on double brackets let into the masonry.
 n=round(l/2.14)
 for i in range(n+1):
  u=l*(i/n-.5)
  box(wood,*q(u,-d/2+.22),z-.388,.313,d+.938,.397,r)
  beam(timber,p(u,.237,-3.614),p(u,-d+.018,-.25),.198,.187,5)
  box(wood,*q(u,-d+.157),z-.15,.262,.268,3.151,r)
  box(timber,*q(u,-d/2),z+2.753,.266,d+.643,.213,r)
  if i==n:continue
  for j in range(6):
   box(wood,*q(u+l/n*.5,-d+.073),z+.173*j+.112,l/n,.116,.158,r)
  beam(wood,p(u,-d+.216,.977),p(u+l/n,-d+.22,2.721),.081,None,5)
 for i in range(round(l/.372)):
  box(wood,*q(l*((i+.5)/round(l/.372)-.5),-d/2),z-.021,l/round(l/.372)-.017,d+.431,.167,r)
 box(timber,*q(0,-d+.14),z+1.141,l+.519,.261,.163,r)
 box(timber,*q(0,-d/2),z+2.891,l+.842,d+.618,.266,r)
 hip(salmon,*q(0,-d/2),z+3.12,l+1.25,d+1.002,1.67,r,.23)
def town_gate(P,t,H,i):
 x,y=P;z=height(x,y)-.19
 def xy(a,d):return shift(x,y,a,d,t)
 for j in [-1,1]:
  X,Y=xy(j*10,-2)
  watch(X,Y,min(z-8,0 if i<2 else z-6),6.77,H+10.73,wall,'batt',True,j==-1 and i%2==1,14)
  box(wall,*xy(j*5.45,0),z-7,3.7,9.81,H+11.91-z,t)
 segment_arch(wall,*xy(0,-4.86),z,7.25,10.628,t,9.72,.168)
 for sign in [-1,1]:
  for j in range(3):archivolt(trim,*xy(0,sign*(4.93+.185*j)),z,7.34+.83*j,9.91+.42*j,t,.391,.677,.168,14)
 box(wall,x,y,z+10.43,19.41,9.77,H-z-4.23,t)
 cornice(trim,x,y,H+5.97,19.6,9.77,t,.8);block_battlement(wall,x,y,H+6.76,19.97,10.2,t)
 for sign in [-1,1]:
  for j in range(5):vents(*xy(-4.21+j*2.105,sign*4.919),H+.14,t+(pi if sign==1 else 0),.93,2.59)
  box(trim,*xy(0,sign*4.97),H-1.21,12.6,.51,.51,t)
 for j in range(15):
  Z=z+6.04+abs(j-7)*.22
  box(iron,*xy((j-7)*.481,-2.36),Z,.11,.14,z+11.4-Z,t)
 for k in range(3):box(iron,*xy(0,-2.36),z+8.4+k*.93,7.21,.116,.127,t)
 for side in [-1,1]:
  # Long standards and mantlets over the approaches.
  hanging(*xy(side*9.925,-8.924),H+3.776,t,2.086,10.288,wine if i%2 else incense,braid,.171)
  for m in [-1,1]:
   angle=t+(pi if m==1 else 0)
   hanging(*xy(side*4.107,5.256*m),H+4.73,angle,1.48,5.437,incense,braid,.159)
 if i>=2 or i==0:timber_walk(*xy(0,-4.968),H-1.046,t,8.6,2.481)
 if i<2:
  keepwalk(xy(0,-33),xy(0,-4.2),2.95,z+.07,8.84,max(13,int((z-2.95)/.18)))
 else:
  for j in [-1,1]:
   X,Y=xy(j*8,-17);tree(X,Y,height(X,Y)-.21,12.4,'cypress')
def townwall():
 for chain,points in enumerate(plan['walls']):
  n=len(points)
  for j,(A,C) in enumerate(zip(points,points[1:])):
   a=along(A,C);z1=height(*A);z2=height(*C);L=span(A,C)
   tall=max(z1,z2)+13.77
   if chain==0:tall=max(tall,24.7)
   if j==0 and chain==1:tall=82.76
   if j==n-2 and chain==0:tall=39
   start=midway(A,C,6.25/L) if A in plan['gates'] else A
   end=midway(C,A,6.25/L) if C in plan['gates'] else C
   curtain(start,end,min(z1,z2)-10.11,tall,wall,4.64,chain==0,True)
   if L>29.61:
    sal=min(z1,z2)+.392*(tall-min(z1,z2))
    wallstrip(trim,start,end,sal,4.896,.328)
    wallstrip(mortar,start,end,sal-.387,4.823,.291)
    # Splayed base gives the wall a heavier silhouette toward the shore.
    if chain==0 or j%2==0:
     x0,y0=midway(start,end)
     slab(mosswall,rect(x0,y0,span(start,end),6.958,a),min(z1,z2)-8.61,9.981,rect(x0,y0,span(start,end),4.86,a))
    if (chain==0 and j%7==1 and j<26) or (chain==1 and j%11==6 and j>4):
     if min(dist(midway(A,C),G) for G in plan['gates'])>19:
      timber_walk(*shift(*midway(A,C),0,-2.285,a),tall-4.056,a,12.489,3.041)
    elif j%4==1:
     X,Y=shift(*midway(start,end),0,-2.359,a)
     hanging(X,Y,tall-.929,a,1.837,8.548,wine,braid,.187)
   # Gate arches cut into the approach, and the flanking merlons double as a protected walkway.
   if A in plan['gates']:
    town_gate(A,a,tall,plan['gates'].index(A))
   elif j!=0:
    if j%5==2:
     box(wall,*A,z1-9,11.42,12,tall+15-z1,a)
     cornice(trim,*A,tall+5.74,11.42,12,a,.81)
     block_battlement(wall,*A,tall+6.49,11.44,12,a,False)
     for k in [-2.4,0,2.4]:vents(*shift(*A,k,-6.06,a),tall+.46,a,1.16,3.57)
     if chain==0:banner(*A,tall+12.1,4.35,1.87,2.89)
    else:
     watch(*A,z1-7.4,U(5.1,7.6),max(tall,z1+19.6)+U(1.72,4.28),wall,'batt' if j%3 else 'slate',chain==0,j%9==0,14)
   for k in range(1,max(1,round(L/13.8))):
    u=k/max(1,round(L/13.8));P=midway(A,C,u)
    if j==0 and chain==1:continue
    if min(dist(P,G) for G in plan['gates'])<15:continue
    box(wall,*shift(*P,0,-2.33,a),min(z1,z2)-4,1.83,2.934,tall-min(z1,z2)-.32,a)
    box(trim,*shift(*P,0,-2.33,a),tall-4.39,2,3.12,.39,a)
    # Buttress flares out in stages. Each has a short strip of worn coping.
    Q=shift(*P,0,-2.388,a)
    slab(mortar,rect(*Q,2.746,5.836,a),min(z1,z2)-6.,10.44,rect(*Q,1.92,3.318,a))
    box(trim,*Q,min(z1,z2)+4.387,2.085,3.511,.376,a)
    for sign in [-1,1]:
     X,Y=shift(*P,sign*1.741,-2.346,a)
     box(black,X,Y,tall-5.43,.211,.172,1.267,a)
  flush('Sea wall and harbor gates' if chain==0 else 'Riding walls, northern gates and watchtowers')
townwall()
stage('05.3  •  Squares and neighborhood landmarks',city)
def guildhall(x,y,r,z,R0=11.,H=31):
 # Square campanile rising from a portico.
 box(cream,x,y,z-4,R0,R0,H+4,r)
 for k in [6.4,H-12.67,H-9.62,H-.89]:
  cornice(trim,x,y,z+k,R0,R0,r,.53)
 for A,C in closed(rect(x,y,R0+.091,R0+.091,r)):
  a=along(A,C);xx,yy=midway(A,C)
  for u in [-1,0,1]:
   XX,YY=polar(xx,yy,u*R0*.253,a)
   vents(XX,YY,z+H-8.33,a,R0*.162,5.57,trim)
   column(trim,*shift(XX,YY,-R0*.124,-.146,a),z+H-9.08,7.73,.212)
  for k in range(max(1,int((H-17)/5))):
   Z=z+2.37+k*5.221;vents(xx,yy,Z,a,1.1,2.51)
 cyl(marble,x,y,z+H,R0*.536,2.47,8)
 dome(x,y,z+H+2.34,R0*.558,R0*.72,12,8,pick([roofs[1],slate,copper]))
def chapel(x,y,z,r):
 rad=10.66
 cyl(septwhite,x,y,z-4,rad,17.78,12,r+pi/12)
 for k in [1.14,9.51,12.47,13.67]:cyl(marble,x,y,z+k,rad+.513,.39,12,r+pi/12)
 for i in range(12):
  t=tau*i/12+r;angle=t+HALF
  vents(*polar(x,y,rad*.97,t),z+3.59,angle,1.94,5.48)
  column(trim,*polar(x,y,rad,t+pi/12),z,13.38,.47)
 dome(x,y,z+14.1,rad+.33,7.93,12,12,pick([slate,copper,leadblue]))
 keepwing(*shift(x,y,0,-11.36,r),z,11,9,8.43,cream,roofs[4],r,1)
def commons():
 for i,(x,y,gap) in enumerate(plan['landmarks']):
  t=U(-.5,.5);Z=height(x,y);typ=i%6
  if typ==0 or typ==3:
   a=pick([-1,1])
   keepwing(x,y,Z-.48,28.4,14.77,14.51,pick([cream,wall,homes[1]]),pick([roofs[2],roofs[4],slate]),t,3)
   guildhall(*shift(x,y,-10.4,a*7.2,t),t,Z,U(7.64,11.08),U(28.25,41.1))
   for k in range(5):
    X,Y=shift(x,y,(k-2)*5.12,-10.42,t)
    column(trim,X,Y,Z-1.8,10.68,.557)
    if k<4:
     segment_arch(cream,*shift(X,Y,2.56,-.46,t),Z,5.21,8.82,t,1.02,.05)
   box(wall,*shift(x,y,0,-8.27,t),Z+8.78,24,5.53,1.01,t)
  elif typ==1:chapel(x,y,Z,t)
  elif typ==2:
   fountain(x,y,Z,5.4)
   for side in [-1,1]:
    for k in range(6):
     X,Y=shift(x,y,(k-2.5)*5.93,side*11.1,t)
     kiosk(X,Y,height(X,Y),4.68,t+(pi if side<0 else 0),pick([blue,linen,flag,ochre]),False)
  elif typ==4:
   watch(x,y,Z-4.4,8.26,Z+29.71,pick([redstone,wall]),'batt',True,True)
   keepwing(*shift(x,y,-6.8,0,t),Z-.29,14.1,16.04,14.57,wall,roofs[2],t,2)
  else:
   keepwing(x,y,Z-1,30,17.24,12.3,wall,roofs[0],t)
   for j in range(2):
    for k in range(3):
     X,Y=shift(x,y,-9+9*k,(-1)**j*12,t)
     kiosk(X,Y,height(X,Y),5.8,t+pi*j,pick(awningcloth),False)
  for k in range(7):
   X,Y=polar(x,y,gap*U(.76,.92),U(0,tau))
   tree(X,Y,height(X,Y)-.27,U(7.82,15.51),pick(['cypress','pine','oak']))
commons()
flush('Guildhalls, bell towers, small septs and trading squares')
def processional():
 x,y=SEPT
 for i in range(64):
  t=tau*i/64;r=t+HALF
  if sin(t)<-.83:continue
  X,Y=polar(x,y,60.17,t)
  portal(mosswall,X,Y,59.76,4.25,10.94,r,.7,.044)
  archivolt(trim,*shift(X,Y,0,-.126,r),59.76,4.25,10.94,r,.34,.53,.044)
  X1,Y1=polar(x,y,59.61,t+pi/64);box(wall,X1,Y1,48,1.54,2.59,24.41,r+pi/64)
  P=polar(x,y,59.55,t);Q=polar(x,y,59.55,t+tau/64)
  rail(P,Q,74,n=.91)
  if i%3==0:tree(*polar(x,y,56.81,t),74,U(8.16,11.38))
  if i%2==0:tree(*polar(x,y,65.4,t),height(*polar(x,y,65.4,t))-.23,U(8,14),'oak')
 for k in [71.62,73.63]:cyl(trim,x,y,k,60.74,.44,70)
processional()
flush('The marble plaza and sept arcade')
