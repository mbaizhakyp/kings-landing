# Lower walled precincts sit between the densely packed houses and the
# royal terraces. Coordinates are converted by place_keep as a final step.
stage('03.6  •  Armoury and stable yards',castle)
seed(42112)
yard=[(-234,-23),(-207,-48),(-175,-57),(-144,-70),(-133,-46),(-142,-38),(-179,-23),(-216,4),(-233,-1)]
gardenwall=[(-151,-68),(-137,-82),(-70,-103),(-24,-112),(39,-100),(65,-69),(42,-50),(-54,-71),(-116,-49)]
enclosure(yard,11.6,44.9,wall,2.48,True,paving,2.65,{0:(4.17,9.12),1:(4.03,7.84),3:(5.46,11.56,'batt'),8:(4.1,7.9,'flat')})
enclosure(gardenwall,18.31,59.4,wall,3.2,True,paving,2.74,{1:(4.08,11.14),2:(4.4,8.38),4:(5.17,11.4),5:(4.92,8.7,'slate')})
keepwing(-213,-26,44.91,22.4,10.9,8.23,mortar,salmon,-.71,1)
keepwing(-175,-48,44.91,39.8,8.4,6.4,wall,slate,-.351,1)
keepwing(-159,-32,44.91,17.3,8.6,7.67,cream,slate,-.49,1)
canopy(-190,-36,44.965,-.448,11.76,5.86,3.5,incense,wool)
for i in range(6):
 x,y=shift(-179,-38,(i-2.5)*2.39,0,-.354)
 cyl(wood,x,y,44.927,.61,1.46,10)
 for z in [45.14,46.13]:cyl(iron,x,y,z,.639,.11,10)
for i in range(7):
 x,y=shift(-168,-45,-6+2*i,11.51,-.34)
 if i in (1,3,5):
  box(wood,x,y,44.9,1.34,1.21,1.03,-.34)
 else:tree(x,y,44.917,U(6.46,9.65))
# Narrow plinth with cypresses and an artillery court.
for i,j in [(1,2),(2,3),(3,4),(4,5)]:
 A=gardenwall[i];C=gardenwall[j];r=along(A,C)
 for k in range(max(1,round(span(A,C)/5.08))):
  x,y=shift(*midway(A,C,(k+.5)/max(1,round(span(A,C)/5.08))),0,4.68,r)
  if k%3!=2:tree(x,y,59.39,U(7.82,12.6))
  else:lowbush(x,y,59.44,2.9)
canopy(-124,-75,59.41,-.32,12.4,5.6,3.56,wool,flag)
keepwing(43.1,-81.2,59.41,19.62,8.47,11.63,redstone,slate,1.08,2)
for j in range(5):
 x,y=shift(-48,-100.75,8*j,0,-.128)
 box(trim,x,y,59.44,1.5,1.5,.41);lathe(redstone,x,y,[(59.781,.67),(60.21,.57),(60.37,.76),(61.04,.56),(61.29,.65)],10)
 lowbush(x,y,61.25,1.67)
# Terraced service lane under the sea wall.
lowerS=[(-245,34),(-222,32),(-198,53),(-196,72),(-231,63),(-247,54)]
enclosure(lowerS,3.,36.1,mortar,1.9,True,paving,2.18,{4:(4.52,9.54,'batt')})
keepwing(-229,49,36.12,18.7,9.46,8.21,wall,salmon,.41,2)
for x,y in [(-220,54),(-237,43),(-232,56),(-219,46)]:
 tree(x,y,36.14,U(6.37,9.98))
for k in range(5):
 x,y=shift(-196,81,(k-2)*4,0,.33)
 lowbush(x,y,48.56,U(1.37,2.73))
# Offset the servants' stair from the processional causeway.
keepwalk((-251.3,35),(-228,35),26.29,36.23,5.53,53)
frame_gate(-224.13,36.75,36.09,-HALF,3.43,6.38,trim)
flush('Stables • armory • the servants’ route')

stage('03.7  •  The royal heralds and the privy garden',castle)
# Royal guards' gallery above the outer stair.
for x,y,z,r,w,h in [(-224,5.22,58.48,-HALF,1.72,6.05),(-224,30.21,58.48,-HALF,1.72,6.05),(-151,13.7,74.46,-HALF,1.73,7.9),(-151,22.3,74.46,-HALF,1.73,7.9),(-72.4,-8.74,92.84,-HALF,1.77,9.5),(-72.4,5.78,92.84,-HALF,1.77,9.5)]:
 hanging(x,y,z,r,w,h)
for x,y,z in [(-228.2,7.5,51.6),(-228.2,28.5,51.6),(-152.1,11,65.7),(-152.1,25,65.7),(-73,-9,85.7),(-73,5.4,85.7)]:
 box(trim,x+.38,y,z-.19,1.22,1.59,.35)
 lathe(iron,x,y,[(z,.31),(z+.47,.39),(z+.91,.77),(z+1.04,.81)],10)
 for j in range(6):
  X,Y=polar(x,y,.734,tau*j/6);beam(iron,(X,Y,z+.893),(X,Y,z+1.537),.036)
 cyl(iron,x,y,z+1.46,.799,.071,12)
# Small tournaments and the shadow of the stable awnings.
canopy(-170,40.67,outerZ+.036,-.08,19.2,6.81,3.56,incense,wool)
canopy(-198,-.41,outerZ+.033,-.25,11.9,5.43,3.461,cloth_dark,linen)
for j in range(4):
 x=-194+9.44*j
 box(wood,x,37,outerZ+.07,4.133,1.46,.97)
 for sign in [-1,1]:box(timber,x,37+sign*1.16,outerZ+.08,4.17,.526,.5)
for P,Q in [((-135,1.1),(-111,1.1)),((-142,28.68),(-70,28.68)),((-101.7,-47),(-101.7,-12)),((-106.8,51),(-106.8,84)),((-96.7,31),(-96.7,79))]:
 for sign in [-1,1]:
  a=along(P,Q)
  wallstrip(trim,shift(*P,0,sign*1.482,a),shift(*Q,0,sign*1.482,a),midZ+.028,.24,.031)
for X in [-120,-82]:
 for Y in [-23.5,43.5]:
  for i in [-1,1]:
   for j in [-1,1]:
    a=X+7.14*i;c=Y+8.32*j
    # Slightly raised concentric beds planted with flowering herbs and orange trees.
    for f in range(7):
     xx,yy=polar(a,c,1.859,tau*f/7)
     plant(lib['shrub_03.'+str(f%4)],xx,yy,midZ+.45,U(.43,.88),.931,.88)
    cyl(trim,a,c,midZ+.43,.647,.14,11)
    lathe(rust,a,c,[(midZ+.566,.386),(midZ+.713,.55),(midZ+1.118,.674),(midZ+1.227,.693)],12)
    if (i+j)%3:tree(a,c,midZ+1.15,U(3.11,4.47),'bush')
    else:lowbush(a,c,midZ+1.18,1.85)
  for sign in [-1,1]:
   for k in [-1,1]:
    xx=X+sign*5.36;yy=Y+k*9.43
    wallstrip(leafmats[3],(xx-2.6,yy),(xx+2.6,yy),midZ+.44,.56,.684)
  for j in range(19):
   t=tau*j/19
   X1,Y1=polar(X,Y,4.33,t);X2,Y2=polar(X,Y,4.33,t+tau/19)
   wallstrip(mortar,(X1,Y1),(X2,Y2),midZ+.53,.54,.51)
for i in [-1,1]:
 for x in [-123,-81]:
  y=18+8*i
  box(mortar,x,y,midZ+.61,4.29,.861,.209)
  for j in [-1,1]:box(trim,x+1.451*j,y,midZ+.034,.54,.682,.673)
for x,y in [(-139.3,-34),(-136.1,43.2),(-134,59),(-132.3,67.4),(-100.2,66),(-78.1,65),(-63.5,82.3),(-43.6,89.85),(-21,90.4)]:
 tree(x,y,midZ+.021,U(8.96,14.93))
# Awnings and an open arcade terminate the upper promenade.
loggia(-72.4,30.71,midZ+.117,-HALF,36,10.52,8,wall,trim,4.9)
for y in [16.3,24.1,38.3,46.3]:
 hanging(-73.,y,76.19,-HALF,1.45,3.81,cloth_dark,braid)
for j in [1,2,3,6]:
 A=middle[j];C=middle[j+1];r=along(A,C)
 for i in range(1,6):
  if i not in (1,5):
   x,y=shift(*midway(A,C,i/6),0,-.118,r);double_lancet(x,y,57.56,r,1.462,3.36,wall)
flush('Hanging standards • marble seating • parterre')
