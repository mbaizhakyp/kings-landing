"""Near-field detail in the public courts. Work from the last checked .blend."""
from pathlib import Path
import time,os
D=Path.cwd();T0=time.time()
exec((D/'craft/core.py').read_text())
exec((D/'craft/materials.py').read_text().split('# Faces retain')[0])
s=b.context.scene
def material(label):return next(m for m in b.data.materials if m.name.endswith('• '+label))
def slots(label,n):return [material(label+' %02d'%i) for i in range(n)]
skinset=slots('Complexion',6);hairset=slots('Hair',7);dyedwools=slots('Dyed cloth',23);leafmats=slots('Leaf',10)
steel,calfskin,belt,mail,hessian,minium,umber,brass,iron,timber,flag,linen,sail,leather,ochre,faded,crimson,greenpot,wine,wool,marble,stepStone,gold=map(material,['Cast steel','Waxed calfskin','Waxed leather','Dark plate','Wicker','Carmine','Blackened timber','Aged brass','Ironwork','Timbers','Deep madder','Linen','Flax','Hide','Saffron','Old canvas','Worn rose','Glazed earthenware','Faded scarlet','Parchment silk','Pale veined marble','Processional stair','Hammered gold'])
green=leafmats[3]
def replace_material(m,kind):
 # Separate shaders keep distant instances inexpensive.
 c=list(m.diffuse_color[:3]);H=kind=='hair';C=kind=='skin';L=kind=='hide'
 name='14 • '+m.name.split('• ')[-1]
 if name in b.data.materials:return b.data.materials[name]
 c=[.88*x for x in c]
 a=surface(name,c,rough=.498 if H or L else (.61 if C else .812))
 nt=a.node_tree;p=nt.nodes['Principled BSDF']
 pos=node(nt,'TexCoord',-1590,100).outputs['Object']
 freq=(3.7,3.7,.84)if H else (.742,.842,1.1)if C or L else (1.,1.,.562)
 tex=mulvec(nt,pos,freq,-1370,151)
 noise1=noisetex(nt,tex,47.2 if H else 5.1,-1120,112,5,.578,.235)
 noise2=noisetex(nt,tex,251 if not H else 147,-1120,-209,2,.61,.246)
 factor=color_ramp(nt,noise1,[(.171,(.40,.33,.298)),(.516,(.837,.793,.741)),(.818,(1.34,1.23,1.122))],-784,124)
 col=blend(nt,'MULTIPLY',rgb(c),factor,.454 if C else .865,-411,363)
 factor2=color_ramp(nt,noise2,[(.22,(.455,.410,.381)),(.744,(1.281,1.251,1.161))],-784,-184)
 feed(nt,blend(nt,'MULTIPLY',col,factor2,.438 if C else .639,-143,330),p.inputs['Base Color'])
 inter=normal(nt,None,noise1,.00051 if C else .00187,-488,-72,.461)
 normal(nt,p,noise2,.00031 if C else .00097,-113,-182,.409,inter)
 if C:
  p.inputs['Subsurface Weight'].default_value=.107
  p.inputs['Subsurface Scale'].default_value=.0074
 elif not H and not L:
  p.inputs['Sheen Weight'].default_value=.163;p.inputs['Sheen Roughness'].default_value=.596
  p.inputs['Sheen Tint'].default_value=rgb([q*.61+.139 for q in c])
 elif L:p.inputs['Coat Weight'].default_value=.068
 return a
skinset=[replace_material(m,'skin') for m in skinset]
hairset=[replace_material(m,'hair') for m in hairset]
dyedwools=[replace_material(m,'wool') for m in dyedwools]
calfskin=replace_material(calfskin,'hide');belt=replace_material(belt,'hide');hessian=replace_material(hessian,'wool')
worn=surface('14 • Faded trim',(.438,.23,.081),rough=.612,weather=32.7)
heather=surface('14 • Heather and flax',(.392,.338,.257),rough=.87,weather=33.7)
auburn=surface('14 • Cherry wool',(.132,.031,.022),rough=.81,weather=17.6)
ivory=surface('14 • Sclera',(.321,.252,.184),rough=.492)
brown=surface('14 • Hazel',(.049,.024,.014),rough=.264)
dark=surface('14 • Eyelash',(.017,.008,.0041),rough=.635)
pink=surface('14 • Lips',(.219,.076,.058),rough=.576)
button=surface('14 • Horn and bone',(.191,.147,.083),rough=.369,metal=.232,weather=7.1)
def line(m,pts,rad,finish=0,n=6):
 # Continuous tube with rotation-minimizing ribbons and a tapered tip.
 if type(rad) in (tuple,list):radius=rad
 else:radius=[mix(rad,finish,j/(len(pts)-1))for j in range(len(pts))]
 v=[];f=[];axis=None
 for j,p in enumerate(pts):
  normal=(Vector(pts[min(j+1,len(pts)-1)])-Vector(pts[max(0,j-1)])).normalized()
  if axis is None or abs(axis.dot(normal))>.999:axis=normal.orthogonal()
  sec=normal.cross(axis).normalized();axis=sec.cross(normal)
  for k in range(n):
   a=k*tau/n;v.append(tuple(Vector(p)+axis*(radius[j]*cos(a))+sec*(radius[j]*sin(a))))
   p0=n*j+k;p1=n*j+(k+1)%n
   if j:f.append((p0-n,p1-n,p1,p0))
 f.extend((tuple(reversed(range(n))),tuple(range((len(pts)-1)*n,len(pts)*n))))
 add(m,v,f)
def cord(m,A,C,w,d):
 out=[]
 for i in range(10):
  x,y,z=midway(A,C,i/9);out.append((x,y-.054*sin(i*pi/9),z-d*sin(i*pi/9)))
 line(m,out,w,w,5);return out[5]
def interpolate(z,tab):
 for i in range(1,len(tab)):
  if z<=tab[i][0]:
   return midway(tab[i-1][1:],tab[i][1:],clamp((z-tab[i-1][0])/(tab[i][0]-tab[i-1][0])))
 return tab[-1][1:]
def faces(t,q,skin,hair,variant,robe,guard):
 # Profile, jawline, nose ridge, orbit, zygoma, temples, ears and eyelid margins.
 zt=[(1.479,.021,.032,-.049),(1.483,.032,.043,-.048),(1.489,.043,.053,-.044),(1.502,.056,.065,-.031),
     (1.516,.062,.074,-.021),(1.536,.068,.081,-.012),(1.557,.074,.087,-.007),(1.571,.077,.091,-.004),
     (1.584,.078,.092,-.002),(1.595,.078,.098,.000),(1.61,.079,.099,.002),(1.624,.08,.1,.003),
     (1.644,.079,.097,.006),(1.666,.075,.089,.009),(1.688,.063,.081,.013),(1.707,.042,.063,.014),(1.718,.008,.017,.013)]
 # Use analytic local offsets for the fine features of the face.
 def feature(x,z):
  X=abs(x);u=1000
  def bump(xc,zc,w,d):
   a=(X-xc)/w;b=(z-zc)/d
   return exp(-a*a-b*b)
  return (.0047*bump(.044,1.565,.027,.016)+.012*bump(.001,1.58,.009,.026)+.0223*bump(.001,1.558,.013,.011)
          +.0079*bump(.014,1.554,.0058,.006)-.0052*bump(.032,1.586,.019,.009)+.0053*bump(.033,1.6,.024,.008)
          +.006*bump(0,1.527,.027,.016)+.0024*bump(.012,1.53,.009,.004)+.0029*bump(0,1.519,.017,.004)
          +.0027*bump(0,1.491,.021,.008)-.003*bump(.054,1.539,.016,.018))
 def face(x,z):
  a,d,b=interpolate(z,zt)
  return b-d*sqrt(max(.014,1-(x/a)**2))-feature(x,z)
 def loc(x,z,off=.00071):
  return q(x,face(x,z)-off,z)
 zrow=[1.479,1.483,1.489,1.497,1.503,1.511,1.516,1.519,1.522,1.525,1.529,1.534,1.542,1.548,1.552,1.556,1.559,1.563,1.57,1.576,1.582,1.585,1.589,1.594,1.6,1.605,1.612,1.624,1.644,1.666,1.688,1.707,1.718]
 v=[];f=[]
 angles=[(j-13)*.077 for j in range(27)]+[mix(1.001,tau-1.001,j/16)for j in range(1,16)];N=len(angles)
 for j,z in enumerate(zrow):
  a,d,b=interpolate(z,zt)
  for i,theta in enumerate(angles):
   x=sin(theta)*a;y=b-d*cos(theta)
   if abs(theta)<1.36:y-=feature(x,z)
   v.append(q(x,y,z))
   k=j*N+i;l=j*N+(i+1)%N
   if j:f.append((k-N,l-N,l,k))
 f.extend((tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))))
 add(skin,v,f)
 for sg in (-1,1):
  cx=sg*.0315
  upper=[];lower=[];Brow=[]
  for i in range(10):
   t0=i/9;xx=(.017+.029*t0)*sg;theta=pi*t0
   z0=1.5841+.0016*t0
   upper.append(loc(xx,z0+.00485*sin(theta),.00163))
   lower.append(loc(xx,z0-.00301*sin(theta),.00149))
   Brow.append(loc((.013+t0*.041)*sg,1.599+.0058*sin(pi*t0*.876)-.0036*t0,.00151))
  for i in range(9):add(ivory,[upper[i],lower[i],lower[i+1],upper[i+1]],[(0,1,2,3)if sg>0 else(3,2,1,0)])
  ex,ey,ez=loc(cx,1.5851,.00141)
  ellipsoid(brown,ex,ey,ez,.00431,.00223,.00424,9,5)
  ellipsoid(dark,*loc(cx,1.5852,.00368),.00242,.0011,.0026,6,4)
  line(skin,upper,[.001+.0011*sin(i*pi/9)for i in range(10)])
  line(dark,upper,.00088,.000421,5)
  line(skin,lower,.00121,.00059,5)
  line(hair,Brow,[.0008+.0025*sin(pi*(i+.91)/10) for i in range(10)],n=5)
  ellipsoid(brown,*loc(.0107*sg,1.5522,.00051),.00431,.0019,.00172,8,4)
  ex,ey,ez=q(.076*sg,.004,1.56)
  ellipsoid(skin,ex,ey,ez,.01375,.018,.0307,11,7,0,t)
  points=[q(sg*(.084+.004*cos(a)),.004-.012*sin(a)+.005*cos(a),1.561+.023*cos(a))for a in np.linspace(-1.4,3.03,12)]
  line(skin,points,.00348,.0014,6)
  if robe and variant%4==0:
   circ=[q(.083*sg+.0076*cos(a),.001,1.529+.009*sin(a)) for a in np.linspace(0,tau,13)]
   line(brass,circ,.0016,.0016,5)
 # Warm lip, with a quiet closed expression.
 for j in range(3):
  pts=[];rs=[]
  for k in range(15):
   x=(k-7)*.00345;w=sin(pi*k/14)
   z=1.5241+.0016*(1-w)+(.00273+.0019*sin(198*abs(x)))*w*(1-j)
   pts.append(loc(x,z,.00123 if j!=1 else .00275))
   rs.append(.00041+(.00214 if j!=1 else .00053)*w)
  line(pink if j!=1 else umber,pts,rs,n=5)
def locks(pt,r,hair,variant,robe,hooded):
 if hooded:return
 state=R.getstate();R.seed(1124+variant)
 for i in range(63):
  theta=tau*(i+U(-.34,.34))/63;fr=sin(theta)
  dr=.104*(.87+.15*fr);lean=U(-.19,.23)
  low=(1.578-.071*fr-.011*abs(cos(theta)))+U(-.017,.024) if fr>-.65 else 1.621+U(.0,.016)
  if robe and fr>0:low-=.023*fr
  pts=[];rs=[]
  for k in range(6):
   t=k/5;angle=theta+lean*sin(pi*t)+.148*t
   rad=(.683+.241*sin(t*2.4)+.02*cos(t*7))*.094
   x=rad*cos(angle)
   y=.022+rad*1.259*sin(angle)+max(0.,fr)*.023*t
   pts.append(pt(x,y,mix(1.709,low,t)))
   rs.append((.0039+.0024*sin(t*pi))*(1-t**6)+.00101)
  line(hair,pts,rs,n=5)
 R.setstate(state)
def handmesh(m,wrist,fore,side,grasp):
 # The palm follows the forearm. Independent knuckles curl toward the thumb.
 dr=(Vector(wrist)-Vector(fore)).normalized()
 outward=Vector((side,0.,0.))
 axis=dr.cross(outward).normalized()*side
 inward=-outward+dr*dr.dot(outward)
 inward.normalize()
 def q(s,t,b):return tuple(Vector(wrist)+dr*s+axis*t+inward*b)
 # palm breadth across the four roots
 rings=[(-.023,.031,.023),(.016,.034,.024),(.052,.044,.021),(.08,.043,.018),(.092,.039,.015)]
 v=[];f=[];n=12
 for k,(s,u,h) in enumerate(rings):
  for j in range(n):
   theta=tau*j/n
   v.append(q(s,u*cos(theta),h*sin(theta)*side+.008*(s/.091)**2))
   i=n*k+j;g=n*k+(j+1)%n
   if k:f.append((i-n,g-n,g,i))
 f.extend((tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))))
 add(m,v,f)
 for k in range(4):
  u=(1.5-k)*.01836;L=[.062,.072,.068,.054][k];r=.0107-.00063*k
  if grasp:
   pts=[q(.069,u,-.002),q(.092,u,.0021),q(.111,u,.017),q(.112,u,.039),q(.094,u,.055),q(.079,u,.052)]
  else:
   pts=[q(.07,u,-.004),q(.089,u,.001),q(.089+L*.436,u*1.034,.007),q(.089+L*.695,u*1.08,.021),q(.089+L*.872,u*1.079,.033),q(.089+L*.904,u,.04)]
  line(m,pts,[r*1.121,r,r*.964,r*.865,r*.724,r*.451],n=7)
 line(m,[q(.012,.016,.016),q(.038,.034,.023),q(.055,.042,.033),q(.078,.04,.046),q(.087,.03,.049)],[.019,.018,.013,.011,.008],n=8)
def cloth_drape(m,hood=False,long=.23,scale=1.):
 v=[];f=[];N=44;M=22;edge=[];opposite=[]
 for j in range(M+1):
  u=j/M
  for k in range(N):
   a=k/(N-1)
   t=mix(.367+.201*u,pi-.367-.201*u,a)if not hood else mix(-.942,pi+.942,a)
   wave=sin(9*t+.661+.79*u)+.368*cos(19*t-3*u)+.306*sin(23*t+u*4.1)+.27*cos(5*t+6*u)
   if hood:
    r=.099+.098*u**2+.0072*wave
    z=mix(1.694,1.38-.048*sin(t),u)
    x=r*cos(t)*.968;y=-.023+sin(t)*r*1.086
   else:
    # Keep the front edges behind the sleeves and clear of the back of the tunic.
    r=mix(.199*scale,.384,u**.764)+(.022*u+.009)*wave
    z=mix(1.379,long+.083*abs(cos(t)),u)+.022*wave*u**3
    x=r*cos(t)-.037*u+.022*u*sin(5*u)
    y=.012+.205*u**1.4+.761*r*sin(t)+.103*u**.62
   i=j*N+k
   v.append((x,y,z))
   if not k:edge.append(v[-1])
   if k==N-1:opposite.append(v[-1])
   if k and j:f.append((i-N-1,i-1,i,i-N))
 add(m,v,f)
 for d in [edge,opposite,v[-N:]]:line(m if hood else heather,d,.0037,.0037,4)
def decoration(i,rows,w,sleeve,cloth,belt,hem,guard,robe):
 # Brocade at the skirt and hem, tiny belt fittings and lacing across the breast.
 trim=worn if guard or i%6 in (1,2,5) else heather if i%2 else belt
 xrad=rows[0][1]*w;yrad=rows[0][2]
 for dz,d in ((.019,.006),(.032,.002)):
  pts=[]
  for j in range(73):
   a=tau*j/72+.03*i
   z=hem+.61*(.026*sin(2*a+.865)+.046*cos(a+.628))
   p=11*a+hem*.656+.03*i
   wave=1+.131*1.26*(.67*sin(p)+.33*cos(p*2.931+1.12))
   pts.append((*shift(0,.018,(xrad+.003)*wave*cos(a),(yrad+.004)*wave*sin(a),.01),z+dz))
  line(trim,pts,d,d,4)
 for j in range(6):
  theta=-pi/2+(j-2.5)*.218
  ellipsoid(brass,.1621*w*cos(theta),.005+.1275*sin(theta),1.035,.0049,.005,.0047,6,4)
 for t in (-1,1):
  path=[]
  for j in range(12):
   z=1.075+j*.0262;a,b,x,y,amp=interpolate(z,rows)
   path.append((.022*t,y-b-.005,z))
  line(belt,path,.0045,.0032,5)
  if i%5 or guard:
   for j in range(6):
    x,y,z=path[j*2]
    ellipsoid(button,x,y-.0038,z,.008,.006,.008,7,4)
    if t<0:beam(trim,(x,y-.005,z),(-x,y-.008,z+.022),.0024,.0024,5)
 if not guard and i%3!=1:
  loc=cord(brass,(-.139,-.093,1.387),(.139,-.093,1.387),.0035,.135)
  x,y,z=loc
  ellipsoid(brass,x,y-.013,z-.019,.0173,.007,.023,10,5)
  ellipsoid(button,x,y-.022,z-.015,.0081,.004,.012,8,4)
def rest_pose(data,variant,guard):
 # Mild weight shift in the hip, shoulders and neck, consistent on all layers.
 v=np.empty((len(data.vertices),3),dtype='f');data.vertices.foreach_get('co',v.ravel())
 x,y,z=v.T
 bias=sin(variant*2.61+.14)*(.32 if guard else 1.)
 w=np.clip((z-.101)/.76,0,1)
 t=np.clip((z-.891)/.521,0,1)
 yaw=.148*bias*(t-.153)*w
 x0=x.copy();y0=y.copy()
 x[:]=np.cos(yaw)*x0-np.sin(yaw)*y0+bias*(.036*w-.054*t)
 y[:]=np.sin(yaw)*x0+np.cos(yaw)*y0-.026*t**1.6-.016*np.clip((z-1.46)*7.4,0,1)
 z[:]=z-.117*x0*t*bias
 data.vertices.foreach_set('co',v.ravel());data.update()
exec((D/'craft/courtfigures.py').read_text())
def attire():
 # Keep the original simplified figures in remote streets and the viewport.
 # Create a second library for the two courtyards and the Sept staircase.
 labelmap={'Civilian':'civilian','Guard':'guard','Cleric':'cleric'}
 cache={};libs={};num=0;counter=0
 for name in ['Red Keep • the court','Red Keep • the watch','Red Keep • clerics','Sept • visitors','Sept • the Faith','Sept • the watch','Neighbors in the herb market']:
  ob=s.objects[name];nt=ob.modifiers[0].node_group
  node=next(item for item in nt.nodes if item.type=='COLLECTION_INFO'and not item.inputs['Collection'].default_value.name.startswith('Draft'))
  lib=node.inputs['Collection'].default_value;key=tuple(src.data.name for src in sorted(lib.objects,key=lambda x:x.name))
  if key not in libs:
   tag=key[0].split(' • ')[0]
   store=b.data.collections.new('Wardrobe • '+tag)
   for idx,item in enumerate(key):
    typ,id0=item.split(' • ')
    if item not in cache:
     cache[item]=tailor(int(id0),labelmap[typ])
    mod=cache[item]
    object_for(mod,'%02d • '%idx+mod.name,store)
   libs[key]=store
  node.inputs['Collection'].default_value=libs[key]
  node.label='Ceremonial dress'
  num+=len(ob.data.vertices);counter+=1
  log('Attired',name,len(ob.data.vertices))
 log('Detailed people',num,len(cache),sum(len(u.polygons)for u in cache.values()))
 assert num>234
attire()
# Keep a clear space for the viewer by the near side of the lower pool.
def courtesy():
 ob=s.objects['Red Keep • the court'];me=ob.data
 shifts=[]
 for v in me.vertices:
  x,y,z=v.co
  if hypot(x+110.771,y-16.131)<.02:dst=(-108.43,19.652,65.025);heading=122.
  elif hypot(x+110.158,y-17.751)<.02:dst=(-107.422,20.483,65.025);heading=-49.
  else:continue
  before=list(v.co)
  v.co=dst;me.attributes['turn'].data[v.index].vector.z=radians(heading)
  shifts.append([before,list(dst),heading])
 assert len(shifts)==2
 me.update()
 (D/'tour/arena/people.json').write_text(json.dumps(shifts))
 log('Court by the stair',shifts)
courtesy()
exec((D/'craft/hydraulics.py').read_text())
b.context.view_layer.update()
# Closeups are ordinary perspective camera tests and are not saved with the scene.
assert b.data.objects.get('The court • three cascades and impact pools')
assert not len(b.data.libraries)
b.context.preferences.filepaths.save_version=0
dest=Path(os.environ.get('TARGET','tests/finery.blend')).resolve()
assert dest != Path(b.data.filepath)
b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
log('Saved',dest)
