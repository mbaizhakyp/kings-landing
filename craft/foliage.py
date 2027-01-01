# Trees are real instanced meshes including branch forks and broken foliage edges.
seed(4495)
stage('02  |  Cypress, holm oak and umbrella pine')
def leaves(x,y,z,a,d,h,mat,amount,rad=.039):
 ellipsoid(mat,x,y,z,a*.805,d*.774,h*.692,8,4,.319,U(0,tau))
 for i in range(amount):
  u=U(0,tau);v=U(-1,1);rho=U(.56,1.187);co=sqrt(1-v*v)
  X=x+rho*a*co*cos(u);Y=y+rho*d*co*sin(u);Z=z+v*h*rho
  t=u+U(-1.46,1.46)
  m=pick([mat,mat,mat,leafmats[1],leafmats[3],leafmats[5]])
  w=U(.597,1.34)*rad
  p=(*polar(X,Y,-w,t),Z-U(.0,.8)*w);q=(*polar(X,Y,w,t),Z+U(-.38,.58)*w)
  c=(*polar(X,Y,.64*w,t-HALF),Z-U(.1,.5)*w);e=(*polar(X,Y,.67*w,t+HALF),Z+U(.25,.68)*w)
  add(m,[p,c,q,e],[(0,1,2),(0,2,3)])
def italian(k):
 N=15;A=U(.061,.098)
 beam(timber,(0,0,-.055),(0,0,.92),.017,.005,8)
 m=pick([leafmats[0],leafmats[1],leafmats[8],leafmats[9]])
 lathe(m,0,0,[(.08,.028),(.15,A),(.44,A*.86),(.69,A*.62),(.86,A*.28),(1,.003)],12,.236)
 spiral=U(0,tau)
 for j in range(84):
  u=j/84;t=spiral+2.4*j
  a=A*(1-u**2.2)*U(.75,1.23);z=mix(.145,.968,u)
  x,y=polar(0,0,a*.74,t);m2=pick([m,m,m,leafmats[9],leafmats[1]])
  leaves(x,y,z,.51*a,.48*a,U(.052,.083)*(1-.56*u),m2,35,.0106)
 return flush('Cupressus %02d'%k,True)
def oak(k,umbrella=False):
 crown=U(.55,.75) if umbrella else U(.23,.42);lean=U(-.105,.1)
 head=Vector((lean,0,crown));m=pick([2,5,9] if umbrella else [2,3,4,5,6])
 beam(timber,(0,0,-.09),(lean*.32,.026,crown*.6),.045,.029,9)
 beam(timber,(lean*.32,.026,crown*.59),head,.03,.023,8)
 for j in range(9):
  t=2.4*j;radius=U(.19,.498)*(1-j/13)
  a=Vector((lean,0,crown*U(.79,1.09)))
  point=Vector((*polar(lean,0,radius,t),(.8+U(.027,.12)*j/9+U(-.04,.04)) if umbrella else U(.52,.78)+j*.017))
  joint=Vector(midway(a,point,U(.35,.57)));joint[2]-=U(.03,.083)
  beam(timber,a,joint,.017,.011,6);beam(timber,joint,point,.011,.006,6)
  for i in range(6):
   u=t+i*2.4;X,Y=polar(point[0],point[1],U(.025,.172),u)
   Z=point[2]+(U(-.045,.05) if umbrella else U(-.103,.119))
   beam(timber,point,(X,Y,Z),.007,.0016,5)
   leaves(X,Y,Z,U(.096,.166),U(.085,.138),U(.038,.08) if umbrella else U(.084,.129),leafmats[pick([m,m,m,m,1,2,3,5])],93,U(.014,.023))
 return flush(('Pinus pinea ' if umbrella else 'Holm oak ')+str(k),True)
def distant_woods(k):
 seed(83433+k*63)
 m=pick([0,1,1,2,3,5,7,8,9])
 beam(timber,(0,0,-.093),(.028,0,.59),.035,.015,6)
 # Trees on the opposite shore are seen from hundreds of metres. Asymmetric,
 # multi-lobed canopies with sparse outlying sprays hold detail at the skyline.
 for j in range(11):
  a=U(.141,.284);t=j*2.4;r=U(.11,.33)
  cx,cy=polar(.028,0,r,t)
  cz=U(.57,.84)-r*.194+.085*sin(t+.41*k)
  if j==10:cx=cy=.026;cz=.886
  beam(timber,(.021,0,.312),(cx,cy,cz),.011,.004,4)
  colr=leafmats[pick([m,m,m,0,1,2,5])]
  ellipsoid(colr,cx,cy,cz,a*1.119,a*.898,a*.797,9,5,.195,t)
  for f in range(6):
   u=f*2.4+.78*k;dx=U(.741,1.127)
   xx,yy=polar(cx,cy,a*dx,u)
   h=cz+a*U(-.416,.592)
   m1=leafmats[pick([m,m,m,1,2,8])]
   ellipsoid(m1,xx,yy,h,a*.526,a*.579,a*.489,6,3,.296,u)
   for j0 in range(13):
    ang=U(0,tau);cx1,cy1=polar(xx,yy,a*U(.175,.684),ang)
    z=h+a*U(-.47,.66);w=a*U(.094,.277)
    p=(*polar(cx1,cy1,-w,ang),z-w*.381)
    q=(*polar(cx1,cy1,w,ang),z+w*.547)
    o=(*polar(cx1,cy1,w*.76,ang+HALF),z+w*.632)
    g=(*polar(cx1,cy1,w*.71,ang-HALF),z-w*.418)
    add(m1,[p,g,q,o],[(0,1,2),(0,2,3)])
 return flush('Holm woodland %02d'%k,True,True)
def coppice(k):
 mat=pick([0,1,1,2,3,5,7,8,9])
 for j in range(16):
  a=U(.085,.21);t=j*2.398
  l=U(.096,.43)*(1-j*.0293)
  xx,yy=polar(0,0,l,t);h=U(.58,.994)-l*.63
  beam(timber,(0,0,-.03),(xx,yy,h),.017,.0048,5)
  for z in range(3):
   X,Y=polar(xx,yy,a*U(.19,.723),t+z*tau/3)
   leaves(X,Y,h-U(-.015,.194),a*U(.68,1.012),a*.82,a*U(.62,1.19),leafmats[pick([mat,mat,mat,mat,1,2,3])],24,.042)
 return flush('Macchia %02d'%k,True)
cypresses=[italian(i) for i in range(4)]
pines=[oak(i,True) for i in range(4)]
olives=[oak(i) for i in range(5)]
thickets=[coppice(i)for i in range(7)]
valley=[distant_woods(i)for i in range(9)]
shrubbery=[lib['shrub_02.'+str(j)]for j in range(4)]
def plant(mesh,x,y,z,h,w=1,d=1,angle=None):
 return instance(mesh,(x,y,z),(h*w,h*d,h),U(0,tau) if angle is None else angle)
def tree(x,y,z,h,kind='cypress'):
 l={'cypress':cypresses,'pine':pines,'oak':olives,'scrub':thickets,'bush':shrubbery}[kind]
 w=U(.89,1.17)
 if kind=='cypress' and 'mature_cypress' in globals() and (group.name[:2] in ['03','04']):
  return plant(pick(mature_cypress),x,y,z,h,w,w*U(.86,1.11))
 if kind=='oak' and 'island_tree_02.0' in lib and ((x*x+y*y<22000 and (x+y)%3>.648) or group.name.startswith('04')):
  return plant(lib['island_tree_02.0'],x,y,z-.155,h*.849,1.395,1.37)
 return plant(pick(l),x,y,z,h,w,w*U(.87,1.08))
def lowbush(x,y,z,h):
 return plant(pick(thickets),x,y,z-.27*h,h,U(1.04,1.68),U(1.06,1.61))
