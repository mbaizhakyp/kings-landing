# Domestic-scale ornaments, applied only to the occupied courts and gatehouses.
incense=surface('01 • Blood-red silk',(.214,.012,.016),weather=.614,rough=.51)
braid=surface('01 • Thread of gold',(.692,.361,.076),weather=1.61,rough=.58,metal=.24)
wine=surface('01 • Faded scarlet',(.261,.038,.021),weather=1.3)
cloth_dark=surface('01 • Night-blue silk',(.015,.028,.052),weather=.46)
umber=surface('01 • Blackened timber',(.066,.035,.018),weather=.55)
salmon=surface('01 • Burnished red tile',(1.58,1.67,1.47),'clay_roof_tiles',3.77,.028,.67,.21,object_color=(.362,.109,.05))
mortar=surface('02 • Dressed masonry',(1.,.911,.79),'medieval_blocks_03',3.36,.026,.78,.221,object_color=(.482,.435,.294))
wool=surface('05 • Parchment silk',(.836,.656,.404),weather=.81)
def hanging(x,y,z,r,w=2.3,h=6.,base=incense,edge=braid,taper=.088,royal=True):
 # Bracketed crossbar, woven colored edges, gathered cloth and tail.
 def pt(u,d,H):return (*shift(x,y,u,d,r),z+H)
 def warp(u,v,offset=0.):
  d=-.304*w+(sin(u*24+v*1.69)*.034+sin(11.4*u-v*2)*.038)*w
  d-=v*(.146+.049*cos(u*7+v*11))*w+offset
  H=-v*h+v**6*abs(u)*taper*h*2
  return pt(u*w+v**3*.056*w,d,H)
 v=[];f=[]
 nx=22;ny=12
 beam(iron,pt(-w*.624,-.275*w,.048),pt(w*.624,-.275*w,.048),.061*w/2,None,8)
 for k in [-1,1]:
  xx=pt(k*w*.628,-.275*w,.048);ellipsoid(edge,*xx,w*.063,w*.063,w*.063,8,4)
  beam(iron,pt(k*w*.419,-.276*w,.047),pt(k*w*.419,.226,.047),.069)
  beam(iron,pt(k*w*.419,-.275*w,.047),pt(k*w*.419,0,-.648),.048)
 for j in range(ny):
  for i in range(nx):
   t=i/nx-.5;a=(i+1)/nx-.5;q=j/ny;p=(j+1)/ny
   color=edge if i in (1,nx-2) or j==ny-2 else base
   add(color,[warp(t,p),warp(a,p),warp(a,q),warp(t,q)],[(0,1,2,3)])
 if royal:
  band=w/h
  for j in range(20):
   t=-.288+j*.0288;a=t+.0288
   add(edge,[warp(t,.256+band*.136,.008),warp(a,.256+band*.136,.008),warp(a,.256+band*.194,.008),warp(t,.256+band*.194,.008)],[(0,1,2,3)])
  for j in range(5):
   u=(j-2)*.119;v=.256-band*(.143+.099*(1-abs(u)/.238))
   add(edge,[warp(u-.071,.256+band*.137,.011),warp(u+.071,.256+band*.137,.011),warp(u+u*.14,v,.011)],[(0,1,2)])
def oriel(x,y,z,r,w=3.6,h=6.8,mat=redstone,top=slate):
 def xy(X,Y):return shift(x,y,X,Y,r)
 outline=[xy(a*w,t*w)for a,t in [(-.5,.121),(-.5,-.21),(-.295,-.469),(.295,-.469),(.5,-.21),(.5,.121)]]
 # Faces from below are visible over the sea.
 support=[xy(a*w,t*w)for a,t in [(-.283,.114),(-.292,-.03),(-.26,-.064),(.26,-.064),(.292,-.03),(.283,.114)]]
 slab(mat,support,z-1.731,1.789,outline)
 slab(mat,outline,z,w*.221+h)
 for i in [0,1,2,3,4]:
  A=outline[i];C=outline[i+1];t=along(A,C);L=span(A,C)
  for a in [.34,h-1.04,h+.29]:
   wallstrip(rust,A,C,z+a,.59,.26)
  X,Y=shift(*midway(A,C),0,-.076,t)
  if i==2:
   for off in [-.243,.243]:vents(*polar(X,Y,L*off,t),z+.851,t,L*.37,h-2.12,trim,True)
  else:vents(X,Y,z+.851,t,L*.57,h-2.13,rust)
  column(rust,*A,z+.35,h,.195)
 cap=[xy(.03*a,-.067*w+.04*t)for a,t in [(-.5,.12),(-.5,-.21),(-.29,-.469),(.29,-.469),(.5,-.21),(.5,.12)]]
 slab(top,outline,z+w*.221+h-.02,1.94,cap)
def loggia(x,y,z,r,span0,H,arches,material,accent,depth=3.,parapet=True):
 def p(x0,y0):return shift(x,y,x0,y0,r)
 a=span0/arches
 box(material,*p(0,depth*.5),z-.316,span0+.32,depth+.65,.46,r)
 for i in range(arches+1):
  u=(i-arches/2)*a
  if i in [0,arches]:box(material,*p(u,0),z,.78,1.04,H,r)
  else:column(accent,*p(u,0),z,H-a*.437,.294)
  if i==arches:break
  P=p(u+a*.5,-.372)
  segment_arch(material,*P,z+H-1.45*a,a+.04,1.45*a,r,.747,.032)
  archivolt(accent,*p(u+a*.5,-.516),z+H-.62*a-.61,a-.19,.62*a,r,.149,.98,.033,11)
  if i%2==0:
   portal(wood,*p(u+a*.5,depth-.101),z,1.82,3.2,r,.278,.25)
   archivolt(accent,*p(u+a*.5,depth-.31),z,1.82,3.2,r,.18,.4,.25)
  else:vents(*p(u+a*.5,depth-.109),z+1.17,r,1.38,2.89,accent)
 box(material,*p(0,depth/2),z+H-.117,span0+1.14,depth+1.13,.62,r)
 box(accent,*p(0,depth/2),z+H+.403,span0+1.57,depth+1.36,.236,r)
 if parapet:rail(p(-span0/2,-.15),p(span0/2,-.15),z+H+.64,accent,.824,1.054)
def gallery_bay(x,y,z,r,w,h,m=redstone):
 def p(u,d):return shift(x,y,u,d,r)
 for i in range(4):
  k=(i-1.5)/4*w
  box(m,*p(k,-.288),z-1.191,w*.083,.845,1.416,r)
  beam(m,(*p(k,-.09),z-1.58),(*p(k,-1.5),z),.247,.39)
 box(m,*p(0,-.873),z,w,2.18,.41,r)
 box(trim,*p(0,-.89),z+.36,w+.29,2.36,.16,r)
 rail(p(-w/2,-1.81),p(w/2,-1.81),z+.52,rust,.79,1.26)
 for sign in [-1,1]:rail(p(sign*w*.491,-1.81),p(sign*w*.491,.01),z+.52,rust,.69,1.26)
def double_lancet(x,y,z,r,w,h,mat=trim,darkmat=glass):
 def p(u,d):return shift(x,y,u,d,r)
 portal(black,*p(0,-.031),z,w,h,r,.19,.65)
 for side in [-1,1]:
  X,Y=p(side*w*.222,-.104)
  portal(darkmat,X,Y,z+.128,w*.38,h-w*.328,r,.24,.61)
  archivolt(mat,*p(side*w*.222,-.217),z+.136,w*.38,h-w*.328,r,.092,.31,.61,8)
  for k in [1,2]:
   box(lead,*p(side*w*.222,-.162),z+k*h*.261,w*.411,.098,.087,r)
 archivolt(mat,*p(0,-.267),z,w,h,r,max(.135,w*.096),.38,.65,14)
 box(mat,*p(0,-.126),z-.163,w*1.39,.695,.19,r)
def canopy(x,y,z,r,w,d,hs,cloth,trim0):
 def q(a,t,h):return (*shift(x,y,a,t,r),z+h)
 for a in [-.49,.49]:
  for t in [-.485,.485]:beam(timber,q(w*a,d*t,-.048),q(w*a,d*t,hs+.094),.076)
 for side in [-1,1]:
  beam(timber,q(-w/2,side*d/2,hs),q(w/2,side*d/2,hs),.089)
 for i in range(15):
  a=w*(i/15-.5);b0=a+w/15;mat=cloth if i%2==0 else trim0
  for side in [-1,1]:
   v=[q(a,0,hs+1.24),q(b0,0,hs+1.24),q(b0,side*d*.29,hs+.365),q(a,side*d*.29,hs+.365),q(a,side*d*.5,hs),q(b0,side*d*.5,hs),q(b0,side*d*.5,hs-.23),q((a+b0)*.5,side*d*.5,hs-.58),q(a,side*d*.5,hs-.23)]
   add(mat,v,[(0,1,2,3),(3,2,5,4),(4,5,6,7,8)])
 for a in [-.48,.48]:
  xx,yy=shift(x,y,w*a,0,r);cyl(brass,xx,yy,z-.01,.081,hs+1.57,7);ellipsoid(gold,xx,yy,z+hs+1.534,.135,.135,.169,8,5)
# Stained and leaded glass with projecting stone tracery. All dimensions are metres.
raven=surface('04 • Cathedral glass I',(.041,.105,.132),rough=.193,metal=.64,weather=.87)
aqua_glass=surface('04 • Cathedral glass II',(.085,.197,.251),rough=.238,metal=.48,weather=1.27)
amber_glass=surface('04 • Cathedral glass III',(.25,.14,.059),rough=.206,metal=.43,weather=.89)
def traceries(x,y,z,r,w,h,mat=trim,palette=(glass,raven),columns=3):
 def p(u,d):return shift(x,y,u,d,r)
 def pt(u,d,high):return (*p(u,d),z+high)
 portal(black,*p(0,-.061),z,w,h,r,.14,.62)
 archivolt(mat,*p(0,-.447),z-.049,w+.16,h+.106,r,.138,.561,.62,18)
 archivolt(mat,*p(0,-.292),z,w-.082,h-.078,r,.11,.331,.62,18)
 box(mat,*p(0,-.224),z-.163,w+.765,.791,.218,r)
 step=(w-.221)/columns
 for j in range(columns):
  u=(j-(columns-1)*.5)*step;W=step-.064
  H=h-.587*w-.3
  portal(palette[j%len(palette)],*p(u,-.127),z+.11,W,H,r,.13,.55)
  archivolt(mat,*p(u,-.174),z+.11,W,H,r,.052,.19,.55,10)
  # Narrow horizontal cames and braces
  for k in range(1,int(H/1.096)):
   hh=1.09*k
   if hh>H-W*.59:continue
   box(iron,*p(u,-.158),z+.134+hh,W,.059,.047,r)
  for delta in [-.194,.194]:
   box(lead,*p(u+delta*W,-.152),z+.124,.035,.038,H-.175*W,r)
 Z=h-.43*w
 for j in range(4):
  t=tau*j/4;xx=.092*w*cos(t);zz=Z+.092*w*sin(t)
  plane_ring(palette[(j+1)%len(palette)],pt(xx,-.122,zz),.001,.089*w,r,12)
  plane_ring(mat,pt(xx,-.141,zz),.082*w,.095*w,r,12)
 plane_ring(mat,pt(0,-.184,Z),.181*w,.207*w,r,24)
 ellipsoid(brass,*pt(0,-.187,Z),.029*w,.029*w,.029*w,8,5)
def scupper(x,y,z,r,mat=rust,water=False):
 def pt(u,d,h):return (*shift(x,y,u,d,r),z+h)
 beam(mat,pt(0,.09,-.668),pt(0,-.842,.033),.243,.326)
 box(mat,*shift(x,y,0,-.572,r),z,.51,1.34,.244,r)
 for i in [-1,1]:box(mat,*shift(x,y,i*.224,-.621,r),z+.19,.133,1.39,.186,r)
 if water:beam(iron,pt(0,-1.29,.221),pt(0,-1.304,-.221),.081)
