from pathlib import Path
from math import *
from mathutils import Vector
D=Path.cwd()
import bpy as b
import os,json
T0=time.time()
exec((D/'craft/navigation.py').read_text())
exec((D/'craft/ancient.py').read_text())
exec((D/'craft/vantage.py').read_text())
env=os.environ
s=b.context.scene
record=env.get('TOURFILE','tests/vantages.json')
destinations=panoramas(s,which=['Deck','Aegon','Court','Gate','Pit','Market','Steps','Bells','Ruin','Road','Aloft','Palace','Harbor'],record=record)
def fixcamera(name,pt,heading,angle,length=22.,slide=0,dof=None):
 ca=b.data.cameras.new(name);ca.lens=length;ca.shift_y=slide;ca.clip_end=50000;ca.clip_start=.085;ca.passepartout_alpha=1
 ca.display_size=.216 if name in ['Chart','Quarterdeck'] else 1.
 ob=b.data.objects.new(name,ca);b.data.objects['Blackwater'].users_collection[0].objects.link(ob)
 ob.location=pt;ob.rotation_euler=(radians(90+angle),0,-radians(heading))
 if dof:ca.dof.use_dof=True;ca.dof.focus_distance=dof;ca.dof.aperture_fstop=4.8;ca.dof.aperture_blades=9
 return ob
eye=destinations['Deck'].location
fixcamera('Quarterdeck',eye,32,1.39,15.335,-.007)
fixcamera('Chart',eye,27,-30.6,22.51,-.008,1.638)
fixcamera('Lookout',(-.882,50.41,168.),282,-11,24.5,-.014)
fixcamera('Full tide',(495.1,-277.74,108.61),299,.743,38.4,.021)
fixcamera('The ridge',(-459.,922.,122.17),213,-15,18.8,-.031)
fixcamera('Seven towers',(-1054.,193.,107.22),349,.75,29.7,-.028)
fixcamera('The cistern',destinations['Court'].location,109,13.,21.05,-.018)
fixcamera('Arrivals',(-1261.,-243.,54.088),17,4,38.16,-.021)
fixcamera('The watch',(-120.67,-293.61,173.93),19,-3.,30.31,-.024)
fixcamera('The crown',(-269.,172.283,181.06),121.49,-6.,30.32,-.047)
fixcamera('Mariners',(412.14,626.12,47.67),224,-.1,38.463,.067)
fixcamera('Procession',(-1095.168,274.14,60.07),.05,16.9,21.55,.011)
# Light desktop view. Transform and scale remain correct in every copy.
for collection in b.data.collections:
 name=collection.name
 if name.startswith(('Draft','Stock')):continue
 palette={'01':'04','02':'02','03':'01','04':'05','05':'03','06':'05','07':'06','08':'04','09':'03','10':'07','11':'07'}
 if name[:2] in palette:collection.color_tag='COLOR_'+palette[name[:2]]
for obj in b.data.objects:
 if obj.type=='CAMERA':obj.hide_render=False
s.render.film_transparent=False
def add_guidance():
 txt=b.data.texts.new('START HERE  •  King’s Landing')
 txt.use_fake_user=True
 txt.write("""KING’S LANDING     /     The capital before the destruction of the Sept
____________________________________________________________________

A meter-scale exterior study in Blender 4.5 LTS. Render with Cycles.

F12 renders the current camera with full materials and atmosphere. Change
the Scene selector along the top edge of the window to explore other light.
All five scenes share the actual buildings, streets, boats and cameras.
Each has its own sky, sun, cloud layer and color settings. Blue hour adds
firelight. Haze, open water and candlelight are in Scene > Custom Properties.

CAMERAS

Select an object in 10 | Vantage points. In the 3D Viewport choose View >
Cameras > Set Active Object as Camera, or press Ctrl + Numpad 0.
Numpad 0 toggles between the active camera and the free view.
F12 uses the full scene, even when simplified objects are shown in Solid.

Try Aegon, Market, Quarterdeck, Blackwater, Bells, Steps or The cistern.
For a close look at the pilot’s street plan, render Chart. Each camera
under 11 | Spherical views records a complete 360-degree panorama. Set
the output to a 2:1 frame such as 4096 × 2048 and render in Cycles.
Use a spherical viewer to look around the resulting image.

DETAIL

The screen preview uses simplified linked geometry for dense vegetation,
housing and crowds. F12 restores the original resolution automatically.
Buildings are exterior shells. Camera locations, dimensions and unseen
areas were inferred from selected stills and production breakdowns.
There is no claim of survey accuracy or canonical street alignment.

Materials and scanned props include Poly Haven CC0 assets. Images are
packed. No external library or custom add-on is needed to render.
See Read me.md for the sources and notes on model scale.
""")
add_guidance()
