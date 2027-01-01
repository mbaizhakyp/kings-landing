"""All paths in Z-up metres. Yaw is clockwise from world +Y."""
import math,json
from pathlib import Path
from math import sin,cos,radians,degrees,atan2,sqrt,pi,tau
C=json.loads(Path('tour/geo/city.json').read_text())['cams']
def mix(a,b,t):return (1-t)*a+b*t
def ease(t,m=.42): return (1-m)*t+m*t*t*(3-2*t)
def forward(name,u,v=0,dz=0):
 a=C[name];x,y,z=a['eye'];fx,fy,_=a['aim'];g=math.hypot(fx,fy);fx/=g;fy/=g
 return (x+fx*u+fy*v,y+fy*u-fx*v,z+dz)
def look(eye,target,dyaw=0,dpitch=0):
 x,y,z=[a-b for a,b in zip(target,eye)]
 return degrees(atan2(x,y))+dyaw,degrees(atan2(z,math.hypot(x,y)))+dpitch
def arc(center,radius,angle,dz):
 a=radians(angle)
 return [center[0]+cos(a)*radius,center[1]+sin(a)*radius,center[2]+dz]
def compose(k,t,n=120):
 s=ease(t,.24);u=ease(t,.73);sec=t*(n-1)/24
 roll=0;shift=0;fstop=0;focus=25
 # Small vertical gait and lateral drift, with head stabilization.
 w=sec*1.772*tau;up=.013*sin(w+.51)+.003*sin(w*2-.8);side=.025*sin(w*.5+.329)
 if k=='deck':
  eye=forward('Quarterdeck',mix(-.17,.446,s),.43-.785*s,+.081+.267*s+.026*sin(1.58*sec))
  v=ease(1-(1-t)**1.51,.78);yaw=23.5+15.45*v;pitch=-25.85+35.58*v
  roll=.41*sin(sec*1.34-.46)
  lens=18.92
  fstop=3.6;focus=1/(mix(1/1.665,1/87,ease(min(1,max(0,(t-.078)*1.97)),.83)))
 elif k=='quay':
  d=-.7+7.41*s
  eye=forward('West quay',d,side+.4-.78*s,-.01+up)
  yaw=mix(109.4,88.85,u);pitch=mix(4.35,7.65,u);lens=19.63
 elif k=='alley':
  d=-1.85+7.119*s
  eye=forward('Along River Row',d,side+.63-1.22*s,.024+up)
  yaw=mix(82.3,90.,u);pitch=4.3+2*u;lens=18.54
 elif k=='linen':
  d=-.64+7.77*s
  eye=forward('Hanging linen',d,side+.15-.65*s,up-.187*d-.00075*d*d-.013)
  yaw=mix(-119.2,-114.25,u);pitch=mix(-5.37,2.1,u);lens=17.61
 elif k=='stairs':
  d=5.51*s
  eye=(-1096.41+1.243*s+side,284.526+d,59.69+.49315*d+up*.89)
  yaw=1.83-1.71*u;pitch=18.13+14.53*u;lens=16.55
 elif k=='square':
  eye=(-1099.9+4.67*s+side,260.23+6.8*s,59.618+up)
  yaw=6.53-6.32*u;pitch=14.6+10*u;lens=17.89
 elif k=='garden':
  eye=(-115.19+5.74*s,11.27-3.02*s-1.55*sin(s*pi),67.36+.14*u+up)
  yaw=93.-17*u;pitch=2.1+24.56*u;lens=20.48
 elif k=='bells':
  eye=arc((-1095,393,0),258-53*s,-142-12*s,112+35*s)
  yaw,pitch=look(eye,(-1096,392,117),19.1+1.47*s,1)
  lens=25.1
 elif k=='crown':
  eye=arc((0,0,0),597-128*s,-134+14*s,246-50*s)
  yaw,pitch=look(eye,(-29,19,110),-3,-.55);lens=40.75
 elif k=='bird':
  eye=arc((-12,12,0),558-98*s,135+14*s,174+68*s)
  yaw,pitch=look(eye,(-33,5,106),1.46,-2.7);lens=35.27
 elif k=='bay':
  eye=arc((-45,10,0),1022+102*s,-52.-10*s,103+54*s)
  yaw,pitch=look(eye,(-35,3,111),-8.48,-.92);lens=42.18
 elif k=='east':
  eye=arc((0,0,0),1365+166*s,38.5-6.2*s,67+60*s)
  yaw,pitch=look(eye,(-35,9,112),11.27,-.29);lens=51.0
 elif k=='mast':
  eye=forward('Harbor',-60.+116*s,-47.+57*s,-6.+35*s)
  yaw,pitch=look(eye,(6,14,100),-7.45,0.67);lens=40.65
 else:raise ValueError(k)
 return {'eye':list(eye),'yaw':yaw,'pitch':pitch,'lens':lens,'roll':roll,'shift':shift,'fstop':fstop,'focus':focus}
