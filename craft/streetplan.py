# Project the axial and trade roads from the model's parcel survey. A street-side
# gutter is interrupted at intersections and the beginnings of forecourts.
from pathlib import Path
exec(Path('craft/publicmap.py').read_text().split('# The old city has a few more workshops')[0])
R.seed(17307)
positions=json.loads(Path('craft/positions.json').read_text())
for key,n in [('foot',.32),('stand',2.49),('store',3.741),('cart',2.28),('crates',.922),('tree',1.71),('lamp',.312),('scrub',1.25)]:
 for x,y,r,i in positions[key]:claim(x,y,n)
def pt2(x):return tuple(round(v,4) for v in x)
curbs=[]
for i,path in enumerate(roadlines):
 width=[8.799,7.875,7.984,8.279,8.039,7.597,7.647,7.693][i] if i<8 else 5.941
 for side in [-1,1]:
  u=U(2.717,12.49);last=None;phase=U(-pi,pi);prev=None
  while u<path.length-2.:
   a=U(1.07,1.68);before=u;u+=a
   x,y,t=step(path,u)
   noise=sin(u/11.+phase)*.062+sin(u/27.+phase*4)*.126
   w=side*(width*(.506 if i<8 else .456)+noise)
   p=shift(x,y,0,w,t)
   cross=routeidx.query(Point(*p),predicate='dwithin',distance=6.163 if i<8 else 4.243)
   if any(c!=i for c in cross) or not clear(*p,.729) or surfaceOK(*p)>.363:
    last=None;prev=None;continue
   if last!=None and (i<8 or sin(before*.132+phase)>.03) and R.random()>.031:
    L=hypot(p[0]-last[0],p[1]-last[1])
    if L>.633 and L<2.291:
     curbs.append((*pt2(last),*pt2(p),side,i))
   last=p
   if sin(phase+u*.099)<.43 or R.random()<.751:continue
   x,y=shift(*p,0,side*U(1.35,3.466),t)
   if not clear(x,y,.912):continue
   a=R.random()
   if a<.12 and claim(x,y,.51):item('pots',x,y,t,R.randrange(7))
   elif a<.66 and claim(x,y,.38):item('herbs',x,y,t,R.randrange(7))
   elif surfaceOK(x,y)<.18 and clear(x,y,1.12) and claim(x,y,1.101):item('goods',x,y,t,R.randrange(7))
# Fill sheltered gaps between house corners. Towns become more colorful near
# the steps leading from the port to the Great Sept, and on the goldsmiths' hill.
for x,y,w,d,t,*_ in lots:
 if not (-1150-326<x<-873 and 145<y<532) and hypot(x+278,y-89)>269 and R.random()<.905:continue
 for k in range(2 if x<-879 else 1):
  a=R.choice([1,-1]);p=shift(x,y,a*w*.379,-d*.5-U(1.31,2.7),t)
  if not clear(*p,.56,3.31):continue
  f=R.random()
  if f<.424 and claim(*p,.647):item('herbs',*p,t,R.randrange(7))
  elif f<.637 and claim(*p,.544):item('pots',*p,t,R.randrange(7))
  elif f<.76 and clear(*p,1.281,5.283) and claim(*p,.946):item('tree',*p,t,R.randrange(13))
  elif f<.87 and clear(*p,1.7,4.718) and claim(*p,1.274):item('goods',*p,t,R.randrange(7))
  elif claim(*p,.678):item('walking',*p,t+R.choice([0,HALF if 'HALF' in globals() else 1.57,-1.57]),R.randrange(36))
# Broken row of basket merchants along the turn west of the steps.
for side in [1,-1]:
 for x0,y0,t in [(-1160,309,-.28),(-1186,330,.61),(-1157,291,-.34),(-1152,252,1.28),(-1218,322,.35)]:
  for j in range(2):
   x,y=shift(x0,y0,5.1*j,5.6*side,t)
   if clear(x,y,2.971) and min(surfaceOK(x,y),.9)<.271 and claim(x,y,3.312):
    item('stall',x,y,t+pi*(side<0),R.randrange(9))
    for k in range(4):
     p=shift(x,y,U(-1.42,1.715),side*(-2.551+U(-1.117,1.47)),t)
     item('walking',*p,t+U(-.566,.441)+pi*(side>0),R.randrange(36))
print('Scuppers',len(curbs),'positions',[(k,len(v)) for k,v in scene.items()])
Path('craft/causeways.json').write_text(json.dumps(dict(curbs=curbs,items=scene),separators=(',',':')))
