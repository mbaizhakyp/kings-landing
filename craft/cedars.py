# Flame-shaped cypresses for the terraces, the Sept and the upper lanes.
def waxy_leaf(m):
 nt=m.node_tree
 p=nt.nodes.get('Principled BSDF')
 tint=p.inputs[0].default_value[:]
 pos=node(nt,'NewGeometry',-1242,526).outputs[0]
 a=noisetex(nt,pos,15.25,-929,339,3,.683,.17)
 var=color_ramp(nt,a,[(.218,(.257,.259,.216)),(.429,(.597,.608,.537)),(.562,(1.161,1.136,1.128)),(.73,(2.26,2.032,1.829))],-691,336)
 big=noisetex(nt,pos,1.362,-943,735,3,.52,.26)
 tone=color_ramp(nt,big,[(.27,(.456,.535,.492)),(.551,(.921,.887,.873)),(.73,(1.337,1.404,1.327))],-662,771)
 feed(nt,blend(nt,'MULTIPLY',blend(nt,'MULTIPLY',tint,var,.927,-371,351),tone,.726,-106,646),p.inputs[0])
 normal(nt,p,a,.044,-183,-221,.711)
 p.inputs['Specular IOR Level'].default_value=.24
for mat in leafmats:waxy_leaf(mat)
def fastigiate(j):
 seed(2294+j*610)
 # A narrow trunk and rising branches, with sprays of fine-scaled needles.
 bark=timber;m=pick([1,8,0])
 H=U(.081,.16)
 radius=U(.067,.093)
 points=[(.0,.016),(.15,.013),(.48,.009),(.76,.005),(.97,.001)]
 lathe(bark,0,0,points,11,.059)
 centers=[]
 for i in range(226):
  u=U(.002,.991);a=tau*(u*.57+i*.618);x=H+u*(.926-H)
  rad=radius*(1-.643*u**1.51-.32*u**6.1)*(.739+.261*smooth(0,.14,u))
  rad*=U(.714,1.26)
  r1=U(.032,.067)*(1-.38*u)
  S0=(0,0,x-r1*.695)
  S1=(*polar(0,0,rad*.81,a),x+r1*.89)
  if i%2==0:beam(bark,S0,S1,.0044,.001,5)
  # A matt, dark inner mass surrounded by a broken penumbra of needles.
  x0,y0=polar(0,0,rad*.527,a)
  M=leafmats[pick([0,1,1,8,m,m,m])]
  ellipsoid(M,x0,y0,x+r1*.47,rad*.42,rad*.389,r1,7,4,.21,a)
  for k in range(13):
   angle=a+U(-1.39,1.39)
   xx,yy=polar(x0,y0,rad*U(.07,.617),angle)
   z0=x+r1*(U(-.51,1.01)+.484*(k/13))
   shade=pick([M,M,M,leafmats[8],leafmats[0],leafmats[2],leafmats[1],leafmats[9]])
   # Sprays emerge above the adjacent tier and enclose a short woody axis.
   v=[];f=[]
   def blade(X,Y,Z,L,W,t,lean):
    ix=len(v)
    left=(*polar(X,Y,-W,t),Z+.297*L);right=(*polar(X,Y,W,t),Z+.321*L)
    q=polar(X,Y,lean,t-HALF)
    v.extend([left,(X,Y,Z),right,(*q,Z+L),(*midway((X,Y),q,.415),Z+L*.589)])
    f.extend([(ix,ix+1,ix+4),(ix+1,ix+2,ix+4),(ix+2,ix+3,ix+4),(ix+3,ix,ix+4)])
   w=U(.003,.0083);length=U(.017,.047)
   for zed in range(4):
    t=angle+2.39*zed
    ux,uy=polar(xx,yy,rad*U(.03,.211),t)
    blade(ux,uy,z0+U(-.014,.013),length,w,t+HALF,U(.002,.022))
   add(shade,v,f)
 # A feathered point just below full height.
 for j0 in range(5):
  ellipsoid(leafmats[m],0,0,.912+j0*.019,.01-.00167*j0,.009-.00142*j0,.037,6,4,.52)
 return flush('Cupressus sempervirens • mature %02d'%j,True)
mature_cypress=[fastigiate(i)for i in range(3)]
