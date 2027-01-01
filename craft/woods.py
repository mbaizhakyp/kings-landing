if 'terrain' not in env.get('EXCLUDE',''):
 stage('02  |  Cypress, holm oak and umbrella pine')
 seed(29106)
 def woods():
  space=b.data.objects['Cape • city slopes • hinterland']
  ground=space.evaluated_get(b.context.evaluated_depsgraph_get())
  result=[];thick=[];small=[];outlying=[];saplings=[];tufts=[]
  def hittest(x,y):
   hit,p,n,idx=ground.ray_cast((x,y,1300),(0.,0.,-1.))
   if not hit:return (0,0)
   return p[2],n[2]
  # The ledges facing Blackwater Bay alternate rock outcrops, juniper and clusters of umbrella pines.
  for i in range(11462):
   u=U(-295,382) if i<8173 else U(-1305,1176)
   x,y,r=cliffpoint(u)
   dist=U(-2,83 if abs(u)<260 else 18)
   X,Y=polar(x,y,-dist,r)
   if castle_zone(X,Y,-16) and Y> -30 and X<63:continue
   if X> -21 and X<91 and Y>-56 and Y<65:continue
   if X>76 and Y>-52 and X<114 and Y<64:continue
   if inside_city(X,Y,0) and not castle_zone(X,Y,6):continue
   if fnoise(X*.036,Y*.039,4,3)+U(-.27,.22)<-.14:continue
   Z,slope=hittest(X,Y)
   if Z<4 or slope<.014:continue
   if chance()<.084 and slope>.74 and Z>21:
    h=U(5.7,12)
    result.append(((X,Y,Z-.61),(h,h,h),U(0,tau),R.randrange(9)))
   else:
    h=U(.726,4.19)
    if chance()<.31:
     small.append(((X,Y,Z-.53),(h*1.3,h*1.22,h),U(0,tau),R.randrange(4)))
    else:thick.append(((X,Y,Z-h*.245),(h*1.3,h*1.24,h),U(0,tau),R.randrange(7)))
  for i in range(169674):
   X=U(-3520,1850);Y=U(-362,2635)
   if edge(X,Y)<6 or inside_city(X,Y,-12) or castle_zone(X,Y,55):continue
   if 'clear_valley' in globals() and not clear_valley(X,Y):continue
   if fnoise(X*.0065,Y*.0065,57,5)+U(-.28,.34)<-.069:continue
   z,slope=hittest(X,Y)
   if z<3 or slope<.47:continue
   h=U(3.55,13.85);a=h*U(.949,1.539)
   if z>7 and chance()<.087:
    saplings.append(((X,Y,z-.113*h),(a,a,h),U(0,tau),R.randrange(9)))
   else:outlying.append(((X,Y,z-.26*h),(a,a,h),U(0,tau),R.randrange(9)))
  for i in range(3651):
   u=U(-272,303);x,y,r=cliffpoint(u)
   X,Y=polar(x,y,-U(2,62),r)
   if (X>-86 and X<106 and Y>-65 and Y<71) or (X<-46 and Y>-52):continue
   Z,slope=hittest(X,Y)
   if Z<6 or slope<.12:continue
   h=U(.36,1.46);a=h*U(.71,1.34)
   tufts.append(((X,Y,Z-.18*h),(a,a,h),U(0,tau),R.randrange(4)))
  log('Vegetation counts',list(map(len,[result,thick,small,outlying])))
  grove('The cliffs • pine and oak',pines+olives,result)
  grove('The cliffs • maquis',thickets,thick)
  grove('The cliffs • undergrowth',shrubbery,small)
  grove('Outer woods',valley,outlying)
  grove('Ridge pines',pines+olives,saplings)
  grove('Spurges', [lib['shrub_03.'+str(j)]for j in range(4)],tufts)
 woods()
