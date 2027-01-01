def merlons(m,A,C,z,w=.72,pitch=2.48,H=1.26,cap=None):
 length=span(A,C);r=along(A,C);n=max(1,round(length/pitch));step=length/n
 for j in range(n):
  x,y=midway(A,C,(j+.5)/n);box(m,x,y,z,step*.56,w,H,r)
  if cap:box(cap,x,y,z+H-.036,step*.6,w+.08,.136,r)
def cornice(m,x,y,z,a,d,r=0,th=.64):
 for o,t,h in [(0,.34,.29),(.29,.56,.13),(.42,.78,.35),(.77,1,.23)]:
  box(m,x,y,z+o*th,a+2*t*th,d+2*t*th,th*h,r)
def block_battlement(m,x,y,z,a,d,r=0,both=True):
 for A,C in closed(rect(x,y,a-.65,d-.65,r)):
  merlons(m,A,C,z,.72,2.4,1.25,trim if both else None)
def banner(x,y,z,L,H,r=pi,m=flag,notch=.14):
 cyl(brass,x,y,z-H-4.7,.063,H+5.07,7)
 ellipsoid(gold,x,y,z+.42,.161,.161,.205,7,4)
 v=[];f=[];phase=U(-pi,pi)
 for j in range(8):
  t=j/7
  for k in range(19):
   a=k/18;u=L*a*(1-notch*2*min(t,1-t)*a**5)
   w=sin(a*8.6+t*1.91+phase)*L*.096*a**.75+sin(a*17.9-t*3.17)*L*.023*a
   v.append((*shift(x,y,u,w,r),z-t*H-a*H*.12+H*.125*sin(a*5.69+t*.51)*a))
 add(m,v,gridfaces(19,8))
def vents(x,y,z,r,w=1,h=2,mat=trim,border=True):
 # Local negative Y is out.
 portal(black,x,y,z,w,h,r,.16,.56)
 if border:
  archivolt(mat,*shift(x,y,0,-.049,r),z,w,h,r,max(.074,w*.104),.257,.56,8)
  box(mat,x,y,z-.164,w*1.38,.62,.19,r)
 if border and h>2.14 and w>.615 and 'group' in globals() and group.name[:2] in ['03','04']:
  # The reveal projects toward the light. Dark mullions are separate from the glazing.
  def q(a,d):return shift(x,y,a,d,r)
  portal(glass,*q(0,-.036),z+.062,w*.881,h-.144,r,.152,.482)
  for i in [-1,1]:
   box(mat,*q(i*w*.492,-.071),z,.105,.266,h-.654*w,r)
  box(lead,*q(0,-.081),z+.039,.047,.111,h-.17,r)
  for j in range(1,max(3,int(h/.52))):
   H=j*(h-w*.39)/max(3,int(h/.52))
   box(lead,*q(0,-.084),z+H,w*.945,.059,.048,r)
def battlement(m,x,y,z,r,count=0,cap=True,phase=0):
 count=count or max(9,round(tau*r/2.39))
 for i in range(count):
  t=i*tau/count+phase;u,v=polar(x,y,r-.413,t)
  box(m,u,v,z,.876,tau*r/count*.535,1.23,t)
  if cap:box(trim if m==wall else m,u,v,z+1.204,.96,tau*r/count*.574,.151,t)
def watch(x,y,bottom,R0,top,m=wall,roof='batt',rich=True,bannered=False,N=12):
 r=R0;z=top;u=max(.7,min(1.45,r/5));a=pi/N
 rim=trim if m in (wall,cream,mosswall) else rust
 section=[(bottom,r*1.14),(min(bottom+(z-bottom)*.33,z-6.2*u),r),(z-5.94*u,r),(z-5.64*u,r+.28*u),(z-5.53*u,r+.38*u),(z-5.31*u,r+.49*u),(z-4.97*u,r+.76*u),(z-.8*u,r+.76*u),(z-.51*u,r+1.17*u),(z,r+1.17*u)]
 lathe(m,x,y,section,N,angle=a)
 for off,rad,h,mat in [(-6.18,.23,.28,rim),(-5.15,.93,.29,rim),(-1.26,.92,.17,rim),(-.61,1.22,.26,rim),(0,1.21,.22,rim)]:
  cyl(mat,x,y,z+off*u,r+rad*u,h*u,N,a)
 for i in range(N):
  t=i*tau/N;q=t+HALF
  X,Y=polar(x,y,(r+.76*u)*cos(a)+.039,t)
  if rich:
   vents(X,Y,z-4.38*u,q,min(.98*u,r*.31),2.62*u,rim,False)
   for side in [-1,1]:box(rim,*polar(X,Y,side*min(.61*u,r*.196),q),z-4.59*u,.18*u,.204*u,2.91*u,q)
   box(rim,X,Y,z-4.57*u,1.42*u,.59*u,.25*u,q)
   if r>4.8:box(rim,*polar(x,y,r+.733*u,t+a),z-4.97*u,.36*u,.38*u,3.83*u,q+a)
  else:box(black,X,Y,z-4.28*u,min(1,r*.31),.206,2.47*u,q)
  if i%2==0:
   X,Y=polar(x,y,r*cos(a)+.043,t)
   for j in range(1,max(2,int((top-bottom-2)/8))):
    f=z-5.87*u-j*7.7
    if f<bottom+.26*(top-bottom) or f<bottom+2.2:break
    if j%2 and rich and r>=5.2:
     for d in [-.59,.59]:vents(*polar(X,Y,d,q),f,q,.623,2.22,rim,False)
    else:box(black,X,Y,f,.316,.19,1.81,q)
 if roof in ('batt','flat'):
  cyl(m,x,y,z,r+.886*u,.5,N,a)
  if roof=='batt':battlement(m,x,y,z+.46,r+.87*u,N if r<5.55 else N*2,rich,a/2)
 else:
  covering=slate if roof=='slate' else (gold if roof=='gold' else copper)
  rr=r+1.36*u;hh=r*.54
  lathe(covering,x,y,[(z+.18*u,rr),(z+.3*u,rr),(z+.47*u,rr*.81),(z+hh,.28)],N,angle=a)
  if rich:
   for i in range(N):
    t=a+i*tau/N;beam(lead,(*polar(x,y,rr,t),z+.3*u),(x,y,z+hh+.12),.093,.067,5)
   cyl(brass,x,y,z+hh-.2,.087,1.23,7)
 if bannered:banner(x,y,z+(7.1 if roof=='batt' else 9.4),5.7,2.41,2.95)
def parapet(A,C,z,m=wall,w=1.62,rich=True):
 r=along(A,C)
 wallstrip(m,A,C,z-1.84,w,2.01);wallstrip(trim,A,C,z-.28,w+.32,.361)
 merlons(m,A,C,z+.05,w*.53,2.45,1.2,trim if rich else None)
def curtain(A,C,z,Z,m=wall,width=3.2,rich=False,interior=False):
 L=span(A,C);r=along(A,C)
 wallstrip(m,A,C,z,width,Z-z)
 wallstrip(trim,A,C,Z-.92,width+.89,.35)
 wallstrip(m,A,C,Z-.63,width+.76,.53)
 wallstrip(trim,A,C,Z-.17,width+1,.24)
 if rich:
  N=max(1,int(L/1.77))
  for i in range(N):
   u=(i+.5)/N;X,Y=shift(*midway(A,C,u),0,-width*.5,r)
   box(m,X,Y,Z-2.31,.55,.74,1.42,r)
   box(trim,X,Y,Z-1.54,.71,.86,.28,r)
   if i%5==0 and Z-z>7:box(dark,X,Y,Z-6.11,.31,.27,1.64,r)
 for sign in ([-1,1] if interior else [-1]):
  P=shift(*A,0,sign*(width*.5-.364),r);Q=shift(*C,0,sign*(width*.5-.364),r)
  wallstrip(m,P,Q,Z,.83,.63);merlons(m,P,Q,Z+.55,.867,2.36,1.18,trim if rich else None)
def enclosure(P,base,deck,m=wall,rampart=4.5,rich=True,stone=paving,depth=3.3,towers=()):
 # Ramparts follow CCW perimeter and keep the internal court level.
 slab(m,P,base,deck-base)
 slab(stone,P,deck-.066,.082)
 for j,(A,C) in enumerate(closed(P)):
  curtain(A,C,deck-1.5,deck+rampart,m,depth,rich)
  if j in towers:
   t=towers[j]
   watch(*A,base-.16,t[0],deck+t[1],m,t[2] if len(t)>2 else 'batt',rich,t[3] if len(t)>3 else False)
def rail(A,C,z,m=trim,n=1.18,h=1.34):
 r=along(A,C);N=max(2,round(span(A,C)/n))
 wallstrip(m,A,C,z,.42,.185);wallstrip(m,A,C,z+h-.19,.447,.217)
 for j in range(N+1):
  P=midway(A,C,j/N)
  if j%6==0 or j==N:
   box(m,*P,z,.62,.62,h+.06,r);box(m,*P,z+h+.04,.74,.74,.14,r)
  else:
   lathe(m,*P,[(z+.12,.173),(z+.41,.121),(z+.54,.186),(z+h-.32,.093),(z+h-.17,.178)],7)
def frame_gate(x,y,z,r,w=5,h=8,mat=trim,gate=wood,palisade=True):
 def p(u,d):return shift(x,y,u,d,r)
 portal(black,*p(0,-.11),z-.02,w+.28,h+.184,r,.5,.2)
 portal(gate,*p(0,-.164),z,w,h,r,.32,.2)
 for j in range(3):archivolt(mat,*p(0,-.28-.09*j),z,w+.36+j*.59,h+.18+j*.295,r,.264,.57+.09*j,.2,16)
 for side in [-1,1]:
  X,Y=p(side*(w/2+1.37),-.4);column(mat,X,Y,z,h*.83,.38,10)
  box(mat,X,Y,z,.98,1.22,1.18,r);box(mat,X,Y,z+h*.81,1.216,1.44,.43,r)
 if palisade:
  for j in range(17):
   u=w*(j/17-.47)
   top=h-w*.62*(1-sqrt(max(0,1-(u*2/w)**2)))-.37
   box(iron,*p(u,-.201),z,.087,.107,top,r)
  for j in range(1,6):box(iron,*p(0,-.242),z+h*j*.113,w,.11,.117,r)
def viaduct(A,C,z,top,width,arches=3,m=wall):
 r=along(A,C);L=span(A,C);step=L/arches;b=min(3.9,step*.29);a=step-b
 for j in range(arches+1):
  P=midway(A,C,j/arches);box(m,*P,z,b,width,top-z,r)
  box(trim,*P,top-a*.57-1.36,b+.48,width+.54,.48,r)
  if j<arches:
   Q=midway(A,C,(j+.5)/arches)
   segment_arch(m,*shift(*Q,0,-width*.5,r),top-a-1.1,a,a+1.1,r,width,.03)
   for i in [-1,1]:
    X,Y=shift(*Q,0,i*(width/2+.13),r)
    archivolt(trim,X,Y,top-a-1.1,a,a+.5,r,.39,.33,.03,16)
 wallstrip(trim,A,C,top-.26,width+.66,.48)
 for side in [-1,1]:
  P=shift(*A,0,side*(width/2-.166),r);Q=shift(*C,0,side*(width/2-.166),r)
  wallstrip(m,P,Q,top,.56,1.46);wallstrip(trim,P,Q,top+1.4,.72,.19)
