"""Retarget the original tailored clothes onto an articulated walk cycle in local metres.
+X is the character's right, -Y is forward, +Z is up. Shoes remain anchored in world
space on the supporting treads. Each foot provides the moving IK target for its knee.
"""
import numpy as np
from math import sin, cos, atan2, atan, hypot, pi, tau, sqrt, floor
from elements import groups

def unit(v):return v/max(1e-9,np.linalg.norm(v))
def smooth(t):
 t=max(0.,min(1.,t));return t*t*(3-2*t)
def vec(x,y,z):return np.array([x,y,z],'f')
def rx(a):
 c=cos(a);s=sin(a)
 return np.array([[1,0,0],[0,c,-s],[0,s,c]],'f')
def ry(a):
 c=cos(a);s=sin(a)
 return np.array([[c,0,s],[0,1,0],[-s,0,c]],'f')
def rz(a):
 c=cos(a);s=sin(a)
 return np.array([[c,-s,0],[s,c,0],[0,0,1]],'f')
def rot(x,o,Q):
 return (x-o)@Q.T+o
def neutral(v,i):
 # Reverse the weight shift baked into the still figures before applying the new pose.
 bias=sin(i*2.61+.14)
 src=v.astype(np.float32).copy();x,y,z=v.copy().T
 for j in range(5):
  w=np.clip((z-.101)/.76,0,1);t=np.clip((z-.891)/.521,0,1)
  yaw=.148*bias*(t-.153)*w
  c=np.cos(yaw);s=np.sin(yaw)
  ax=src[:,0]-bias*(.036*w-.054*t)
  ay=src[:,1]+.026*t**1.6+.016*np.clip((z-1.46)*7.4,0,1)
  x[:]=ax*c+ay*s;y[:]=ay*c-ax*s
  z[:]=src[:,2]+.117*x*t*bias
 return np.column_stack((x,y,z))
def axis(a,c):
 w=c-a;u=unit(np.cross(w,vec(1,0,0)));v=unit(np.cross(u,w))
 return np.column_stack((v,u,w))
def muscle(src,out,span,pivot,tip,A,B):
 T=axis(A,B)@np.linalg.inv(axis(pivot,tip))
 out[span]=(src[span]-pivot)@T.T+A
def step(phase,stride,rise,stair,grade,side,base_height=0.,scale=.96,foot_height=None):
 """phase 0 is heel strike. Positive extension is in the direction of travel."""
 p=phase%2.
 q=.5-p
 lift=0.
 tilt=atan(-grade)
 if p<1.126:
  toe_start=.792 if stair else .792-.169*smooth((grade+.14)*3.12)
  pitch=tilt-(.083 if stair else .174)*(1-smooth(p/.18)) + (.343 if stair else .395)*smooth((p-toe_start)/(1.126-toe_start))
 else:
  s=(p-1.126)/.874;d=smooth(s)
  q+=2*d
  if stair:
   # The toe clears each nosing before it begins to move forward.
   lift=2.*rise*(smooth(s*1.525)-d)+.139*sin(s*pi)**.83+.028*sin(2*pi*s)
   pitch=.343+.145*sin(s*pi)-.601*smooth((s-.24)/.62)+.175*smooth((s-.86)/.14)
  else:
   lift=.096*sin(s*pi)+.021*sin(2*s*pi)
   pitch=tilt+.395+.174*sin(2*pi*s)-.568*smooth((s-.21)/.654)
 delta=abs(sin(pitch-tilt))*.121
 A=vec(.091*side,-stride*q,rise*q+lift+delta+base_height)
 return A,rx(pitch),p
def leg(H,A):
 d=A-H;length=np.linalg.norm(d);n=unit(d)
 k=unit(np.cross(vec(1,0,0),n))*(-1.)
 # Ankle to knee is slightly longer than hip to knee.
 l1,l2=.398,.411
 target=min(length,l1+l2-.003)
 u=(target*target+l1*l1-l2*l2)/(2*target)
 offset=sqrt(max(.00001,l1*l1-u*u))
 return H+n*(u*length/target)+k*offset

class Model:
 def __init__(self,i,xyz,edges):
  self.i=i
  a=neutral(xyz,i);self.src=a
  g=groups(len(a),edges);sizes=g[:,1]-g[:,0]
  N=int(np.where(sizes==3240)[0][0]);assert N in (16,18)
  self.robe=N==16;self.start=g[N,0];self.hem=float(a[self.start:self.start+72,2].mean())
  def ix(start,count=1):return slice(g[start,0],g[start+count-1,1])
  arms=np.where(sizes==437)[0]
  assert len(arms)==2
  self.neck=g[arms[1]+9,0];assert sizes[arms[1]+9]==26
  self.maskbody=slice(self.start,len(a));self.parts=[]
  self.jacket=slice(self.start,g[arms[0],0])
  self.back=None
  for i0 in np.where(sizes==1012)[0]:
   if i0<arms[0]:self.back=ix(i0)
  for k,side in enumerate([-1,1]):
   j=k*(N//2)
   if self.robe:j-=1
   foot=a[ix(j+1)][:10].mean(0)
   knee=vec(.085*side,.52*foot[1]-.022,.513)
   hip=vec(.087*side,0,.903)
   bootref=foot+vec(0,-.069,-.128)
   limb=dict(hip=hip,knee=knee,ankle=foot,bootref=bootref,shin=[ix(j+1,2),ix(j+5,2)],boot=[ix(j+3,2),ix(j+7,2)])
   if not self.robe:limb['thigh']=ix(j)
   # Include the carried basket and all its woven straps with the loaded arm.
   arm=arms[k];carrying=(i%6==1 and side<0 or i%7==4 and side>0) and i%6!=3
   brace=i%6==3 or i%8==4
   shoulder=a[ix(arm)][2*23:3*23].mean(0)
   begin=arm-23 if carrying else arm
   if carrying:assert sizes[begin]==64,(i,begin,sizes[begin])
   armgeo=ix(begin,arm+9-begin)
   if k==0:self.jacket=slice(self.start,armgeo.start)
   limb.update(arm=armgeo,loaded=carrying,elbow=brace,pivot=shoulder)
   self.parts.append(limb)
  j=a[self.jacket]
  self.skirt=np.clip((.96-j[:,2])/(.96-self.hem),0,1)**1.5
  self.skirtx=np.clip(j[:,0]*4,-1,1)
  self.yaw=np.clip((a[self.maskbody,2]-.755)*1.65,0,1)
  self.dress=np.clip((.93-a[self.maskbody,2])*1.755,0,1)
 def solve(self,beats,stride,grade=0,stair=False,t=0.,height_offsets=(0,0),scale_z=1.,look=0.):
  a=self.src;out=a.copy();i=self.i
  stride_z=grade*stride
  base=(.842 if stair else .899)-(.026 if stair else .036)*cos(tau*(beats-.039))
  sway=.029*sin(pi*beats)+.004*cos(pi*2*beats-.1)
  body=vec(sway,-(.028 if stair else .004),base-.903)
  # Let the hips settle as the rear leg nears extension on an uphill step.
  targets=[]
  for k,side in enumerate([-1,1]):
   info=self.parts[k]
   sole,R,p=step(beats+(1 if k==0 else 0),stride,stride_z,stair,0 if stair else grade,side,height_offsets[k])
   ankle=sole+R@(info['ankle']-info['bootref'])
   H=info['hip']+body;dif=H-ankle
   excess=dif[2]-sqrt(max(.02,.805**2-dif[0]**2-dif[1]**2))
   body[2]-=.5*(excess+sqrt(excess*excess+.000046))
   targets.append((sole,R,p,ankle))
  skies=[]
  for k,side in enumerate([-1,1]):
   info=self.parts[k];H=info['hip']+body
   sole,R,p,ankle=targets[k];knee=leg(H,ankle)
   skies.append((H,knee,ankle,sole))
   if not self.robe:muscle(a,out,info['thigh'],info['hip'],info['knee'],H,knee)
   for block in info['shin']:muscle(a,out,block,info['ankle'],info['knee'],ankle,knee)
   for block in info['boot']:out[block]=(a[block]-info['bootref'])@R.T+sole
   # Swing from the shoulder, opposite the supporting leg. Heavy loads stay low.
   C=cos(pi*(p-.042));arm=info['arm'];pivot=info['pivot']
   if info['loaded']:swing=.046*C-.034*sin(t*4.8+i)
   elif info['elbow']:swing=.059*C
   else:swing=(.216 if stair else .263)*C + .83*atan(info['ankle'][1]/(.435 if self.robe else .507))
   out[arm]=rot(a[arm],pivot,rx(swing))
  # The leading knee lifts the skirt. A separate travelling fold passes down longer mantles.
  cloth=out[self.jacket]
  if self.robe:
   w=np.maximum(np.clip(-cloth[:,1]*4.7,0.,1.),0.)
   knee=np.minimum(skies[0][1][1],skies[1][1][1])
   cloth[:,1]-=self.skirt*((.054 if not stair else .091)+.075*self.skirtx*cos(pi*beats))*w
   cloth[:,2]+=self.skirt*(w*(.11 if stair else .034)*(1+.6*cos(pi*beats)*self.skirtx)+.056)
   cloth[:,2]+=self.skirt*np.maximum(0,-cloth[:,1]*grade)*.75
   cloth[:,1]+=.026*self.skirt*np.sin(13*cloth[:,0]+3.5*t+i)
  else:
   cloth[:,1]-=self.skirt*(.041*self.skirtx*cos(pi*beats)+.025+.018*sin(5*t))
  if self.back is not None:
   cap=out[self.back];f=np.clip((1.32-cap[:,2])*1.35,0,1)**1.6
   cap[:,1]+=f*(.073+.052*np.sin(cap[:,0]*9+cap[:,2]*6.1+5.8*t+i)+.055*sin(t*4.3+i))
   cap[:,2]+=f*(.028+.027*np.sin(cap[:,0]*12+4*t))
   cap[:,0]+=.038*f*np.sin(cap[:,2]*7.1-4*t)
  # Shoulders turn and lean into the climb, while gaze stays near the horizon.
  torso=out[self.maskbody];cx=torso[:,0].copy();cy=torso[:,1].copy()
  yaw=(.071*cos(pi*beats-.12)+.018*sin(i+1.4*t))*(self.yaw-.19)
  torso[:,0]=cx-cy*yaw;torso[:,1]=cy+cx*yaw
  turn=look*(.43+.57*cos(t*1.53+i*2.61))+.033*sin(2.4*t+i)
  head=out[self.neck:];pivot=vec(0,-.025,1.419)
  head[:]=rot(head,pivot,rz(turn)@rx(.043*cos(t*2.77+i)+.018*cos(2*pi*beats)))
  # Local upright silhouette and arms share the same hip displacement.
  pivot=vec(0,0,.903)
  lean=rx((.122 if stair else .033)+.012*cos(tau*beats))@ry(-.026*sin(pi*beats))
  torso[:]=rot(torso,pivot,lean)+body
  return out,skies
 def rest(self,t,phase,mutual=0.,magnitude=1):
  a=self.src;out=a.copy();i=self.i
  sigh=.006*sin(t*2.51+phase)
  moving=sin(t*1.62+phase);lean=ry(.024*sin(t*1.37+phase)*magnitude)@rx(.019*cos(1.71*t+phase))
  torso=out[self.maskbody]
  head=out[self.neck:];pivot=vec(0,-.025,1.419)
  head[:]=rot(head,pivot,rz((mutual+.179*sin(2*t+phase)+.096*sin(3.56*t+phase))*magnitude)@rx(.048*sin(3.6*t+i)))
  for p in self.parts:
   arm=out[p['arm']];arm[:]=rot(arm,p['pivot'],rx(.086*sin(2.256*t+i+.33*phase)*magnitude))
  pivot=vec(0,0,.903)
  torso[:]=rot(torso,pivot,lean@rz(.048*moving*magnitude))
  torso[:,2]+=self.yaw*sigh
  return out
