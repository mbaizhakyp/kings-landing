import os,time,sys
from pathlib import Path
D=Path(__file__).resolve().parents[1];os.chdir(D)
def run(name):
 path=D/'craft'/(name+'.py');exec(compile(path.read_text(),str(path),'exec'),globals())
T0=time.time();env=os.environ
run('core')
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.name='King’s Landing  •  The Crownlands'
s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.
b.context.preferences.filepaths.save_version=0
run('materials')
lib=load_lib()
log('Library',list(lib))
for key in ['setting','geology','foliage','cedars','terrain','coast_detail','rush','fortifications','gilding','spring','keep','ward','regalia','gatehouse','royalstone','lantern','enamel','espalier','place_keep','sanctuary','marblestair','marketkit','housestock','urban','pit','hearths','procession','goods','people','publiclife','causeways','carillon','waterfront','seaborne','tide','pavement','fringe','holdings','woods','cliffgarden','openwater','textiles','weave','sky','aerial']:
 if key=='textiles' and env.get('STUDY'):run('portraits')
 path=D/'craft'/(key+'.py')
 if path.is_file() and key not in env.get('EXCLUDE','').split(','):
  run(key)
  if B.v:flush(key.title())
  gc.collect()
log('Mesh totals',len(b.data.meshes),len(b.data.objects),sum(len(m.vertices) for m in b.data.meshes),sum(len(m.polygons) for m in b.data.meshes))
if (D/'craft'/'finish.py').is_file():run('finish')
