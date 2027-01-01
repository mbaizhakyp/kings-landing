"""The master is six cuts at 24 fps. No interpolated, duplicate or held images."""
import os,sys,json,time,subprocess as sp
from pathlib import Path
from camdata import make
from edit import EDIT
D=Path("film/stage");D.mkdir(exist_ok=True)
SOUND=Path('film/audio/mix.wav')
OUT=(Path('build')/'Kings-Landing-Walkthrough.mp4').resolve()
OUT.parent.mkdir(exist_ok=True)
Path('film/logs').mkdir(exist_ok=True)
def ff(args,**kw):
 return sp.run(['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-y']+list(map(str,args)),check=True,**kw)
def verify(p,count,audio=False):
 assert p.is_file()
 data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
 v=data['streams'][0]
 assert int(v['nb_frames'])==count and v['r_frame_rate']=='24/1' and v['avg_frame_rate']=='24/1',(p,v['nb_frames'],v['avg_frame_rate'])
 assert v['width']==2560 and v['height']==1152 and v['color_space']=='bt709' and v['pix_fmt']=='yuv420p'
 assert abs(float(v['duration'])-count/24)<.00006
 if audio:
    a=data['streams'][1]
    assert a['codec_name']=='aac' and a['channels']==2
    assert int(a['sample_rate'])==48000
    assert abs(float(a['duration'])-count/24)<.0001,(p,a['duration'])
 print('VERIFIED',str(p.name),v['nb_frames'],'frames',v['duration'],'sec',str(round(p.stat().st_size/1e6,2))+' MB',flush=True)
 return data

def video(name,lower=1,upper=None,tag=None,radius=3):
 cfg=make(name)
 w,h,n=cfg['width'],cfg['height'],cfg['count']
 if upper is None:upper=n
 tag=tag or name
 final=D/(tag+'.mp4');tmp=D/(tag+'.part.mp4')
 source=Path('film/cuts')/name
 total=upper-lower+1
 floor=max(lower-radius,1)
 ceiling=upper
 for f in range(floor,ceiling+1):
    for k in ['rgb','z']:
        q=source/f'{k}_{f:04d}.png'
        assert q.is_file() and q.stat().st_size>2048,str(q)
 env=os.environ.copy();env.setdefault('OMP_NUM_THREADS','3')
 with (Path('film/logs')/(tag+'.grade.log')).open('w')as log:
    process=sp.Popen(['film/finish',str(source),str(lower),str(upper),str(radius),str(floor),str(ceiling)],stderr=log,stdout=sp.PIPE,env=env)
    try:
        vf='scale=w=2560:h=1152:in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1'
        ff(['-filter_threads',2,'-f','rawvideo','-pix_fmt','rgb48le','-video_size',f'{w}x{h}','-framerate',24,'-i','pipe:0',
            '-map','0:v:0','-vf',vf,'-an','-c:v','libx264','-threads',3,'-preset',os.getenv('ENC','medium'),'-tune','film',
            '-profile:v','high','-level:v','5.0','-crf',os.getenv('CRF','14.4'),'-maxrate','64M','-bufsize','96M',
            '-g',240,'-bf',3,'-refs',4,'-x264-params','aq-mode=3:aq-strength=0.84:rc-lookahead=28:scenecut=0',
            '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale',24000,
            '-movflags','+faststart',tmp],stdin=process.stdout)
    finally:
        process.stdout.close()
        status=process.wait()
    assert status==0,(name,'depth resolve failed',status)
 verify(tmp,total);tmp.replace(final)
 return final

def marry(names,frames,target):
 lst=D/'takes.ffconcat';lst.write_text('ffconcat version 1.0\n'+''.join(f"file '{name}.mp4'\n" for name in names))
 ff(['-f','concat','-safe',1,'-i',lst,'-i',SOUND,'-t',f'{frames/24:.8f}','-map','0:v:0','-map','1:a:0',
     '-c:v','copy','-c:a','aac','-b:a','320k','-ar','48000','-ac',2,'-movflags','+faststart','-map_metadata','-1',
     '-video_track_timescale','24000','-metadata','title=King’s Landing — A Walk from Blackwater Bay',
     '-metadata','comment=An original camera journey through a reconstructed city, rendered in Blender.',
     '-metadata:s:a:0','title=Original score and city ambience',target])
 return verify(target,frames,True)

def assemble():
 for k,(count,*_) in EDIT.items():verify(D/(k+'.mp4'),count)
 final=D/'master.mp4'
 info=marry(list(EDIT),720,final)
 (D/'metadata.json').write_text(json.dumps(info,indent=1))
 return final
if __name__=='__main__':
 arg=sys.argv[1]
 if arg=='assemble':assemble()
 elif arg=='print':
    p=D/'master.mp4';verify(p,720,True);assert not OUT.exists();p.replace(OUT);verify(OUT,720,True)
 elif arg=='pilot':
    k=sys.argv[2];n=int(sys.argv[3]);video(k,1,n,'first');marry(['first'],n,D/'pilot.mp4')
 else:
    for k in sys.argv[1:]:video(k)
