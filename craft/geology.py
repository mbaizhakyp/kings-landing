# Layered cretaceous limestone where the rock face drops into the bay.
def karst_shader(name,stone,brightness=1):
 m=surface(name,(.34,.314,.268),rough=.809)
 nt=m.node_tree;P=nt.nodes['Principled BSDF']
 geometry=node(nt,'NewGeometry',-1900,20)
 pos=geometry.outputs['Position']
 coord=mulvec(nt,pos,(1/11,1/11,1/8),-1640,190)
 txt=boxtex(nt,coord,stone,'Diffuse',-1362,172);disp=boxtex(nt,coord,stone,'Displacement',-1362,-162)
 large=mulvec(nt,pos,(.028,.032,.087),-1610,586);lith=noisetex(nt,large,1.17,-1360,610,5,.66,.54)
 k=mulvec(nt,pos,(.29,.27,.996),-1634,-533);erosion=noisetex(nt,k,1.23,-1311,-546,6,.67,.381)
 hue=color_ramp(nt,lith,[(.29,(.205,.193,.174)),(.45,(.596,.703,.716)),(.53,(.93,1.083,1.219)),(.77,(1.57,1.71,1.79))],-960,561)
 stones=blend(nt,'MULTIPLY',txt,hue,1,-685,255)
 stains=color_ramp(nt,erosion,[(.29,(.209,.189,.162)),(.455,(.702,.689,.643)),(.557,(1.16,1.15,1.14)),(.744,(1.49,1.44,1.38))],-956,-409)
 colored=blend(nt,'MULTIPLY',stones,stains,.766,-463,298)
 heightN=node(nt,'SeparateXYZ',-947,-47);feed(nt,pos,heightN.inputs[0])
 tide=mathnode(nt,'MULTIPLY',heightN.outputs[2],.16,-730,7)
 line=color_ramp(nt,tide,[(0,(.27,.27,.25)),(.29,(.446,.457,.433)),(.42,(.827,.802,.69)),(.91,(brightness,brightness,brightness))],-460,34)
 wet=blend(nt,'MULTIPLY',colored,line,1,-127,316)
 feed(nt,wet,P.inputs[0])
 bump=normal(nt,None,disp,.356,-796,-649,.82)
 normal(nt,P,erosion,.148,-144,-380,.67,bump)
 return m
rock=karst_shader('03 • Weathered limestone','rock_05',1.036)
chalk=karst_shader('03 • Exposed sandstone','rock_wall_03',1.185)
def limestone(n):
 # Fractured bedding planes with a consistent dip. No photogrammetry required for the unseen cliff.
 rng=R.Random(9763+n);coef=rng.uniform(.34,.69);num=38;rows=49
 def sq(a):return copysign(abs(a)**coef,a)
 seedx=rng.uniform(-13,13);seedy=rng.uniform(12,29)
 v=[];f=[]
 ax=rng.uniform(.06,.3);ay=rng.uniform(-.22,.25)
 cut=rng.uniform(.83,1.033);slope=rng.uniform(.09,.36)
 ledges=sorted((rng.uniform(.14,.954),rng.uniform(.019,.069)) for _ in range(8))
 for j in range(rows):
  z=j/(rows-1)
  for i in range(num):
   t=tau*(i+sin(j*.68+i*1.2)*.23)/num
   u=sq(cos(t));d=sq(sin(t));p=z+u*.04+sin(d*6+u)*.01
   r0=1.096-.261*z-.246*smooth(.971,1,z)
   large=fnoise(u*1.6+seedx,d*1.9+seedy,z*1.421,4,.76)
   small=fnoise(u*5.46+seedy,d*5.014,z*9.4+seedx,4,.74)
   ledge=sum(k*(.51-smooth(h-.016,h+.006,p)) for h,k in ledges)
   L=r0+large*.21+small*.147+ledge
   x=u*L+z*ax;y=d*L+z*ay
   top=min(1.04,cut-u*slope*.28+.073*d+.061*large+.029*small)
   h=z*top+small*.0123+large*.027
   v.append((x*.5,y*.5,h))
   k=j*num+i;g=j*num+(i+1)%num
   if j:
    if i%2:f.extend([(k-num,g-num,k),(g-num,g,k)])
    else:f.extend([(k-num,g-num,g),(k-num,g,k)])
 v.append((ax*.5,ay*.5,cut-.014));top=len(v)-1
 for i in range(num):f.append(((rows-1)*num+i,(rows-1)*num+(i+1)%num,top))
 f.append(tuple(reversed(range(num))))
 return finish_mesh(v,f,'Limestone stack %02d'%n,[rock if n%3 else chalk],smooth_shading=True)
stacks=[limestone(j) for j in range(13)]
