"""Decode the web videos and check film and opening delivery constraints."""
from pathlib import Path
import json
import subprocess

for movie in ('film', 'harbor'):
    path = Path('portfolio') / (movie + '.mp4')
    assert 0 < path.stat().st_size < 95_000_000
    header = path.read_bytes()[:100000]
    assert 0 < header.find(b'moov') < header.find(b'mdat')
    data = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', path]))
    video, *tracks = data['streams']
    assert video['codec_name'] == 'h264' and video['pix_fmt'] == 'yuv420p'
    assert video['r_frame_rate'] == '24/1'
    if movie == 'film':
        assert len(tracks) == 1 and tracks[0]['channels'] == 2
        assert tracks[0]['codec_name'] == 'aac'
        assert int(video['nb_frames']) == 720
        assert abs(float(data['format']['duration']) - 30) < .05
    else:
        assert not tracks and int(video["nb_frames"]) == 120
    subprocess.run(['ffmpeg','-v','error','-xerror','-threads','2','-i',path,'-f','null','-'],check=True)
    print(path, video['width'], video['height'], video['nb_frames'], 'frames decoded')
