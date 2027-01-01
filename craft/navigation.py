# Additional detail at the eye level of a passenger in the harbor.
# All parts of the instrument desk follow the transform of the vessel.
from pathlib import Path
import time,os
T0=time.time()
exec((Path.cwd()/'craft/core.py').read_text())
def navigator():
 import bmesh
 R.seed(818)
 vessel=min([o for o in b.data.objects if o.name.startswith('Trading ship')],key=lambda o:hypot(o.location.x+339,o.location.y+244))
 if hypot(vessel.location.x+339,vessel.location.y+244)>1:return
 # Clear the station on the raised deck. The other sailors remain on the main deck.
 cm=b.data.objects['Deck crews'].data
 bm=bmesh.new();bm.from_mesh(cm);inverse=vessel.matrix_world.inverted()
 crew=[v for v in bm.verts if (lambda p:-14<p.x<-7 and abs(p.y)<3.1 and p.z>3.53)(inverse@v.co)]
 print('Moved from chart station',len(crew),flush=True)
 bmesh.ops.delete(bm,geom=crew,context='VERTS')
 bm.to_mesh(cm);bm.free();cm.update()
 def get(name):return next(m for m in b.data.materials if m.name.endswith('• '+name))
 brass,gold,dark,iron,lead,wood,beamwood,rope,tar,yard,chart,vermillion,ink,leather,cord,sand=[get(k) for k in ['Aged brass','Hammered gold','Oak under shadow','Ironwork','Lead flashing','Oak decking','Timbers','Hemp','Tarred planks','Dark rigging','Flax','Deep madder','Indigo','Hide','Linen','Saffron']]
 def fit(me,tag,x=0,y=0,z=0,angle=0,k=1):
  ob=object_for(me,tag,vessel.users_collection[0]);ob.parent=vessel;ob.location=(x,y,z);ob.rotation_euler.z=angle;ob.scale=(k,)*3
  return ob
 def antique(obj,tag,*a):
  mesh=next((m for m in b.data.meshes if obj in m.name and m.name.startswith('Study •')),None)
  if mesh:fit(mesh,tag,*a)
 def strand(m,pts,r,n=6):
  vs=[];fs=[]
  for j,p in enumerate(pts):
   p=Vector(p)
   d=(Vector(pts[min(j+1,len(pts)-1)])-Vector(pts[max(j-1,0)])).normalized()
   a=Vector((0,0,1)).cross(d)
   if a.length<.02:a=Vector((0,1,0)).cross(d)
   a.normalize();w=d.cross(a)
   for i in range(n):
    t=tau*i/n;vs.append(tuple(p+r*cos(t)*a+r*sin(t)*w))
    if j:
     h=j*n+i;g=j*n+(i+1)%n;fs.append((h-n,g-n,g,h))
  add(m,vs,fs)
 def ring(m,x,y,z,r,h=.009,w=64):strand(m,[(*polar(x,y,r,i*tau/w),z)for i in range(w+1)],h)
 def turns(x,y,z,r,u,v,n,w):
  pts=[]
  for j in range(56*n+1):
   t=tau*j/56
   a=r+j/56*u
   pts.append((x+a*cos(t),y+a*sin(t),z+j/56*v+.003*cos(2*t)))
  strand(rope,pts,w,9)
 # Aft taffrail and rails with iron fastening plates.
 deck=4.024
 for j in range(-2,3):
  y=j*.922
  box(wood,-13.251,y,deck,.152,.162,.92)
  box(iron,-13.251,y,4.598,.161,.166,.074)
 for z in [4.223,4.755,4.904]:box(wood,-13.25,0,z,.162,5.612,.085)
 for sy in (-1,1):
  for j in range(5):
   x=-13.139+1.527*j;y=sy*2.793
   for v in (4.063,4.649,4.8):
    cyl(iron,x,y,v,.075,.047,12)
   for u in (-1,1):
    ellipsoid(brass,x+.07*u,y,4.766,.018,.023,.02,9,6)
  box(tar,-10.12,sy*2.783,4.049,6.211,.109,.28)
  box(wood,-10.14,sy*2.782,4.941,6.384,.207,.056)
  for x in [-12.155,-9.11]:
   cyl(tar,x,sy*2.453,deck,.138,.748)
   for h in [.177,.693]:cyl(iron,x,sy*2.453,deck+h,.149,.051,16)
   turns(x,sy*2.453,deck+.236,.16,.0008,.048,6,.0236)
   beam(wood,(x-.251,sy*2.453,4.576),(x+.251,sy*2.453,4.576),.052,None,12)
  # Belaying pins, edging, turnbuckles, lanyards.
  box(wood,-7.865,sy*2.354,4.651,1.549,.438,.079)
  for x in [-8.532,-7.245]:box(tar,x,sy*2.396,deck,.153,.123,.677)
  for i in range(6):
   x=-8.484+i*.24
   lathe(brass if i==5 else wood,x,sy*2.289,[(4.41,.024),(4.729,.029),(4.731,.048),(4.752,.043),(4.769,.028),(4.901,.043),(4.932,.018)],12)
  for j in range(4):
   x=-9.73+.271*j;y=sy*2.734
   beam(tar,(x,y,4.913),(x+.081,y-.014*sy,5.2),.057)
   ellipsoid(wood,x+.084,y-.02*sy,5.199,.117,.061,.126,13,7)
   for k in [-1,0,1]:
    ellipsoid(iron,x+.08+.057*k,y-.074*sy,5.205+(k%2-.49)*.076,.018,.009,.019,10,5)
   start=Vector((x+.135,y-.024*sy,5.292))
   anchor=Vector((-8.37,0,14.-.27*j))
   v=start.lerp(anchor,.107)
   beam(rope,start,v,.024)
   beam(yard,v,anchor,.032)
 # Gear by the rudder and a low canvas-topped bench
 for i in range(5):box(wood,-11.74,-1.77+.14*i,4.475,1.606,.135,.067)
 for x in [-12.329,-11.192]:
  for y in [-1.723,-1.245]:box(tar,x,y,deck,.143,.108,.461)
 turns(-11.812,-1.531,4.564,.077,.0423,.0005,6,.02)
 turns(-9.064,1.306,4.055,.102,.0537,.00065,7,.0247)
 turns(-8.366,0,4.077,.242,-.0033,.053,7,.025)
 for z in (4.53,5.498,8.231,10.212,12.301,13.841):
  r=.219-(z-1.747)*.00565
  cyl(iron,-8.37,0,z,r+.016,.118,16)
  if z>5.4:turns(-8.37,0,z+.196,r+.019,.0001,.0441,5,.021)
 for i in [-1,1]:
  beam(wood,(-8.37,i*.69,4.111),(-8.37,0,4.678),.085)
  cyl(brass,-8.37,i*.69,4.048,.156,.094)
 turns(-12.35,2.165,4.046,.091,.0342,.0013,5,.016)
 for j in range(17):
  for k in range(-7,8):
   y=k*.34
   ellipsoid(iron,-13.284+j*.36,y,deck+.003,.012,.012,.008,7,4)
 fit(flush('Stern • rails and tackle',True),'Rudder deck • rails and tackle')
 # Brass-mounted timber chart table, period instruments, an engraved street plan.
 for x in [-.784,.784]:
  for y in [-.364,.364]:
   lathe(wood,x,y,[(0,.076),(.09,.073),(.127,.053),(.469,.05),(.611,.064),(.754,.062)],8)
   for z in [.055,.643]:cyl(brass,x,y,z,.077,.04,10)
   box(iron,x,y,.004,.186,.186,.022)
  box(tar,x,0,.158,.086,.786,.089)
 box(wood,0,0,.196,1.606,.09,.071)
 for i in (-1,1):
  box(tar,0,i*.359,.649,1.655,.098,.116)
  beam(wood,(.776*i,0,.22),(.319*i,0,.733),.037,None,8)
 for j in range(-2,3):box(wood,0,j*.179,.743,1.836,.175,.084)
 for sy in [-1,1]:
  box(brass,0,sy*.453,.767,1.871,.022,.074)
  box(brass,sy*.924,0,.766,.028,.918,.076)
  for j in range(11):
   ellipsoid(gold,(j-5)*.177,sy*.466,.81,.012,.008,.013,9,6)
 # Parchment sheet, soft rolls at both edges and a lined border.
 box(chart,-.071,0,.831,1.117,.781,.003)
 plan=json.load(open('craft/plan.json'))
 for sign in [-1,1]:
  x=-.071+sign*.558
  beam(chart,(x,-.389,.868),(x,.389,.868),.035,None,21)
  for j in [-1,1]:
   beam(dark,(x,j*.389,.868),(x,j*.391,.868),.026,None,17)
   beam(chart,(x,j*.392,.868),(x,j*.397,.868),.017,None,17)
  for k in range(2):
   box(leather,-.071,sign*(.344+k*.01),.834,1.027,.0022,.0006)
   box(leather,-.071+sign*(.502+k*.011),0,.834,.0023,.687,.0006)
 def place(x,y):return (-.067+(x+751)*.000418,(y-544)*.000418)
 for wall in plan['walls']:strand(dark,[(*place(*pos),.835)for pos in wall],.0036)
 for track in plan['roads']:strand(leather,[(*place(*pos),.835)for pos in track],.00137,4)
 for pos in plan['gates']:
  x,y=place(*pos);cyl(vermillion,x,y,.835,.006,.0012,12)
 for x,y,r in [(-1095,398,84),(-510,851,64),(-16,4,127)]:
  x,y=place(x,y);R0=.000418*r;ring(ink,x,y,.835,R0,.0028,25)
  cyl(vermillion,x,y,.835,R0*.389,.003,8,pi/8)
 # Rhumb lines and an eight-point rose.
 def rose(x,y,z,r):
  for j in range(16):
   a=tau*j/16;P=(x,y,z)
   A=(*polar(x,y,r*(1 if j%4==0 else .761 if j%2==0 else .503),a),z)
   for k in [-1,1]:
    C=(*polar(x,y,r*.245,a+.194*k),z)
    add(vermillion if k==1 else ink,[P,A,C],[(0,1,2)])
  for t in (.303,.799,.819):ring(leather,x,y,z,r*t,.00127,44)
 rose(.347,-.209,.837,.069)
 # Tiny burnt sienna parcel marks follow the same surveyed roof footprints
 # as the city beyond the rail. Scored lead lines trace the bay outside.
 for X,Y,a,d,t,*rest in plan['lots']:
  u,v=place(X,Y)
  pt=rect(u,v,.000299*a,.000299*d,t)
  if (u-.347)**2+(v+.209)**2<.072**2:continue
  add(leather if chance()<.716 else dark,[(x,y,.83423)for x,y in pt],[(0,1,2,3)])
 for i in range(39):
  x=U(-.532,.301);y=U(-.323,-.268)
  if (x-.347)**2+(y+.209)**2<.088**2 or (x-.237)**2+(y+.226)**2<.079**2:continue
  for k in range(2):
   strand(ink,[(x+j*.0033,y+.004*k+.0016*sin(j*1.102),.83466)for j in range(9)],.00067,4)
 for i in range(25):
  x=U(-.522,-.233);y=U(.293,.318)
  strand(leather,[(x+j*.00189,y+.0053*sin(pi*j/10),.83483)for j in range(11)],.000688,4)

 # Compass bowl, dial and pivot, dividers, measuring staff and inkwell
 x=.68;y=.038
 lathe(brass,x,y,[(.828,.116),(.842,.153),(.876,.158),(.921,.162),(.934,.154)],88)
 cyl(iron,x,y,.932,.148,.012,72);cyl(chart,x,y,.944,.136,.002,76)
 rose(x,y,.947,.12)
 for i in range(64):
  a=tau*i/64
  box(iron,*polar(x,y,.121,a),.948,.013 if i%4 else .021,.0028,.002,a)
 for j in range(2):
  a=.689+j*pi
  add(iron if j else brass,[(*polar(x,y,.013,a+HALF),.956),(*polar(x,y,.116,a),.957),(*polar(x,y,.013,a-HALF),.956)],[(0,1,2)])
 cyl(gold,x,y,.948,.02,.016,24)
 for z in [.842,.878,.912,.931]:
  ring(brass if z>.92 else iron,x,y,z,.162 if z>.858 else .151,.0036)
 for i in range(48):
  a=i*tau/48
  ellipsoid(gold,*polar(x,y,.159,a),.888,.0037,.0037,.0083,8,4)

 box(brass,-.13,-.209,.838,.683,.039,.007,.296)
 for i in range(32):box(iron,*shift(-.13,-.209,(i-16)*.02,.011,.296),.845,.002,.007 if i%4 else .013,.0008,.296)
 cyl(brass,.181,-.194,.841,.026,.012)
 for a in [1.011,1.665]:
  beam(brass,(.181,-.194,.846),(*polar(.181,-.194,.316,a),.844),.009,.0021,10)
 lathe(ink,-.748,-.174,[(.835,.049),(.869,.065),(.913,.056),(.925,.027),(.963,.026)],16)
 cyl(brass,-.748,-.174,.953,.028,.012);cyl(dark,-.748,-.174,.964,.024,.001)
 fit(flush('Pilot’s chart • instruments',True),'Piloting desk and chart',-11.239,1.783,deck+.009,-.138)
 antique('wooden_lantern_01','Quarterdeck lantern',-12.03,1.977,4.876,.612,.499)
 antique('wine_barrel_01','Cask of fresh water',-8.384,-1.643,4.026,.468,1.096)
 antique('wooden_crate_02','Ship stores',-9.376,-1.575,4.026,.104,.817)
 antique('wooden_crate_02','Ship stores',-7.46,-1.451,4.026,.25,.612)
 print('Details ready •',vessel.name,flush=True)
navigator()
