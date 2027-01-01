import bpy as b,numpy as np
from math import pi,sin,cos
from motion import xyz,deform,linked
from elements import groups
def gauze(old):
    m=old.copy();m.name='Hanging • '+old.name
    tr=m.node_tree;p=tr.nodes.get('Principled BSDF')
    # Anchor the fibre map to the rest pose, so it moves with a fold.
    reference=tr.nodes.new('ShaderNodeAttribute');reference.attribute_name='Resting weave'
    for nd in list(tr.nodes):
        if nd.type=='TEX_COORD':
            for link in list(nd.outputs['Object'].links):tr.links.new(reference.outputs['Vector'],link.to_socket)
    if p is None:return m
    out=tr.nodes.get('Material Output')
    srf=out.inputs['Surface'];before=srf.links[0].from_socket
    envelope=tr.nodes.new('ShaderNodeBsdfTranslucent');mix=tr.nodes.new('ShaderNodeMixShader')
    color=p.inputs[0]
    if color.is_linked:tr.links.new(color.links[0].from_socket,envelope.inputs[0])
    else:envelope.inputs[0].default_value=color.default_value
    tr.links.new(before,mix.inputs[1]);tr.links.new(envelope.outputs['BSDF'],mix.inputs[2])
    mix.inputs[0].default_value=.237 if 'rose' in old.name else .172
    tr.links.new(mix.outputs[0],srf)
    return m

def wash(s,n,work):
    original=s.objects['Rope and linen • between the eaves'].data
    a=xyz(original)
    # Only rebuild the hand-cut linens that are within reach of the lens.
    patterns=[(117096,4),(117124,1),(117152,7),(117180,2),(117208,1),(118036,7),(118064,4),(118092,3)]
    verts=[];faces=[];material=[];q=[];mats=[]
    nx=42;ny=30
    for i,(j,k) in enumerate(patterns):
        top=a[j:j+28].reshape(7,4,3)[:,0]
        last=a[j+25];p=a[j].copy()
        base=a[j:j+28].copy().reshape(7,4,3)
        mids=base[:,1];low=base[:,2]
        length=float(np.mean(mids[:,2]-low[:,2]))
        tangent=last-p;tangent[2]=0;tangent/=np.linalg.norm(tangent)
        normal=np.array([-tangent[1],tangent[0],0])
        sag=np.polyfit(np.arange(8)/7,np.r_[top[:,2],last[2]],2)
        width=float(np.linalg.norm((last-p)[:2]))
        slip=(-.79/width) if j==118064 else 0
        height=length*(.913 if j==118064 else 1.)
        U,V=np.meshgrid(np.linspace(0,1,nx+1),np.linspace(0,1,ny+1));U=U.ravel();V=V.ravel()
        # Cross hems at the corners are supported by the line. Centimetre-scale tucks catch the light.
        T=U+slip
        X=p[None,:]+(last-p)[None,:]*T[:,None]
        X[:,2]=np.polyval(sag,T)
        height=height-.046*np.cos((U-.5)*11)-.024*np.cos((U-.49)*18.777+i*4.1)
        anchor=X.copy();X[:,2]-=height*V
        w=len(verts);verts.extend(X)
        for v in range(ny):
            for u in range(nx):
                z=w+u+v*(nx+1)
                faces.append((z,z+1,z+nx+2,z+nx+1));material.append(i)
        a[j:j+28]=p
        q.append((slice(w,len(verts)),anchor,U,V,height,normal,tangent,float(i*2.5)))
        mats.append(gauze(original.materials[k]))
    deform(original,a)
    me=b.data.meshes.new('Linen • moving folds')
    me.from_pydata(verts,[],faces)
    for m in mats:me.materials.append(m)
    me.polygons.foreach_set('material_index',np.array(material,dtype='i'))
    me.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
    me.attributes.new('Resting weave','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.array(verts,'f').ravel())
    me.update();o=linked(s,me,'Sunlit laundry')
    o.cycles.use_deform_motion=False
    v=np.array(verts,'f')
    def flow(t):
        for select,p,u,h,L,N,H,ph in q:
            # A slow gust shifts the body. Quicker, smaller ripples travel to the loose hem.
            wind=(.196+.102*sin(ph+2.22*t)+.066*cos(.76*ph+3.961*t))
            broad=(.064*np.sin(5.47*u-2.62*t+ph+h*1.185)+.058*np.cos(11.75*u-3.89*t+h*3.18+ph))
            roll=(.036*np.sin(19.9*u+h*3.16-ph-3.28*t)+.016*np.cos(44*u-2.78*h+ph+2.4*t))
            gust=.046*np.sin(7.716*h+5.2*u+ph-6.942*t)+.026*np.cos(14.04*h-12.06*u+ph-5.7*t)
            depth=h*(wind+broad+roll)+h*h*gust+.017*np.sin(h*pi)*np.sin(24*u+ph+.46*t)
            sideways=h*(.031*np.sin(3.16*t+ph+h*4.16)+.079*(.5-u)+.016*np.sin(6*u+2.9*h-4.56*t))
            depth+=.0078*np.exp(-np.minimum(h,1-h)*78)+.0065*np.exp(-np.minimum(u,1-u)*154)
            pts=p+N*depth[:,None]+H*sideways[:,None]
            # Inextensible vertical strips. Integrate the actual arc length of each moving column.
            mat=pts.reshape(ny+1,nx+1,3)
            dd=np.diff(mat[:,:,:2],axis=0)
            dh=L[:nx+1][None,:]/ny
            drop=np.sqrt(np.maximum(.26*dh*dh,dh*dh-np.einsum('ijk,ijk->ij',dd,dd)))
            mat[1:,:,2]-=np.cumsum(drop,axis=0)
            v[select]=pts
        deform(me,v)
    work.append(flow)
def garlands(s,work):
    m=s.objects['Pennants and braided cords above the markets'].data
    ref=xyz(m);p=ref.copy();e=np.empty((len(m.edges),2),'i');m.edges.foreach_get('vertices',e.ravel())
    g=groups(len(p),e)
    starts=g[(g[:,1]-g[:,0])==5,0]
    ids=starts[:,None]+np.array([[2,3,4]])
    xy=p[starts,:2];phase=xy[:,0]*.706+xy[:,1]*.276
    def wave(t):
        u=phase-t*5.416
        a=np.sin(u)+.57*np.cos(-3.91*t+phase*1.672)
        v=np.array([[.086,.094,.246]])
        p[ids,1]=ref[ids,1]+v*a[:,None]
        p[ids,0]=ref[ids,0]+v*np.cos(phase[:,None]-3.74*t)*.599
        p[ids,2]=ref[ids,2]+v*(.21*a[:,None]+.08*a[:,None]**2)
        deform(m,p)
    work.append(wave)

def standards(s,work):
    # A gentle intermittent draught passes across the court from the sea.
    # Apply one continuous field to the folds, stitched border and heraldic device.
    ob=s.objects['Hanging standards • marble seating • parterre'];m=ob.data
    ref=xyz(m);p=ref.copy()
    items=[]
    # Work in the final castle orientation using the 22 pinned top edges.
    for z,w,h in [(92.84,1.77,9.5),(76.19,1.45,3.81)]:
        top=np.where(np.abs(ref[:,2]-z)<.0004)[0]
        for strip in np.split(top,np.where(np.diff(top)>12)[0]+1):
            if len(strip)!=44:continue
            first=int(strip[0])-2;sl=slice(first,first+1151)
            coords=ref[sl]
            if len(coords)!=1151 or np.min(coords[:,2])<z-h-.01 or np.max(coords[:,2])>z+.01:continue
            y=coords[strip-first,1].mean()
            drop=np.clip((z-coords[:,2])/h,0,1);u=(coords[:,1]-y)/w
            items.append((sl,u,drop,y*.54,w))
    print('MOVING STANDARDS',len(items),flush=True)
    if not items:return
    ob.cycles.use_deform_motion=False
    def sail(t):
        for sl,u,v,ph,w in items:
            gust=.059+.051*sin(2.104*t+ph)+.023*sin(4.47*t+.413*ph)
            front=7.68*v-4.05*t+ph
            ripple=.047*np.sin(front+u*3.64)+.023*np.sin(1.72*front-u*6.58)+.015*np.cos(12.91*u+front*.687)
            pull=(gust+ripple)*w*v
            p[sl,0]=ref[sl,0]-pull
            p[sl,1]=ref[sl,1]+w*v*(.044*np.cos(front*.57)+.049*sin(ph-2.92*t))
            p[sl,2]=ref[sl,2]+.083*pull+.017*w*v*v*np.sin(3.58*u+front)
        deform(m,p)
    work.append(sail)
