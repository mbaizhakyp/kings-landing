# Municipal and rural roads are locked to world coordinates. R is road class
# and distance from centre. G distinguishes the building line or planted parcel.
# B stores walking lanes inside the walls and field margins beyond them.
def atlas(mt,filename,width,height,x0,y0):
 t=mt.node_tree
 pos=node(t,'NewGeometry',-3390,1560,'Planar location').outputs['Position']
 uv=node(t,'VectorMath',-3083,1717,'Site coordinates');uv.operation='MULTIPLY_ADD'
 feed(t,pos,uv.inputs[0]);uv.inputs[1].default_value=(1/width,1/height,0.);uv.inputs[2].default_value=(-x0/width,-y0/height,0)
 survey=node(t,'TexImage',-2855,1669,'Road and parcel data')
 survey.image=b.data.images.load(str(D/'assets'/(filename+'.png')),check_existing=True)
 survey.image.colorspace_settings.name='Non-Color'
 survey.extension='CLIP';survey.interpolation='Linear'
 feed(t,uv.outputs[0],survey.inputs[0])
 sep=node(t,'SeparateXYZ',-2557,1692,'Route classification');feed(t,survey.outputs[0],sep.inputs[0])
 return t,pos,*sep.outputs[:3]
def greyramp(nt,src,stops,x,y):
 return color_ramp(nt,src,[(u,(w,w,w))for u,w in stops],x,y)
def cobbles():
 nt,pos,road,face,lane=atlas(earth,'plan_centre',2304,1536,-1920,-192)
 p=nt.nodes['Principled BSDF'];base=p.inputs[0].links[0].from_socket
 grain=noisetex(nt,pos,.94,-2528,1257,3,.608,.264)
 variation=mathnode(nt,'SUBTRACT',grain,.489,-2303,1116)
 noisy=mathnode(nt,'ADD',road,mathnode(nt,'MULTIPLY',variation,.268,-2145,1241),-1907,1449)
 centre=greyramp(nt,noisy,[(.329,0),(.493,.479),(.53,.904),(.611,1)],-1754,1475)
 # Permanent broad gray flagstones and two darker wheel tracks.
 broad=mulvec(nt,pos,(.216,.213,.227),-2152,2012)
 tile=boxtex(nt,broad,'cobblestone_floor_13','Diffuse',-1734,1994)
 tile=blend(nt,'MULTIPLY',tile,(1.065,1.167,1.392,1),1,-1447,1901)
 tile_d=boxtex(nt,broad,'cobblestone_floor_13','Displacement',-1725,2359)
 tracks=greyramp(nt,noisy,[(.59,.782),(.649,.419),(.686,.956),(.755,1.021),(.863,.974),(.896,.637),(.931,.981),(1.,1.113)],-1441,1547)
 roadcolor=blend(nt,'MULTIPLY',tile,tracks,1,-1181,1766)
 # Local lanes and softer earth in the yards behind the street.
 local=greyramp(nt,lane,[(.171,0),(.577,.813),(.859,.991)],-1645,1027)
 block=mulvec(nt,pos,(.169,.157,.188),-2179,764)
 roadedge=boxtex(nt,block,'grassy_cobblestone','Diffuse',-1855,798)
 dirt=boxtex(nt,block,'brown_mud_dry','Diffuse',-2165,443)
 edge=blend(nt,'MIX',roadedge,dirt,.21,-1296,808)
 edge=blend(nt,'MULTIPLY',edge,(.737,.777,.691,1.),1,-1093,911)
 worn=blend(nt,'MULTIPLY',base,(1.307,1.337,1.532,1),.711,-811,1161)
 side=blend(nt,'MIX',edge,worn,local,-543,1129)
 surface=blend(nt,'MIX',side,roadcolor,centre,-252,1364)
 damp=greyramp(nt,face,[(.129,1.041),(.747,.928),(.873,.727),(.99,.433)],-1123,1378)
 cut=blend(nt,'MULTIPLY',surface,damp,1,68,1173)
 stain=noisetex(nt,pos,.116,-731,1515,6,.656,.228)
 trav=greyramp(nt,stain,[(.281,.611),(.477,.941),(.601,1.136),(.79,1.194)],-396,1795)
 smudge=blend(nt,'MULTIPLY',cut,trav,.786,412,1072)
 p.location=(796,540);nt.nodes['Material Output'].location=(1162,504)
 feed(nt,smudge,p.inputs[0])
 pred=p.inputs['Normal'].links[0].from_socket
 height=blend(nt,'MULTIPLY',tile_d,centre,1,147,1604)
 normal(nt,p,height,.029,506,1475,.511,pred)
def farmland_color():
 nt,pos,road,field,hedge=atlas(wild,'plan_valley',5632,3328,-3840,-512)
 p=nt.nodes['Principled BSDF'];base=p.inputs[0].links[0].from_socket
 path=greyramp(nt,road,[(.33,0),(.518,.344),(.686,.93),(.799,.797),(.86,.919),(1.,.943)],-2189,2176)
 farms=greyramp(nt,field,[(.014,0),(.066,.097),(.103,.791),(.146,.891)],-2203,1683)
 crop=color_ramp(nt,field,[(.038,(.031,.041,.022)),(.16,(.081,.059,.031)),(.272,(.193,.14,.064)),(.432,(.121,.119,.043)),(.527,(.111,.148,.051)),(.633,(.061,.093,.033)),(.761,(.26,.18,.093)),(.878,(.117,.1,.047)),(1,(.131,.145,.054))],-2173,1252)
 # Irregular plough lines on pastoral holdings, old boundary hedges.
 seedbed=mulvec(nt,pos,(1.,.076,.213),-2358,826)
 rows=noisetex(nt,seedbed,.769,-2166,731,3,.531,.194)
 furrows=greyramp(nt,rows,[(.255,.327),(.455,.793),(.618,1.21),(.754,1.477)],-1816,916)
 sides=greyramp(nt,hedge,[(0.,1),(.419,.979),(.711,.591),(.93,.569)],-1776,1358)
 planted=blend(nt,'MULTIPLY',crop,furrows,.737,-1491,1056)
 planted=blend(nt,'MULTIPLY',planted,sides,.927,-1236,1054)
 natural=blend(nt,'MIX',base,planted,farms,-632,1184)
 tex=mulvec(nt,pos,(.13,.13,.081),-2071,2581)
 tone=boxtex(nt,tex,'grass_path_3','Diffuse',-1662,2331)
 grade=blend(nt,'MULTIPLY',tone,(1.31,1.223,1.339,1),1,-1198,1976)
 main=blend(nt,'MIX',natural,grade,path,-166,1523)
 # Fade the finer pattern into the valley.
 air=noisetex(nt,pos,.021,-1561,1718,6,.667,.431)
 shade=greyramp(nt,air,[(.231,.369),(.37,.654),(.481,.92),(.562,1.21),(.682,1.564)],-827,1714)
 vt=blend(nt,'MULTIPLY',main,shade,.614,162,1375)
 p.location=(582,327);nt.nodes['Material Output'].location=(911,327)
 feed(nt,vt,p.inputs[0])
cobbles()
if 'wild' in globals():farmland_color()
