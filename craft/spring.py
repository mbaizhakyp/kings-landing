# Garden hydraulic works. Stone basins are hollow. Streams follow individual
# parabolic falls and terminate just below the surface of the receiving pool.
alabaster=surface('01 • Fountain alabaster',(1.051,1.081,1.096),'marble_rock_02',3.07,.0047,.408,.227,object_color=(.51,.473,.402))
porphyry=surface('01 • Old travertine',(.999,.741,.586),'marble_rock_02',2.1,.012,.611,.447,object_color=(.421,.293,.234))
poolbed=surface('01 • Water-stained stone',(.518,.973,.938),'marble_01',2.32,.027,.621,.344,object_color=(.143,.301,.303))
def garden_water(name,transparency,c,rough,reflect):
 m=surface(name,c,rough=rough)
 nt=m.node_tree;P=nt.nodes['Principled BSDF']
 P.inputs['IOR'].default_value=1.336;P.inputs['Transmission Weight'].default_value=transparency
 P.inputs['Coat Weight'].default_value=reflect;P.inputs['Coat Roughness'].default_value=.063
 P.inputs['Coat IOR'].default_value=1.34
 pos=node(nt,'NewGeometry',-1600,-320).outputs['Position']
 wind=mulvec(nt,pos,(1.,2.88,.77),-1390,-48)
 f=noisetex(nt,wind,2.61,-1080,-17,3,.563,.22)
 g=noisetex(nt,wind,5.61,-1106,-331,2,.493,.234)
 q=normal(nt,None,f,.024,-703,-56,.67)
 normal(nt,P,g,.013,-389,-56,.728,q)
 return m
poolwater=garden_water('01 • Blue-green pool',.477,(.068,.283,.242),.127,.581)
stream=garden_water('01 • Spring water',.884,(.862,.907,.914),.041,.841)
froth=surface('01 • Foam on the pool',(.56,.671,.675),rough=.311,metal=.087)
def hoop(m,x,y,z,rad,thick,n=32,v=6):
 section=[]
 for j in range(v+1):
  phi=2*pi*j/v
  section.append((z+thick*sin(phi),rad+thick*cos(phi)))
 lathe(m,x,y,section,n,cap=False)
def garden_fountain(x,y,z,d):
 state=R.getstate();seed(int(d*1000)+1877)
 q=min(1.,d/6.2);H=z+.91*q
 # The outer coping, inner lining and lead pipe are separate castings.
 lathe(mortar,x,y,[(z-.018,d*1.013),(z+.177*q,d*1.013),(z+.211*q,d*.991),(z+.239*q,d*.991),(z+.296*q,d*.978),(z+.339*q,d*.96),(z+.661*q,d*.949),(z+.757*q,d*.948),(z+.814*q,d*.977),(z+.843*q,d*.87),(z+.462*q,d*.87),(z+.453*q,.03)],60)
 lathe(alabaster,x,y,[(z+.741*q,d*.947),(z+.815*q,d*.991),(z+.868*q,d*1.002),(z+1.042*q,d*1.002),(z+1.09*q,d*.988),(z+1.095*q,d*.884),(z+1.028*q,d*.867),(z+.792*q,d*.871),(z+.741*q,d*.947)],60,cap=False)
 for f,t in [(.228,.999),(.33,.969),(.677,.953),(.811,.995)]:
  hoop(porphyry,x,y,z+f*q,d*t,q*.033,60)
 # Small ornamental joints break up the continuous coping.
 for k in range(30):
  a=tau*k/30
  box(porphyry,*polar(x,y,.932*d,a),z+1.091*q,.105*d,.042*q,.0051*q,a)
  if not k%5:
   px,py=polar(x,y,.952*d,a)
   lathe(porphyry,px,py,[(z+.011*q,.517*q),(z+.24*q,.519*q),(z+.41*q,.468*q),(z+.895*q,.405*q),(z+1.052*q,.469*q),(z+1.162*q,.46*q)],9)
   ellipsoid(brass,px,py,z+1.231*q,.171*q,.171*q,.096*q,13,7)
 cyl(poolbed,x,y,z+.453*q,d*.873,.051*q,60)
 cyl(poolwater,x,y,z+.523*q,d*.868,.387*q,64)
 # A carved quatrefoil base and turned shaft support two progressively smaller bowls.
 def profile(m,sec,n=37):
  lathe(m,x,y,[(z+h*q,r*q)for h,r in sec],n)
 profile(porphyry,[(.481,1.341),(.91,1.342),(1.084,1.175),(1.141,1.128),(1.186,1.197),(1.288,1.211),(1.329,1.089),(1.391,.701),(1.522,.669),(1.579,.731),(1.66,.729),(1.705,.631),(1.827,.64),(1.984,.716),(2.147,.697),(2.241,.56),(2.351,.692),(2.416,.989),(2.536,1.098)])
 for k in range(12):
  u=k*tau/12
  X,Y=polar(x,y,.657*q,u)
  lathe(alabaster,X,Y,[(z+1.35*q,.169*q),(z+1.66*q,.163*q),(z+1.927*q,.128*q),(z+2.214*q,.137*q),(z+2.414*q,.234*q)],8)
  beam(brass,(*polar(x,y,.886*q,u),z+2.467*q),(*polar(x,y,2.551*q,u),z+2.919*q),q*.077,q*.081,8)
 profile(alabaster,[(2.493,1.04),(2.534,1.486),(2.602,1.619),(2.662,1.668),(2.721,2.073),(2.851,2.461),(2.864,2.585),(2.919,2.641),(3.026,2.668),(3.116,2.728),(3.173,2.666),(3.171,2.472),(3.01,2.191),(2.971,.252)],60)
 for f,t in [(1.496,.671),(2.43,1.03),(2.879,2.58),(3.087,2.695)]:
  hoop(brass,x,y,z+f*q,t*q,.053*q,60)
 cyl(poolwater,x,y,z+2.983*q,2.431*q,.15*q,60)
 profile(porphyry,[(3.056,.53),(3.214,.566),(3.34,.459),(3.461,.374),(3.706,.403),(3.926,.288),(4.081,.341),(4.191,.512)])
 profile(alabaster,[(4.119,.396),(4.231,.801),(4.423,1.231),(4.448,1.308),(4.661,1.344),(4.712,1.232),(4.568,1.137),(4.412,.284)],36)
 hoop(brass,x,y,z+4.622*q,1.331*q,.047*q,36)
 cyl(poolwater,x,y,z+4.487*q,1.207*q,.18*q,36)
 profile(brass,[(4.537,.271),(4.647,.321),(4.738,.441),(4.914,.347),(5.04,.233),(5.157,.316),(5.233,.303),(5.309,.221)])
 ellipsoid(gold,x,y,z+5.511*q,.179*q,.179*q,.313*q,24,13)
 def fall(theta,r1,h1,r2,h2,thickness,arc):
  # Solve a constant-acceleration arc from source to destination.
  delta=h1-h2
  def at(t):
   a=theta+.0024*sin(t*11)
   rad=(r1+t*(r2-r1))*q
   return (*polar(x,y,rad,a),z+q*(h1+arc*t*(1-t)-delta*t*t))
  for j in range(13):
   a,c=j/13,(j+1)/13
   r=thickness*q
   rr=r*(1-.48*a)*U(.843,1.19)
   beam(stream,at(a),at(c),rr,rr*.948,7)
   if j>6:
    A,B,Z=at(a);dr=rr*U(.9,1.79);sw=rr*U(.61,1.23)
    T=theta+U(0,tau)
    ellipsoid(stream,*polar(A,B,dr,T),Z,sw*.773,sw*.819,sw*1.733,6,4,.127,T)
  ax,ay,h=at(1.)
  for j in range(13):
   t=j*2.3998;w=.197*sqrt(j/13)
   rr=q*U(.011,.044)
   ellipsoid(froth if j%3==1 else stream,*polar(ax,ay,w*q,t),h+q*U(.043,.144),rr,rr*1.21,rr*U(1.073,2.541),7,4,.11)
  for j in range(2):
   hoop(stream,ax,ay,h+.059*q,(j+1)*.222*q,.0135*q,26,5)
 for k in range(12):
  t=tau*(k+.25)/12
  X,Y=polar(x,y,2.638*q,t)
  beam(brass,(*polar(x,y,2.44*q,t),z+3.074*q),(*polar(x,y,2.971*q,t),z+3.074*q),.112*q,.093*q,12)
  ellipsoid(gold,X,Y,z+3.07*q,.212*q,.131*q,.176*q,12,7,0,t)
  fall(t,2.933,3.08,U(4.09,4.661),.855,.043,U(.311,.636))
 for k in range(8):
  t=tau*k/8
  fall(t,1.231,4.737,U(1.923,2.21),3.076,.044,U(.419,.584))
  fall(t+.117,.15,5.627,U(.74,1.09),4.605,.033,U(2.479,2.658))
 R.setstate(state)
