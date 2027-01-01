"""Render real 3D camera takes to the work directory with matching depth plates."""
import bpy as b, math, os, sys, time, json
from pathlib import Path
sys.path.insert(0,str(Path('film').resolve()))
from path import compose
from edit import EDIT
from cycle import setup
from vista import shot,camera,animate
def depth_pass(s,d):
    layer=s.view_layers[0];layer.use_pass_z=True
    graph=s.node_tree
    base=graph.nodes['Render Layers']
    link=graph.links.new
    def mathop(src,op,b):
        nd=graph.nodes.new('CompositorNodeMath');nd.operation=op
        link(src,nd.inputs[0]);nd.inputs[1].default_value=b
        return nd.outputs[0]
    value=mathop(mathop(mathop(base.outputs['Depth'],'LOGARITHM',2.),'ADD',4.),'DIVIDE',20.)
    out=graph.nodes.new('CompositorNodeOutputFile');out.base_path=str(d)
    form=out.format;form.file_format='PNG';form.color_mode='BW';form.color_depth='16';form.compression=51
    form.color_management='OVERRIDE';form.view_settings.view_transform='Raw';form.view_settings.look='None';form.view_settings.exposure=0.
    slot=out.file_slots[0];slot.path='z_';slot.save_as_render=False
    link(value,out.inputs[0])
def main():
    key,folder,width,num,frames,*other=sys.argv[sys.argv.index('--')+1:]
    d=Path('film/cuts',folder).resolve();d.mkdir(parents=True,exist_ok=True)
    n,light,add=EDIT[key]
    opts={k:v for k,v in (q.split('=')for q in other)}
    light=opts.get('light',light);add=float(opts.get('add',add))
    s=shot(light)
    c,r=setup(s,int(width),int(num),float(opts.get('clamp',3.6)))
    if opts.get('animated','0')=='1':c.use_animated_seed=True
    if opts.get('noise'):
        c.use_adaptive_sampling=True
        c.adaptive_threshold=float(opts['noise'])
        c.adaptive_min_samples=int(opts.get('floor',4))
    if opts.get('fast'):
        c.max_bounces=int(opts.get('fast'))
        c.diffuse_bounces=1;c.glossy_bounces=2;c.transparent_max_bounces=5
    r.image_settings.compression=54;r.dither_intensity=.48
    s.view_settings.exposure+=add
    shutter=float(opts.get('blur',.42))
    r.use_motion_blur=shutter>0;r.motion_blur_shutter=shutter
    if opts.get('depth','1')=='1':depth_pass(s,d)
    r.filepath=str(d/'rgb_')
    rows=[compose(key,(f-1)/(n-1),n)for f in range(1,n+1)]
    cam=camera(s);animate(s,cam,rows)
    if opts.get('trim','1')=='1':
        from cull import cull
        cull(s,key)
    if opts.get('motion','1')=='1':
        from motion import stage
        stage(s,key,n,rows,opts)
    Path(d,'camera.json').write_text(json.dumps(dict(take=key,fps=24,start=1,count=n,width=r.resolution_x,height=r.resolution_y,samples=c.samples,settings=opts,rows=rows),indent=1))
    if frames!='all':
        lo,hi,step=([int(i) for i in frames.split(':')]+[1])[:3];s.frame_start=lo;s.frame_end=hi;s.frame_step=step
    s.frame_set(s.frame_start)
    print('TAKE',key,folder,light,r.resolution_x,r.resolution_y,s.frame_start,s.frame_end,c.samples,opts,flush=True)
    t=[time.time()]
    def status(sc):
        nt=time.time()
        print('SHOT',key,sc.frame_current,'in',round(nt-t[-1],3),'s elapsed',round(nt-t[0],2),flush=True)
        t.append(nt)
    b.app.handlers.render_write.append(status)
    b.ops.render.render(animation=True,scene=s.name)
    print('DONE',key,folder,len(t)-1,'frames',round(time.time()-t[0],3),'s',flush=True)
if __name__=='__main__':main()
