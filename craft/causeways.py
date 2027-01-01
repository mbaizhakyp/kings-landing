# Street edge dressing over the same datum as the market and pedestrian groups.
if 'terrain' not in env.get('EXCLUDE','') and 'urban' not in env.get('EXCLUDE','') and 'publiclife' not in env.get('EXCLUDE',''):
 stage('05.6  •  Street gutters and hilly passages',city)
 seed(7794)
 def causeway():
  wet=surface('06 • Slate channels',(.723,.734,.656),'medieval_blocks_03',3.716,.041,.741,.221,object_color=(.197,.154,.096))
  stock=[wall,mortar,wall,mosswall,trim]
  pots=[]
  for i in range(7):
   h=U(.572,1.173)
   mat=[claypot,greenpot,mosswall][i%3]
   lathe(mat,0,0,[(-.118,.226),(.151,.302),(h*.568,.423),(h*.905,.381),(h*.901,.435),(h,.421),(h,.382),(h*.914,.316)],10)
   if i%3!=2:
    for j in range(9):
     X,Y=polar(0,0,U(.094,.549),j*.71)
     ellipsoid(pick(leafmats),X,Y,h+.117*U(.79,1.682),.258,.273,.298,5,3,.261,j)
     if j%4==0:ellipsoid(pick([crimson,linen,ochre]),X,Y,h+.366,.094,.097,.122,6,3)
   else:cyl(earth,0,0,h*.884,.32,.018,9)
   pots.append(flush('Street planter %02d'%i,True))
  grid=json.loads((D/'craft'/'causeways.json').read_text())
  g=b.data.objects['Cape • city slopes • hinterland'].evaluated_get(b.context.evaluated_depsgraph_get())
  def floor_(p):
   ok,pt,no,i=g.ray_cast((*p,315),(0,0,-1))
   return pt.z if ok else height(*p)
  def strip(mat,P,Q,a,w,level,h):
   t=along(P,Q);p=shift(*P,.011,a,t);q=shift(*Q,-.011,a,t)
   ramp(mat,p,q,floor_(p)+level,floor_(q)+level,w,h)
  for x,y,x1,y1,sg,j in grid['curbs']:
   P=(x,y);Q=(x1,y1)
   strip(pick(stock),P,Q,0,U(.263,.324),U(.078,.144),.382)
   if j<8:
    strip(wet,P,Q,-sg*.368,.432,U(.013,.041),.236)
    if chance()<.015:
     r=along(P,Q)
     x,y=shift(*midway(P,Q),0,-sg*.414,r)
     for k in range(6):
      p=shift(x,y,(k-2.5)*.084,0,r)
      box(iron,*p,floor_(p)+.032,.052,.448,.026,r)
  flush('Carriageway • worn curb stones and drains')
  spots=grid['items']
  for key,name,meshes,l,h,offset in [
   ('goods','Shops on the hill',shipments,.819,1.061,-.069),('herbs','Ground ivy and wild herbs',thickets,.418,1.451,-.187),
   ('pots','Potted herbs and blooms',pots,.74,1.454,-.012),('tree','Spice gardens',olives+cypresses+pines,5.484,12.66,-.362),
   ('stall','Freestanding cloth stall',canvasstalls,.86,1.,-.142),('walking','Passageways • pedestrians',residents,.932,1.068,-.017)]:
   calls=[]
   for x,y,t,i in spots[key]:
    k=U(l,h)
    calls.append(((x,y,floor_((x,y))+offset),(k,k,k),t,i%len(meshes)))
   grove(name,meshes,calls)
  # Small raised courts on old footings with a public way cut into the slope.
  people=[]
  for j,(u,y,w) in enumerate([(-55.91,257.54,9.121),(-56.803,271.341,10.128),(-54.762,286.251,10.084),(-57.741,304.789,13.762),(-53.766,320.964,9.8)]):
   x=SEPT[0]+u;z=floor_((x,y))+.581
   X=x-1.371
   box(mosswall,X,y,z-3,3.49,w+.136,3.037)
   box(stepStone,X,y,z-.053,3.614,w+.164,.15)
   for k in [-1,1]:
    beam(timber,(x+.123,y+k*w*.448,z),(x+.123,y+k*w*.448,z+5.618),.079,.071,6)
   if j%2:
    awning(x+.166,y,z+4.26,w*.874,-HALF,faded if j==3 else blue,2.567,True)
    for k in range(2):
     instance(shipments[(j+3*k)%7],(x-1.296,y+(k-.5)*3.241,z+.126),.996,U(0,pi),'Street • stores')
    for k in range(3):
     attend(people,X+U(-1.,1.),y+(k-1)*2.578,z+.103,-HALF+U(-.751,.281))
   elif j!=2:
    handrail(x-1.621,y,z+.091,-HALF,w*.664,timber,False)
    tree(x-2.11,y+.286*w,z+.039,U(6.26,9.816))
    for k in range(3):
     instance(pick(pots),(x-1.894,y-2.481+k*1.261,z+.146),U(.88,1.244),0,'Street • amphora')
   else:
    for k in range(3):attend(people,X+U(-1.36,1.36),y+2.461-1.536*k,z+.079,U(-pi,pi))
    clothesline((x+.13,y-w*.448,z+5.541),(x+.13,y+w*.448,z+5.541),.986,1)
   for k in range(5):
    box(mortar,x-3.223-.376*k,y+.096,z-3.164,.422,2.11,3.282-.201*k)
  flush('The herb market • terraces over the street')
  grove('Neighbors in the herb market',residents,people)
 causeway()
