"""Read through every compressed frame and audit timing, brightness, motion and cut positions."""
import os,sys,json,subprocess as sp
from pathlib import Path
import numpy as np
from edit import EDIT
def qc(p,whole=False):
    p=Path(p);stats=[]
    clip=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-show_frames','-show_entries','frame=best_effort_timestamp_time,pict_type,key_frame:stream=nb_frames,width,height,codec_name,avg_frame_rate','-of','json',str(p)]))
    f=clip['frames'];count=int(clip['streams'][0]['nb_frames'])
    ts=np.array([float(q['best_effort_timestamp_time'])for q in f])
    assert len(f)==count and np.all(np.abs(ts-np.arange(count)/24)<1e-6),(len(f),count,ts[:5])
    keys=[i for i,l in enumerate(f) if l['key_frame']];print(p.name,len(f),'frames',round(ts[0],6),'to',round(ts[-1],6),'keyframes',keys)
    if whole:assert len(f)==720 and keys==[0,120,225,345,465,585]
    r=sp.Popen(['ffmpeg','-xerror','-nostdin','-v','error','-threads','3','-i',str(p),'-filter_threads','2','-vf','scale=480:216:flags=area','-pix_fmt','gray','-an','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
    prev=None
    for i in range(count):
        raw=r.stdout.read(480*216)
        assert len(raw)==480*216
        gray=np.frombuffer(raw,np.uint8).astype('f')
        diff=0. if prev is None else float(abs(gray-prev).mean())
        stats.append([i,i/24,float(gray.mean()),float(gray.std()),float((gray<3).mean()),float((gray>252).mean()),diff])
        prev=gray
    assert r.wait()==0
    data=np.array(stats);np.savetxt('film/logs/'+p.stem+'-audit.tsv',data,delimiter='\t',fmt='%.5f',header='index\ttime\tluma\tSD\tlow\thigh\tchange')
    print('biggest steps',[(int(i),round(float(data[i,-1]),2))for i in np.argsort(-data[:,-1])[:8]])
    print('smallest between adjacent frames',[(int(i),round(float(data[i,-1]),3))for i in np.argsort(data[1:,-1])[:4]+1])
    print('near-black',np.where(data[:,2]<4.)[0][:10].tolist(),'highest clipped fraction',round(float(np.max(data[:,-2])),6))
    for start,stop in zip(keys,keys[1:]+[count]):
        A=data[start:stop,2];rates=data[start+1:stop,-1]
        print('shot',start,'luminance',*[round(float(q),2)for q in(A.min(),A.mean(),A.max())],'median pixel delta',round(float(np.median(rates)),2))
    if whole:assert not np.any(data[1:,-1]<.01)
    return data
if __name__=='__main__':qc(sys.argv[1],len(sys.argv)>2)
