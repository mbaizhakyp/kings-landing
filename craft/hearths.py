# Translucent chimney plumes follow the prevailing westerly drift of the flags.
if 'urban' not in env.get('EXCLUDE','') and float(env.get('SMOKE','1'))>0:
 stage('05.5  •  Smoke from the kitchens',city)
 seed(61166)
 def smokestack():
  m=b.data.materials.new('14 • Hearth smoke');m.use_nodes=True;m.diffuse_color=(.18,.18,.18,.082)
  nt=m.node_tree;nt.nodes.clear()
  q=node(nt,'TexCoord',-3145,590);uvw=q.outputs['Object']
  geom=node(nt,'NewGeometry',-3156,-109);world=geom.outputs['Position']
  split=node(nt,'SeparateXYZ',-2911,582);feed(nt,uvw,split.inputs[0])
  x,y,z=split.outputs[:3]
  def M(op,a,b,x,y):return mathnode(nt,op,a,b,x,y)
  def add0(a,b,x,y):return M('ADD',a,b,x,y)
  def mult(a,b,x,y):return M('MULTIPLY',a,b,x,y)
  def sub(a,b,x,y):return M('SUBTRACT',a,b,x,y)
  bend=mult(add0(mult(z,.822,-2681,376),.181,-2474,376),z,-2242,395)
  width=add0(mult(z,.246,-2474,839),.0172,-2231,842)
  # Two independent lateral vortices drive the edge of the smoke.
  warpX=noisetex(nt,world,.176,-2777,-176,3,.565,.471)
  shifted=node(nt,'VectorMath',-2948,-669);shifted.operation='ADD';feed(nt,world,shifted.inputs[0]);shifted.inputs[1].default_value=(21,2,3.22)
  warpY=noisetex(nt,shifted.outputs[0],.149,-2681,-677,3,.562,.411)
  twist=lambda f,t:mult(mult(sub(f,.497,-2412,t),1.596,-2199,t),width,-1969,t)
  dx=add0(sub(x,bend,-1941,409),twist(warpX,-49),-1732,369)
  dy=add0(y,twist(warpY,-427),-1689,19)
  u=M('DIVIDE',dx,width,-1483,423);v=M('DIVIDE',dy,width,-1493,95)
  rr=add0(mult(u,u,-1277,423),mult(v,v,-1277,95),-1065,279)
  roll=color_ramp(nt,rr,[(.0,(1.,1.,1.)),(.144,(.65,.65,.65)),(.391,(.205,.205,.205)),(.712,(.036,.036,.036)),(1.,(0.,0.,0.))],-818,356)
  fade=color_ramp(nt,z,[(.0,(1.,1.,1.)),(.072,(.564,.564,.564)),(.185,(.329,.329,.329)),(.38,(.168,.168,.168)),(.573,(.087,.087,.087)),(.833,(.023,.023,.023)),(1.,(0.,0.,0.))],-1107,796)
  plume=noisetex(nt,world,.719,-1593,-559,4,.56,.457)
  fill=color_ramp(nt,plume,[(.258,(.01,.01,.01)),(.41,(.231,.231,.231)),(.57,(1.692,1.692,1.692)),(.762,(2.483,2.483,2.483))],-1219,-390)
  density=mult(mult(roll,fade,-486,498),mult(fill,.587*float(env.get('SMOKE','1')),-465,79),-284,353)
  density.node.label=density.node.name='Opacity of smoke'
  vapour=node(nt,'BsdfPrincipled',28,-263);nt.nodes.remove(vapour)
  scatter=node(nt,'VolumeScatter',-38,338)
  scatter.inputs['Color'].default_value=(.737,.747,.776,1)
  scatter.inputs['Anisotropy'].default_value=.246
  feed(nt,density,scatter.inputs['Density'])
  output=node(nt,'OutputMaterial',234,333);feed(nt,scatter.outputs['Volume'],output.inputs['Volume'])
  # Closed, outward-facing, tapered geometry minimizes empty ray marching.
  v=[];fc=[];n=10
  for j in range(12):
   z=j/11.;r=(.246*z+.0172)*1.479;fx=(.822*z+.181)*z
   for i in range(n):
    u=i*tau/n;v.append((fx+cos(u)*r,sin(u)*r,z))
    a=i+j*n;b0=j*n+(i+1)%n
    if j:fc.append((a-n,b0-n,b0,a))
  fc.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
  return finish_mesh(v,fc,'Hearth smoke • envelope',[m])
 mist=smokestack()
 plumes=[]
 for x,y,z,a,d,zz,r,i,ward in lots_3d:
  if i not in roofvents:continue
  f=.023
  if ward=='Flea Bottom':f=.039
  if x<-980 and y<581.:f=.044
  if chance()>f or hypot(x+319,y-59)<148:continue
  if any(hypot(v-x,w-y)<53.7 for v,w,q in plumes):continue
  ux,uy,uz=pick(roofvents[i]);X,Y=shift(x,y,ux*a/11,uy*d/9.8,r)
  H=U(12.91,31.31);A=U(.36,.92)
  if chance()<.106:H*=1.392
  ob=instance(mist,(X,Y,z+zz*uz-.21),(A*H,H*U(.535,.933),H),U(2.884,3.358),'Wood smoke')
  ob.visible_shadow=False;ob.visible_diffuse=False;ob.visible_volume_scatter=False
  ob.display_type='WIRE';ob.hide_set(True)
  plumes.append((X,Y,H))
 log('Plumes',len(plumes))
