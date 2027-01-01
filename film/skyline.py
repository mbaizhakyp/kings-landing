"""One continuous camera and one continuous set of atmospheric conditions."""
import bpy as b
from math import pi,sin,cos,radians,exp
from mathutils import Vector
from path import mix
from motion import linear

def keyprop(target,attr,val,f):
    if attr.startswith('['):
        target[attr[2:-2]]=val
    else:setattr(target,attr,val)
    target.keyframe_insert(data_path=attr,frame=f)
def sun(o,az,el,energy,tint,diameter,f):
    keyprop(o,'rotation_euler',(radians(90-el),0.,radians(az+90)),f)
    keyprop(o.data,'energy',energy,f)
    keyprop(o.data,'color',tint,f)
    keyprop(o.data,'angle',radians(diameter),f)

def skies(s,key,n,rows,opts,work):
    if opts.get('plain','0')=='1':return
    keylight=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN')
    cloud=next((o for o in s.objects if o.type=='MESH' and o.name.startswith('Cloud shadows')),None)
    tree=s.world.node_tree
    N=tree.nodes;bg=next(nd for nd in N if nd.type=='BACKGROUND')
    fog=s.node_tree.nodes['Coastal haze'].inputs[2]
    def blackbody(f,mult,radiance,fogcolor,sat,angle):
        keyprop(bg.inputs['Strength'],'default_value',radiance,f)
        keyprop(N['Saturation'].inputs['Saturation'],'default_value',sat,f)
        keyprop(N['Sky color'].inputs[2],'default_value',(*mult,1.),f)
        keyprop(N['Sea horizon'].outputs[0],'default_value',tuple(k/radiance for k in fogcolor)+(1.,),f)
        keyprop(N['Horizon'].inputs['Rotation'],'default_value',(0,0,radians(angle)),f)
        keyprop(fog,'default_value',(*fogcolor,1.),f)
        keyprop(s,'["Horizon color"]',list(fogcolor),f)
    if key=='bells':
        from fabric import garlands
        garlands(s,work)
        if cloud:cloud.hide_render=True
        az=float(opts.get('az',216));el=float(opts.get('el',20.5))
        base=float(opts.get('angle',-283.8))
        for f in [1,n]:
            u=(f-1)/(n-1)
            sun(keylight,az,el,8.98,(1.,.748,.505),.746,f)
            blackbody(f,(1.109,.959,.957),.416,(.411,.425,.471),1.082,base-.362*u)
        s['Haze density']=.836
        s['Open sea color']=[.038,.112,.187]
        s['Offshore contrast']=.728
        return
    if cloud:cloud.hide_render=True
    # The city is a kilometre away. Most of the visible lights are the textured
    # emissive windows. Illuminate them using their per-face, per-building attributes.
    for ob in list(s.objects):
        if ob.type=='LIGHT' and ob.data.type!='SUN':ob.hide_render=True
    if float(opts.get('fire','1'))>0.:
        from firelight import illuminate
        illuminate(s,n,float(opts.get('fire','1')))
    blu=b.data.lights.new('Twilight','SUN')
    edge=b.data.objects.new('Twilight key',blu);s.collection.objects.link(edge)
    blu.color=(.421,.602,1.0);blu.angle=radians(1.43)
    edge.rotation_euler=(radians(65.1),0.,radians(341))
    # Normalized time, low sun height, radiance, colour, sky intensity, sky tint, horizon,
    # twilight level, window strength, exposure, saturation.
    curves=[
        (0.,18.83,9.97,(1.,.734,.462),.408,(1.22,1.018,.904),(.436,.446,.482),.0,.005,-.078,1.061),
        (.138,15.66,9.24,(1.,.656,.367),.382,(1.29,.992,.881),(.478,.417,.396),.08,.016,-.054,1.072),
        (.291,10.73,7.28,(1.,.521,.224),.309,(1.371,.867,.816),(.448,.322,.291),.131,.064,.006,1.14),
        (.412,6.24,4.67,(1.,.402,.139),.236,(1.321,.764,.825),(.382,.237,.215),.294,.171,.097,1.162),
        (.497,3.03,2.68,(1.,.365,.106),.181,(1.088,.687,.964),(.274,.18,.197),.446,.338,.18,1.099),
        (.578,.52,.66,(1.,.262,.072),.139,(.829,.692,1.133),(.169,.139,.193),.637,.526,.346,1.022),
        (.666,-1.9,0.,(1.,.232,.066),.119,(.583,.697,1.294),(.097,.124,.212),.865,.746,.476,.964),
        (.809,-2.4,0.,(1.,.221,.062),.094,(.426,.704,1.408),(.054,.098,.192),.97,.961,.591,.894),
        (1.,-3.1,0.,(1.,.207,.052),.08,(.399,.661,1.394),(.038,.079,.164),.949,1.09,.597,.923)]
    offset=float(opts.get('angle',-306.58));az=float(opts.get('az',237.))
    s['Haze density']=.882;s['Open sea color']=[.024,.082,.183];s['Offshore contrast']=.733
    N['Clamp sky'].inputs[1].default_value=(13.15,10.117,6.51)
    for u,el,power,color,radiance,mult,haze,blue,lamp,ev,sat in curves:
        f=(n-1)*u+1
        sun(keylight,az-12.44*u,el,power,color,.862+u*.529,f)
        blackbody(f,mult,radiance,haze,sat,offset-2.56*u)
        keyprop(blu,'energy',blue,f)
        keyprop(s,'["Candlelight"]',lamp,f)
        try:
            s.view_settings.exposure=ev
            s.keyframe_insert(data_path='view_settings.exposure',frame=f)
        except (TypeError,ValueError,RuntimeError):
            pass
    def expose(t):
        u=min(1.,max(.0,t*24/(n-1)))
        for a,z in zip(curves,curves[1:]):
            if u>z[0]:continue
            w=(u-a[0])/(z[0]-a[0])
            s.view_settings.exposure=mix(a[-2],z[-2],w)
            break
    work.append(expose)
