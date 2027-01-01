stage('04.3  •  The processional stair',septgroup)
seed(53649)
# The filming site in Girona has 90 steps. The balusters interleave the posts on both sides.
SFLIGHTS=[(284.32,295.27,57.88,63.28,15.94),(299.47,310.42,63.28,68.68,16.56),(314.62,325.57,68.68,74.08,15.64)]
def step_surface(y):
 # Use the exact constructed walking surface to place people, lamps and statuary.
 for low,high,z0,z1,w in SFLIGHTS:
  if y<low:return z0
  if y<high:return mix(z0,z1,(floor((y-low)/(high-low)*30)+1)/30)
 return 74.08
def marble_post(x,y,z):
 box(stepStone,x,y,z-.19,1.027,1.027,.54)
 box(marble,x,y,z+.333,1.105,1.105,.131)
 box(marble,x,y,z+.423,.938,.938,.77)
 box(trim,x,y,z+1.163,1.059,1.059,.15)
 box(marble,x,y,z+1.271,1.221,1.221,.178)
 lathe(marble,x,y,[(z+1.449,.436),(z+1.501,.43),(z+1.572,.349),(z+1.616,.255)],22)
 ellipsoid(marble,x,y,z+1.942,.413,.413,.436,32,22)
def palladian(A,C,z,Z):
 r=along(A,C)
 for dh,w,t,mat in [(+.169,.641,.429,stepStone),(.276,.733,.137,marble),(1.179,.45,.17,marble),(1.233,.554,.091,marble),(1.292,.49,.066,marble)]:
  ramp(mat,A,C,z+dh,Z+dh,w,t)
 for k in range(1,round(span(A,C)/.542)):
  u=k/round(span(A,C)/.542)
  x,y=midway(A,C,u);h=mix(z,Z,u)
  lathe(marble,x,y,[(h+.151,.175),(h+.334,.18),(h+.393,.127),(h+.45,.113),(h+.519,.162),(h+.613,.181),(h+.684,.164),(h+.801,.09),(h+.986,.083),(h+1.017,.164),(h+1.092,.172)],12)
def marble_steps():
 x,y=SEPT
 # Upper apron, kept clear for ceremonies. The center threads through two garden courts.
 box(wall,x,340,38,56.52,29.33,36);box(tiles,x,340,73.94,56.67,29.33,.143)
 for sign in [-1,1]:
  X=x+sign*27.99
  rail((X,325.48),(X,355),74.084,marble,.64,1.26)
  for j in range(6):
   Y=328.19+j*4.36
   cyl(marble,x+sign*24.21,Y,74.039,1.51,.719,12)
   cyl(stepStone,x+sign*24.21,Y,74.625,1.702,.177,12)
   tree(x+sign*24.21,Y,74.69,U(8.677,13.911))
   lowbush(x+sign*25.43,Y,74.43,U(1.34,2.1))
  gallery_bay(X,333.928,65.04,sign*HALF,9.,1.3,wall)
  for j in range(3):
   Y=330.31+j*5.916
   double_lancet(X+sign*.348,Y,66.12,sign*HALF,2.31,5.046,trim)
   box(mortar,X,Y+2.96,47,2.21,1.43,26.63)
  for j in range(3):
   X1=x+sign*(13.89+j*3.93)
   portal(mosswall,X1,325.263,57.46,3.287,12.32,0,.506,.05)
   archivolt(cream,X1,325.048,57.46,3.287,12.32,0,.266,.66,.05)
  box(stepStone,x+sign*18.06,325.318,71.612,19.66,1.043,.614)
  # Lamp-bordered processional strip.
  for u in [5.59,6.35]:
   box(gneiss,x+u*sign,338,74.079,.284,24.689,.0141)
  for Y in [328.059,344.52]:
   X1=x+sign*10.642
   box(marble,X1,Y,74.091,1.09,1.074,.422)
   lathe(marble,X1,Y,[(74.478,.528),(74.899,.437),(75.938,.256),(75.992,.417),(76.361,.526)],12)
   lathe(verderame,X1,Y,[(76.29,.38),(76.58,.67),(76.72,.746),(76.798,.734)],16)
   for j in range(9):
    a=tau*j/9;u,v=polar(X1,Y,.675,a)
    beam(brass,(u,v,76.652),(u,v,77.206),.051,.034)
   cyl(verderame,X1,Y,77.143,.741,.091,15)
 # Three runs, with large terraces at the head of each flight.
 for flight,(a,d,lo,hi,width) in enumerate(SFLIGHTS):
  N=30;tread=(d-a)/N
  risers(stepStone,(x,a),(x,d),lo,hi,width,N,30.6)
  for i in range(N):
   yy=a+i*tread;Z=mix(lo,hi,(i+1)/N)
   box(marble,x,yy-.009,Z-.037,width,.093,.041)
   # Cut joints run with the limestone to the nosing.
   for k in range(10):
    X=x+(k-4.5+.31*(i%2))*1.52
    box(gneiss,X,yy+tread/2,Z-.0417,.018,tread+.011,.043)
  if flight<2:
   box(mortar,x,d+2.077,34,36.571,4.431,hi-34-.046)
   box(gneiss,x,d+2.079,hi-.137,36.583,4.45,.141)
   for y0 in [d+.27,d+3.925]:box(marble,x,y0,hi,.314+width,.239,.019)
  for sign in [-1,1]:
   X=x+sign*width*.5
   palladian((X,a),(X,d),lo,hi)
   for Y,Z in [(a,lo),(d,hi)]:marble_post(X,Y,Z)
   P=x+sign*(.5*width+.013);Q=x+sign*18.147
   # Six side promenades and the arched undercrofts.
   S=d-4.664;T=(d+4.37) if flight<2 else d+7.81
   X1=(P+Q)/2
   box(mortar,X1,(S+T)/2,39,abs(Q-P),T-S,hi-39-.094)
   box(gneiss,X1,(S+T)/2,hi-.131,abs(Q-P),T-S,.136)
   box(stepStone,X1,S,hi-.63,abs(Q-P)+.28,.764,.624)
   palladian((P,S+.128),(Q,S+.128),hi,hi)
   marble_post(P,S+.128,hi)
   palladian((P,S+.128),(P,d),hi,hi)
   for ix in [0,1,2]:
    XX=X1+(ix-1)*4.713
    box(stepStone,XX,S-.182,hi-9.431,.634,.741,8.987)
    box(trim,XX,S-.174,hi-3.821,.838,.884,.237)
   palladian((Q,S+.128),(Q,T),hi,hi)
   marble_post(Q,S+.128,hi)
   if flight==2:palladian((Q,325.5),(x+sign*27.96,325.5),hi,hi)
   for i in [-1,1]:
    XX=X1+i*2.364
    portal(mosswall,XX,S-.061,hi-12.46,3.82,10.887,0,.338,.072)
    archivolt(trim,XX,S-.238,hi-12.467,3.84,10.912,0,.214,.517,.074)
   # Visitors can rest in the shade on each landing.
   for i in [-1,1]:
    XX=Q-sign*2.57;YY=S+3.792
    box(marble,XX,YY+i*.897,hi,.631,.491,.48)
   box(stepStone,XX,YY,hi+.431,.713,2.642,.136)
   XX=Q-sign*2.061;YY=T-1.561
   lathe(marble,XX,YY,[(hi,.695),(hi+.175,.714),(hi+.212,.457),(hi+.81,.764),(hi+.911,.776),(hi+1.001,.812)],14)
   plant(pick(shrubbery),XX,YY,hi+.795,U(1.38,1.951),1.036,.917)
 # Piazza before the flight. Its lower steps meet the market road.
 box(mortar,x,268.619,29,65.84,31.428,28.79)
 box(gneiss,x,268.62,57.76,65.96,31.431,.119)
 for sign in [-1,1]:
  for k in [0,.53]:
   box(tiles,x+sign*(9.792+k),268.61,57.868,.272,31.431,.022)
  for k in [253.71,254.62,281.55]:
   box(tiles,x+sign*14.93,k,57.864,29.812,.231,.022)
 for r in [2.462,3.118]:
  for j in range(36):
   a=polar(x,268.872,r,tau*j/36);c=polar(x,268.872,r,tau*(j+1)/36)
   wallstrip(tiles,a,c,57.874,.137,.022)
 for j in range(7):
  a=polar(x,268.872,2.471,HALF+tau*j/7);c=polar(x,268.872,2.471,HALF+tau*(j+3)/7)
  wallstrip(marble,a,c,57.882+.0015*j,.102,.022)
 risers(stepStone,(x,242),(x,253),53.032,57.882,31.345,27,37)
 for side in [-1,1]:
  X=x+side*15.621
  palladian((X,242),(X,253),53.032,57.882)
  marble_post(X,242,53.032);marble_post(X,253,57.882)
  X0=x+side*21.526
  box(wall,X0,248,34,10.437,10.,18.988)
  box(gneiss,X0,248,52.91,10.53,10.118,.151)
  rail((x+side*16.5,243.26),(x+side*26.64,243.26),53.09,marble,.68,1.211)
  # Protect the arcade with pairs of old, olive-green cypresses.
  for u in [-1,1]:
   Y=248.079
   tree(X0+u*2.891,Y,53.061,U(10.652,14.77))
   lowbush(X0+u*2.891,Y+1.71,53.057,U(2.047,3.98))
marble_steps()
flush('Visenya’s Hill • ninety steps in three flights')
