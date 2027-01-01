"""The fountain in the Red Keep's middle court. Coordinates in metres."""
import bmesh
def waters():
 global group
 root=s.objects['Terrace II • parterre and stair'];me=root.data
 group=root.users_collection[0]
 cx,cy=shift(0,14,-101.,-18.,-.176)
 stone,ochre,foam,water,spray=[material(k)for k in ('Fountain alabaster','Old travertine','Foam on the pool','Blue-green pool','Spring water')]
 seed(604871)
 # Remove old stand-ins for the flowing water only.
 bm=bmesh.new();bm.from_mesh(me)
 ids=[i for i,m in enumerate(me.materials)if m in (spray,foam)]
 vs={v for f in bm.faces if f.material_index in ids for v in f.verts}
 assert len(vs)==31612,len(vs)
 bmesh.ops.delete(bm,geom=list(vs),context='VERTS')
 bm.to_mesh(me);bm.free();me.update()
 # Smooth circular profiles, while keeping the cornices and radial joints sharp.
 ids=[i for i,m in enumerate(me.materials)if m in (stone,ochre,water,gold,brass)]
 for f in me.polygons:
  if f.material_index not in ids:continue
  x,y,z=f.center
  if hypot(x-cx,y-cy)<6.88 and z>=65.:
   f.use_smooth=True
 me.set_sharp_from_angle(angle=radians(34.2));me.update()
 # Stream refraction. The cloud's tiny droplets need broad highlights.
 jet=spray.copy();jet.name='14 • Running water'
 jetP=jet.node_tree.nodes['Principled BSDF']
 jetP.inputs['Roughness'].default_value=.061
 jetP.inputs['Coat Roughness'].default_value=.026
 jetP.inputs['Base Color'].default_value=(.86,.964,.972,1.)
 jetP.inputs['Transmission Weight'].default_value=.918
 mist=surface('14 • Droplet',(.328,.506,.556),rough=.162,metal=.139)
 P=mist.node_tree.nodes['Principled BSDF']
 P.inputs['Coat Weight'].default_value=.924
 P.inputs['Transmission Weight'].default_value=.327
 P.inputs['IOR'].default_value=1.333
 bubbles=surface('14 • Air in water',(.284,.427,.436),rough=.338,metal=.179)
 P=bubbles.node_tree.nodes['Principled BSDF'];P.inputs['Coat Weight'].default_value=.683
 P.inputs['Transmission Weight'].default_value=.237;P.inputs['IOR'].default_value=1.333
 def crash(x,y,z,scale,theta,angle,wing):
  phase=U(1,6)
  # Curved annuli of outgoing capillary waves and a hollow impact crown.
  for number in range(4):
   v=[];f=[];N=53 if not number else 47
   r0=(.086,.164,.283,.424)[number]*scale
   if number==0:section=[(.006,-.013),(-.014,.021),(.003,.049),(.021,.088),(.049,.094),(.021,.039),(.054,.012),(.069,-.012)]
   else:
    strength=[0,1,.62,.383][number]
    section=[(-.044,-.006),(-.023,.006*strength),(-.004,.014*strength),(.019,.005*strength),(.047,-.006)]
   for j,(d,h) in enumerate(section):
    for i in range(N):
     a=tau*i/N
     offset=.017*sin(7*a+angle)+.009*sin(11*a+phase)+.007*cos(18*a+.36*angle)
     r=r0+scale*(d+offset*(1. if number==0 else .67))
     if number==0:
      dz=(h if h<0 else h*(.414+.25*sin(8*a+phase)+.109*sin(19*a-1.73*phase)+.101*sin(22*a)-.084*cos(a)))
     else:dz=h-.004+.004*sin(4*a+phase)+.004*sin(3*a-1.33)+.003*sin(9*a)
     u,w=shift(x,y,1.16*r*cos(a),r*sin(a),theta);v.append((u,w,z+dz*scale))
     t=j*N+i;l=j*N+(i+1)%N
     if j:f.append((t-N,t,l,l-N))
   add(jet if number else mist,v,f)
  for j in range(98 if wing else 36):
   a=U(0,tau);d=scale*(.018+.254*sqrt(chance())*U(.317,1.21))
   x0,y0=polar(x,y,d,a);r=scale*U(.0037,.017)*(1.-.478*smooth(.07,.24,d/scale))
   c=pick([foam,mist,jet,bubbles,bubbles]);z0=z+U(.001,.024)*scale
   ellipsoid(c,x0,y0,z0,r*1.33,r,r*.889,6,3,.124,a)
  for j in range(52 if wing else 14):
   u=U(0,tau);a=U(.23,.83)
   d=scale*(.056+.243*a)
   height=scale*(.041+U(.173,1.031)*a*(1-a))
   x0,y0=polar(x,y,d,u);r=U(.0021,.007)*scale
   ellipsoid(pick([mist,jet,mist,foam]),x0,y0,z+height,r,r*.926,r*U(1.06,2.117),6,4,.117,u)
 def jetpath(theta,r0,h0,r1,h1,diam,lift,wing=False):
  # For constant acceleration along -Z, solve the transit time. Conserve flow
  # Q = speed times area, then break thin filaments off the windward side.
  h0+=65;h1+=65
  t_total=sqrt(2.*(lift+h0-h1)/9.81);vx=(r1-r0)/t_total;vz0=lift/t_total
  assert .06<t_total<2 and vx>0
  v0=hypot(vx,vz0)
  phase=U(0,tau)
  def path(q):
   elapsed=q*t_total;r=r0+elapsed*vx
   x,y=polar(cx,cy,r,theta)
   x+=.006*sin(12.91*q+phase)*q;y+=.007*sin(10.1*q-phase)*q
   z=h0+vz0*elapsed-4.905*elapsed**2
   return (x,y,z)
  def radius(q):return .5*diam*sqrt(v0/hypot(vx,vz0-q*9.81*t_total))
  n=62 if wing else 36;N=13;v=[];f=[]
  for j in range(n+1):
   q=mix(-.021,1.022,j/n)
   T=Vector(path(q+.0001))-Vector(path(q-.0001));T.normalize()
   A=Vector((-sin(theta),cos(theta),0));C=T.cross(A).normalized();A=C.cross(T)
   center=Vector(path(q));R0=radius(q)
   for i in range(N):
    t=tau*i/N
    d=R0*(1+(.073+q*.105)*(.72*sin(4*t+phase+21.*q)+.65*sin(7*t-54.*q+phase)+.422*cos(34.*q+t)+.362*cos(85.*q+phase)))
    v.append(tuple(center+(A*cos(t)+C*sin(t))*d))
    a=j*N+i;k=j*N+(i+1)%N
    if j:f.append((a-N,k-N,k,a))
  add(jet,v,f)
  for j in range(17 if wing else 8):
   q=U(.26,.998);r=radius(q);x,y,z=path(q);x,y=polar(x,y,r*U(.84,2.008),U(0,tau))
   d=U(.043,.317)*r;ellipsoid(jet,x,y,z,d,d*1.046,d*U(1.37,3.96),6,3,.081)
  x,y,z=path(1)
  crash(x,y,z,min(1.07,diam*11.78),theta,phase,wing)
 for i in range(12):
  t=-.176-tau*(i+.25)/12
  jetpath(t,2.939,3.075,U(4.189,4.662),.91,U(.071,.084),U(.329,.644),True)
 for i in range(8):
  t=-.176-tau*i/8
  beam(brass,(*polar(cx,cy,1.153,t),69.642),(*polar(cx,cy,1.354,t),69.657),.067,.046,12)
  jetpath(t,1.349,4.657,U(1.836,2.153),3.133,.059,U(.541,.69))
  jetpath(t-.117,.117,5.621,U(.766,1.041),4.667,.054,U(2.416,2.564))
 body=flush('The court • three cascades and impact pools',smooth_shading=True)
 log('Cascades',len(body.data.vertices),len(body.data.polygons))
 # Smaller brass details around the twelve spouts and the gilded finial.
 enamel=surface('14 • Bronze patina',(.113,.175,.131),rough=.559,metal=.49,weather=3.2)
 for i in range(12):
  t=-.176-tau*(i+.25)/12
  def at(r,d,h):return (*shift(cx,cy,r,d,t),65+h)
  for rr,w in [(2.754,.121),(2.836,.11),(2.932,.108)]:
   pts=[at(rr,w*cos(T),3.074+w*sin(T))for T in np.linspace(0,tau,21)]
   line(enamel if rr<2.799 else brass,pts,.012,.012,6)
  for sign in (-1,1):
   line(gold,[at(2.612,sign*.068,3.211),at(2.687,sign*.118,3.182),at(2.721,sign*.138,3.123),at(2.773,sign*.097,3.096)],[.038,.042,.028,.014],n=7)
   ellipsoid(enamel,*at(2.707,sign*.093,3.188),.028,.035,.019,9,5)
   ellipsoid(gold,*at(2.715,sign*.094,3.198),.0165,.019,.014,8,4)
  for j in range(6):
   a=tau*j/6
   X,Y,Z=at(2.818,.099*cos(a),3.074+.099*sin(a))
   ellipsoid(button,X,Y,Z,.016,.017,.017,7,4)
 for i in range(16):
  t=tau*i/16
  points=[(*polar(cx,cy,r,t),65+h)for h,r in [(5.265,.178),(5.377,.171),(5.534,.185),(5.68,.137),(5.783,.068)]]
  line(gold,points,[.013,.019,.021,.016,.008],n=6)
 # A few spent leaves on the pool surface create small scale shadows.
 shade=material('Leaf 04')
 for i in range(45):
  a=U(0,tau)
  x,y=polar(cx,cy,U(4.86,5.67),a)
  t=U(0,tau);h=65.916+U(.0,.0037);r=U(.055,.13)
  p=[(x,y,h+.009)]
  for j in range(10):
   b0=tau*j/10
   p.append((*shift(x,y,r*.5*cos(b0),r*.218*sin(b0),t),h+.005*cos(b0)))
  add(pick([shade,green,heather,green,worn]),p,[(0,j+1,1+(j+1)%10)for j in range(10)])
  beam(shade,(*polar(x,y,r*.36,t),h+.008),(*polar(x,y,r*.737,t),h+.008),.0021,.0013,5)
 flush('Fountain • chased spouts, acanthus buds and floating leaves',smooth_shading=True)
waters()
