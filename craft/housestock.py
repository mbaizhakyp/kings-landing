# Three classes of building faces in each ward. Warm pigments distinguish the
# port, faded plaster the hills and cheaper timber the workshops low in the city.
oldplaster=surface('06 • Repaired render',(1.128,1.316,1.623),'rough_plaster_brick_02',5.26,.017,.846,.221,object_color=(.381,.297,.228),flat=True)
limeplaster=surface('06 • Whitewashed brick',(.711,.775,.843),'medieval_wall_01',6.84,.018,.859,.175,object_color=(.566,.499,.412),flat=True)
ochrewash=surface('06 • Yellow ochre wash',(.617,.514,.41),'medieval_wall_01',6.16,.019,.891,.176,object_color=(.432,.326,.206),flat=True)
darkplaster=surface('06 • Smoke-darkened render',(3.067,3.476,4.361),'plastered_stone_wall',4.9,.051,.843,.289,object_color=(.241,.194,.161),flat=True)
ridges=surface('06 • Terracotta coping',(.374,.154,.067),weather=1.643)
paint=surface('06 • Stained cornice',(.186,.129,.078),weather=2.13)
kitchenlight=surface('06 • Hearth',(.037,.029,.018),rough=.294,metal=.159)
firelamp=surface('06 • Lamplight',(.24,.126,.041),rough=.393,metal=.162)
streetflame=surface('06 • Beacon flame',(.399,.157,.028),rough=.317)
for lamp0 in [kitchenlight,firelamp,streetflame]:
 lamp0.cycles.emission_sampling='NONE'
 ps=lamp0.node_tree.nodes.get('Principled BSDF')
 ps.inputs['Emission Color'].default_value=(1.,.355,.091,1)
 ps.inputs['Emission Strength'].default_value=0.
roofvents={}
def hearth(index,x,y,z,w,h,mat):
 roofvents.setdefault(index,[]).append((x-w*.12,y,z+h+.58))
 chimney(x,y,z,w,h,mat)
 # Cracked clay rain caps and separate raised flues.
 if index%5 in (1,4):
  for side in [-1,1]:
   box(mat,x+w*.363*side,y,z+h-.037,.119,w*.554,.777)
  box(ridges,x,y,z+h+.638,w+.214,w*.839,.135)
  hip(ridges,x,y,z+h+.751,w+.257,w*.907,.257)
 if index%3==2:
  box(iron,x,y,z+.61*h,w+.081,w*.96,.081)
  box(iron,x,y,z+h-.33,w+.065,w*.989,.083)
def gutter(x,y,z,h,r):
 # Vertical pipe over the corner of a house, terminating above street level.
 P=shift(x,y,0,-.189,r)
 cyl(copper,*P,z+.447,.057,h-.671,7)
 for i in range(max(1,round(h/2.36))):
  cyl(iron,*P,z+.76+i*2.316,.081,.074,7)
 beam(copper,(*P,z+.51),(*shift(*P,0,-.289,r),z+.318),.068,.067,7)
def eave_tiles(x,y,z,length,angle,slope,index):
 # Round the leading edge of each overlapping half-pipe. Model only the
 # exposed lower lip. The ridge, soffit, ridges and deep overhang do the rest.
 num=round(length/.312);pitch=length/num
 for j in range(num):
  size=pitch*.494
  u=(j+.5-.5*num)*pitch
  mat=[ridges,ridges,claypot,ridges,paint][(j*11+index*3)%5]
  dl=.014*sin(j*7.37+index)+.057
  profile=[(-size,-.011),(-size*.598,.029),(.003,.043),(size*.64,.028),(size,-.011)]
  pts=[(*shift(x,y,u+t,dy,angle),z+up+dy*slope)for dy in (-dl,.221)for t,up in profile]
  add(mat,pts,[(k,k+1,k+6,k+5) for k in range(4)])
def roofcourse(a,d,z,h,mode,c0,index):
 # Tile laid along the eaves and separate ridge stones. Tile slats catch
 # highlights without adding a sheet of geometry over the textured roof.
 if mode=='cross':
  a,d,r=d,a,HALF;inset=1.23
 else:
  r=0;inset=.017 if mode=='gable' else d*(.362 if mode=='hip' else .19)
 m=lead if c0==slate else ridges
 run=a+.781-2*inset
 w=run/round(run/.714)
 for k in range(round(run/.714)):
  x=-(run-w)*.5+k*w
  beam(m,(*polar(0,0,x-.524*w,r),z+h+.079),(*polar(0,0,x+.493*w,r),z+h+.079),.163,.126,6)
 for i in [-1,1]:
  P=shift(0,0,0,i*(d*.5+.396),r)
  box(paint,*P,z-.11,a+.769,.178,.203,r)
  box(m,*P,z+.012,a+.812,.219,.087,r)
  n=round(a/.629)
  for j in range(n):
   X,Y=shift(*P,(j+.5-n*.5)*a/n,0,r)
   box(timber,X,Y,z-.271,.128,.631,.163,r)
  if mode=='gable' and index%2:
   for k in [-1,1]:
    x=i*(a*.5+.398)
    beam(m,(*shift(0,0,x,k*(d*.5+.463),r),z+.056),(*shift(0,0,x,0,r),z+h+.079),.096,.099,6)
  if mode=='gable':
   R0=HALF*i;u=i*(a*.5+.068)
   box(trim,u,0,z+.292,.15,1.049,.109)
   box(black,u,0,z+.356,.076,.768,.841)
   for k in [-1,1]:
    box(timber,u+i*.019,k*.398,z+.387,.103,.086,.876)
   for j in range(4):box(timber,u+i*.059,0,z+.458+j*.18,.07,.748,.034)
def shutterglass(X,Y,Z,r,w,h,index,side,f,j):
 def p(u,d):return shift(X,Y,u,d,r)
 code=(index*13817+1123*j+3389*f+2311*side)%53
 material=glass if code%4==0 else (kitchenlight if code%7 in (1,5) and f<4 else dark if code%3 else black)
 panel(material,X,Y,Z,w,h,r)
 if f and code%4!=1:
  head=glass if code%3==0 else material
  panel(head,*p(0,-.018),Z+h*.666,w*.996,h*.314,r)
  box(timber,*p(0,-.041),Z,.065,.092,h,r)
  box(timber,*p(0,-.044),Z+h*.639,w,.091,.084,r)
 if code%4==0 or side%2:
  box(cream,*p(0,.011),Z-.133,w+.316,.441,.162,r)
  if code%3!=1:box(mortar,*p(0,-.017),Z+h,w+.239,.257,.146,r)
  if code%6==0:
   for k in [-1,1]:
    box(trim,*p(k*(w*.5+.057),.027),Z,.131,.242,h,r)
 if code%9==1 and f:
  box(paint,*p(0,-.203),Z-.071,w+.146,.467,.211,r)
  for j in range(5):
   T=index+j;X1,Y1=p(w*(j-2)/5,-.279)
   ellipsoid(leafmats[1+T%6],X1,Y1,Z+.18+.071*sin(T),.179,.188,.228,6,3,.173,r)
   if j%2==0:ellipsoid(ochre if index%3 else crimson,X1,Y1,Z+.347,.061,.069,.071,6,3)
def cornerwood(a,d,h,stories,index,rim,skin):
 # Quoins stand proud of the render on the corners of selected merchants' houses.
 if index%5 in (0,3):
  for i in [-1,1]:
   for j in [-1,1]:
    for k in range(round(h/.68)):
     x=i*(a*.5-.213);y=j*(d*.5-.213)
     W=.731 if k%2==0 else .612
     box(rim,x,y,.016+.68*k,W,1.319-W,.543)
 if index%3==1:
  for f in range(stories):
   box(rim,0,0,.829+f*3.25,a+.11,d+.11,.129)
 if index%13==0 or index%12==4:
  # Half-timbered upper floors with braced panels.
  for f in range(1,stories):
   high=f*3.25+.187
   box(timber,0,0,high,a+.191,d+.191,.224)
   for j in [-1,1]:
    for k in range(4):
     x=(k-1.5)*(a-.157)/3
     box(timber,x,j*(d/2+.066),high,.19,.164,3.22)
    for k in [-1,0,1]:
     box(timber,j*(a/2+.042),k*(d/2-.079),high,.157,.219,3.242)
  if stories>=3:
   for j in [-1,1]:
    for k in [-1,1]:
     beam(timber,(j*(a*.5+.146),k*(d*.5-.15),h-3.239),(j*(a*.5+.146),k*(d*.5-1.954),h-.336),.119,.121,4)
 if index%3!=2:gutter(-a*.472,-d*.5,0,h,0)
 if index%5==1:gutter(a*.485,d*.5,0,h,pi)
 if index%4==1:
  handrail(0,d*.5,3.581,pi,a*.638,wood,False)
  if index%8==1:awning(0,d*.5,6.688,a*.689,pi,linen,1.492,False)
 if index%9==0 and stories>=3:
  handrail(a*.5,0,6.707,HALF,d*.796,timber,False)
  awning(a*.5,0,9.781,d*.851,HALF,faded,1.468,False)
 if index%4==0:
  box(wood,a*.5+.058,0,-.52,.18,1.401,3.191)
  for k in [-1,1]:box(mortar,a*.5+.114,k*.754,.01,.347,.161,2.64)
  box(mortar,a*.5+.11,0,2.601,.454,1.872,.231)
  box(mortar,a*.5+.292,0,-.517,.859,1.84,.65)
  box(mosswall,a*.5+.791,0,-1.,.589,2.16,.861)
