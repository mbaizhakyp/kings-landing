import numpy as np
from math import pi,tau,sqrt
from elements import groups
class Spray:
    """Follow the original 28 jet arcs and the crowns and droplets sculpted for each one."""
    def __init__(self,x,ed):
        g=groups(len(x),ed);sizes=g[:,1]-g[:,0];rng=np.random.default_rng(501)
        self.x=x;self.out=x.copy();self.tubes=[]
        flight=[];foam=[];crests=[];ripples=[];debris=[]
        for i in np.flatnonzero((sizes==481)|(sizes==819)):
            big=sizes[i]==819
            a,c=g[i];stream=x[a:c].reshape(-1,13,3)
            mids=stream.mean(1)
            U=np.linspace(-.021,1.022,len(mids))
            coeff=np.polyfit(U,mids,2)
            travel=sqrt(-coeff[0,2]/4.905)
            phase=rng.uniform(0,tau);sections=stream-mids[:,None,:]
            self.tubes.append((slice(a,c),mids,sections,U,travel,phase))
            # Match arc flight time and allow the short water threads to separate.
            m=17 if big else 8
            for j in range(i+1,i+m+1):
                f=g[j,0];piece=x[f:f+24]
                loc=piece.mean(0);near=np.argmin(np.linalg.norm(mids-loc,axis=1))
                jitter=loc-mids[near]
                debris.append((f,piece-loc,coeff,jitter,travel,U[near]))
            k=i+1+m
            assert sizes[k]==424
            a,c=g[k];origin=coeff.sum(0);surf=origin[2]
            points=x[a:c]-origin;crests.append((a,origin,points,phase))
            for u in range(1,4):
                first=g[k+u,0];assert sizes[k+u]==235
                arr=x[first:first+235].copy()-origin
                ripples.append((first,origin,arr,phase+(u-1)/3,1. if big else .64))
            count=98 if big else 36
            for j in range(k+4,k+4+count):
                j0=g[j,0];assert sizes[j]==24
                foam.append((j0,origin,phase+j))
            for j in range(k+4+count,k+4+count+(52 if big else 14)):
                j0=g[j,0];assert sizes[j]==30
                drop=x[j0:j0+30];center=drop.mean(0);off=center-origin
                travel=sqrt(8*max(.042,off[2])/9.81)
                flight.append((j0,origin,off,travel,rng.uniform(0.,1.),drop-center))
        def stack(data,sz):
            cols=[np.array(a,'f')for a in zip(*data)]
            cols[0]=cols[0].astype('i')[:,None]+np.arange(sz)[None,:]
            return cols
        self.air=stack(flight,30);self.foam=stack(foam,24);self.crests=stack(crests,424)
        self.ripples=stack(ripples,235);self.debris=stack(debris,24)
        self.foam0=x[self.foam[0]]
    def solve(self,t):
        out=self.out
        for block,centers,sections,U,travel,phase in self.tubes:
            flow=U-t/travel
            # Advect a pressure disturbance along each parabolic stream, retaining the muzzle position.
            wobble=U*(.008*np.sin(flow*23+phase)+.004*np.sin(flow*47+phase*.68))
            points=centers.copy();points[:,0]+=wobble;points[:,1]+=wobble*.633
            points[:,2]+=.014*np.sin(flow*8+phase)*np.sin(U*pi)
            radius=1+(.097*np.sin(flow*31+phase)+.115*np.cos(flow*41-phase))*np.clip(1.5*U,0,1)
            out[block]=(points[:,None,:]+sections*radius[:,None,None]).reshape(-1,3)
        i,ball,curve,jitter,span,delay=self.debris
        q=((delay+t/span)%.8)+.2
        p=curve[:,0]*q[:,None]**2+curve[:,1]*q[:,None]+curve[:,2]
        p+=jitter*(.241+q[:,None]*1.35)
        out[i]=ball+p[:,None,:]
        i,center,delta,span,delay,drop=self.air
        u=(delay+t/span)%1
        point=center.copy()
        point[:,:2]+=delta[:,:2]*(.47+1.156*u[:,None])
        point[:,2]+=4.905*span**2*u*(1-u)-.008
        out[i]=drop+point[:,None,:]
        i,origin,ph=self.foam
        phase=ph+12.8*t
        out[i]=self.foam0+np.column_stack((.008*np.sin(phase),.009*np.cos(.87*phase),.009*np.sin(phase*1.39)))[:,None,:]
        i,origin,points,ph=self.crests
        angle=np.arange(424)[None,:]/53*tau
        peaks=.682+.32*np.sin(11*angle-13.6*t+ph[:,None])+.318*np.cos(5*angle+ph[:,None]+16.867*t)
        a=points.copy();a[:,:,2]*=peaks*1.168
        a[:,:,:2]*=(.991+.109*np.sin(angle*5-9.37*t))[:,:,None]
        out[i]=origin[:,None,:]+a
        i,origin,points,ph,extent=self.ripples
        wave=(ph+t*.813)%1
        a=points.copy();r=np.linalg.norm(a[:,:,:2],axis=2);ref=r.mean(1)
        target=extent*(.134+.374*wave)
        a[:,:,:2]*=(1+(target-ref)[:,None]/np.maximum(.01,r))[:,:,None]
        a[:,:,2]=a[:,:,2]*np.sin(pi*wave[:,None])-.011*(1-np.sin(pi*wave[:,None]))
        out[i]=origin[:,None,:]+a
        return out
