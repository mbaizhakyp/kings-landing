# Convert model-space tower locations to the promontory coordinate system.
def align_keep():
 T=Matrix.Translation((0,14,0)) @ Matrix.Rotation(-.176,4,'Z') @ Matrix.Diagonal((1,-1,1,1))
 b.context.view_layer.update()
 for ob in list(castle.all_objects):
  if ob.type!='MESH':continue
  if ob.location.length<.0001 and ob.scale.x==1 and ob.scale.y==1 and ob.scale.z==1:
   ob.data.transform(T);ob.data.flip_normals();ob.data.update()
  else:
   # The botanic specimens can be rotated independently.
   ob.location=T @ ob.location;ob.rotation_euler.z=-ob.rotation_euler.z-.176
align_keep()
