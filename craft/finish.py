stage('10  |  Vantage points')
cameraList={
 'Blackwater':((533,-823,126),(-283,122,94),43),
 'Kingsgate':((*precinct(-337.6,15.19),24.2),(*precinct(-218,18.3),54.4),21.4),
 'Fountain':((*precinct(-120.5,33.5),67.41),(*precinct(-68,8),74.69),28.8),
 'Promenade':((*precinct(-79.39,28.8),68.44),(*precinct(-135.,6.541),70.4),28.3),
 'Highcourt':((*precinct(193.,-103.),163.8),(*precinct(70,-7),153.4),32.7),
 'Dragonpit':((-557.491,777.22,124.47),(-499.5,861.,76.11),27.3),
 'Arena':((-530.828,844.43,72.193),(-467,864,81.39),24.5),
 'Rhaenys':((-651.168,1034.44,181.6),(-373.,665.,57.39),27.09),
 'Farmland':((-2122,316,147),(-1424,632,28),41.65),
 'Kingsroad':((-934,1565,177),(-1037,865,41),35.6),
 'Bells':((-1319.3,275.5,132.4),(-848.7,444.4,132.4),21.82),
 'Straits':((1465,1162,75),(965.,872.89,75.),60.91),
 'Breakwater':((1368,915,84),(448.,512.,84.),54.318),
 'Approaches':((-1288.35,337.4,137.61),(-881.,367.,137.61),13.402),
 'Eaves':((-1278.067,301.9,118.57),(-418,510,118.57),21.38),
 'Quarter':((-1294,293.,84),(-1175,355,90.86),29.79),
 'Redroofs':((-1418,243,145),(-826,419,48),27.8),
 'Crown':((-485,-361,268),(-63,15,102),43),
 'Capital':((-1500,-1816,847),(-728,463,35),39),
 'Sept':((-1172,133,123),(-1095,394,100),37),
 'Aegon':((-462,290,208),(-76,-66,79.5),30.85),
 'Harbor':((-683,-466,78),(-167,17,93),44),
 'Hightide':((243,-527,111),(-33,7,115),41),
 'Battlements':((-85,35,147),(-1088,385,53),57),
 'Hill':((-1368,248,123),(-789,423,39),25.2),
 'Queensway':((-1152,74,115),(-441,72,79),36),
 'Steps':((-1095,326.66,76.24),(-1094,196,32),24),
 'Narrows':((1147,971,95),(448,516,79),53),
 'Garden':((*precinct(-138.,20.),72),(*precinct(39.,10.),121),20),
 'Pavilion':((*precinct(-168,50),82),(*precinct(-4,5),112),28),
 'Bridges':((193,-166,139),(49,1,146),39),
 'West':((-1590,387,169),(-668,235,78),45),
 'Beacon':((-485,-222,147),(-17,8,101),36),
 'Court':((-228,-195,53),(16,12,115),27),
 'Market':((-1096.68,261.73,59.69),(-1095,367,101),18.91),
 'Approach':((-1094,269,59.52),(-1095,383,95.5),18.7),
 'Nave':((-1100,301,66.83),(-1093,356,89),18.4),
 'Plaza':((-1101,318,77.95),(-1094,243,50.55),24)
}
for name,(pos,aim,lens) in cameraList.items():
 ca=b.data.cameras.new(name);ca.lens=lens;ca.clip_end=50000;ca.clip_start=.25;ca.passepartout_alpha=1
 ca.shift_y={'Bells':-.126,'Breakwater':.0013,'Straits':-.011,'Approaches':-.097,'Eaves':-.073}.get(name,0.)
 ob=object_for(ca,name);ob.location=pos;ob.rotation_euler=(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
s.camera=b.data.objects['Blackwater']
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  view=area.spaces.active;view.clip_end=50000;view.clip_start=.35
  view.region_3d.view_location=(-120,100,90);view.region_3d.view_distance=800
  view.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion()
  view.region_3d.view_perspective='CAMERA';view.overlay.show_overlays=False
  view.shading.color_type='MATERIAL';view.shading.show_cavity=True;view.shading.cavity_type='WORLD'
  view.shading.studio_light='paint.sl';view.shading.show_shadows=True;view.shading.shadow_intensity=.42
  view.region_3d.view_camera_zoom=6
if env.get('SAVE'):
 b.ops.file.pack_all()
 b.ops.wm.save_as_mainfile(filepath=str((D/env['SAVE']).resolve()),compress=True)
 log('Saved',env['SAVE'])
if env.get('CAM'):
 exec(compile((D/'craft'/'preview.py').read_text(),'preview.py','exec'),globals())
