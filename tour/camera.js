// A static, right-handed Z-up camera. Its 16:9 crop is wholly inside the
// visible image even if the browser has a portrait viewport or letterboxing.
function takeLens(view,rect,width,height){
 const ratio=16/9,{Eye,Fwd,Right,Up,Fr,Shift}=view;
 const l=Math.max(rect.x,0),r=Math.min(rect.x+rect.a,width);
 const t=Math.max(rect.y,0),b=Math.min(rect.y+rect.b,height);
 const a=Math.min(r-l,(b-t)*ratio),h=a/ratio;
 if(!(a>1&&h>0))throw Error('The view is too small.');
 const x=(l+r-a)*.5,y=(t+b-h)*.5;
 const centerX=(x+.5*a-rect.x)/rect.a,centerY=(y+.5*h-rect.y)/rect.b;
 const half=Fr[0]*a/rect.a;
 const u=(centerX*2-1)*Fr[0],v=(1.-centerY*2+Shift)*Fr[1];
 const axes=[unit(Right),unit(Up),mul(unit(Fwd),-1),[...Eye]];
 const info={axes,lens:18./half,hShift:u/(2.*half),vShift:v/(2.*half),crop:[(x-rect.x)/rect.a,(y-rect.y)/rect.b,a/rect.a,h/rect.b]};
 if(![...axes.flat(),info.lens,info.hShift,info.vShift,...info.crop].every(Number.isFinite))throw Error('Invalid viewpoint.');
 return info;
}
const nativeScene={A:'Blackwater',X:'Blue hour',W:'Golden hour',E:'High sun',M:'First light'};
function shotId(title,light){
 const suffix=title.normalize('NFD').replace(/[\u0300-\u036f’']/g,'').replace(/[^A-Za-z0-9]+/g,'_').replace(/^_+|_+$/g,'').slice(0,31);
 return 'KL_'+(suffix||'View')+'_'+nativeScene[light].replaceAll(' ','_');
}
function usdCamera(shot,title,light){
 const n=shotId(title,light);
 const fmt=x=>Number(x.toFixed(10)).toString();
 const mat=shot.axes.map((a,i)=>'('+[...a.map(fmt),i===3?'1':'0'].join(', ')+')').join(',\n        ');
 const rows=[
 '#usda 1.0','(', '    defaultPrim = "'+n+'"', '    metersPerUnit = 1', '    upAxis = "Z"',')','',
 'def Camera "'+n+'"','{',
 '    uniform token projection = "perspective"',
 '    float horizontalAperture = 0.36',
 '    float verticalAperture = 0.2025',
 '    float horizontalApertureOffset = '+fmt(.36*shot.hShift),
 '    float verticalApertureOffset = '+fmt(.36*shot.vShift),
 '    float focalLength = '+fmt(.01*shot.lens),
 '    float2 clippingRange = (0.05, 31000)',
 '    matrix4d xformOp:transform = (',
 '        '+mat,
 '    )',
 '    uniform token[] xformOpOrder = ["xformOp:transform"]',
 '}',''];
 return rows.join('\n');
}
let cameraFile=null;
function prepareCamera(){
 if(S.loading||!$('failure').hidden){notice('Wait for the view to finish opening.');return}
 try{
  const gallery=S.mode==='gallery',live=S.mode==='model',record=current();
  if(live){cancelRefinement();city.draw(false)}
  const source=$(gallery?'plate':live?'scene':'sphere');
  const a=gallery?source.naturalWidth:source.width,b=gallery?source.naturalHeight:source.height;
  if(a<1||b<1)throw Error('No image');
  const f=surveyFrame();
  if(S.mode==='tour')f.Fr[0]=f.Fr[1]*a/b;
  const shot=gallery?takeLens(f,S.picture,innerWidth,innerHeight):takeLens(f,{x:0,y:0,a,b},a,b);
  const [x,y,w,h]=shot.crop;
  const light=live?S.light:record.sun,scene=nativeScene[light];
  const preview=$('lensProof'),ctx=preview.getContext('2d',{alpha:false});
  ctx.imageSmoothingEnabled=true;ctx.imageSmoothingQuality='high';
  ctx.drawImage(source,x*a,y*b,w*a,h*b,0,0,preview.width,preview.height);
  $('lensTitle').textContent=record.title;
  $('lensFocal').textContent=shot.lens.toFixed(1)+' mm';
  $('lensLevel').textContent=shot.axes[3][2].toFixed(1)+' m';
  $('lensSky').textContent=scene;
  $('lensHint').textContent=live&&(S.lift||S.angle||edition.hour!==null||edition.weather!=='clear')?'The camera preserves your framing. Custom lighting and weather stay in this viewer.':
   gallery&&lightWipe.active?'Both lighting studies use this camera. The preview shows '+headings[light].toLowerCase()+'.':
   'The file contains one perspective camera. The lighting comes from the Blender scene you choose.';
  cameraFile={data:usdCamera(shot,record.title,light),filename:shotId(record.title,light)+'.usda'};
  $('cameraLab').showModal();$('cameraLab').scrollTop=0;
 }catch(e){cameraFile=null;notice('This view is still loading. Try the camera again in a moment.')}
}
function initCamera(){
 $('frameBtn').onclick=prepareCamera;
 $('lensClose').onclick=()=>$('cameraLab').close();
 $('saveCamera').onclick=()=>{
  if(cameraFile)dl(new Blob([cameraFile.data],{type:'application/octet-stream'}),cameraFile.filename);
 };
 $('cameraLab').addEventListener('close',()=>{cameraFile=null});
}
