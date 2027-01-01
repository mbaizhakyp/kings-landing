shutters=[surface('06 • Faded shutters '+str(i),v,weather=.75) for i,v in enumerate([(.086,.113,.091),(.18,.193,.15),(.084,.092,.093),(.248,.129,.073),(.122,.161,.173),(.254,.227,.158)])]
claypot=surface('06 • Chimney pots',(.26,.118,.057),rough=.73)
faded=surface('06 • Old canvas',(.5,.389,.26),weather=.45)
awningcloth=[faded,linen,ochre,blue,flag]
def awning(x,y,z,width,r,m=linen,D0=2.28,post=True):
 def a(u,d,h):return (*shift(x,y,u,d,r),z+h)
 for side in [-1,1]:
  t=side*width/2;beam(timber,a(t,0,-1.16),a(t,-D0,-.658),.062,None,5)
  if post:beam(timber,a(t,-D0,-.814),a(t,-D0,-3.79),.068,None,5)
 beam(timber,a(-width/2,-D0,-.66),a(width/2,-D0,-.66),.085,None,5)
 for i in range(9):
  u=width*(i/9-.5);v=u+width/9
  pattern=m if i%2==0 else linen
  add(pattern,[a(u,0,0),a(u,-D0*.51,-.469),a(u,-D0,-.64),a(u,-D0,-.84),a((u+v)*.5,-D0,-.94),a(v,-D0,-.84),a(v,-D0,-.64),a(v,-D0*.51,-.469),a(v,0,0)],[(0,1,7,8),(1,2,6,7),(2,3,4,5,6)])
def chimney(x,y,eaves,w,h,mat):
 box(mat,x,y,eaves,w,w*.93,h)
 for dh in [.67,.16]:
  box(trim,x,y,eaves+h-dh,w+.2,w+.14,.145)
 for i in range(pick([1,1,1,2])):
  X=x+(i-.27)*w*.456
  cyl(claypot,X,y,eaves+h,.173,.47,8);cyl(claypot,X,y,eaves+h+.44,.217,.14,8);cyl(black,X,y,eaves+h+.573,.15,.011,8)
def balcony(x,y,z,w,m=timber,rich=False):
 box(m,x,y-.679,z,w,1.47,.217)
 for xx in [x-w*.42,x+w*.42]:
  beam(m,(xx,y,z-.89),(xx,y-1.22,z),.115,None,5)
 for j in range(2):box(m,x,y-1.328,z+.29+.881*j,w,.128,.127)
 for j in range(2):
  X=x+(j-.5)*(w-.12);box(m,X,y-.7,z+1.17,.128,1.33,.12)
  for k in range(4):box(m,X,y-.11-.411*k,z+.2,.088,.088,1.01)
 for j in range(int(w/.326)):box(m,x-w/2+j*.326,y-1.328,z+.21,.071,.081,.97)
 if rich:box(claypot,x-.031,y-1.341,z+.892,w*.43,.32,.34);ellipsoid(leaf,x,y-1.297,z+1.22,w*.243,.27,.28,7,4,.24)
def kiosk(x,y,z,width,r,m,detail=True):
 def pos(a,d,h):return (*shift(x,y,a,d,r),z+h)
 for a in [-width*.5,width*.5]:
  for d in [-1.44,1.44]:cyl(timber,*pos(a,d,-.86),.063,3.36,6)
  for d in [-1.46,1.46]:beam(timber,pos(a,d,2.48),pos(a,0,3.14),.062)
 box(timber,*pos(0,-.944,-.21),width-.46,.87,1.,r);box(wood,*pos(0,-.94,.78),width,.996,.128,r)
 for i in range(11):
  u=width*(i/11-.5);v=u+width/11
  cloth=m if i%2==0 else linen
  add(cloth,[pos(u,-1.657,2.33),pos(v,-1.657,2.33),pos(v,0,3.17),pos(u,0,3.17),pos(v,1.67,2.28),pos(u,1.67,2.28),pos(u,-1.663,2.08),pos(v,-1.663,2.08)],[(0,1,2,3),(3,2,4,5),(6,7,1,0)])
 if detail:
  for j in range(4):
   X,Y,_=pos((j-1.5)*(width-.38)/4,-.96,1)
   box(wood,X,Y,z+.9,(width-.56)/4,.87,.21,r)
   mat=pick([flag,ochre,green,linen,claypot])
   for k in range(6):
    ellipsoid(mat,X+U(-.29,.29),Y+U(-.24,.24),z+1.101,.164,.141,.141,5,3,.18)
terracotta=surface('06 • Sun dried tile',(.863,.787,.847),'clay_roof_tiles_03',4.67,.027,.76,.168,object_color=(.38,.157,.082))
oldtile=surface('06 • Barrel tile',(.696,.722,.891),'clay_roof_tiles_02',3.87,.038,.657,.18,object_color=(.417,.193,.073))
crimson=surface('05 • Worn rose',(.34,.084,.052),weather=.27)
indigo=surface('05 • Dyed wool',(.057,.083,.155),weather=.49)
sunbleach=surface('05 • Tent linen',(.617,.538,.364),'plaster_stone_wall_02',1.9,.004,.927,.48,object_color=(.39,.307,.19))
greenpot=surface('06 • Glazed earthenware',(.098,.142,.088),rough=.25,weather=1.137)
def roof_pavilion(x,y,z,a,d,h,r,m):
 hip(m,x,y,z,a,d,h,r)
 corner=.39*min(a,d)
 for i in [-1,1]:
  for j in [-1,1]:
   beam(claypot,(*shift(x,y,i*a/2,j*d/2,r),z+.06),(*shift(x,y,i*(a/2-corner),0,r),z+h+.033),.154,.143)
 k=a*.5-corner
 if k>0:beam(claypot,(*shift(x,y,-k,0,r),z+h+.075),(*shift(x,y,k,0,r),z+h+.075),.154,None,9)
def shutters_open(x,y,z,r,w,h,m,shade=0,moulding=trim):
 def q(u,d):return shift(x,y,u,d,r)
 box(black,*q(0,-.013),z,w,.147,h,r)
 box(moulding,*q(0,-.107),z-.171,w+.441,.494,.167,r)
 box(moulding,*q(0,-.046),z+h,w+.41,.294,.144,r)
 box(timber,*q(0,-.091),z,.071,.067,h,r)
 box(timber,*q(0,-.087),z+h*.71,w,.067,.075,r)
 if chance()>.59:
  # Reflection of the upper sky
  panel(glass,*q(0,-.093),z+h*.756,w*.867,h*.226,r)
 for sign in [-1,1]:
  box(moulding,*q(sign*(w/2+.083),-.046),z,.123,.264,h,r)
  t=sign*(pi-shade)+r
  X,Y=polar(*q(sign*(w/2+.036),-.216),-sign*w*.253,t)
  box(m,X,Y,z,.482*w,.086,h,r-sign*shade)
  for k in [-1,1]:
   U0,V0=shift(X,Y,0,-.049,r-sign*shade)
   box(timber,U0,V0,z+.5*h+k*.33*h,.44*w,.047,.074,r-sign*shade)
  if shade<HALF:
   for j in [-1,1]:
    box(timber,*shift(X,Y,j*.091*w,-.045,r-sign*shade),z,.017,.022,h,r-sign*shade)
def handrail(x,y,z,r,w,m=timber,rich=False):
 def q(u,d):return shift(x,y,u,d,r)
 for j in range(5):
  box(wood,*q(0,-.17-j*.282),z,w,.263,.116,r)
 for sign in [-1,1]:
  for t in [.31,.998]:box(m,*q(sign*w*.482,-.69),z+t,.115,1.37,.092,r)
  for k in range(6):box(m,*q(sign*w*.482,-.132-.244*k),z+.107,.058,.061,.94,r)
  beam(m,(*q(sign*w*.39,0),z-.91),(*q(sign*w*.39,-1.25),z),.116)
 for t in [.319,.998]:box(m,*q(0,-1.348),z+t,w,.144,.117,r)
 for j in range(1,round(w/.22)):
  XX,YY=q(w*(j/round(w/.22)-.5),-1.338)
  if rich:lathe(m,XX,YY,[(z+.093,.04),(z+.32,.05),(z+.522,.069),(z+.82,.033),(z+1.02,.059)],7)
  else:box(m,XX,YY,z+.094,.066,.082,.986,r)
def bigpot(x,y,z,h,m=claypot,plants=True):
 lathe(m,x,y,[(z+h*k,h*r)for k,r in [(0,.189),(.11,.26),(.23,.317),(.55,.36),(.72,.341),(.87,.289),(.889,.365),(.926,.376),(.953,.353),(.971,.321),(.913,.271)]],16)
 for sign in [-1,1]:
  cable(m,[(x+sign*h*r,y,z+h*high)for r,high in [(.23,.904),(.398,.909),(.44,.81),(.437,.676),(.338,.53)]],.041*h)
 cyl(dark,x,y,z+h*.908,h*.264,h*.013,12)
 if plants:
  plant(pick(shrubbery),x,y,z+h*.781,h*U(.88,1.62),.786,.766)
def clothesline(A,C,sag=.73,mode=0):
 d=span(A,C);r=along(A,C)
 def q(t,off=0,H=0):
  P=midway(A,C,t)
  return (*shift(*P[:2],0,off,r),P[2]+H-sag*4*t*(1-t))
 cable(rope,[q(j/22)for j in range(23)],.024,5)
 n=round(d/(1.57 if mode==1 else 1.13))
 for k in range(1,n):
  if mode==1 and chance()<.37:continue
  t=k/n;w=U(.56,.872)/n;h=U(.747,1.31)
  colth=pick([faded,linen,wool,linen,sunbleach,blue,crimson,ochre] if mode==1 else [crimson,wool,braid,indigo])
  if mode:
   for j in range(7):
    u=(j/7-.5)*w;v=u+w/7
    def drape(a):
     return q(t+a,.158+.081*cos(a*8/w)+.127*sin(t*18.1),-h+.061*cos(a*11/w))
    add(colth,[q(t+u),q(t+v),drape(v),drape(u)],[(0,1,2,3)])
  else:
   add(colth,[q(t-w/2),q(t+w/2),q(t+w*.14,.133,-h*.58),q(t+.088*w,.151,-h*.91)],[(0,1,2),(2,3,0)])
def cask(x,y,z,w=.46):
 if group.name.startswith('06.1') and 'furnish' in globals():
  furnish('wine_barrel_01',x,y,z,w*2.387,(x+y)%tau)
  return
 h=w*2.57
 lathe(wood,x,y,[(z,w*.86),(z+h*.37,w),(z+h*.68,w),(z+h,w*.86)],11)
 for a in [.1,.29,.71,.91]:cyl(iron,x,y,z+a*h,w*(.903+.37*min(a,1-a)),.084,11)
def packing(x,y,z,w,r):
 if group.name.startswith('06.1') and 'furnish' in globals() and x%2>.61:
  furnish('wooden_crate_02',x,y,z,w*.618,r+HALF)
  return
 box(wood,x,y,z,w*1.24,w*.977,w*.93,r)
 for sign in [-1,1]:
  X,Y=shift(x,y,0,sign*w*.469,r)
  for j in range(2):box(timber,X,Y,z+j*w*.854,w*1.31,.127,.113,r)
  beam(timber,(*polar(X,Y,-w*.592,r),z+.047),(*polar(X,Y,w*.592,r),z+w*.899),.076,None,5)
def simplecart(i):
 # Timber handcarts with a dished pair of wheels and individual spokes.
 a=1.18;w=.687
 beam(iron,(0,-.977,.591),(0,.977,.591),.061,None,8)
 for s0 in [-1,1]:
  Y=s0*.83
  plane_ring(timber,(0,Y,.576),.469,.578,0,22)
  for j in range(24):
   t=tau*j/24;u=tau*(j+1)/24
   def pt(ang):return (.562*cos(ang),Y,.576+.562*sin(ang))
   beam(iron,pt(t),pt(u),.036,None,6)
   if j%2==0:beam(wood,(0,Y,.576),pt(t),.031,.026,6)
  beam(wood,(0,s0*.741,.576),(0,s0*.943,.576),.089,None,9)
  box(timber,.649,s0*.553,.623,4.041,.104,.14)
  for j in range(3):box(wood,0,s0*w,.812+.14*j,a*2+.04,.077,.111)
 for k in range(8):box(wood,0,-w+.081+k*.176,.741,a*2,.168,.064)
 for k in [-1,1]:
  box(wood,k*a,0,.81,.068,w*2,.307)
  for l in [-1,1]:box(timber,k*a,l*w,.735,.087,.084,.451)
 if i%3==0:
  for j in range(3):cask(.66*(j-1),0,.804,.316)
 elif i%3==1:
  for j in [-1,1]:packing(j*.493,0,.804,.752,.02)
 else:
  for j in range(24):
   ellipsoid(pick([linen,faded,wool]),U(-.871,.826),U(-.453,.432),U(1.,1.278),.294,.231,.251,7,4,.123,U(0,tau))
 return flush('Wagon • %02d'%i,True)
def goods(i):
 for k in range([2,3,1,4,3,3,2][i]):
  X=(k%2-.5)*.886;Y=(k//2-.5)*.866
  if i%3==0:cask(X,Y,-.082,U(.294,.419))
  elif i%3==1:packing(X,Y,-.092,U(.581,.792),U(-.047,.073))
  else:bigpot(X,Y,-.061,U(.625,1.112),pick([greenpot,claypot,ochre]),False)
 return flush('Consignment • %02d'%i,True)
def roof_stall(i):
 m=pick([ochre,linen,crimson,faded,blue,wool,wool,cloth_dark])
 kiosk(0,0,-.013,U(4.151,5.33),0,m)
 for j in range(2):
  cask((j*2-1)*1.923,.397,.002,U(.304,.393))
  if i%2:bigpot((j*2-1)*1.751,.415,.715,.5,claypot,False)
 return flush('Canvas stalls • %02d'%i,True)
def wayside_lamp():
 cyl(wood,0,0,-.497,.103,4.451,8)
 cyl(mortar,0,0,-.281,.234,.826,8)
 beam(wood,(-.22,0,3.78),(.86,0,3.78),.073)
 beam(wood,(0,0,3.183),(.671,0,3.794),.052)
 beam(iron,(.646,0,3.81),(.646,0,3.41),.027)
 lathe(copper,.646,0,[(3.26,.184),(3.312,.194),(3.424,.056)],6)
 lathe(amber_glass,.646,0,[(2.93,.149),(3.251,.167)],6)
 cyl(iron,.646,0,2.887,.174,.068,6)
 for k in range(6):
  t=tau*k/6;beam(iron,(*polar(.646,0,.157,t),2.907),(*polar(.646,0,.169,t),3.274),.018,None,5)
 return flush('Wrought iron • street lantern',True)
def workshop(i):
 # Small single-bay storerooms tucked below the residential eaves.
 h=U(3.179,4.292);w=U(4.786,5.831);d=U(3.759,4.714)
 m=pick(homes)
 box(m,0,0,-1.82,w,d,h+1.82)
 box(timber,0,0,h-.121,w+.41,d+.436,.212)
 hip(pick([oldtile,roofs[2],terracotta,roofs[4]]),0,0,h,w+.68,d+.743,1.23,0,.153 if i%2 else None)
 box(wood,w*.187,-d*.5,.016,1.753,.253,2.619)
 vents(-w*.259,-d*.5-.026,.89,0,.98,1.426,trim)
 if i%2:awning(-w*.116,-d*.5,h-.18,2.993,0,pick([wool,crimson,linen]),1.381,False)
 if i%3:chimney(w*.231,-.441,h,.641,1.713,wall)
 return flush('Workshop %02d'%i,True)
