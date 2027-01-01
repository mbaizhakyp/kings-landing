# Water displacement on the base ocean and a finer, sub-metre Kelvin pattern.
# Each hull is the origin of the paired wavefronts. White flecks appear at
# breaking peaks diminishing abaft. Less sail gives smaller waves.
if 'waterfront' not in env.get('EXCLUDE','') and 'terrain' not in env.get('EXCLUDE',''):
 def tidal_atlas():
  seed(929377)
  ob=b.data.objects['Wind ripples • coastal shelves'];me=ob.data
  xyz=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',xyz.ravel())
  wh=me.attributes['wake'];intensity=np.empty(len(xyz),'f');wh.data.foreach_get('value',intensity)
  X,Y,Z=xyz.T
  # Small capillary waves overlay the dominant swell.
  Z+=.164*intensity+.029*np.sin(.197*X-.166*Y+1.07*np.sin(.061*X+.198*Y))
  me.vertices.foreach_set('co',xyz.ravel());me.update()
  W=6656;H=3840;res=2.47;x0=-1699;y0=-675
  f=np.zeros((H,W,2),'f')
  for v in SHIPS+FISHERY:
   x,y,z=v.location;fish=v in FISHERY
   k=v.scale.x;t=v.rotation_euler.z;co=cos(t);si=sin(t)
   l=(7.6 if fish else 27.5)*k
   moving=not(y>-184 and x<-421) and v.data.name not in ['Carrack • 02','Carrack • 04']
   speed=U(.734,1.114) if moving else .067
   i0=(x-x0)*res-.5;j0=(y-y0)*res-.5
   px=l*res;rad=ceil(px*(4.92 if moving else .95))
   xa=max(0,floor(i0-rad));xb=min(W,ceil(i0+rad));ya=max(0,floor(j0-rad));yb=min(H,ceil(j0+rad))
   if xa>=xb or ya>=yb:continue
   B0,A0=np.ogrid[ya:yb,xa:xb];dx=(A0-i0)/px;dy=(B0-j0)/px
   u=.517-(dx*co+dy*si)
   d=np.abs(dy*co-dx*si)
   # Widening paired arms and a fainter parallel train of reflected crests.
   gauss=lambda x:np.exp(-np.square(x))
   fall=np.clip((4.3-u)/3.33,0,1)**2*np.clip(u*12,0,1)
   u0=np.maximum(0,u)
   centre=.079*np.sqrt(u0)+.167*u
   w=(.020 if not fish else .039)+.023*u0
   front=gauss((d-centre)/w)*(1+.24*np.sin(29*u+16*d))
   secondary=gauss((d-centre*1.32)/(w*1.193))*(.36+.274*np.cos(17*u+27*d))
   aft=gauss(d/(.081+.037*u0))*np.clip((u-.72)*5.4,0,1)
   crest=gauss((d-.127*np.sin(np.clip(u,0,1)*pi)**.56)/(.023 if not fish else .047))*np.clip((1.19-u)*15,0,1)*np.clip(u*19,0,1)
   cross=np.sin(36*u+5*np.sin(7*d)+.3*np.sin(77*u))*.5+.5
   decay=1 if not fish else .591
   wave=decay*.814*((front+secondary)*fall*speed+.64*crest)
   white=decay*(aft*(.118+.462*cross)+.796*front+.163*secondary)*fall*speed+.606*crest
   slate=f[ya:yb,xa:xb];np.maximum(slate[:,:,0],white,out=slate[:,:,0]);np.maximum(slate[:,:,1],wave,out=slate[:,:,1])
  # Keep the non-color field local: no rendered image or external data source.
  # Store a compact non-color PNG, avoiding a four-channel float image in RAM.
  import struct,zlib
  def chunk(k,v):return struct.pack('>I',len(v))+k+v+struct.pack('>I',zlib.crc32(k+v))
  png=D/'assets'/'shiptracks.png'
  p8=np.zeros((H,W*3+1),'u1');p8[:,1::3]=np.minimum(f[::-1,:,0]*254.9,255).astype('u1');p8[:,2::3]=np.minimum(f[::-1,:,1]*254.9,255).astype('u1')
  buf=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(p8.tobytes(),3))+chunk(b'IEND',b'')
  png.write_bytes(buf)
  del p8,f
  tex=b.data.images.load(str(png),check_existing=True);tex.colorspace_settings.name='Non-Color';tex.name='Keel wakes • world coordinates'
  nt=me.materials[0].node_tree;p=nt.nodes.get('Principled BSDF')
  pos=node(nt,'NewGeometry',-2412,2634).outputs['Position']
  uv=node(nt,'VectorMath',-2120,2693,'Track position');uv.operation='MULTIPLY_ADD'
  feed(nt,pos,uv.inputs[0]);uv.inputs[1].default_value=(res/W,res/H,0);uv.inputs[2].default_value=(-x0*res/W,-y0*res/H,0)
  density=node(nt,'TexImage',-1876,2681,'Sub-metre wakes');density.image=tex;density.extension='CLIP';feed(nt,uv.outputs[0],density.inputs[0])
  sel=node(nt,'SeparateXYZ',-1535,2694);feed(nt,density.outputs[0],sel.inputs[0])
  d=noisetex(nt,pos,1.459,-1947,2151,4,.659,.537)
  breakup=color_ramp(nt,d,[(.241,(0,0,0)),(.369,(.095,.095,.095)),(.488,(.501,.501,.501)),(.613,(.982,.982,.982)),(.798,(.824,.824,.824))],-1627,2153)
  foam=mathnode(nt,'MULTIPLY',sel.outputs[0],breakup,-1186,2547)
  mix=mathnode(nt,'MULTIPLY',foam,.877,-928,2503)
  coolant=blend(nt,'MIX',p.inputs[0].links[0].from_socket,(.496,.597,.618,1),mix,-423,2235)
  feed(nt,coolant,p.inputs['Base Color'])
  rough=blend(nt,'MIX',p.inputs['Roughness'].links[0].from_socket,(.647,.647,.647,1),mix,-107,2506)
  feed(nt,rough,p.inputs['Roughness'])
  ridge=mathnode(nt,'MULTIPLY',sel.outputs[1],d,-647,2659)
  prev=p.inputs['Normal'].links[0].from_socket
  normal(nt,p,ridge,.693,-51,1776,.726,prev)
 tidal_atlas()
