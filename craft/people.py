# Small figures bring the architecture to life. The models describe residents, crews,
# ordinary watchmen and clerics. They are generic, with no likenesses of performers.
crew_group=col('07  |  Life of the city')
stage('07.1  •  Tailors and the public square',crew_group)
skinset=[surface('11 • Complexion %02d'%i,c,rough=.692)for i,c in enumerate([(.327,.157,.088),(.236,.103,.061),(.434,.246,.157),(.156,.068,.043),(.474,.28,.2),(.076,.034,.022)])]
hairset=[surface('11 • Hair %02d'%i,c,rough=.61)for i,c in enumerate([(.067,.026,.011),(.025,.014,.009),(.032,.022,.013),(.142,.068,.027),(.187,.128,.078),(.289,.226,.135),(.177,.175,.165)])]
dyedwools=[surface('11 • Dyed cloth %02d'%i,c,rough=.84,weather=4.031)for i,c in enumerate([
 (.104,.079,.055),(.036,.044,.047),(.169,.126,.089),(.127,.131,.068),(.174,.091,.047),(.256,.215,.154),(.263,.129,.055),(.116,.05,.061),(.065,.099,.114),(.143,.151,.149),(.296,.267,.195),(.191,.123,.081),(.115,.065,.029),(.146,.034,.029),(.057,.028,.018),(.339,.229,.137),(.154,.186,.16),(.41,.317,.193),(.022,.029,.023),(.266,.196,.134),(.413,.312,.205),(.216,.135,.088),(.062,.067,.043)])]
steel=surface('11 • Cast steel',(.243,.224,.194),rough=.438,metal=.87,weather=.94)
calfskin=surface('11 • Waxed calfskin',(.063,.031,.019),rough=.59,weather=2.76)
belt=surface('11 • Waxed leather',(.091,.051,.024),rough=.551)
mail=surface('11 • Dark plate',(.084,.071,.054),rough=.473,metal=.68)
hessian=surface('11 • Wicker',(.336,.175,.064),rough=.673,weather=4.643)
bronze_skin=surface('08 • Carved marble',(.741,.827,.889),'marble_rock_02',3.01,.008,.581,.19,object_color=(.491,.465,.399))
def elliptical(m,forms,n=16,pleats=0,waves=0.,initial=0.,turn=0.,top=True,hem=0.):
 # forms consist of (height, radius x, radius y, x, y, gathering scale).
 v=[];f=[]
 for k,row in enumerate(forms):
  z,a,d,x,y=row[:5]
  A=row[5] if len(row)>5 else 1
  for i in range(n):
   u=initial+tau*i/n
   p=pleats*u+z*.656+initial
   l=1+waves*A*(.67*sin(p)+.33*cos(p*2.931+1.12))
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
 for j,(u,rad) in enumerate(profile):
  for k in range(N):
   t=tau*k/N
   v.append(tuple(Vector(A)+dr*u+(a*cos(t)+p*sin(t))*rad))
   i=j*N+k;g=j*N+(k+1)%N
   if j:f.append((i-N,g-N,g,i))
 f+=[tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))]
 add(m,v,f)
def cloth_drape(m,hood=False,long=.23,scale=1.):
 v=[];f=[];N=23;M=9
 for j in range(M+1):
  u=j/M
  for k in range(N):
   a=k/(N-1)
   t=mix(-.47,pi+.47,a) if not hood else mix(-.872,pi+.872,a)
   wave=sin(8*t+.661+.79*u)+.368*cos(17*t-3*u)
   if hood:
    r=.101+.081*u**2+.0091*wave
    z=mix(1.709,1.39-.064*sin(t),u)
    x=r*cos(t)*.987;y=-.033+sin(t)*r*1.071
   else:
    r=mix(.247*scale,.347,u**.73)+(.019*u+.007)*wave
    z=mix(1.419,long+.094*abs(cos(t)),u)+.024*wave*u**3
    x=r*cos(t)+.046*u;y=.012+.686*r*sin(t)+.116*u**2
   i=j*N+k
   v.append((x,y,z))
   if k and j:f.append((i-N-1,i-1,i,i-N))
 add(m,v,f)
def portrait(variant,cloth,skin,hair,headwear,guard,robe,cleric,stone,hooded,adult):
 turn=U(-.451,.41) if not stone else U(-.154,.131)
 def p(u,d):return shift(0,-.048,u,d,turn)
 def pt(u,d,h):return (*p(u,d),h)
 # Chin, jaw, cheek and brow, with a defined nose. Neutral expressions, intended for a distant view.
 elliptical(skin,[(z,a,d,*p(0,Y))for z,a,d,Y in [
  (1.484,.028,.036,-.051),(1.492,.044,.049,-.048),(1.517,.064,.075,-.022),(1.549,.071,.092,-.01),(1.573,.077,.094,-.004),(1.599,.077,.092,-.001),(1.616,.081,.099,.002),(1.648,.083,.098,.006),(1.693,.07,.084,.013),(1.715,.036,.047,.013),(1.718,.021,.033,.011)]],n=18,turn=turn)
 elliptical(skin,[(1.547,.015,.008,*p(0,-.098)),(1.553,.016,.017,*p(0,-.108)),(1.565,.013,.017,*p(0,-.108)),(1.586,.009,.012,*p(0,-.092)),(1.61,.009,.008,*p(0,-.091))],n=8,turn=turn)
 for side in [-1,1]:
  ellipsoid(skin,*pt(.076*side,.002,1.559),.017,.019,.031,8,6,0,turn)
  if not stone:
   ellipsoid(umber,*pt(side*.0321,-.0851,1.586),.014,.0038,.00361,7,4,0,turn)
   beam(hair,pt(.017*side,-.093,1.603),pt(.047*side,-.083,1.6035),.0037,.0023,5)
 ellipsoid(skin if stone else minium,*pt(0,-.098,1.525),.021,.0051,.0041,7,4,0,turn)
 if not guard or stone:
  # Hair projects beyond the forehead and over the nape.
  ellipsoid(hair,*pt(.004,.025,1.651),.093,.115,.094,12,8,.053,turn)
  ellipsoid(hair,*pt(0,.072,1.576),.082,.064,.106,11,7,.07,turn)
  if robe and variant%4:
   ellipsoid(hair,*pt(.002,.132,1.565),.058,.063,.061,10,6,.057,turn)
  if adult and variant%3 in [0,2] and not robe and not guard:
   elliptical(hair,[(1.439,.031,.052,*p(0,-.066)),(1.482,.063,.074,*p(0,-.045)),(1.52,.078,.078,*p(0,-.022)),(1.549,.074,.072,*p(0,-.011))],n=16,turn=turn)
   for i in range(11):
    t=pi*(i+.3)/11;d=-sin(t)
    X,Y=p(.064*cos(t),.001+d*.078)
    L=(.051+.024*sin(t))*(1.26 if variant%2 else .83)
    ellipsoid(hair,X,Y,1.496,.024,.028,L*.762,7,5,.073,turn)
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
  cyl(belt,*p(0,0),1.669,.107,.017,16)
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
minium=surface('11 • Carmine',(.187,.052,.048),rough=.87)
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
  elliptical(umber,[(-.022,.059,.128,a,d-.069),(.009,.06,.134,a,d-.069)],n=11,turn=bootang)
 # Tunic or full dress, gathered at a leather belt and layered beneath the cloak.
 hem=U(.084,.173) if robe else (.461 if guard else U(.532,.794))
 wide=.267 if robe else .222
 rows=[(hem,wide,(.258 if robe else .189)+abs(stride)*.565,0,.018,1.26),
 (hem+.061,wide-.004,(.251 if robe else .186)+abs(stride)*.53,-.004,.022,1.147),
 (mix(hem,.937,.52),.214,.164+abs(stride)*.293,.011,.019,.919),(.913,.183,.143,0,.005,.63),(.999,.148,.112,0,.011,.551),
 (1.042,.145,.113,0,.003,.51),(1.069,.159,.123,0,.005,.737),(1.138,.152,.123,0,-.002,.639),(1.29,.183,.139,0,-.017,.444),
 (1.352,.204,.128,0,-.016,.42),(1.395,.209,.098,0,-.007,.319),(1.442,.094,.084,0,-.019,.314)]
 elliptical(cloth,[(z,a*w,d,x,y,q) for z,a,d,x,y,q in rows],32,11,.131,.03*i,.01,True,.61)
 for z0 in [1.034]:
  elliptical(belt,[(z0-.029,.161*w,.128,0,.005),(z0+.026,.159*w,.126,0,.006)],16,11,.024)
 box(brass,0,-.126,1.026,.072,.022,.048)
 if i%2 and not stone:
  ellipsoid(leather,-.142,-.101,.937,.064,.047,.091,8,5)
  beam(belt,(-.119,-.098,1.043),(-.142,-.103,.959),.019)
 if guard or cleric or stone or i%5==0:
  cloth_drape(mantle,False,.16 if cleric or stone else U(.262,.531),w)
  elliptical(mail if guard else mantle,[(1.31,.211,.162,0,.02),(1.346,.249,.167,0,.011),(1.396,.23,.131,0,.006),(1.463,.121,.107,0,-.013)],28,10,.09,.027*i)
  ellipsoid(brass if guard else belt,.109,-.133,1.357,.023,.015,.022,8,5)
 if guard:
  elliptical(mail,[(1.064,.172,.141,0,0),(1.143,.181,.144,0,-.004),(1.29,.215,.161,0,-.017),(1.319,.223,.149,0,-.018),(1.417,.179,.107,0,-.014)],24)
  for z0 in [1.098,1.174,1.236]:
   elliptical(brass,[(z0,.18+(z0-1.098)*.28,.146+(z0-1.098)*.161,0,-.011),(z0+.015,.183+(z0-1.098)*.28,.148+(z0-1.098)*.161,0,-.011)],19)
 if not guard and not robe and (mariner or i%4==0):
  cable(belt,[(.173,-.114,1.417),(.112,-.144,1.337),(-.019,-.163,1.241),(-.158,-.093,1.078)],.019,6)
 # Arms are flexed toward the load, the walking direction, the spear or the book.
 for side in [-1,1]:
  shoulder=(.174*w*side,.001,1.37)
  elbow=(side*(.226+.036*abs(stride)),.025-.44*stride*side,1.087)
  wrist=(side*.23,-.051-stride*side,.827)
  if guard or stone:
   elbow=(side*.254,-.073,1.103)
   wrist=(.278,-.243,1.213) if side==1 else (-.215,-.156,.88)
   if stone:wrist=(side*.147,-.293,1.211)
  elif cleric or i%6==3:
   elbow=(.229*side,-.026,1.078);wrist=(.066*side,-.208,1.046)
  elif (i%6==1 and side<0) or (i%7==4 and side==1):
   elbow=(.243*side,-.041,1.105);wrist=(.283*side,-.251,.979)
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
  ellipsoid(calfskin if guard else skin,*hand,.041,.051,.059,9,6)
  ellipsoid(calfskin if guard else skin,hand[0]-.028*side,hand[1]-.025,hand[2]+.012,.022,.026,.033,7,5)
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
 return flush(mode.title()+' • '+str(i),True,True)
residents=[tailor(i) for i in range(36)]
guardians=[tailor(i,'guard')for i in range(4)]
acolytes=[tailor(i,'cleric')for i in range(4)]
sailors=[tailor(i,'crew')for i in range(9)]
effigies=[tailor(i,'stone')for i in range(2)]
seed(80675)
log('Figures',len(residents),len(guardians),len(acolytes),len(sailors))
