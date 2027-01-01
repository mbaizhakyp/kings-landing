def elliptical(m,forms,n=16,pleats=0,waves=0.,initial=0.,turn=0.,top=True,hem=0.):
 # forms consist of (height, radius x, radius y, x, y, gathering scale).
 v=[];f=[]
 if n==32 and pleats==11:
  # Extra fold stations ease the transition between shoulder, belt and skirt.
  n=72
  out=[]
  for a,b0 in zip(forms,forms[1:]):
   out.append(a)
   for j in [.25,.5,.75]:
    out.append(midway(a,b0,j))
  forms=out+[forms[-1]]
 for k,row in enumerate(forms):
  z,a,d,x,y=row[:5]
  A=row[5] if len(row)>5 else 1
  for i in range(n):
   u=initial+tau*i/n
   p=pleats*u+z*.656+initial
   l=1+waves*A*(.67*sin(p)+.33*cos(p*2.931+1.12))
   if n==72:
    blue=sin(u*3.8+6.3*z+.6)+.41*cos(u*11.88-z*6.921)
    shearing=.073*sin(23.*z+3*u+blue)
    center=smooth(.873,1.046,z)*smooth(1.4,1.,z)
    l+=.042*center*sin(z*104+blue*3.+3*u)+.023*sin(u*19-6*z+shearing)*A+.020*cos(u*31+z*4)*A+.014*cos(u*9-z*24+1.21)
   X,Y=shift(x,y,a*l*cos(u),d*l*sin(u),turn)
   h=z+(.026*sin(u*2+.865)+.046*cos(u+.628))*hem*(1-k/(len(forms)-1))**4
   v.append((X,Y,h))
   j=k*n+i;t=k*n+(i+1)%n
   if k:f.append((j-n,t-n,t,j))
 if top:f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
 add(m,v,f)
def soft_joint(m,A,C,profile,N=10):
 dr=Vector(C)-Vector(A)
 a=dr.orthogonal().normalized();p=dr.normalized().cross(a)
 v=[];f=[]
 tunic=N==12 and len(profile)>=5
 if tunic:
  N=23;vals=[]
  for a0,a1 in zip(profile,profile[1:]):
   vals+=[a0,midway(a0,a1,.33),midway(a0,a1,.66)]
  profile=vals+[profile[-1]]
 for j,(u,rad) in enumerate(profile):
  for k in range(N):
   t=tau*k/N
   h=(.0048*sin(5*t+u*5)+.0052*cos(u*18.54+3.14*sin(t)+.86)+.0035*sin(7*t-25.1*u)) if tunic else 0.
   v.append(tuple(Vector(A)+dr*u+(a*cos(t)+p*sin(t))*(rad+h)))
   i=j*N+k;g=j*N+(k+1)%N
   if j:f.append((i-N,g-N,g,i))
 f+=[tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))]
 add(m,v,f)
def portrait(variant,cloth,skin,hair,headwear,guard,robe,cleric,stone,hooded,adult):
 turn=U(-.451,.41) if not stone else U(-.154,.131)
 def p(u,d):return shift(0,-.048,u,d,turn)
 def pt(u,d,h):return (*p(u,d),h)
 faces(turn,pt,skin,hair,variant,robe,guard)
 if not guard:locks(pt,turn,hair,variant,robe,hooded)
 if (not guard or stone) and not hooded and not cleric:
  # Hair projects beyond the forehead and over the nape.
  ellipsoid(hair,*pt(.004,.025,1.651),.089,.113,.094,20,13,.035,turn)
  ellipsoid(hair,*pt(0,.072,1.576),.076,.063,.098,18,11,.057,turn)
  if robe and variant%4:
   ellipsoid(hair,*pt(.002,.132,1.565),.058,.063,.061,10,6,.057,turn)
  if adult and variant%3 in [0,2] and not robe and not guard:
   elliptical(hair,[(1.448,.031,.052,*p(0,-.066)),(1.482,.063,.074,*p(0,-.045)),(1.52,.078,.078,*p(0,-.022)),(1.549,.074,.072,*p(0,-.011))],n=16,turn=turn)
   state=R.getstate()
   for s0 in range(42):
    t=pi*(s0+U(.11,.868))/42
    x=.073*cos(t);y=-.012-.079*sin(t)
    z1=1.532-.006*sin(t)+.025*abs(cos(t))
    z2=1.466-.031*sin(t)+U(-.008,.009)
    pts=[pt(x*(1-.368*g)+.003*sin(4*g+2*s0),y*(1+.24*sin(g*pi))-.016*g,mix(z1,z2,g)) for g in (0,.248,.49,.74,1)]
    line(hair,pts,[.006,.0058,.004,.0027,.00086],n=5)
   R.setstate(state)
   for i in range(11):
    t=pi*(i+.3)/11;d=-sin(t)
    X,Y=p(.064*cos(t),.001+d*.078)
    L=(.051+.024*sin(t))*(1.26 if variant%2 else .83)
    ellipsoid(hair,X,Y,1.498,.017,.021,L*.621,7,5,.073,turn)
   for s0 in [-1,1]:
    beam(hair,pt(0,-.099,1.538),pt(.029*s0,-.094,1.527),.0081,.011,6)
 if guard:
  # Cheek guards, ridge and band.
  elliptical(mail,[(1.608,.097,.127,*p(0,0)),(1.641,.099,.123,*p(0,0)),(1.714,.089,.101,*p(0,0)),(1.748,.05,.066,*p(0,.003)),(1.761,.011,.026,*p(0,.006))],n=18,turn=turn)
  elliptical(brass,[(1.607,.101,.132,*p(0,0)),(1.621,.103,.131,*p(0,0)),(1.636,.097,.127,*p(0,0))],n=18,turn=turn)
  for side in [-1,1]:
   t=turn+side*1.418
   shape(mail,*pt(side*.083,-.013,1.482),[(-.044,.131),(-.046,.045),(.014,0),(.059,.113),(.052,.141)],t,.023)
  cable(brass,[pt(0,-.124*cos(t),1.633+.128*sin(t))for t in [pi*i/9 for i in range(10)]],.008,6)
 elif hooded or cleric:
  ellipsoid(headwear,*pt(.003,.023,1.661),.118,.147,.115,17,12,.008,turn)
  cloth_drape(headwear,True)
 elif robe:
  if variant%3==0:
   ellipsoid(headwear,*pt(0,.029,1.662),.112,.124,.086,12,8,.071,turn)
   elliptical(headwear,[(1.625,.099,.11,*p(0,.012)),(1.645,.108,.126,*p(0,.014)),(1.665,.107,.121,*p(0,.015))],16,6,.047,turn,turn)
 elif variant%5==1:
  lathe(hessian,*p(0,0),[(1.623,.203),(1.647,.198),(1.652,.104),(1.713,.099),(1.736,.084)],19,.041)
  cyl(belt,*p(0,0),1.669,.107,.017,22)
  for w0 in [.659,.692,.727]:
   cyl(leather,*p(0,0),1+w0,.104-(w0-.659)*.218,.0038,28)
 elif variant%4:
  elliptical(headwear,[(1.62,.099,.113,*p(0,.014)),(1.628,.106,.121,*p(0,.011)),(1.659,.108,.124,*p(0,.009)),(1.693,.119,.137,*p(.008,.012)),(1.751,.086,.092,*p(.036,.029)),(1.76,.026,.028,*p(.043,.023))],n=18,pleats=8,waves=.051,turn=turn)
def basket(x,y,z,rad,m,flower=False):
 # Bottom at hand height minus a forearm.
 lathe(m,x,y,[(z,.79*rad),(z+.028,.821*rad),(z+rad,rad),(z+rad+.013,rad*1.068)],16,cap=True)
 for j in range(5):cyl(belt,x,y,z+rad*(j+.23)*.239,rad*(.846+.048*j),.008,16)
 cable(m,[(x+rad*cos(k*pi/9),y,z+rad*(.93+1.014*sin(k*pi/9)))for k in range(10)],.015,6)
 for k in range(8):
  X,Y=polar(x,y,U(0,rad*.739),k*2.391)
  ellipsoid(pick([crimson,green,greenpot,ochre,green]) if not flower else pick([leafmats[2],leafmats[4],crimson]),X,Y,z+rad*(1.03+.15*(k%2)),rad*.219,rad*.217,rad*.226,7,4,.09)
def tailor(i,mode='civilian'):
 seed(9765+i*39+len(mode)*84)
 stone=mode=='stone';guard=mode=='guard';cleric=mode=='cleric';mariner=mode=='crew'
 robe=(not guard and not mariner and (i%3==0 or i%7==1)) or cleric or stone
 walking=not (guard or cleric or stone or mariner) and i%3!=1
 if stone:walking=False
 skin=pick(skinset+[skinset[0],skinset[2],skinset[0],skinset[1]])
 hair=pick(hairset)
 cloth=flag if guard else (dyedwools[1] if cleric else pick(dyedwools))
 mantle=wine if guard else (dyedwools[18] if cleric else pick(dyedwools))
 sleeve=mail if guard else (cloth if i%4 in [0,1] or cleric else pick(dyedwools))
 headwear=mantle if cleric or not robe else pick([faded,sail,wool,linen,dyedwools[10],dyedwools[17]])
 if robe and not cleric and i==15:
  headwear=dyedwools[8];mantle=dyedwools[7]
 if robe and i==0 and not cleric:
  cloth=dyedwools[2];mantle=dyedwools[13]
 sock=pick([dyedwools[0],dyedwools[1],dyedwools[14],dyedwools[12],dyedwools[9]])
 # Width, leg stride and degree of drape vary by role.
 w=U(.919,1.054) if not guard else 1.078
 stride=U(.114,.216)*(-1 if i%2 else 1) if walking else U(-.056,.041)
 beltZ=1.039
 for side in [-1,1]:
  a=side*(.082 if robe else .096)+U(-.008,.01)
  d=stride*side*(.675 if robe else .907)
  ankle=(a,d,.105);knee=(.085*side,.52*d-.022,.513);hip=(.087*side,0,.903)
  if not robe:soft_joint(sock,knee,hip,[(-.06,.065),(.01,.069),(.41,.081),(.95,.086),(1.027,.078)])
  soft_joint(sock,ankle,(a,d,.321) if robe else knee,[(0,.048),(.41,.054),(.68,.062),(.88,.063),(1.014,.066)])
  H=U(.112,.157) if robe else (U(.173,.288) if not guard else .365)
  soft_joint(calfskin,ankle,knee,[(-.123,.054),(.036,.061),(.232,.061),(H/.41,.077),(H/.41+.018,.084),(H/.41+.046,.083)])
  bootang=side*U(.071,.151)
  elliptical(calfskin,[(-.017,.056,.119,a,d-.067),(.004,.059,.131,a,d-.071),(.055,.057,.126,a,d-.069),(.084,.048,.104,a,d-.044),(.129,.044,.068,a,d-.007)],n=12,turn=bootang)
  elliptical(umber,[(-.023,.059,.131,a,d-.069),(-.011,.063,.134,a,d-.069),(.009,.06,.134,a,d-.069)],n=16,turn=bootang)
  soft_joint(belt,ankle,knee,[(.041,.061),(.05,.068),(.108,.067),(.119,.061)],16)
  soft_joint(belt,ankle,knee,[(H/.41-.024,.077),(H/.41+.013,.085),(H/.41+.049,.083)],14)
  X,Y=shift(a,d,.048*side,-.049,bootang)
  box(button,X,Y,.139,.019,.01,.018,bootang)
  line(belt,[(a+.048*cos(t),d-.054+.102*sin(t),.064+.017*cos(t)**2)for t in [tau*k/19 for k in range(20)]],.0024,.0024,4)
 # Tunic or full dress, gathered at a leather belt and layered beneath the cloak.
 hem=U(.084,.173) if robe else (.461 if guard else U(.532,.794))
 wide=.267 if robe else .222
 rows=[(hem,wide,(.258 if robe else .189)+abs(stride)*.565,0,.018,1.26),
 (hem+.061,wide-.004,(.251 if robe else .186)+abs(stride)*.53,-.004,.022,1.147),
 (mix(hem,.937,.52),.214,.164+abs(stride)*.293,.011,.019,.919),(.913,.183,.143,0,.005,.63),(.999,.148,.112,0,.011,.551),
 (1.042,.145,.113,0,.003,.51),(1.069,.159,.123,0,.005,.737),(1.138,.152,.123,0,-.002,.639),(1.29,.183,.139,0,-.017,.444),
 (1.352,.204,.128,0,-.016,.42),(1.395,.209,.098,0,-.007,.319),(1.442,.094,.084,0,-.019,.314)]
 elliptical(cloth,[(z,a*w,d,x,y,q) for z,a,d,x,y,q in rows],32,11,.131,.03*i,.01,True,.61)
 decoration(i,rows,w,sleeve,cloth,belt,hem,guard,robe)
 for z0 in [1.034]:
  elliptical(belt,[(z0-.029,.161*w,.128,0,.005),(z0+.026,.159*w,.126,0,.006)],16,11,.024)
 box(brass,0,-.126,1.026,.072,.022,.048)
 if i%2 and not stone:
  ellipsoid(leather,-.142,-.101,.937,.064,.047,.091,8,5)
  beam(belt,(-.119,-.098,1.043),(-.142,-.103,.959),.019)
 if guard or cleric or stone or i%5==0:
  cloth_drape(mantle,False,.16 if cleric or stone else U(.262,.531),w)
  elliptical(mail if guard else mantle,[(1.275,.331,.189,0,.007),(1.32,.336,.193,0,.002),(1.388,.308,.17,0,-.008),(1.429,.243,.139,0,-.008),(1.463,.12,.112,0,-.013)],44,12,.047,.027*i)
  ellipsoid(brass if guard else belt,.109,-.133,1.357,.023,.015,.022,8,5)
 if guard:
  elliptical(mail,[(1.064,.172,.141,0,0),(1.143,.181,.144,0,-.004),(1.29,.215,.161,0,-.017),(1.319,.223,.149,0,-.018),(1.417,.179,.107,0,-.014)],24)
  for z0 in [1.098,1.174,1.236]:
   elliptical(brass,[(z0,.18+(z0-1.098)*.28,.146+(z0-1.098)*.161,0,-.011),(z0+.015,.183+(z0-1.098)*.28,.148+(z0-1.098)*.161,0,-.011)],19)
 if not guard and not robe and (mariner or i%4==0):
  cable(belt,[(.173,-.114,1.417),(.112,-.144,1.337),(-.019,-.163,1.241),(-.158,-.093,1.078)],.019,6)
 # Arms are flexed toward the load, the walking direction, the spear or the book.
 for side in [-1,1]:
  shoulder=(.174*w*side,.001,1.355);grasp=guard or cleric or i%6==3
  elbow=(side*(.209+.038*abs(stride)),.039-.429*stride*side,1.087)
  wrist=(side*(.228+.012*sin(i*3.16+side)),-.076-stride*side+.033*cos(4.73*i-side),.832+.076*abs(stride))
  if guard or stone:
   elbow=(side*.254,-.073,1.103)
   wrist=(.278,-.243,1.213) if side==1 else (-.215,-.156,.88)
   if stone:wrist=(side*.147,-.293,1.211)
  elif cleric or i%6==3:
   elbow=(.229*side,-.026,1.078);wrist=(.066*side,-.208,1.046)
  elif (i%6==1 and side<0) or (i%7==4 and side==1):
   elbow=(.243*side,-.041,1.105);wrist=(.283*side,-.251,.979)
   grasp=True
   basket(wrist[0],wrist[1]-.044,wrist[2]-.361,.168,hessian,i%5==1)
  elif i%8==4 or mariner and i%3==0:
   elbow=(.274*side,.025,1.103);wrist=(.181*side,-.081,.976)
  upper=[(-.182,.056),(-.08,.079),(.122,.083),(.41,.078),(.777,.061),(.893,.068),(1.027,.063)]
  soft_joint(sleeve,shoulder,elbow,upper,12)
  lower=[(-.077,.056),(.17,.064),(.438,.059),(.874,.039),(.934,.047),(1.022,.042)]
  if robe:lower=[(-.056,.066),(.43,.073),(.761,.081),(.941,.093),(.984,.084)]
  soft_joint(skin if mariner and i%2 else sleeve,elbow,wrist,lower,12)
  if guard:
   ellipsoid(steel,*shoulder,.114,.145,.093,12,8)
   soft_joint(mail,elbow,wrist,[(.43,.073),(.5,.077),(.914,.052),(1.007,.053)])
  dr=Vector(wrist)-Vector(elbow)
  hand=tuple(Vector(wrist)+dr.normalized()*.071)
  if not robe:soft_joint((belt if i%2 else mantle),elbow,wrist,[(.887,.046),(.906,.051),(.956,.051),(1.013,.044)],17)
  if robe:soft_joint(mantle,elbow,wrist,[(.882,.094),(.911,.095),(.942,.098),(.966,.093)],19)
  handmesh(calfskin if guard else skin,wrist,elbow,side,grasp)
  if guard and side>0:
   xx,yy=hand[:2]
   cyl(timber,xx,yy,-.009,.019,2.439,8)
   lathe(steel,xx,yy,[(2.315,.039),(2.349,.022),(2.44,.021),(2.494,.046),(2.719,.001)],7)
   cyl(brass,xx,yy,2.343,.029,.026,7)
  if guard and side<0:
   xx,yy=hand[:2]
   cyl(calfskin,xx,yy,.419,.027,.613,7);cyl(iron,xx,yy,.995,.041,.079,7)
   box(brass,xx,yy,.979,.157,.03,.021)
 if stone:
  # A heavy codex or votive bowl carried at chest height.
  if i%2:
   box(marble,0,-.354,1.224,.512,.273,.077)
   for sign in [-1,1]:
    box(stepStone,sign*.115,-.351,1.299,.218,.255,.027)
  else:
   lathe(marble,0,-.346,[(1.211,.111),(1.337,.216),(1.375,.236)],16)
 cyl(skin,0,-.024,1.359,.061,.186,13)
 elliptical(mantle if not guard else mail,[(1.396,.124,.107,0,-.017),(1.441,.109,.113,0,-.027),(1.471,.092,.081,0,-.022)],17,6,.09)
 portrait(i,cloth,skin,hair,headwear,guard,robe,cleric,stone,robe and i%3==0 or stone,True)
 if stone:
  B.mats={bronze_skin:0};B.mi=[0]*len(B.mi)
 me=flush('Tailor • '+mode.title()+' • '+str(i),True,True)
 rest_pose(me,i,guard)
 return me
