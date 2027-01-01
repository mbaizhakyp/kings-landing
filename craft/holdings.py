if 'urban' not in env.get('EXCLUDE','') and 'terrain' not in env.get('EXCLUDE',''):
 stage('01.3  •  Orchards and smallholdings',col('01  |  Blackwater and the Crownlands'))
 seed(18471)
 field_file=D/'craft'/'fieldplan.json'
 farms=json.loads(field_file.read_text())
 # Raster layout in world order, origin at the lower left. Load selected
 # channels once for insertion tests, then release the temporary arrays.
 def field_lookup():
  material=b.data.materials.get('03 • Foothills')
  im=material.node_tree.nodes['Road and parcel data'].image
  w,h=im.size
  buf=np.empty((h,w,4),'f')
  im.pixels.foreach_get(buf.ravel())
  taken=(buf[:,:,0]>.09)|(buf[:,:,1]>.062)
  return taken
 field_occupancy=field_lookup()
 def clear_valley(x,y):
  i=floor(x+3840);j=floor(y+512)
  return not (0<=i<5632 and 0<=j<3328 and field_occupancy[j,i])
 def farmholdings():
  terrain=b.data.objects['Cape • city slopes • hinterland'].evaluated_get(b.context.evaluated_depsgraph_get())
  def ground(x,y):
   ok,p,n,idx=terrain.ray_cast((x,y,1450),(0.,0.,-1.))
   return p[2] if ok else -50
  orchard=[];breaks=[];cottages=[];bushland=[];trees=[]
  for x,y,h,r,k in farms['trees']:
   z=ground(x,y)
   if z<2.51:continue
   a=h*(1.331 if k==0 else .952)
   orchard.append(((x,y,z-.136*h),(a,a,h),r,R.randrange(5) if k==1 else R.randrange(5,9)))
  for i,(P,Q) in enumerate(farms['fences']):
   L=span(P,Q);n=round(L/5.541);r=along(P,Q)
   if i%4==3:
    last=(P[0],P[1],ground(*P))
    for j in range(1,n+1):
     x,y=midway(P,Q,j/n);z=ground(x,y)
     if z>3 and last[2]>3:
      ramp(mosswall,last[:2],(x,y),last[2]+1.4,z+1.4,.892,2.936)
     last=(x,y,z)
   elif i%3==2:
    for j in range(n):
     X,Y=midway(P,Q,(j+.5)/n);z=ground(X,Y)
     if z<3:continue
     h=U(7.28,14.929)
     breaks.append(((X,Y,z-.327),(h,h,h),U(-pi,pi),R.randrange(len(cypresses))))
   else:
    for j in range(n*2):
     X,Y=shift(*midway(P,Q,(j+.5)/(2*n)),U(-.628,.631),U(-.46,.467),r);z=ground(X,Y)
     if z<3:continue
     h=U(1.366,3.451)
     bushland.append(((X,Y,z-.385*h),(h*1.118,h*1.397,h),r+U(-.618,.661),R.randrange(7)))
  for k,(x,y,d,r) in enumerate(farms['farms']):
   z=ground(x,y)
   if z<5:continue
   for i in range(4):
    u=(-.315 if i%2 else .316)*d;v=(-.28 if i//2 else .27)*d
    x1,y1=shift(x,y,u,v,r);Z=ground(x1,y1)
    if Z<4.:continue
    idx=12*R.randrange(8)+pick([0,1,3,10])
    cottages.append(((x1,y1,Z-.389),(U(1.046,1.312),U(.943,1.169),U(.823,1.016)),r+(pi if i//2 else 0),idx))
   for i in range(13):
    a=(i+U(-.347,.283))*tau/13
    X,Y=polar(x,y,U(d*.691,d*.895),a);Z=ground(X,Y)
    if Z<3:continue
    h=U(6.416,12.276)
    trees.append(((X,Y,Z-.061*h),(h,h,h),U(-pi,pi),R.randrange(9)))
   if k%3!=1:
    # Grain towers with conical tile roofs and narrow upper doors.
    xx,yy=shift(x,y,0,.457*d,r)
    Z=ground(xx,yy)
    if Z<3:continue
    cyl(wall,xx,yy,Z-2.56,4.231,16.67,14)
    for f in [4.,12.464,13.93]:cyl(trim,xx,yy,Z+f,4.497,.484,14)
    lathe(salmon,xx,yy,[(Z+14.43,4.795),(Z+19.1,.436)],14)
    for i in range(7):
     t=i*tau/7+pi/14
     vents(*polar(xx,yy,4.129,t),Z+10,t+HALF,.876,2.216,trim,False)
  grove('Fruit trees',pines+olives,orchard);grove('Windbreaks',cypresses,breaks)
  grove('Homesteads',houses,cottages);grove('Hedgerows',thickets,bushland);grove('Farmyards',pines+olives,trees)
  log('Farmhouses, fruit trees, windbreaks, shrubs',len(cottages),len(orchard),len(breaks),len(bushland))
 farmholdings()
