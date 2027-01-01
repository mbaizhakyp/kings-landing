seed(5331)
stage('04.4  •  The hospices',septgroup)
# An arcade and galleried lodgings rise up on the east side of the great stair.
def palazzo(x,y,z,r,L,D0,H,n):
 def p(u,d):return shift(x,y,u,d,r)
 step=L/n
 box(wall,*p(0,D0/2),min(z-18,41),L,D0,z-min(z-18,41)+.13,r)
 box(septwhite,*p(0,D0/2),z,L,D0,H,r)
 if H>14.6:
  # Shadow arcade beneath a narrow balcony.
  loggia(*p(0,-2.62),z+.12,r,L-.94,5.37,n,mortar,marble,2.683,True)
 for k in range(n):
  u=(k-(n-1)*.5)*step
  if H<=14.6:
   X,Y=p(u,-.034)
   portal(dark,X,Y,z+.33,2.087,3.456,r,.306,.121)
   archivolt(trim,*p(u,-.195),z+.311,2.132,3.46,r,.183,.379,.121)
  else:
   double_lancet(*p(u,-.047),z+7.514,r,1.824,3.905,marble)
   if k%3==0:hanging(*p(u,-3.024),z+6.916,r,1.047,3.61,indigo,linen,.16,False)
  # Three small grouped arches and a rosette over the centre light.
  for i in [-1,0,1]:
   xx=u+.924*i
   h=2.73-.35*abs(i)
   portal(dark,*p(xx,-.048),z+H-4.282,.783,h,r,.126,.501)
   archivolt(marble,*p(xx,-.148),z+H-4.282,.783,h,r,.092,.327,.501,9)
  for sign in [-1,1]:
   column(marble,*p(u+1.445*sign,-.158),z+H-4.45,3.12,.137)
  for off in [1.4,4.641]:
   box(trim,*p(u,-.104),z+H-off,3.644,.469,.184,r)
 for off,w in [(6.32,.52),(6.91,.36),(H-5.56,.34),(H-.88,.612)]:
  box(trim,*p(0,D0*.5),z+off,L+w,D0+w,.231,r)
 cornice(mortar,*p(0,D0/2),z+H-.697,L,D0,r,.746)
 for j,(A,C) in enumerate(closed(rect(*p(0,D0*.5),L-.44,D0-.41,r))):
  t=along(A,C)
  if j>0:
   M=max(2,int(span(A,C)/3.036))
   for k in range(M):
    xx,yy=shift(*midway(A,C,(k+.5)/M),0,-.291,t)
    for f in range(int((H-1.32)/4.1)):
     h=z+H-4.43-f*4.04
     if f==0 and k%2==0:double_lancet(xx,yy,h,t,1.55,2.49,trim)
     else:vents(xx,yy,h,t,.936,1.967,marble,True)
  M=round(span(A,C)/1.478)
  wallstrip(mortar,A,C,z+H-.261,.478,.951)
  for k in range(M):
   xy=midway(A,C,(k+.5)/M)
   W=span(A,C)/M*.43
   shape(septwhite,*shift(*xy,0,-.281,t),z+H+.419,[(-W,0),(W,0),(W,.78),(W*.58,.817),(W*.43,1.066),(0,1.431),(-W*.43,1.066),(-W*.58,.817),(-W,.78)],t,.567)
   box(marble,*xy,z+H+1.13,2.049*W,.687,.159,t)
   if k%3==0:scupper(*shift(*xy,0,-.304,t),z+H-.58,t,marble)
 # Inset roofed court and ventilating cowls
 hip(terracotta,*p(0,D0*.541),z+H+.15,L-2.43,D0*.665,2.62,r)
 for u in [-L*.311,L*.3]:
  chimney(*p(u,D0*.56),z+H,.791,3.35,mortar)
XSEPT=SEPT[0]
palazzo(XSEPT+22.48,303.335,62.92,-HALF,39.12,17.94,17.39,9)
palazzo(XSEPT+25.63,269.371,57.88,-HALF,28.18,15.97,13.71,6)
palazzo(XSEPT+42.02,316.134,57.16,-HALF,24.841,14.63,13.11,5)
# Annex facing the plaza.
loggia(XSEPT+27.44,281.723,57.998,0,18.3,5.031,4,mortar,trim,3.481,True)
for i in range(6):
 y=261.421+i*3.47
 X=XSEPT+22.16
 if i%3:tree(X,y,57.896,U(7.599,12.055))
 else:bigpot(X,y,57.88,1.22,greenpot)
for i in range(4):
 x=XSEPT+47.627;y=265.69+9.31*i
 tree(x,y,height(x,y)-.191,U(8.035,13.66),'oak')
flush('The eastern cloister and hospice')

stage('04.5  •  Goldsmiths’ Lane and the sept market',septgroup)
def stationer(x,y,z,r,w,d,n,idx,rich=False):
 # Local front on -Y.
 def p(u,v):return shift(x,y,u,v,r)
 h=4.332+3.393*(n-1)
 m=homes[idx%len(homes)];front=pick(shutters)
 roof=[roofs[3],oldtile,roofs[1],terracotta,roofs[4],roofs[5],salmon][idx%7]
 box(mortar,*p(0,d/2),z-16.96,w+.05,d+.05,17.312,r)
 box(m,*p(0,d/2),z+.31,w,d,h-.29,r)
 box(wood,*p(0,d/2),z+h-.03,w+.97,d+1.171,.173,r)
 a=U(2.463,3.742)
 if d<w:roof_pavilion(*p(0,d/2),z+h+.09,w+1.168,d+1.292,a,r,roof)
 else:roof_pavilion(*p(0,d/2),z+h+.09,d+1.292,w+1.168,a,r+HALF,roof)
 chimney(*p(w*.278,d*.59),z+h+.05,1.079,a+U(.64,1.64),m)
 if rich:chimney(*p(-w*.328,d*.418),z+h,.67,a+U(.474,.991),m)
 for sign in [-1,1]:
  u=sign*(w*.5-.23)
  box(cream,*p(u,.14),z,.557,.743,h-.22,r)
  for j in range(round(h/.527)):
   box(trim,*p(u,.217),z+.527*j,.76 if j%2 else .524,.862,.427,r)
 for i,(A,C) in enumerate(closed(rect(*p(0,d/2),w,d,r))):
  t=along(A,C);length=span(A,C)
  k0=max(2,round(length/3.06))
  for j in range(k0):
   xx,yy=shift(*midway(A,C,(j+.5)/k0),0,-.038,t)
   if i==0:
    portal(black,xx,yy,z+.071,1.972,3.16,r,.174,.046)
    archivolt(trim,*shift(xx,yy,0,-.194,r),z+.061,1.972,3.171,r,.227,.56,.046)
    if j in [0,k0-1]:
     portal(wood,*shift(xx,yy,0,-.041,r),z+.063,1.687,3.008,r,.159,.046)
     box(iron,*shift(xx,yy,0,-.085,r),z+.184,.031,.09,2.786,r)
     for dz in [.51,2.034,2.434]:box(iron,*shift(xx,yy,0,-.096,r),z+dz,1.663,.079,.044,r)
    else:
     box(wood,*shift(xx,yy,0,-.244,r),z-.038,2.047,.593,.991,r)
     for k in range(4):bigpot(*shift(xx,yy,(k-1.5)*.41,-.144,r),z+.961,U(.27,.531),pick([claypot,greenpot,trim]),False)
   elif i==2:
    double_lancet(xx,yy,z+1.056,t,1.171,1.91,mortar)
   for k in range(n-1):
    Z=z+h-2.813-3.393*k
    if i==0 or i==1 and idx%2:
     shade=pick([.125,.21,.23,.39,.611,.884,1.82,3.103])
     shutters_open(xx,yy,Z,t,1.239,1.945,front,shade,trim)
    elif rich:vents(xx,yy,Z,t,1.16,2.016,trim)
    elif i==2 or chance()>.2:
     code=(idx*1167+k*631+j*431+i*211)%37
     state=R.getstate()
     if (code%4!=2 or k==0) and k!=3:
      shutters_open(xx,yy,Z,t,1.178,1.886,front,[.133,.256,.375,.733,1.866,2.795][code%6],trim)
     else:shutterglass(xx,yy,Z,t,1.175,1.866,idx,i,k+1,j)
     if j==k0-1 and i==2 and (idx+k)%3==1:
      handrail(*shift(xx,yy,-.318,-.211,t),Z-.427,t,3.026,wood,True)
     R.setstate(state)
  if i!=0:
   if i%2 and idx%2==1:
    x0,y0=shift(*midway(A,C,.432),0,-.084,t)
    portal(timber,x0,y0,z-.324,1.733,3.373,t,.191,.052)
    archivolt(trim,*shift(x0,y0,0,-.091,t),z-.307,1.697,3.36,t,.192,.331,.051)
    box(mortar,*shift(x0,y0,0,-.366,t),z-1.341,2.146,1.125,1.426,t)
   if i==2:
    if idx%3:
     state=R.getstate()
     handrail(*shift(*midway(A,C,.445),0,-.069,t),z+3.776,t,w*.602,timber,False)
     R.setstate(state)
    if idx%4==2:awning(*shift(*midway(A,C,.5),0,-.059,t),z+3.811,w*.62,t,linen,1.71,False)
   if idx%4!=1:gutter(*midway(A,C,.036),z,h,t)
   wallstrip(mortar,A,C,z+3.602,.227,.226)
   wallstrip(trim,A,C,z+h-3.46,.177,.149)
  wallstrip(trim,A,C,z+h-.525,.419,.212)
  if i%2==0:
   for j in range(max(6,round(length/.81))):
    XX,YY=midway(A,C,(j+.5)/max(6,round(length/.81)))
    box(timber,XX,YY,z+h-.296,.175,1.081,.316,t)
 if idx%3:handrail(*p(-.042*w,-.23),z+4.284,r,w*.682,front,rich)
 if idx%2:handrail(*p(w*.19,-.161),z+7.655,r,w*.38,front,rich)
 if idx%4!=2:
  awning(*p(.063*w,-.14),z+3.674,w*.71,r,[ochre,wool,crimson,faded,linen][idx%5],2.607,True)
 elif n>2:
  awning(*p(.033*w,-.1),z+7.507,w*.676,r,wool,1.675,False)
 if rich:
  hanging(*p(-w*.362,-.32),z+h-.897,r,.947,4.188,cloth_dark,braid,.081,False)
 for sign in [-1,1]:
  xx,yy=p(sign*w*.416,-.973)
  bigpot(xx,yy,z+.013,U(.831,1.262),pick([greenpot,claypot]))
 if z>59.:
  for j in range(2):
   box(mortar,*p(0,-.153-j*.397),z-.495,w,.417,.435-j*.211,r)
for idx,(u,y,z,w,d,n) in enumerate([
 (-25.29,258.32,57.88,11.131,14.21,3),(-21.96,270.66,57.88,13.168,13.26,4),
 (-23.91,282.18,57.88,9.419,10.36,4),(-21.64,293.731,63.28,12.987,14.14,4),
 (-21.15,305.368,65.129,9.86,12.118,4),(-22.3,316.99,68.68,12.87,11.137,3),
 (-38.883,321.14,59.405,16.13,12.274,4),(-40.41,304.459,54.531,16.679,15.431,4),
 (-42.16,287.29,51.356,14.36,11.22,4),(-44.382,271.626,49.58,15.21,11.032,3),
 (-41.86,257.39,48.82,11.7,12.116,4),(56.43,293.73,53.16,15.83,10.431,4),
 (56.17,275.26,50.36,20.25,12.111,3),(55.74,258.37,50.16,11.344,10.45,4)]):
 stationer(XSEPT+u,y,z,HALF,w,d,n,idx,idx%4==1)
for i in range(3):
 z=[63.28,65.129,68.68][i];y=[293.671,305.448,316.962][i]
 box(stepStone,XSEPT-20.209,y,49.,5.127,[13.61,9.963,13.498][i],z-49+.011)
for j in [0,1,2]:
 Y=[292.87,310.527,319.41][j]
 X=XSEPT-32.5
 clothesline((X,Y,73.41),(XSEPT-41.2,Y+1.61,68.55),.688,1)
# Street-edge homes outside the raised apron and a pair of sheltered shrines.
for sign in [-1,1]:
 box(mortar,XSEPT+sign*13.491,287.512,42,11.015,6.377,15.786)
 box(gneiss,XSEPT+sign*13.491,287.512,57.762,11.015,6.377,.121)
 v=XSEPT+sign*13.076
 bigpot(v,286.89,57.88,1.61,greenpot)
 tree(v+sign*3.329,287.12,57.796,U(8.14,10.866))
 for j in range(5):
  XX=XSEPT+sign*(25+j*.191);Y=202+8.3*j
  r=-sign*HALF
  kiosk(XX,Y,height(XX,Y)+.053,5.61,r,pick(awningcloth))
 for j in range(3):
  XX=XSEPT+sign*14.01;YY=259.4+7.936*j
  m=([faded,crimson,ochre] if sign==1 else [blue,ochre,wool])[j]
  kiosk(XX,YY,57.891,5.793,-sign*HALF,m)
  bigpot(XX+sign*1.34,YY+3.297,57.881,U(.836,1.221),pick([claypot,greenpot]),j==1)
 for k in range(3):
  XX=XSEPT+sign*(18.71+k*.19);Y=261.264+8.63*k
  clothesline((XX,Y-3.3,61.884),(XSEPT+sign*(21.7 if sign<0 else 25.494),Y+5.863,65.71),.963,1)
  beam(timber,(XX,Y-3.3,57.89),(XX,Y-3.3,62.017),.071)
# Devotional streamers strung between façades, above the market.
clothesline((XSEPT-24.994,258.037,67.68),(XSEPT+25.705,261.451,68.431),3.143)
for side in [-1,1]:
 xx=XSEPT+side*20.754
 beam(timber,(xx,242.416,49),(xx,242.416,62.951),.15,.065)
 ellipsoid(braid,xx,242.416,62.922,.161,.161,.216)
clothesline((XSEPT-20.754,242.416,62.79),(XSEPT+20.754,242.416,62.79),2.118)
flush('Shopfronts, goldsmiths’ lodgings and awnings')
