# Physical objects used for scale. All third-party meshes are from Poly Haven under CC0.
with b.data.libraries.load(str(D/'assets'/'collection.blend'),link=False) as (src,dst):
 dst.objects=list(src.objects)
antique={o.name:o.data for o in dst.objects if o and o.type=='MESH'}
def furnish(name,x,y,z,h,r=0,label=None):
 return instance(antique[name+'.0'],(x,y,z),h,r,label or name.replace('_',' ').capitalize())
stage('03.14  •  Gilded lamps and the orange garden',castle)
seed(9187)
def suspend(x,y,z,r,h=.86):
 # Fix a ring to a bracket. The handle meets the end of this chain.
 def pt(u,d,Z):return (*shift(x,y,u,d,r),z+Z)
 beam(iron,pt(0,.27,0),pt(0,-.844,0),.048,.047)
 beam(iron,pt(0,.11,-.534),pt(0,-.41,0),.036,.033)
 box(iron,*shift(x,y,0,-.026,r),z-.641,.176,.14,.806,r)
 beam(brass,pt(0,-.71,.11),pt(0,-.71,-.368),.03,.027)
 ellipsoid(brass,*pt(0,-.71,.107),.083,.083,.095,8,6)
 furnish('wooden_lantern_01',*pt(0,-.71,-h-.352),h,r,'Hanging lantern')
for side in [-1,1]:
 for k in [-338.822,-329.47,-320.041,-311,-301.624,-293.611,-282.871]:
  Y=14.64+side*11.654;r=0 if side>0 else pi
  suspend(k,Y,24.611,r,1.264)
 for k in [-331.1,-289.14]:
  yy=14.642+side*10.281
  furnish('wine_barrel_01',k,yy,18.986,1.01,U(-1.,1.))
  furnish('wooden_crate_02',k+1.318,yy-.13*side,18.992,.547,HALF+.21)
for x,y,r in [(-142.32,12.,HALF),(-142.32,24.,HALF),(-223.53,10.,-HALF),(-223.53,26.,-HALF)]:
 suspend(x,y,70.1 if x>-150 else 52.01,r,1.042)
for y in [17.21,26.21,35.21,44.21]:
 suspend(-72.842,y,73.26,-HALF,.956)
for k in [-44.15,-31.56,-18.93,-6.33,6.27]:
 suspend(k,55.676,89.506,pi)
# Two votive reliefs on side plinths.
for i in [-1,1]:
 X=-278.642;Y=18+11.91*i;Z=threshold
 box(peach,X,Y,Z,2.364,2.516,1.619)
 box(mortar,X,Y,Z+.21,2.581,2.69,.296)
 box(mortar,X,Y,Z+1.591,2.716,2.78,.337)
 # The rearing animal is a relief in oxidized bronze, mirrored on the other side.
 o=furnish('horse_statue_01',X,Y,Z+1.933,2.661,HALF-.51*i if i==1 else -HALF-.52*i,'Bronze horses')
 if i==1:
  o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(brass);horsemesh=o.data
 else:
  o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(brass)
# Shade plants interwoven with the hedge and blue flowers around the citrus.
for x0 in [-120,-82]:
 for y0 in [-23.5,43.5]:
  for i in range(46):
   a=(i+U(-.27,.26))*tau/46
   X,Y=polar(x0,y0,U(2.89,4.05),a)
   plant(antique['periwinkle_plant.'+str(i%6)],X,Y,65.561,U(.37,.88),1.277,1.46)
  for sx in [-1,1]:
   for sy in [-1,1]:
    x=x0+sx*7.7;y=y0+sy*8.
    for i in range(8):
     X,Y=polar(x,y,U(1.713,2.676),tau*i/8)
     plant(antique['flower_heliophila.'+str(1+i%2)],X,Y,65.371,U(.356,.677),1.2,1.227)
# Pilasters around the fountain garden have vases and flower clusters.
for x,y in [(-134,9),(-134,27),(-76,17.682),(-76,28.353),(-74,37.),(-114.,9.182)]:
 cyl(porphyry,x,y,65.032,.835,.196,12)
 lathe(agate,x,y,[(65.173,.565),(65.438,.621),(65.762,.43),(66.18,.597),(66.232,.726),(66.449,.724)],12)
 lathe(porphyry,x,y,[(66.449,.371),(66.61,.359),(66.86,.544),(67.12,.502),(67.154,.58),(67.31,.627)],20)
 for i in range(7):
  X,Y=polar(x,y,.29,tau*i/7)
  plant(antique['periwinkle_plant.'+str(i%4)],X,Y,67.226,U(.516,.981))
flush('The processional lamps • bronze and alabaster')
