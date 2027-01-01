# Three distinctive skyline details. The west hospice and a regional guild tower
# frame the outline of the domed sanctuary from the upper town.
if 'urban' not in env.get('EXCLUDE',''):
 stage('04.7  •  The west hospice and the old belfry',septgroup)
 seed(8791)
 def bellhouse(x,y,z,r,w,h,capH,m,cover,kind=0):
  def P(u,v):return shift(x,y,u,v,r)
  Z=z+h
  low=Z-w*1.231
  box(mosswall,x,y,z-11,w+.28,w+.28,12.764,r)
  box(m,x,y,z+1.62,w,w,low-z-1.37,r)
  for level,k in [(1.77,.821),(5.76,.356),(h*.381,.366),(h*.576,.316),(h-w*1.245,.872)]:
   box(trim,x,y,z+level,w+2*k,w+2*k,k,r)
   box(mortar,x,y,z+level+k-.027,w+1.38*k,w+1.38*k,.44*k,r)
  box(trim,x,y,low+.832,w+.97,w+.97,.336,r)
  for du in [-1,1]:
   for dv in [-1,1]:
    X,Y=P(du*(w*.5-.514),dv*(w*.5-.514))
    box(mortar,X,Y,z+.33,1.317,1.276,low-z+.151,r)
    for j in range(round((low-z-2.18)/1.241)):
     W=1.476 if j%2 else 1.214
     box(trim,X,Y,z+2.136+j*1.241,W,2.681-W,1.17,r)
    box(trim,X,Y,low+.68,1.293,1.283,Z-low-.708,r)
    column(m,*P(du*(w*.5-.064),dv*(w*.5-.064)),low+.888,Z-low-1.073,.439)
  # Open belfry, bell and timber yoke, visible from below.
  for j,(A,C) in enumerate(closed(rect(x,y,w,w,r))):
   t=along(A,C);M=midway(A,C)
   def q(u,d=0):return shift(*M,u,d,t)
   c=3 if kind else 2
   step=(w-1.34)/c
   for i in range(c):
    u=(i-(c-1)*.5)*step
    xx,yy=q(u,-.031)
    segment_arch(m,xx,yy,low+.961,step-.359,Z-low-.8,t,.863,.061)
    archivolt(trim,*q(u,-.171),low+1.03,step-.386,Z-low-1.687,t,.206,.431,.081,16)
    if i:
     column(mortar,*q(u-step*.5,.296),low+1.,Z-low-2.396,.372,10)
    for offset in [h*.413,h*.634]:
     if offset>low-z-3.3:continue
     double_lancet(*q(u,-.041),z+offset,t,min(1.914,w*.211),4.81,mortar)
    if i==kind%2:scupper(*q(u,-.212),low+.329,t,trim)
   if j in [0,2]:
    portal(wood,*q(0,-.013),z-.68,w*.383,5.463,t,.231,.046)
    archivolt(trim,*q(0,-.204),z-.688,w*.383,5.47,t,.417,.574,.041)
   for k in range(8):
    X,Y=q((k-3.5)*w/8.,-.158)
    box(trim,X,Y,Z-.847,.398,.951,.872,t)
    box(mortar,X,Y,Z-.31,.724,1.194,.291,t)
   for offset in [h*.306,h*.506]:
    box(m,*q(0,-.095),z+offset,w-.66,.36,.273,t)
  for i in [-1,1]:
   beam(timber,(*P(w*i*.388,-.482*w),Z-1.421),(*P(w*i*.388,.482*w),Z-1.421),.175,.175,6)
  box(timber,x,y,Z-1.946,w*.943,.392,.536,r)
  beam(iron,(*P(0,0),Z-1.841),(*P(0,0),Z-5.421),.087,None,8)
  bellZ=Z-1.86-w*.368
  lathe(brass,x,y,[(bellZ+.184,w*.17),(bellZ+.284,w*.211),(bellZ+.493,w*.201),(bellZ+.761,w*.166),(Z-2.89,w*.107),(Z-2.523,w*.092),(Z-2.443,.343)],24)
  ellipsoid(iron,x,y,bellZ+.047,.263,.263,.432,12,8)
  cornice(mortar,x,y,Z-.514,w+.213,w+.213,r,.869)
  crownw=w+2.251
  hip(cover,x,y,Z+.25,crownw,crownw,capH,r,crownw*.499)
  for P0 in rect(x,y,crownw,crownw,r):
   beam(lead if cover==slate else ridges,(*P0,Z+.33),(x,y,Z+capH+.324),.134,None,8)
  cyl(gold,x,y,Z+capH+.22,.132,1.586,10)
  ellipsoid(brass,x,y,Z+capH+.759,.359,.359,.359,12,7)
  banner(x,y,Z+capH+3.571,3.613,1.169,3.013,indigo if not kind else faded,.186)
  return (x,y,Z+capH+1.751)
 def hospice():
  x=-1193.1;y=421.8;r=.144;z=65.41;w=15.7;d=42.317
  def P(a,c):return shift(x,y,a,c,r)
  box(wall,x,y,z-16.,28.676,47.928,16.173,r)
  box(tiles,x,y,z,28.8,48.131,.29,r)
  box(septwhite,x,y,z,w,d,29.244,r)
  for side in [-1,1]:
   # End gables of the tall nave and the side aisles.
   g=r if side<0 else r+pi
   X,Y=P(0,d*.501*side)
   shape(septwhite,X,Y,z+29.141,[(-w*.5,0),(w*.5,0),(0,8.522)],g,.57)
   for j in [-1,1]:
    beam(trim,(*P(j*w*.5,d*.503*side),z+29.144),(X,Y,z+37.413),.216,.238)
   rosette(*P(0,d*.503*side),z+25.739,g,2.319)
   double_lancet(*P(0,d*.502*side),z+12.78,g,3.57,8.667,mortar)
   for i in [-1,0,1]:
    portal(wood,*P(i*4.178,d*.502*side),z+.26,2.724,6.613,g,.441,.148)
    archivolt(trim,*P(i*4.178,d*.509*side),z+.25,2.726,6.641,g,.362,.568,.147)
   t=r+HALF*side
   A=P(side*(w*.5+.669),0)
   ramp(slate,A,P(0,0),z+29.023,z+37.949,d+1.482,.217)
   beam(lead,(*A[:2],z+28.942),(*P(side*(w*.5+.669),d*.509),z+28.942),.187,.184)
   box(septwhite,*P(side*9.679,0),z,5.102,d-2.3,13.672,r)
   ramp(roofs[0],P(side*12.964,0),P(side*7.77,0),z+13.436,z+17.866,d-1.38,.276)
   for i in range(8):
    offset=(i-3.5)*4.861
    if not (side>0 and i in [3,4]):
     double_lancet(*P(side*12.301,offset),z+3.344,t,2.16,6.93,mortar)
     column(mortar,*P(side*12.529,offset-2.368),z+.271,13.616,.41)
    X,Y=P(side*7.882,offset)
    traceries(X,Y,z+19.03,t,2.49,7.276,trim,(raven,glass),2)
    box(trim,*P(side*7.919,offset-2.322),z+15.933,.641,.684,12.842,r)
    for j in range(4):
     box(mortar,*P(side*8.064,offset-1.807+j*1.168),z+28.344,.693,.411,.491,r)
   P0=P(side*8.003,-d*.51);Q=P(side*8.003,d*.51)
   wallstrip(trim,P0,Q,z+28.738,.961,.372)
   if side<0:
    for k in [-2,-1,1,2]:
     a,c=P(side*13.279,k*8.11)
     tree(a,c,z+.197,U(16.1,22.86))
  wallstrip(lead,P(0,-d*.536),P(0,d*.536),z+37.591,.451,.574)
  for k in [-1,1]:
   A=P(0,k*d*.451);cyl(brass,*A,z+37.723,.146,1.673,8)
   ellipsoid(gold,*A,z+39.334,.274,.271,.347,8,5)
  for k in range(11):
   H=z+.3-k*.216
   box(stepStone,*P(0,-23.844-k*.395),H-1.356,11.81,.641,1.354,r)
  # The free bell tower and a shady porch open toward the upper marketplace.
  return bellhouse(-1179.11,422.51,z+.239,r,10.07,48.63,7.24,septwhite,slate,0)
 nw=hospice()
 sw=bellhouse(-1171.37,245.9,43.729,.296,10.107,38.58,8.082,oldplaster,roofs[0],0)
 eastgate=bellhouse(-533.8,275.1,29.976,.156,8.01,39.581,4.349,cream,oldtile,1)
 flush('Pilgrim hospice • belfry and the southern carillon')
 stage('04.8  •  Festival garlands',septgroup)
 def pennant_line(A,C,sag,spacing,scale=1):
  d=span(A,C);r=along(A,C)
  def q(u,off=0,H=0):
   p=midway(A,C,u);bow=4*u*(1-u)
   return (*shift(*p[:2],0,off-.51*bow,r),p[2]+H-sag*bow)
  cable(rope,[q(i/40)for i in range(41)],.034,5)
  N=round(d/spacing)
  for i in range(1,N):
   a=i/N;w=.48*U(.903,1.237)/N;h=U(.747,1.473)*scale
   cloth=[braid,linen,crimson,indigo,linen,ochre][i%6]
   pts=[q(a-w),q(a+w),q(a-w*.51,-.158,-h*.413),q(a+w*.451,-.25,-h*.522),q(a-U(.16,.38)/N,-.427,-h)]
   add(cloth,pts,[(0,1,3,2),(2,3,4)])
 apex=[]
 for j in range(7):
  x,y=polar(*SEPT,43.81,-HALF+tau*(j+.5)/7)
  apex.append((x,y,141.4))
  banner(x,y,143.889,3.715,1.157,3.061,indigo if j%2 else ochre,.178)
 for j,(ii,P) in enumerate([(5,nw),(6,sw)]):
  pennant_line(apex[ii],P,6.873+1.928*j,1.353,.84)
 # To the corner lodgings from both altar towers, with a clear sightline through the middle.
 for ii,P in [(0,(SEPT[0]+40.001,315.946,72.216)),(6,(SEPT[0]-35.184,300.451,70.523))]:
  pennant_line(apex[ii],P,5.375,1.019,.77)
 pennant_line((-1151.18,311.492,67.115),sw,6.67,1.396,.817)
 flush('Pennants and braided cords above the markets')
