# Blend scans into continuous relief under the keep. Turn the open ends
# into the rock face so there are no visible orthogonal tile boundaries.
def stock_assets():
 with b.data.libraries.load(str(D/'assets'/'strata.blend'),link=False) as (src,dst):
  dst.objects=[v for v in src.objects if v.startswith(('coastal_cliff','namaqualand','island_tree_02','shrub_04','shrub_03'))]
 return {ob.name:ob.data for ob in dst.objects if ob and ob.type=='MESH'}
lib.update(stock_assets())
def project_outcrop(name,bend=1.):
 me=lib[name+'.0']
 co=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',co.ravel())
 x,y,z=co.T
 # Each strip curves at both ends behind the modelled stone edge.
 t=np.clip((np.abs(x)-.337)*6.24,0,1)
 turn=t*t*(3-2*t)
 foot=np.clip((.182-z)*5.48,0,1)
 crest=np.clip((z-.774)*4.41,0,1)
 y+=turn*bend*.766+np.sin(x*11+z*4)*.039+.26*crest-.029
 z-=foot**1.6*.243+turn*.077
 me.vertices.foreach_set('co',co.ravel());me.update()
 mat=me.materials[0];nt=mat.node_tree;p=next(i for i in nt.nodes if i.type=='BSDF_PRINCIPLED')
 pos=node(nt,'NewGeometry',-1700,1100).outputs['Position']
 c=node(nt,'SeparateXYZ',-1430,1300);feed(nt,pos,c.inputs[0])
 high=mathnode(nt,'MULTIPLY',c.outputs[2],.151,-1170,1300)
 noise=noisetex(nt,pos,.276,-1440,880,4,.65,.22)
 norm=mathnode(nt,'ADD',high,mathnode(nt,'MULTIPLY',noise,.493,-1155,865),-919,1290)
 wet=color_ramp(nt,norm,[(.16,(.33,.392,.43)),(.504,(.655,.728,.759)),(.86,(1.15,1.147,1.15))],-655,1350)
 color=p.inputs['Base Color'].links[0].from_socket
 tone=color_ramp(nt,noise,[(.234,(.57,.577,.521)),(.48,(.993,1.052,1.046)),(.74,(1.51,1.56,1.514))],-892,904)
 t=blend(nt,'MULTIPLY',tone,wet,1,-371,1058)
 if name.startswith('namaqualand'):t=blend(nt,'MULTIPLY',t,(.852,1.,1.073,1),1,-212,1366)
 feed(nt,blend(nt,'MULTIPLY',color,t,1,-5,825),p.inputs['Base Color'])
 return me
reefs=[project_outcrop(k)for k in ['coastal_cliff_01','coastal_cliff_02','namaqualand_cliff_01','namaqualand_cliff_02']]
def outcrop(x,y,r,H,mesh,w,d,offset,base,tilt):
 X,Y=polar(x,y,offset,r)
 ob=instance(mesh,(X,Y,base),(w,d,H),(tilt,U(-.116,.11),r+HALF+U(-.14,.14)),'Salt-cut ledges')
 return ob
def coastal_ledge():
 stage('01.1  •  Sea cliffs and rock ledges',col('01  |  Blackwater and the Crownlands'))
 state=R.getstate();seed(48612)
 u=-322
 while u<497:
  x,y,r=cliffpoint(u);h0=height(*polar(x,y,-32,r));i=pick([1,1,2,3,3,0])
  L=U(39,86) if i in [0,1] else U(23,56)
  W=U(21.2,32);H=h0*U(.47,.81)+5.35
  outcrop(x,y,r,H,reefs[i],L,W,U(-3,5),-U(2,6),-U(.109,.334))
  u+=L*U(.37,.643)
 for j in range(39):
  u=U(-298,363);x,y,r=cliffpoint(u);h=height(*polar(x,y,-34,r))
  i=pick([1,2,3]);L=U(36,67);W=U(16,32);H=h*U(.56,.96)
  outcrop(x,y,r,H,reefs[i],L,W,U(-19,-9),U(-2.1,h*.129),-U(.18,.39))
 for j in range(48):
  u=U(-285,323);x,y,r=cliffpoint(u)
  outcrop(x,y,r,U(5.6,16.2),pick(reefs[1:]),U(17,49),U(13,28),U(4,14),U(-5.6,-2.9),-U(.108,.41))
 R.setstate(state)
if 'terrain' not in env.get('EXCLUDE','').split(','):coastal_ledge()
