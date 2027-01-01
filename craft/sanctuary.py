seed(31232)
septgroup=col('04  |  The Great Sept of Baelor')
stage('04.1  •  Sanctuary and the seven towers',septgroup)
leadblue=surface('08 • Leaded dome',(.098,.113,.122),rough=.435,metal=.41,weather=.27)
domeedge=surface('08 • Raised leadwork',(.164,.163,.145),rough=.38,metal=.57,weather=.48)
septwhite=surface('08 • Sept limestone',(1.71,1.94,2.38),'worn_brick_wall',5.86,.022,.72,.076,object_color=(.65,.63,.549))
marble=surface('08 • Pale veined marble',(.98,1.081,1.237),'marble_rock_02',5.76,.008,.501,.115,object_color=(.652,.627,.596))
tiles=surface('08 • Worn pale paving',(1.51,1.903,2.786),'marble_01',4.67,.022,.65,.102,object_color=(.605,.584,.526))
stepStone=surface('08 • Processional stair',(1.912,2.036,2.201),'seaworn_stone_tiles',5.21,.025,.741,.171,object_color=(.518,.476,.41))
gneiss=surface('08 • Cloister paving',(1.32,1.57,1.76),'seaworn_stone_tiles',4.68,.038,.837,.16,object_color=(.464,.438,.387))
verderame=surface('08 • Old bronze',(.172,.147,.086),weather=.45,metal=.652,rough=.433)
def dome(x,y,z,rad,h,n=24,horiz=17,baseMat=leadblue,ribs=True,finial=True):
 # Dished dome with lead sheets, raised vertical ribs and continuous ring joints.
 def path(phi):return (z+h*sin(phi),rad*max(.004,cos(phi)))
 ringsD=[path(HALF*i/horiz) for i in range(horiz+1)]
 lathe(baseMat,x,y,ringsD,n*3)
 if ribs:
  for i in range(n):
   t=i*tau/n
   points=[(*polar(x,y,r,t),z1)for z1,r in ringsD]
   cable(domeedge,points,rad*(.0093 if i%2==0 else .0046),6)
  for j in range(1,horiz,3):
   phi=HALF*j/horiz
   lathe(domeedge,x,y,[(z1,r+.026) for z1,r in (path(phi-.0026),path(phi+.0026))],n*3,cap=False)
 if finial:
  lathe(brass,x,y,[(z+h-.026*rad,.187*rad),(z+h+.021*rad,.157*rad),(z+h+.027*rad,.112*rad),(z+h+.059*rad,.062*rad),(z+h+.065*rad,.034*rad)],n)
  cyl(brass,x,y,z+h,.012*rad,.217*rad,7)
  ellipsoid(gold,x,y,z+h+.119*rad,.038*rad,.038*rad,.051*rad,10,6)
def lancet(x,y,z,angle,H,w,M=marble):
 traceries(x,y,z,angle,w,H,M,(raven,amber_glass,aqua_glass),3 if w>3.01 else 2)
 # Additional raised fillet along the sill
 box(M,x,y,z-.29,w+.913,.822,.157,angle)
 for sign in [-1,1]:
  X,Y=polar(x,y,sign*w*.533,angle)
  column(M,X,Y,z-.173,H-w*.768,.125)
def septower(X,Y,Z,t,r=7.2):
 # Octagonal upper lantern with a lower skirt and a contrasting lead cap.
 top=Z+62.7;u=pi/8
 for z1,z2,R0 in [(Z-10,Z+33.8,r*1.116),(Z+33.8,Z+42,r*1.21),(Z+42,top,r*.935)]:
  lathe(septwhite,X,Y,[(z1,R0),(z2,R0)],8,angle=u+t)
 for z1,R0,h in [(Z+.34,r*1.24,.84),(Z+6.2,r*1.17,.74),(Z+9.85,r*1.16,.29),(Z+27.4,r*1.17,.31),(Z+33,r*1.27,.84),(Z+34.4,r*1.34,.27),(Z+40.75,r*1.25,.34),(Z+41.2,r*1.38,.8),(Z+43,r*1.05,.48),(top-9.3,r*1.02,.58),(top-3.2,r*1.03,.39),(top-.36,r*1.141,.75)]:
  cyl(marble,X,Y,z1,R0,h,8,t+u)
 for i in range(8):
  a=t+i*tau/8;angle=a+HALF
  for bottom,upper,R0 in [(Z,Z+33.3,r*1.116),(Z+34.,Z+41.,r*1.21),(Z+42.,top,r*.935)]:
   xx,yy=polar(X,Y,R0,a+u);column(marble,xx,yy,bottom,upper-bottom,.41,8)
  xx,yy=polar(X,Y,r*1.116*cos(u)+.084,a)
  if cos(a-t)>-0.37:
   lancet(xx,yy,Z+10.4,angle,15.78,3.287)
   for side in [-1,1]:vents(*polar(xx,yy,side*1.47,angle),Z+28.41,angle,1.5,3.73,marble,False)
   box(marble,xx,yy,Z+8.7,4.81,.91,1.11,angle)
  xx,yy=polar(X,Y,r*.935*cos(u)+.051,a)
  for side in [-1,1]:
   X0,Y0=polar(xx,yy,side*1.087,angle)
   portal(dark,X0,Y0,Z+54,1.52,5.64,angle,.23,.3)
   archivolt(marble,*shift(X0,Y0,0,-.18,angle),Z+54,1.52,5.64,angle,.204,.35,.3,8)
   box(lead,X0,Y0,Z+55.8,1.52,.287,.16,angle)
  vents(xx,yy,Z+46.41,angle,1.84,5.42,marble,True)
  xx,yy=polar(X,Y,r*1.21*cos(u)+.034,a)
  for side in [-1,0,1]:box(dark,*polar(xx,yy,side*1.37,angle),Z+35.29,.96,.184,4.98,angle)
  column(marble,xx,yy,Z+34.25,6.69,.193,8)
  # Frieze of pierced quatrefoils and open arches beneath the lantern.
  X1,Y1=polar(X,Y,r*1.21*cos(u)+.128,a)
  for j in [-1,0,1]:
   x0,y0=polar(X1,Y1,1.366*j,angle)
   archivolt(marble,x0,y0,Z+35.274,.969,4.981,angle,.098,.33,.38,9)
  for side in [-1,1]:
   x0,y0=polar(xx,yy,2.47*side,angle)
   column(marble,x0,y0,Z+34.82,5.891,.184)
  for k in [Z+3.24,Z+32.492]:
   x0,y0=polar(X,Y,r*1.116*cos(u)+.062,a)
   box(marble,x0,y0,k,4.677,.68,.228,angle)
  xx,yy=polar(X,Y,r*1.021,t+pi/8+i*tau/8)
  cyl(marble,xx,yy,top+.124,.353,.671,10)
  ellipsoid(verderame,xx,yy,top+.913,.269,.269,.326,10,6)
 dome(X,Y,top+.34,r*1.142,r*.497,16,11)
 lathe(verderame,X,Y,[(top+r*.521,r*.135),(top+r*.578,r*.113),(top+r*.626,r*.047),(top+r*.651,r*.08)],16)
 cyl(gold,X,Y,top+r*.613,.078,r*.231,10)
 ellipsoid(gold,X,Y,top+r*.782,.219,.219,.279,12,8)
def sept_main():
 x,y=SEPT;Z=74.
 cyl(wall,x,y,42,60,32,70);cyl(tiles,x,y,73.94,60,.115,70)
 for k in range(5):cyl(marble,x,y,Z+.213*k,52.6-k*.755,.26,70)
 cyl(septwhite,x,y,Z,43,42,56)
 for h,r,dh in [(1,44.6,1.46),(5.44,43.5,.59),(27.33,43.5,.47),(32.5,43.6,.6),(34.27,44.1,.44),(40.64,44,.68),(41.41,44.5,.73),(42.33,45,.46)]:
  cyl(marble,x,y,Z+h,r,dh,56)
 for j in range(7):
  t=-HALF+tau/7*j;angle=t+HALF
  for k in [-2,-1,0,1,2]:
   a=t+k*tau/56;xx,yy=polar(x,y,43.054,a)
   if j!=0:lancet(xx,yy,Z+7,a+HALF,19.21,3.79)
   for l in [-1,1]:
    X,Y=polar(x,y,43.19,a+l*.026)
    box(black,X,Y,Z+35.12,1.58,.62,4.87,a+HALF)
    column(marble,X,Y,Z+34.37,6.8,.204)
   X,Y=polar(x,y,43.55,a+pi/56)
   column(marble,X,Y,Z+.92,31.55,.663)
   box(marble,X,Y,Z+3.1,1.758,1.76,1.22,a)
   if j!=0:
    r=a+HALF
    X1,Y1=polar(x,y,43.135,a)
    for i in [-1,1]:
     u,v=polar(X1,Y1,i*1.042,r)
     portal(glass,u,v,Z+28.442,1.543,3.024,r,.243,.642)
     archivolt(marble,*shift(u,v,0,-.183,r),Z+28.442,1.543,3.024,r,.152,.317,.642)
    for side in [-1,1]:
     u,v=polar(X1,Y1,side*1.586,r)
     box(marble,u,v,Z+2.331,.67,.94,3.37,r)
    box(marble,X1,Y1,Z+5.71,3.81,1.228,.27,r)

  X,Y=polar(x,y,43.81,t+pi/7)
  septower(X,Y,Z,t+pi/7)
  if j:
   # lower radial side chapels
   X,Y=polar(x,y,43.1,t);cyl(septwhite,X,Y,Z+.1,8.67,13.82,14)
   cyl(marble,X,Y,Z+13.67,9.18,.73,14)
   dome(X,Y,Z+14.4,9.1,3.58,14,9,leadblue,True,False)
   for i in range(-3,4):
    a=t+i*tau/14+pi/14
    lancet(*polar(X,Y,8.49,a),Z+2.35,a+HALF,9.43,2.32)
 # Lower cone and open colonnade around the dome
 lathe(leadblue,x,y,[(Z+42.8,44.72),(Z+46.5,34.33)],84)
 for j in range(56):
  t=tau*j/56;beam(domeedge,(*polar(x,y,44.77,t),Z+42.88),(*polar(x,y,34.38,t),Z+46.59),.118,.081,5)
 cyl(septwhite,x,y,Z+43.1,32.95,15.9,84)
 for h,r,dh in [(44.7,36.2,.5),(45.31,36.8,.79),(46.12,36.1,.64),(56.7,36.1,.89),(57.5,36.8,.76),(58.35,37.24,.87)]:
  cyl(marble,x,y,Z+h,r,dh,84)
 for j in range(56):
  t=tau*j/56;X,Y=polar(x,y,35.48,t)
  column(marble,X,Y,Z+46.7,10.2,.61,10)
  box(marble,X,Y,Z+55.55,1.98,1.86,1.24,t)
  X,Y=polar(x,y,32.98,t+pi/56)
  angle=t+HALF+pi/56
  portal(glass,X,Y,Z+47.,2.428,8.51,angle,.16,.11)
  for u in [-.867,0.,.867]:
   box(lead,*polar(X,Y,u,angle),Z+47.04,.104,.217,8.319,angle)
  for h in [49.7,52.33,54.53]:box(lead,X,Y,Z+h,2.49,.211,.112,angle)
  u,v=polar(x,y,35.824,t+pi/56)
  segment_arch(septwhite,u,v,Z+49.22,4.,7.64,angle,1.08,.06)
  archivolt(marble,*shift(u,v,0,-.11,angle),Z+47.11,3.701,9.17,angle,.157,.33,.061)
  for k in [-.89,.89]:
   u,v=polar(x,y,36.52,t+pi/56+k*.025)
   box(marble,u,v,Z+57.12,.522,.912,.77,angle)
 dome(x,y,Z+59.1,36.9,23.9,28,32)
 # Narrow overlaid lead sheets and weather caps.
 for j in range(112):
  if j%4==0:continue
  a=tau*j/112
  pts=[]
  for i in range(24):
   t=HALF*i/24
   pts.append((*polar(x,y,36.92*cos(t),a),Z+59.16+23.91*sin(t)))
  cable(domeedge,pts,.048,5)
 for j in range(14):
  t=tau*j/14
  X,Y=polar(x,y,36.16,t)
  lathe(marble,X,Y,[(Z+59,.42),(Z+59.62,.428),(Z+59.71,.31),(Z+60.11,.21)],8)
  ellipsoid(gold,X,Y,Z+60.16,.218,.218,.319,10,6)

sept_main()
flush('The dome, chapels, and towers')
stage('04.2  •  The star and marble steps',septgroup)
def rosette(x,y,z,r,R0):
 plane_ring(raven,(x,y,z),.001,R0,r,56)
 for j in range(7):
  a=pi+.5*pi+j*tau/7
  X,Y=shift(x,y,R0*.449*cos(a),-.035,r)
  plane_ring(amber_glass,(X,Y,z+R0*.449*sin(a)),.001,R0*.199,r,16)
  plane_ring(brass,(*shift(X,Y,0,-.049,r),z+R0*.449*sin(a)),R0*.16,R0*.201,r,16)
 plane_ring(marble,(*shift(x,y,0,-.22,r),z),R0-.31,R0+.14,r,56)
 plane_ring(trim,(*shift(x,y,0,-.19,r),z),R0*.68,R0*.756,r,56)
 plane_ring(brass,(*shift(x,y,0,-.23,r),z),R0*.293,R0*.344,r,42)
 points=[]
 for i in range(7):
  a=HALF+i*tau/7;X,Y=shift(x,y,R0*.865*cos(a),-.37,r);points.append((X,Y,z+R0*.865*sin(a)))
 for i in range(7):beam(marble,points[i],points[(i+3)%7],R0*.055,None,7)
def facade():
 x,y=SEPT;Z=74.;Y=y-46.75
 box(septwhite,x,Y+2.63,Z,21.6,5.26,44.5)
 for u in [-1,1]:
  X=x+10.45*u;box(marble,X,Y,Z,1.94,2.54,43.66)
  box(marble,X,Y,Z,3.3,3.44,5.56)
  for j in [6.34,26.66,40.21,43.2]:box(marble,X,Y,Z+j,2.51,2.96,.65)
 for i in range(3):box(marble,x,Y+1.74,Z+42.27+i*.69,24+i*.67,6+i*.92,.79)
 for i in range(25):
  box(marble,x+(i-12)*.91,Y-.86,Z+40.87,.543,1.9,1.553)
 rosette(x,Y-.084,Z+33.96,0,4.16)
 portal(dark,x,Y-.18,Z+11.74,12.88,15.41,0,.376,.925)
 for i in range(4):archivolt(marble,x,Y-.364-.277*i,Z+11.74,12.9+.82*i,15.45+.46*i,0,.35,.62+i*.288,.926,22)
 portal(wall,x,Y-.285,Z+11.96,10.71,13.11,0,.31,.923)
 rosette(x,Y-.351,Z+18.8,0,2.98)
 box(iron,x,Y-.08,Z,7.16,.32,8.7)
 for u in [-1,1]:
  X=x+u*1.79;box(wood,X,Y-.19,Z,3.52,.39,8.47)
  for i in range(3):
   for j in range(7):
    box(brass,X+(i-1)*1.01,Y-.41,Z+.65+1.08*j,.84,.113,.92)
    box(wood,X+(i-1)*1.01,Y-.473,Z+.735+1.08*j,.681,.081,.714)
  for dist in (4.23,7.56):
   xx=x+dist*u;column(marble,xx,Y-1.18,Z,11.77,.68)
   box(marble,xx,Y-1.18,Z,1.94,1.97,1.31);box(marble,xx,Y-1.18,Z+10.78,2.1,2.23,1.21)
 for j in range(3):box(marble,x,Y-.89,Z+11.59+.54*j,18.4+j,4.3+j*.66,.54)
 shape(marble,x,Y-2.68,Z+8.64,[(-5.33,0),(5.33,0),(0,2.78)],0,2.71)
 for u in [-1,1]:beam(trim,(x+5.66*u,Y-2.76,Z+8.68),(x,Y-2.76,Z+11.66),.26)
 box(marble,x,Y-1.22,Z+8.39,11.4,3.22,.47)
 # The upper landing and 90 stone steps are built separately.
facade()
flush('The broad stair and sept doors')
