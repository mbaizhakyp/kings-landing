const notesByName=[
 ['The gate of the Red Keep','The outer gate','A stepped approach climbs from the city through a fortified entry.'],
 ['Gate of the Red Keep','The outer ward','The first terrace contains stables and military stores.'],
 ['Terrace II','The fountain court','The garden terrace lies about 65 m above the water.'],
 ['Upper baileys','The upper bailey','A covered walkway follows the inner wall.'],
 ['The beacon','The beacon','A group of smaller towers surrounds the royal apartments.'],
 ['High keep','The high keep','The top of the royal apartment block reaches about 227 m above the bay in the model.'],
 ['The high bridges','The high bridges','Two bridges connect the seaward watchtowers to the Keep.'],
 ['The Throne Hall','The Throne Hall','Eight glazed bays line each long side below the pinnacles.'],
 ['Stables','The stables','The service route passes through the first ward of the Keep.'],
 ['Hanging standards','The parterre','Banners and marble seats line the garden.'],
 ['East solar','The east solar','A private wing above the sea.'],
 ['The sea walk','The sea walk','An arcaded gallery overlooks Blackwater Bay.'],
 ['Two council','Council loggias','Open arches look into a court paved in stone.'],
 ['The belfry','The belfry','Carved stone brackets support the upper stories.'],
 ['Stepped foundation','The garden entrance','Stepped buttresses support the terraces.'],
 ['Crown, south','The royal terraces','The upper walls link the apartments and the sky bridge.'],
 ['Roof walks','The belvedere','A row of small lookouts along the roof.'],
 ['Petals, arcades','The rose windows','Stone tracery frames the cathedral glass.'],
 ['The dome, chapels','The Great Sept','Seven towers surround a lead dome. Its crown reaches about 165 m above the bay.'],
 ['The broad stair','The Sept doors','The entrance rises above the three processional flights.'],
 ['Visenya’s Hill • ninety','The Sept steps','Three flights of 30 steps rise 16.2 m between the square and the upper landing.'],
 ['The eastern cloister','The eastern cloister','Sheltered arcades line the edge of the market.'],
 ['Shopfronts,','Goldsmiths’ lodgings','Balconies and awnings overlook the square.'],
 ['The southern portico','The southern portico','A covered edge to the market.'],
 ['Pilgrim hospice','Pilgrim hospice','The bell tower overlooks the lower route to the Sept.'],
 ['Pennants and','Festival pennants','Braided cords connect the facades across the market.'],
 ['Sea wall','The harbor wall','Towers and gates follow the southern waterline.'],
 ['Riding walls','The city wall','The defenses follow the high ground between gates.'],
 ['Guildhalls','The civic quarter','Smaller chapels and guildhalls interrupt the mass of the tiled roofs.'],
 ['The marble plaza','The Sept arcade','An elevated plaza surrounds the Sept.'],
 ['The Dragonpit','The Dragonpit','The arena floor is about 71 by 47 m. Its proportions follow the ruins at Itálica.'],
 ['Ruins •','Broken terraces','Bands of surviving masonry mark the stepped seating.'],
 ['Dragonpit •','The arena','Spalled stone and windblown sand collect beside the walls.'],
 ['Undercroft','The hypogeum','Eight masonry piers stand in a service chamber 4.59 m below the arena floor.'],
 ['Carriageway','The carriageway','Worn curb stones run alongside shallow drains.'],
 ['The herb market','The herb market','Stalls face a raised terrace in the lower streets.'],
 ['The Seven','Votive monuments','Stone figures flank the processional stair.'],
 ['Rope and','Clotheslines','Hemp and linen cross a narrow street.'],
 ['The moles','The dockyards','The breakwaters shelter the quays, cranes and beacons.'],
 ['Stern •','The quarterdeck','Rails and tackle surround the working deck.'],
 ['Pilot’s chart','The pilot’s chart','The street pattern on this chart was drawn from the model.'],
 ['The processional lamps','The processional lamps','Bronze and alabaster lamps mark the route to the Sept.']
];
function distanceText(value){
 const digits=Math.abs(value)<100?.1:1;
 return (Math.round(value/digits)*digits).toLocaleString('en',{maximumFractionDigits:1})+' m';
}
function isFarmhouse(o){
 return FARMS.some(([x,y])=>Math.abs(o[0]-x)<.016&&Math.abs(o[1]-y)<.016);
}
function wardAt(x,y){
 return y<214?(x>-300?'The Hooks':'River Row'):y<660?(x<-810?'Visenya’s Hill':'Flea Bottom'):(x>-890?'Rhaenys’s Hill':'The gate quarter');
}
function materialName(m){
 const same={183:22,184:14,185:17,186:28,187:77,188:87,189:88,190:102};
 const mat=TABLE.materials[same[m]??m];
 if(m===56)return 'Salt water';
 if(m===199)return 'Parchment';
 if(!mat||mat.includes('_'))return '';
 const clean=mat.replace(/ (?:\d+|I|II|III)$/,'');
 return ({'Leaf':'Foliage','Clay':'Clay tile','Foothills':'Soil','Streets':'Street surface','Complexion':'','Hair':'','Dyed cloth':'Dyed linen','Hearth':'Warm glass'})[clean]??clean;
}
function whatIsHere(hit){
 const {pos,matrix:t,origin:o,item, index,m}=hit;
 const [x,y,z]=pos;
 const format=distanceText;
 if(index===-1)return ['Blackwater Bay','Waterline','The water surface defines the project’s zero elevation.'];
 const [name,cl]=TABLE.tags[index];
 if(name==='Coastal track and stone mileposts')return ['The western road','Cart track','The surface follows the slope to the western gate. Each stone marker is a separate modeled landmark.'];
 if(cl==='city'&&x< -1800&&/coaching inn|signal house|toll lodge|wine press|grange|Shepherd/.test(name))return ['The western road',name,'An inferred building in the farming district outside the wall.'];
 const first=notesByName.find(n=>name.startsWith(n[0]));
 const ward=wardAt(x,y);
 const axis=i=>Math.hypot(t[i],t[i+4],t[i+8]);
 if(cl==='housing'){
  const count=name.match(/(\d+) storeys/)[1],height=(item.mn[2]+item.delta[2])*axis(2);
  const title=isFarmhouse(o)?'Beyond the walls':wardAt(o[0],o[1]);
  const text=format(11*axis(0))+' × '+format(9.8*axis(1))+' at the walls. The uppermost detail reaches '+format(height)+' above the lot center.';
  return [title,count+'-story house',text];
 }
 if(name.startsWith('The court • three cascades')||[63,66,67,68,80].includes(m)&&Math.hypot(x+102.59,y-13.96)<7.1)return ['The Red Keep','The fountain','Twenty-eight streams link the upper basins to the garden pool.'];
 if(first){
  const context=index>=254&&index<=281||index===205?'The Red Keep':index>=296&&index<=307||index===475||index===415?'Visenya’s Hill':index>=416&&index<=418||name==='Undercroft'?'Rhaenys’s Hill':index>=527&&index<=531?'The quarterdeck':index===517||index===382?'Blackwater Bay':'King’s Landing';
  return [context,first[1],first[2]];
 }
 if(name.startsWith('Stone •'))return ['Visenya’s Hill','Carved marble figure','Six carved figures on pedestals stand along the stair and on the terrace.'];
 if(cl==='people'){
  const title=['Guard','Cleric','Crew','Courtier'].find(k=>name.includes(k));
  return [title==='Crew'?'Blackwater Bay':Math.hypot(x+1095,y-330)<105?'Visenya’s Hill':Math.hypot(x+131,y-21)<140?'The Red Keep':ward,title==='Crew'?'Sailor':title||'Townsfolk','A scale figure placed at street or deck level.'];
 }
 if(index===608)return ['The quarterdeck','Mizzen shrouds','Eight shrouds lead from the rails to the aft mast. The three strands twist around a shared axis.'];
 if(index===607)return ['Blackwater Bay','The navigator’s ship','The raised stern deck stands about 4.4 m above the water. The pilot’s chart shows the city and the hills.'];
 if(cl==='ships')return ['Blackwater Bay',name.startsWith('Carrack')?'Trading carrack':'Fishing boat','This vessel is one of the individually placed craft in the bay.'];
 if(cl==='rocks'||index===189||index===192)return ['The coast','Tidal rock','The cliff combines modeled ledges and natural rock scans.'];
 if(cl==='trees'||cl==='canopy'){
  const title=name.includes('Cupressus')?'Cypress':name.includes('Pinus')?'Stone pine':name.includes('Holm')?'Holm oak':name.includes('Macchia')?'Coastal scrub':'Planting';
  return ['Vegetation',title,'Tree and shrub groups follow changes in slope and elevation.'];
 }
 if(cl==='ground'&&name==='Soil'&&m===54){
  const area= x < -1780 ? 'The western road' : y<0 ? 'The quays' : ward;
  return [area,'Stone paving','The road follows the modeled terrain. Choose Walk here to stand 1.68 m above the paving.'];
 }
 if(cl==='ground'||cl==='small')return [name==='Soil'?'The Crownlands':'Blackwater Bay',name.includes('Skerries')?'The Skerries':name==='Soil'?'Terrain':name.split(' • ')[0],'Ground heights are reconstructed estimates.'];
 if(cl==='stalls')return [ward,name.includes('Workshop')?'Workshop':'Market stall','Timber framing shelters the stall below a canvas awning.'];
 const particular=[['horse_statue','Horse statue'],['gothic_statue','Stone figure'],['ceramic_pot','Ceramic pot'],['flower_','Flower bed'],['periwinkle','Periwinkle'],['wooden_lantern','Lantern'],['wine_barrel','Wine barrel'],['wooden_crate','Timber crate'],['wicker_basket','Wicker basket'],['planter','Street planter'],['Wagon','Cart'],['Consignment','Market goods'],['Gull','Gull']].find(([k])=>name.includes(k));
 return ['King’s Landing',particular?particular[1]:'Street detail',''];
}
function fieldCaption(){
 if(S.inspection)$('caption').textContent='Click any surface to see its material and height.';
 if(S.measuring)$('caption').textContent=[ 'Select two points to measure the distance between them.', 'Now select the second point.', 'Select another point to start again.' ][S.marks.length];
}
async function prepareSurvey(){
 if(!surveyMesh){
  try{
   const bytes=await sceneMesh();
   if(!surveyMesh)surveyMesh=new SurveyMesh(MODEL,bytes);
  }catch(e){
   if(S.inspection||S.measuring){
    surveyToggle(false);setMeasure(false);
    notice('The survey needs a recent browser with compressed data support.',5500);
   }
   return false;
  }
 }
 return true;
}
function modeOfSurvey(){
 S.surveyNo=(S.surveyNo||0)+1;
 const measuring=S.inspection||S.measuring;
 notice('');syncHeader();updateTargets();
 $('stage').style.cursor=measuring?'crosshair':S.mode==='gallery'?S.picture.scale>1?'grab':'zoom-in':'';
 document.body.classList.toggle('surveying',!!measuring);
 if(measuring){
  if(S.mode==='tour')attr($('targetBtn'),false);
  prepareSurvey();
 }
}
function surveyFrame(){
 if(S.mode==='model')return city?.view||null;
 if(S.mode==='tour'){
  if(!S.sphere)return null;
  const p=S.sphere,{r,f,u}=basis(p.yaw,p.pitch),t=Math.tan(p.fov*rad*.5);
  return {Eye:current().pos,Fwd:f,Right:r,Up:u,Fr:[t*innerWidth/innerHeight,t],Shift:0};
 }
 const s=MODEL.cams[current().cam],p=S.picture,a=p.a/p.b,t=18/s.lens;
 return {Eye:s.eye,Fwd:s.aim,Right:unit(cross(s.aim,s.up)),Up:s.up,Fr:[t,t/a],Shift:2*a*(s.shift||0)};
}
function screenAt(pt,frame){
 if(!frame||!pt)return null;
 const {Eye,Fwd,Right,Up,Fr,Shift}=frame,v=sub(pt,Eye),t=dot(v,Fwd);
 if(t<.04)return null;
 let x=.5+.5*dot(v,Right)/t/Fr[0],y=.5-.5*(dot(v,Up)/t/Fr[1]-Shift);
 if(S.mode==='gallery'){
  const p=S.picture;
  return [x*p.a+p.x,y*p.b+p.y];
 }
 return [x*innerWidth,y*innerHeight];
}
function sightRay(u,v){
 const frame=surveyFrame();if(!frame)return null;
 if(S.mode==='gallery'){
  const p=S.picture;
  u=(u*innerWidth-p.x)/p.a;v=(v*innerHeight-p.y)/p.b;
  if(u<0||v<0||u>1||v>1)return null;
 }
 const {Eye,Fwd,Right,Up,Fr,Shift}=frame;
 return [Eye,add(Fwd,add(mul(Right,(u*2-1)*Fr[0]),mul(Up,(1-v*2+Shift)*Fr[1])))];
}
async function findSurface(u,v){
 const ray=sightRay(u,v);
 if(!ray){notice('Click inside the picture.');return null}
 const step=++S.surveyNo;
 if(!surveyMesh){
  notice('Reading city geometry…',0);
  if(!await prepareSurvey()||step!==S.surveyNo)return null;
 }
 const result=surveyMesh.trace(...ray);
 if(!result){notice('Click a visible surface in the city or the bay.');return null}
 notice('');return result;
}
function surveyToggle(on){
 if(on&&S.placing)stopWalking();
 if(on&&S.measuring)setMeasure(false);
 S.inspection=on;S.selected=null;
 if(on)setLightBox(false);
 $('inspectCard').hidden=$('inspectMark').hidden=true;
 modeOfSurvey();
}
async function surveyHere(u,v){
 if(!S.inspection)return;
 const hit=await findSurface(u,v);
 if(!hit||!S.inspection)return;
 S.selected=hit;$('inspectWalk').hidden=!suitable(hit);
 const [where,title,why]=whatIsHere(hit);
 $('structure').textContent=title;$('buildingGroup').textContent=where;
 $('interpretation').textContent=why;$('interpretation').hidden=!why;
 const m=materialName(hit.m);
 $('materialLine').hidden=!m;$('finishName').textContent=m;
 $('inspectCard').hidden=false;$('inspectCard').scrollTop=0;
 showMarker();
}
function showMarker(){
 const tag=$('inspectMark'),panel=$('inspectCard');
 tag.hidden=true;
 if(!S.inspection||!S.selected||S.hide)return;
 const pt=S.selected.pos,frame=surveyFrame();if(!frame)return;
 const pixel=screenAt(pt,frame);
 $('inspectHeight').textContent=distanceText(pt[2]);
 $('inspectRange').textContent=distanceText(len(sub(pt,frame.Eye)));
 if(!pixel)return;
 const [xx,yy]=pixel;
 if(xx<0||xx>innerWidth||yy<0||yy>innerHeight)return;
 tag.style.left=xx+'px';tag.style.top=yy+'px';tag.hidden=false;
 if(xx<innerWidth*.42)panel.classList.add('east');
 else if(xx>innerWidth*.55)panel.classList.remove('east');
 if(innerWidth<765)panel.classList.toggle('lower',yy<innerHeight*.48);
}
function focusOnSelection(){
 if(!S.selected)return;
 const hit=S.selected,p=hit.pos,eye=surveyFrame().Eye,v=sub(p,eye),d=len(v);
 if(d<.25||!Number.isFinite(d))return;
 const c={focus:p.slice(),range:clamp(d*(d<5?.88:.63),.34,6490),shift:0};
 c.pitch=clamp(Math.asin(clamp(v[2]/d,-1,1))*deg,-87.95,78.5);
 c.yaw=clampIndex(Math.atan2(v[0],v[1])*deg,360);
 c.fov=S.mode==='model'?S.cam.fov:S.mode==='tour'?S.sphere.fov:clamp(2*Math.atan(18/MODEL.cams[current().cam].lens/(innerWidth/innerHeight)/S.picture.scale)*deg,24,72);
 const land={x:p[0],y:p[1],focus:c,title:$('structure').textContent};
 if(S.mode!=='model'){
  S.light=current().sun;S.angle=0;S.lift=0;
  selectView('model',Math.max(0,keys.indexOf(current().cam)),land);
 }else{
  stopWalking();S.drop=land;S.look=false;S.cam={...c,focus:p.slice()};city.setCam(S.cam);
  protectEye();syncHeader();askDraw(false);
 }
}
function initSurvey(){
 $('inspectBtn').onclick=()=>surveyToggle(!S.inspection);
 $('inspectClose').onclick=()=>surveyToggle(false);
 $('inspectFocus').onclick=focusOnSelection;
}
