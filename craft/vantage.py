import bpy as b
from math import *
from mathutils import Vector
import json,os
from pathlib import Path
def at(x,y,z,offset):
 matches=sorted([o for o in b.data.objects if o.name.startswith('Trading ship')],key=lambda o:hypot(o.location[0]-x,o.location[1]-y))
 ob=matches[0]
 return tuple(ob.matrix_world@Vector((-11.052,offset,4.024+z/ob.scale.x)))
def here(name): return tuple(b.data.objects[name].location)
def points_of_interest():
 return {
  'Aegon':(here('Aegon'),132,-14,'M',"Aegon’s High Hill"),
  'Court':((-114.39704672,12.80158337,67.491),103,12,'A',"The fountain court"),
  'Gate':(here('Kingsgate'),100,15,'E',"The King’s Gate"),
  'Market':((-1096.68,261.73,59.79),2,18,'A',"The market"),
  'Steps':(here('Steps'),182,-13,'E',"The Sept steps"),
  'Bells':(here('Bells'),70,-9.8,'X',"Visenya’s Hill"),
  'Pit':(here('Arena'),75,6,'E',"The Dragonpit"),
  'Ruin':(here('Dragonpit'),31,-22,'A',"Rhaenys’s Hill"),
  'Deck':(at(-339,-244,1.715,.607),34,-2,'W',"Aboard a carrack"),
  'Port':(at(-614,-208,1.847,.411),7,2,'A',"The harbor"),
  'Road':(here('Farmland'),65,-9,'E',"The orchards"),
  'Harbor':(here('Harbor'),48,0,'A',"The Blackwater"),
  'Palace':(here('Highcourt'),224,-8,'W',"Maegor’s Holdfast"),
  'Aloft':((-743,513,686),124,-37,'E',"King’s Landing")
 }
def panoramas(scene,which=None,record=''):
 c=b.data.collections.new("11  |  Spherical views");scene.collection.children.link(c)
 userdict={};cameras={}
 for key,(pos,yaw,pitch,sun,title) in points_of_interest().items():
  if which and key not in which:continue
  name="360° • "+key
  cam=b.data.cameras.new(name);cam.type='PANO';cam.panorama_type='EQUIRECTANGULAR';cam.clip_start=.073;cam.clip_end=50000;cam.display_size=.436
  ob=b.data.objects.new(name,cam);ob.location=pos;ob.rotation_euler=(pi/2,0,0)
  c.objects.link(ob);ob["Start heading"]=yaw;ob["Start elevation"]=pitch
  ob["Setting"]=title;ob["Format"]="Equirectangular   •   use a 2:1 frame"
  cameras[key]=ob
  userdict[key]=dict(pos=pos,yaw=yaw,pitch=pitch,sun=sun,title=title)
  print(key,title,*(round(x,3) for x in pos),flush=True)
 if record: Path(record).write_text(json.dumps(userdict,ensure_ascii=False,indent=2))
 return cameras
