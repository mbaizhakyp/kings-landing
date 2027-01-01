"""Build a native six-camera edit that references the finished city. No runtime Python."""
import bpy as b,sys,math,json,ast
from pathlib import Path
from math import radians,pi
from mathutils import Quaternion,Vector
D=Path('film').resolve()
sys.path.insert(0,str(D))
from edit import EDIT,FPS
from path import compose
from motion import linear
from skyline import keyprop,sun
MODEL=Path("project/King's Landing.blend").resolve()
OUT=MODEL.parent/'Camera-edit.blend'
TITLE=('The quarterdeck','The fountain court','Hanging linen','The Sept steps','Over the Great Sept','Dusk on Blackwater Bay')
def link_model():
    empty=b.context.scene
    with b.data.libraries.load(str(MODEL),link=True,relative=False)as (src,req):
        req.scenes=[name for name in src.scenes if name[:2] in ['01','04']]
    main,warm=[next(x for x in req.scenes if x.get('Lighting variant')==k)for k in ['A','W']]
    s=main.copy()
    assert s.library is None
    s.name='King’s Landing    •    Camera edit'
    b.context.window.scene=s
    b.data.scenes.remove(empty)
    s.world=main.world.copy();s.world.name='Sun across Blackwater Bay'
    s.camera=None
    assert s.world.library is None and s.node_tree.library is None
    for nd in s.node_tree.nodes:
        if nd.type=='R_LAYERS':nd.scene=s
    for child in list(s.collection.children):
        print('GROUP',child.name,flush=True)
        if child.name[:2] in ('09','10','11'):s.collection.children.unlink(child)
    s.timeline_markers.clear()
    return s,main,warm
def camreel(s):
    cc=b.data.collections.new('00   |   Six camera moves')
    s.collection.children.link(cc)
    start=1
    for i,(k,(n,light,ev)) in enumerate(EDIT.items()):
        name=f'{i+1:02d}  •  {TITLE[i]}'
        rows=[compose(k,j/(n-1),n) for j in range(n)]
        source=D/'cuts'/k/'camera.json'
        if source.exists():
            baked=json.loads(source.read_text())['rows']
            assert baked==rows,(k,'source camera mismatch')
        cam=b.data.cameras.new(name);cam.sensor_fit='HORIZONTAL';cam.sensor_width=36;cam.type='PERSP';cam.clip_start=.054;cam.clip_end=31000
        cam.display_size=.92;cam.passepartout_alpha=1;cam.lens=rows[0]['lens']
        ob=b.data.objects.new(name,cam);cc.objects.link(ob);ob.rotation_mode='QUATERNION'
        ob['First frame']=start;ob['Last frame']=start+n-1;ob['Take']=k
        cam.dof.use_dof=bool(rows[0]['fstop']);cam.shift_y=rows[0]['shift'];cam.dof.aperture_fstop=rows[0]['fstop'] or 16.
        prev=None
        for j,r in enumerate(rows):
            f=j+start
            q=Quaternion((0,0,1),-radians(r['yaw']))@Quaternion((1,0,0),pi/2+radians(r['pitch']))@Quaternion((0,0,1),radians(r['roll']))
            if prev and prev.dot(q)<0:q.negate()
            prev=q
            keyprop(ob,'rotation_quaternion',q,f);keyprop(ob,'location',r['eye'],f)
            if cam.dof.use_dof:keyprop(cam.dof,'focus_distance',r['focus'],f)
        linear(ob);linear(cam)
        mark=s.timeline_markers.new(TITLE[i],frame=start);mark.camera=ob
        if start==1:s.camera=ob
        print('CAMERA',name,start,start+n-1,cam.lens,flush=True)
        start+=n
    assert start==721
    s.frame_start=1;s.frame_end=720;s.render.fps=24;s.render.fps_base=1;s.frame_step=1

def sky(s,main,warm):
    lamps=b.data.collections.new('09   |   Light through the day')
    s.collection.children.link(lamps)
    primary=next(o for o in main.objects if o.type=='LIGHT'and o.data.type=='SUN')
    amber=next(o for o in warm.objects if o.type=='LIGHT'and o.data.type=='SUN')
    key=primary.copy();key.data=primary.data.copy();key.name='Sun';lamps.objects.link(key)
    edge=b.data.objects.new('Twilight',b.data.lights.new('Twilight','SUN'));lamps.objects.link(edge)
    edge.data.color=(.421,.602,1.0);edge.data.angle=radians(1.43);edge.rotation_euler=(radians(65.1),0.,radians(341))
    for src,first,last in [(main,121,465),(warm,1,120)]:
        sheet=next(o for o in src.objects if 'cloud' in o.name.lower()and o.type=='MESH')
        ob=sheet.copy();lamps.objects.link(ob)
        for f in (1,120,121,465,466,720):keyprop(ob,'hide_render',not first<=f<=last,f)
        ob.hide_viewport=True
    nt=s.world.node_tree;N=nt.nodes
    hdr=N['Photographic sky']
    sunset=N.new('ShaderNodeTexEnvironment');sunset.image=warm.world.node_tree.nodes['Photographic sky'].image
    sunset.location=(hdr.location.x,hdr.location.y-350);sunset.label='Western light'
    nt.links.new(hdr.inputs['Vector'].links[0].from_socket,sunset.inputs['Vector'])
    sw=N.new('ShaderNodeMixRGB');sw.label='Switch after the quarterdeck';sw.location=(hdr.location.x+276,hdr.location.y-88)
    nt.links.new(hdr.outputs[0],sw.inputs[1]);nt.links.new(sunset.outputs[0],sw.inputs[2])
    nt.links.new(sw.outputs[0],N['Clamp sky'].inputs[0])
    bg=next(nd for nd in N if nd.type=='BACKGROUND')
    fog=s.node_tree.nodes['Coastal haze'].inputs[2]
    def setlight(f,sun_data,strength,tint,haze,rotation,sat,clamp,contrast,color,falloff,bulbs,twilight,ev,orange=0):
        rot,en,shade,radius=sun_data
        keyprop(key,'rotation_euler',rot,f);keyprop(key.data,'energy',en,f);keyprop(key.data,'color',shade,f);keyprop(key.data,'angle',radius,f)
        keyprop(edge.data,'energy',twilight,f)
        for inp,value in [(sw.inputs[0],orange),(bg.inputs['Strength'],strength),(N['Saturation'].inputs['Saturation'],sat),
            (N['Sky color'].inputs[2],(*tint,1.)),(N['Horizon'].inputs['Rotation'],(0.,0.,rotation)),(N['Clamp sky'].inputs[1],clamp),
            (fog,(*haze,1.)),(N['Sea horizon'].outputs[0],(*[a/strength for a in haze],1.))]:keyprop(inp,'default_value',value,f)
        for tag,val in [('Horizon color',list(haze)),('Candlelight',float(bulbs)),('Offshore contrast',float(contrast)),('Open sea color',list(color)),('Haze density',float(falloff))]:
            keyprop(s,'["'+tag+'"]',val,f)
        try:
            s.view_settings.exposure=ev;s.keyframe_insert(data_path='view_settings.exposure',frame=f)
        except (TypeError,ValueError,RuntimeError):s.view_settings.exposure=-.04
    def pose(o):return (o.rotation_euler[:],o.data.energy,o.data.color[:],o.data.angle)
    def physical(az,el,en,col,diam):return ((radians(90-el),0.,radians(az+90)),en,col,radians(diam))
    for src,light,framepairs in [(warm,amber,[(1,120,'deck')]),(main,primary,[(121,225,'garden'),(226,345,'linen'),(346,465,'stairs')])]:
        tree=src.world.node_tree
        nd=tree.nodes
        for a,end,k in framepairs:
            for f in [a,end]:
                setlight(f,pose(light),next(n for n in nd if n.type=='BACKGROUND').inputs['Strength'].default_value,
                         nd['Sky color'].inputs[2].default_value[:3],tuple(src['Horizon color']),nd['Horizon'].inputs['Rotation'].default_value.z,
                         nd['Saturation'].inputs['Saturation'].default_value,nd['Clamp sky'].inputs[1].default_value[:],
                         src['Offshore contrast'],list(src['Open sea color']),src['Haze density'],0,0,src.view_settings.exposure+EDIT[k][2],int(src==warm))
    for f,u in ((466,0.),(585,1.)):
        setlight(f,physical(216,20.5,8.98,(1.,.748,.505),.746),.416,(1.109,.959,.957),(.411,.425,.471),radians(-283.8-.362*u),
                 1.082,(231,183,135),.728,(.038,.112,.187),.836,0,0,main.view_settings.exposure+EDIT['bells'][2])
    curves=next(ast.literal_eval(node.value) for node in ast.walk(ast.parse((D/'skyline.py').read_text())) if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name)and node.targets[0].id=='curves')
    for u,el,power,col,radiance,mult,haze,blue,lamp,ev,sat in curves:
        setlight(586+u*134,physical(237-12.44*u,el,power,col,.862+u*.529),radiance,mult,haze,radians(-306.58-2.56*u),
                 sat,(13.15,10.117,6.51),.733,(.024,.082,.183),.882,lamp,blue,ev)
    for block in (s,nt,s.node_tree,key,key.data,edge.data):
        a=block.animation_data
        if a and a.action:
            for fc in a.action.fcurves:
                for point in fc.keyframe_points:
                    # No interpolated lighting or sun positions across editorial cuts.
                    if point.co.x<585.01:point.interpolation='CONSTANT' if int(point.co.x) in (120,225,345,465,585) else 'LINEAR'
def editor(s):
    r=s.render;r.engine='CYCLES';r.resolution_x=2560;r.resolution_y=1152;r.resolution_percentage=100
    r.use_motion_blur=True;r.motion_blur_shutter=.42;r.use_persistent_data=True
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.filepath='//Frames/Walk-'
    s.cycles.samples=32;s.cycles.use_denoising=True
    r.use_sequencer=False
    seq=s.sequence_editor_create();sound=seq.strips.new_sound('A walk from Blackwater Bay',str(D/'audio'/'mix.wav'),1,1)
    sound.sound.name='King’s Landing   •   Score and ambience'
    sound.sound.pack()
    assert sound.sound.packed_file
    sound.sound.filepath='//Sound/Walkthrough.wav'
    print('AUDIO',sound.frame_final_duration,sound.sound.packed_file.size)
    assert sound.frame_final_duration==720
    s.sync_mode='AUDIO_SYNC'
    s.frame_set(1);b.context.view_layer.update()
    sc=b.context.screen
    for area in sc.areas:
        if area.type!='VIEW_3D':continue
        v=area.spaces.active;v.clip_end=50000;v.clip_start=.04
        v.region_3d.view_location=(-125,100,90);v.region_3d.view_distance=680
        v.region_3d.view_rotation=s.camera.rotation_quaternion
        v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False
        v.shading.type='SOLID';v.shading.color_type='MATERIAL'
        v.shading.show_cavity=True;v.shading.cavity_type='SCREEN';v.shading.studio_light='paint.sl'
        v.shading.show_shadows=True;v.shading.shadow_intensity=.38;v.region_3d.view_camera_zoom=21.5
    note=b.data.texts.new('CAMERA EDIT  •  Start here')
    note.write("""KING’S LANDING     /     CAMERA EDIT

Keep this file beside King's Landing.blend. The buildings and their materials
are linked from that city file. All cameras, scene lighting, cuts and sound
are local to this file. No scripts or online services are needed.

Space plays the edit in your viewport. Scrub to inspect an exact frame.
If you leave the camera, use Numpad 0 to return. Use the markers on
the Timeline to navigate between the six animated cameras.

001–120   The quarterdeck
121–225   The fountain court
226–345   Hanging linen
346–465   The Sept steps
466–585   Over the Great Sept
586–720   Dusk on Blackwater Bay

The six cameras use a 36 mm horizontal sensor, 2560 × 1152 framing
and 24 frames per second. The first camera also includes a focus pull.
The sound strip holds the final stereo mix. The scene opens in Solid mode.
Use F12 to see materials and lighting at the selected frame.

This is the camera and lighting edit. The film includes additional animated
performance, fountains, water and cloth, followed by a separate color grade.
See the rendered preview for examples.
""")
def run():
    s,main,warm=link_model()
    camreel(s);sky(s,main,warm);editor(s)
    assert not [a for a in s.objects if a.type=='CAMERA' and a.library]
    assert len(s.objects)>1000 and len(s.timeline_markers)==6
    for sc in [main,warm]:b.data.scenes.remove(sc,do_unlink=True)
    b.context.preferences.filepaths.save_version=0
    for lib in b.data.libraries:
        assert Path(lib.filepath).name==MODEL.name
        lib.filepath='//'+MODEL.name
    b.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True,relative_remap=False)
    print('SAVED',OUT.name,OUT.stat().st_size)
if __name__=='__main__':run()
