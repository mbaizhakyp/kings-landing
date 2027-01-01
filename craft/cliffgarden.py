# Pockets of coral rag, pine and wild olives cling to the uphill break above
# the tidal shelf. Locations follow the exposed cliff mesh by ray intersection.
if 'terrain' not in env.get('EXCLUDE',''):
 stage('01.4  •  The wild terraces',col('01  |  Blackwater and the Crownlands'))
 def fissures():
  seed(27963)
  ground=b.data.objects['Cape • city slopes • hinterland'].evaluated_get(b.context.evaluated_depsgraph_get())
  ledges=[];cover=[];crowns=[]
  for j in range(5368):
   # A few islands of vegetation follow separate broad seams in the limestone.
   t=U(-166,294);x,y,a=cliffpoint(t)
   k=U(4.8,58.12)
   X,Y=polar(x,y,-k,a)
   if Y> -56 and -124<X<108 and Y<63:continue
   ok,p,n,idx=ground.ray_cast((X,Y,460),(0,0,-1))
   if not ok or p.z<5.11 or p.z>63.91:continue
   q=fnoise(X*.053,Y*.043,8,4)+.17*fnoise(X*.142,Y*.138,4,3)
   if n.z>.046 and (q>.042 or (sin(.143*p.z+.077*X+.036*Y)>.492 and q>-.167)):
    h=U(.79,3.21)
    if p.z>33.72 and n.z>.313 and chance()<.091:
     v=U(4.18,8.314)
     crowns.append(((X,Y,p.z-v*.117),(v,v,v),U(0,tau),R.randrange(9)))
    else:cover.append(((X,Y,p.z-h*.283),(h*1.49,h*1.25,h),U(0,tau),R.randrange(7)))
   elif n.z<.71 and chance()<.311 and p.z>18:
    w=U(2.081,14.019);d=w*U(.381,.731);h=w*U(.171,.413)
    ledges.append(((X,Y,p.z-.62*h),(w,d,h),a+HALF+U(-.261,.314),R.randrange(13)))
  grove('High cliff • inclined beds',stacks,ledges)
  grove('High cliff • rooted shrubs',thickets,cover)
  grove('High cliff • old olives',olives+pines,crowns)
  log('Hillside',len(ledges),len(cover),len(crowns))
 fissures()
