seed(15631)
stage('01  |  Blackwater and the Crownlands')
# Distant slopes are colored from slope and world-scale noise instead of tiled detail.
wild=surface('03 • Foothills',(.12,.15,.073),rough=.94)
def wilderness(mat,brightness=1):
 nt=mat.node_tree;P=nt.nodes['Principled BSDF']
 src=node(nt,'NewGeometry',-1480,130)
 low=noisetex(nt,src.outputs[0],.0043,-1210,260,6,.61,.41)
 high=noisetex(nt,src.outputs[0],.044,-1210,-80,5,.65)
 combined=blend(nt,'MIX',low,high,.38,-958,212)
 greenlands=color_ramp(nt,combined,[(.225,(.018,.036,.012)),(.429,(.027,.05,.019)),(.52,(.058,.082,.032)),(.603,(.118,.103,.067)),(.76,(.273,.209,.143))],-706,212)
 axis=node(nt,'SeparateXYZ',-931,-380);nt.links.new(src.outputs['Normal'],axis.inputs[0])
 weight=color_ramp(nt,axis.outputs[2],[(.55,(.91,.91,.91)),(.94,(0,0,0))],-685,-319)
 final=blend(nt,'MIX',greenlands,(.237,.203,.157,1),weight,-342,156)
 feed(nt,final,P.inputs[0]);normal(nt,P,high,1.8,-120,-235,.8)
wilderness(wild)
def coastal_water():
 m=surface('03 • Blackwater Bay',(.009,.043,.057),rough=.113)
 nt=m.node_tree;P=nt.nodes['Principled BSDF'];P.inputs['IOR'].default_value=1.335;P.inputs['Metallic'].default_value=.035
 pos=node(nt,'NewGeometry',-1720,50).outputs[0]
 a=mulvec(nt,pos,(.537,1.78,1),-1510,-60);broad=noisetex(nt,a,.113,-1260,-60,3,.515,.28)
 d=mulvec(nt,pos,(.86,3.39,1),-1510,-432);small=noisetex(nt,d,.873,-1260,-432,3,.493,.23)
 g=noisetex(nt,pos,.008,-1500,600,4,.56,.4)
 watercolor=color_ramp(nt,g,[(.16,(.002,.009,.019)),(.476,(.0029,.019,.036)),(.648,(.004,.029,.041)),(.84,(.008,.054,.066))],-1180,600)
 dist=node(nt,'Attribute',-1190,316,'Local depth');dist.attribute_name='shallows'
 surf=blend(nt,'MIX',watercolor,(.019,.115,.116,1),dist.outputs['Fac'],-905,546)
 j=noisetex(nt,pos,1.3,-923,-131,4,.67,.32)
 spray=mathnode(nt,'MULTIPLY',j,dist.outputs['Fac'],-656,283)
 foam=color_ramp(nt,spray,[(.381,(0,0,0)),(.503,(.504,.504,.504)),(.659,(.899,.899,.899))],-445,425)
 feed(nt,blend(nt,'MIX',surf,(.56,.63,.587,1),foam,-110,398),P.inputs[0])
 val=color_ramp(nt,g,[(.103,(.077,.077,.077)),(.391,(.061,.061,.061)),(.576,(.114,.114,.114)),(.83,(.064,.064,.064))],-611,691)
 feed(nt,blend(nt,'MIX',val,(.68,.68,.68,1),foam,-149,705),P.inputs['Roughness'])
 band=mulvec(nt,pos,(.012,.035,.01),-1520,-771)
 v=noisetex(nt,band,2.83,-1270,-756,3,.469,.57)
 u=normal(nt,None,v,.716,-914,-761,.782)
 q=normal(nt,None,broad,.517,-603,-206,.798,u)
 normal(nt,P,small,.083,-253,-259,.917,q)
 return m
def terrainmesh():
 # Multiresolution lattice. Sampling at 1.8 m along the coast and a soft transition into the mountains.
 def axis(a,b,c,d,e):
  return np.unique(np.r_[np.linspace(-11100,a,92,endpoint=False),np.linspace(a,b,90,endpoint=False),np.arange(b,c,d),np.linspace(c,e,113,endpoint=False),np.linspace(e,11700,96)]).tolist()
 xs=axis(-2580,-1840,428,4.11,1290);ys=axis(-610,-200,252,2.2,1350)
 # More even inland spacing
 ys=[p for p in ys if p<252]+np.arange(252,1283,4.79).tolist()+np.linspace(1283,2550,72).tolist()+np.linspace(2590,10200,111).tolist()
 v=[];ix=[];N=len(xs);urban=[]
 for y in ys:
  for x in xs:
   w=edge(x,y)
   if w < -68:v.append((x,y,-24));ix.append(0);urban.append(0.);continue
   h=relief(x,y);u=urban_weight(x,y)
   a=fnoise(x*.017,y*.017,3,3);f=fnoise(x*.086,y*.086,6,4)
   k=gaussian(x,y,46,-43,220,180)
   # Continuous stratified cliff apron
   d=w+4+a*14+f*7
   z=min(h+mix(5,.42,u)*a,(.84+1.56*k)*d)
   band=smooth(13,-9,d-h/(.84+1.56*k))
   z+=band*(2.71*f+3.18*a)
   if castle_zone(x,y):
    z=min(z,62.8+1.46*a+2.37*f)
    if x < -139:z=min(z,46.1+.83*a+.157*f)
   cliff=band>.002 or (d<22 and u<.8)
   v.append((x+band*(f*2.416+1.07*a),y+band*(a*1.05+2.24*f),z))
   urban.append(u)
   ix.append(1 if cliff else 0 if castle_zone(x,y) or u<.121 else 2 if u>.986 else 3)
 f=gridfaces(N,len(ys));mats=[wild,rock,earth,wild]
 indices=[ix[p[0]] for p in f]
 me=finish_mesh(v,f,'Cape • city slopes • hinterland',mats,indices,True)
 ua=me.attributes.new('urban','FLOAT','POINT');ua.data.foreach_set('value',np.asarray(urban,'f'))
 object_for(me,me.name)
terrainmesh()
def oceanmesh():
 water=coastal_water()
 xs=np.r_[np.linspace(-34000,-2120,50,endpoint=False),np.arange(-2120,-320,3.97),np.arange(-320,231,1.24),np.arange(231,573,3.77),np.linspace(578,34000,150)].tolist()
 ys=np.r_[np.linspace(-34000,-1096,110,endpoint=False),np.arange(-1096,-604,12),np.arange(-604,-224,4.87),np.arange(-224,252,1.317),np.arange(252,1580,8),np.linspace(1582,34000,107)].tolist()
 v=[];blendWeight=[]
 from mathutils.kdtree import KDTree
 kd=KDTree(len(sealine))
 for idx,a in enumerate(sealine):kd.insert((a[0],a[1],0),idx)
 kd.balance()
 for y in ys:
  for x in xs:
   w=edge(x,y)
   wind=fnoise(x*.026,y*.061,18,4)
   shelter=1-.6*smooth(-176,-48,y)*smooth(-1560,-978,x)*smooth(-660,-936,x)
   roll=.104*sin(.1823*y-.024*x+wind*2.63)+.063*sin(.088*x+.441*y+wind*1.58)
   q=(roll+.151*wind+.106*fnoise(x*.073,y*.027,6,3))*shelter
   if -91<w<20:
    g=fnoise(x*.023,y*.023,3,3);n=fnoise(x*.167,y*.167,9,4)
    surf=smooth(-76,1,w+9+g*15+n*7)*.54
    if -370<x<245 and -226<y<260 and w<5:
     _,_,radius=kd.find((x,y,0))
     surf=max(surf,smooth(15,1,radius+n*4.64+g*3.01)*.79+smooth(24,1,radius)*.243)
    else:surf=max(surf,smooth(-17,0,w+6+g*12+n*5)*.92)
    q+=surf*(.13*n+.036*sin(x*.33+y*.77))
   else:surf=0.
   v.append((x,y,q));blendWeight.append(surf)
 me=finish_mesh(v,gridfaces(len(xs),len(ys)),'Wind ripples • coastal shelves',[water],smooth_shading=True)
 att=me.attributes.new('shallows','FLOAT','POINT');att.data.foreach_set('value',np.asarray(blendWeight,'f'))
 object_for(me,me.name)
# Break the coastal edge with asymmetric eroded strata and ledges.
def cliffpoint(u):
 if u<0:
  x=u;y=coast(x)
 elif u<213:
  t=HALF*u/213;x=153*sin(t);y=-140*cos(t)
 else:
  y=u-213;x=east(y)
 angle=coastN(x,y)
 for j in range(3):x,y=polar(x,y,edge(x,y),angle);angle=coastN(x,y)
 return x,y,angle

sealine=[]
def crags():
 stones=[lib['coast_land_rocks_03.0'],lib['coast_land_rocks_02.0']]
 blocks=[lib['rock_moss_set_02.'+str(i)]for i in range(7)]
 # The long coast is continuous. The largest slabs lean into the hill, with a second broken ledge below them.
 def sample(x,y,t,L,W):
  for k in range(9):
   theta=k*tau/9;sealine.append(shift(x,y,.485*L*cos(theta),.48*W*sin(theta),t))
 for i in range(235):
  u=U(-252,397) if i<141 else U(-1873,1280)
  x,y,r=cliffpoint(u);g=mix(.26,1,gaussian(x,y,28,-38,261,231))
  rise=height(*polar(x,y,-33,r))
  h=rise*U(.301,.696)
  length=U(9,36)*(.65+.58*g);width=U(13,34)
  X,Y=polar(x,y,U(-26,-5),r);z=-U(2,9)
  basis=r+U(-pi,pi)
  ob=instance(pick(stacks),(X,Y,z),(length,width,h-z),(U(-.201,.214),U(-.218,.201),basis),'Cliff band')
  sample(X,Y,basis,length,width)
 for i in range(465):
  u=U(-310,410) if i<264 else U(-1739,1400)
  x,y,r=cliffpoint(u);w=U(6,29)
  x,y=polar(x,y,U(4,22),r);t=r+HALF+U(-1.64,1.64);a=w*U(.41,.83)
  instance(pick(stones),(x,y,-U(.76,2.48)),(w,a,w*U(.168,.345)),(U(-.19,.19),U(-.21,.18),t),'Reef')
  sample(x,y,t,w,a)
 for i in range(921):
  u=U(-239,355) if i<616 else U(-1710,1210)
  x,y,r=cliffpoint(u);w=U(.52,7.4)
  x,y=polar(x,y,U(11,34),r);t=U(-pi,pi)
  instance(pick(blocks),(x,y,-w*U(.15,.4)),(w,w*U(.65,1.43),w*U(.53,1.27)),(U(-.42,.42),U(-.34,.35),t),'Outcrop')
  if w>2.3:sealine.append((x,y))
crags();oceanmesh()
