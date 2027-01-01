def wharf_life():
 seed(79585)
 stage('07.3  •  Porters and sailors',crew_group)
 porters=[];vendors=[];mariners=[]
 used=DOCKGOODS[:]
 def free(x,y):
  if any(hypot(x-u,y-v)<r for u,v,r in used):return False
  used.append((x,y,.94));return True
 for X,Y in QUAYS:
  for j in range(R.randint(8,19)):
   x=X+U(-10.426,10.326);y=Y+U(-17.462,-7.248)
   if free(x,y):attend(porters if j%3 else vendors,x,y,3.008,U(0,tau),n=9 if j%3 else 36)
  for j in range(3):
   x=X+U(-6,1.84);y=Y-U(1.961,5.06)
   if free(x,y):attend(vendors,x,y,3.004,U(-1.227,1.87))
 for A,C,w,z in JETTIES:
  t=along(A,C)
  for j in range(R.randint(5,11)):
   x,y=shift(*midway(A,C,U(.106,.984)),0,U(-.327,.329)*w,t)
   if free(x,y):attend(porters,x,y,z+.006,t+pick([-1,1])*HALF+U(-.168,.167),n=9)
 for A,C,t in MOLES:
  for n in range(5):
   x,y=shift(*midway(A,C,U(.13,.882)),0,U(-2.55,2.337),t)
   if free(x,y):attend(porters,x,y,3.968,U(0,tau),n=9)
 # Small crews are instanced upright in ship space and meet the planked decks.
 b.context.view_layer.update()
 for ob in SHIPS:
  for j,(x,y,z) in enumerate([(-11.9,1.1,4.027),(-10.76,-.86,4.027),(-9.667,2.269,4.027),(-9.1,.692,4.026),
       (-2.652,2.57,1.968),(.254,1.667,1.965),(-1.406,-2.441,1.952),(3.396,2.423,1.964),(3.84,-.715,1.982),
       (4.885,-2.118,1.954),(8.721,-1.184,3.18),(10.414,.956,3.18)]):
   if j>2 and chance()<.273:continue
   p=ob.matrix_world@Vector((x,y,z))
   attend(mariners,*tuple(p),ob.rotation_euler.z+U(-1.499,2.92),n=9)
 for ob in FISHERY:
  for j,(x,y,z) in enumerate([(-1.633,.412,.772),(1.628,-.434,.644)]):
   if j and chance()<.334:continue
   p=ob.matrix_world@Vector((x,y,z))
   attend(mariners,*tuple(p),ob.rotation_euler.z+HALF+U(-.49,.54)+j*pi,n=9,low=.868,high=1.044)
 grove('Dockworkers',sailors,porters)
 grove('Harbor vendors',residents,vendors)
 grove('Deck crews',sailors,mariners)
 log('Crews',len(mariners),'vendors',len(vendors),'porters',len(porters),'ships',len(SHIPS),'skiffs',len(FISHERY))
def gull(i):
 wing=surface('11 • Silvery flight feathers '+str(i),(.296,.351,.393),rough=.868)
 # A shallow gull-wing airfoil, with individual, splayed primaries and a tapered tail.
 ellipsoid(marble,0,0,0,.206,.067,.073,11,6)
 ellipsoid(marble,.164,0,.031,.083,.052,.054,10,6)
 beam(ochre,(.226,0,.027),(.302,0,.018),.024,.009,7)
 for s1 in [-1,1]:
  ellipsoid(black,.189,.047*s1,.047,.007,.005,.006,6,4)
  h=[.024,.143,.236,-.104,.284][i]
  lift=[.118,-.097,.074,-.098,.233][i]
  sections=[(.029,.085,-.122,.012),(.164,.111,-.148,h*.56),(.341,.086,-.129,h),(.477,.123,-.103,h*.964),(.61,.056,-.061,h*.67+lift*.58),(.733,-.062,-.168,lift),(.79,-.15,-.158,lift-.041)]
  v=[];f=[]
  for k,(y,front,back,z) in enumerate(sections):
   u=k*4
   v+=[(front,y*s1,z),((front+back)/2,y*s1,z+.037),(back,y*s1,z-.011),((front+back)/2,y*s1,z-.016)]
   if k:
    for a in range(4):f.append((u-4+a,u-4+(a+1)%4,u+(a+1)%4,u+a))
  add(wing,v,f)
  for k in range(6):
   u=k/5
   X=-.133+.117*u;Y=(.631+.164*u)*s1;Z=mix(h*.43+lift*.63,lift-.056,u)
   add(black,[(.016,Y-.107*s1,Z+.033),(X-.103,Y,Z),(X-.112,Y+.017*s1,Z-.008),(.006,Y-.069*s1,Z+.031)],[(0,1,2,3)])
  add(marble,[(-.073,0,.006),(-.257,0,.009),(-.301,.084*s1,.039),(-.114,.062*s1,.033)],[(0,1,2,3)])
 return flush('Gull '+str(i),True,True)
def seabirds():
 seed(82196)
 stage('07.4  •  Wheeling gulls',crew_group)
 gulls=[gull(i)for i in range(5)]
 for xc,yc,zc,heading,W,n in [
   (-1025,-41,32,2.1,48,11),(-1330,-101,39,-1.24,41,12),(-621,-98,38,-.623,60,7),
   (-278,-124,53,.344,74,11),(65,-231,68,2.117,62,8),(271,-62,91,3.417,58,9),
   (177,112,38,.611,43,9),(-526,-383,46,-.771,81,6),(127,-541,82,.527,73,6),
   (-464,50,93,-.751,45,6),(-965,233,112,2.267,53,5)]:
  for j in range(n):
   X,Y=polar(xc,yc,U(.096,1.312)*W,U(0,tau))
   Z=zc+U(-.294,.23)*W
   if height(X,Y)>Z-25:continue
   t=heading+U(-.694,.73)
   instance(pick(gulls),(X,Y,Z),U(.746,1.07),(U(-.924,.923),U(-.123,.26),t),'Sea gull')
def wake_patterns():
 # Blender interpolates a shallow wake field across the actual ocean surface.
 obj=b.data.objects['Wind ripples • coastal shelves']
 me=obj.data;xyz=np.empty((len(me.vertices),3),'f')
 me.vertices.foreach_get('co',xyz.ravel())
 X,Y,Z=xyz.T;foamMask=np.zeros(len(X),'f')
 for v in SHIPS+FISHERY:
  x,y,z=v.location
  fish=v in FISHERY
  if y>-168 and x<-642:continue
  k=v.scale.x
  t=v.rotation_euler.z
  T=sin(t);R0=cos(t)
  length=(7.58 if fish else 27.83)*k
  radius=length*(1.65 if fish else 2.561)
  idx=np.where((np.abs(X-x)<radius)&(np.abs(Y-y)<radius))[0]
  dx=X[idx]-x;dy=Y[idx]-y
  a=(dx*R0+dy*T)/length
  d=np.abs(dy*R0-dx*T)/length
  lip=.037 if not fish else .076
  arm=np.exp(-np.square((d-(.51-a)*.179-.065)/lip))
  aft=np.exp(-np.square(d/.146))*.48
  width=np.maximum(0,np.minimum(1,1.13+.535*a))*np.clip((.533-a)*2.7,0,1)
  water=(arm+aft)*width
  foamMask[idx]=np.maximum(foamMask[idx],water*(.65 if fish else 1.))
 att=me.attributes.new('wake','FLOAT','POINT')
 att.data.foreach_set('value',foamMask)
 me.update()
 m=me.materials[0];nt=m.node_tree;P=nt.nodes['Principled BSDF']
 pos=node(nt,'NewGeometry',-1330,1331).outputs[0]
 trail=node(nt,'Attribute',-1073,1743,'Kelvin wake');trail.attribute_name='wake'
 churn=noisetex(nt,pos,.714,-1073,1326,6,.719,.733)
 froth=color_ramp(nt,churn,[(.285,(0.,0.,0.)),(.48,(.047,.047,.047)),(.637,(.763,.763,.763)),(.81,(.96,.96,.96))],-809,1346)
 spray=mathnode(nt,'MULTIPLY',trail.outputs['Fac'],froth,-583,1514)
 opacity=mathnode(nt,'MULTIPLY',spray,.27,-369,1517)
 color=blend(nt,'MIX',P.inputs[0].links[0].from_socket,(.266,.386,.384,1.),opacity,31,1142)
 feed(nt,color,P.inputs[0])
if 'waterfront'not in env.get('EXCLUDE',''):
 wharf_life();seabirds()
 if 'terrain'not in env.get('EXCLUDE',''):wake_patterns()
