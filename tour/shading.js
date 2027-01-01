// Coordinates preserve Blender's Z-up world and meter scale.
const camGL=`
uniform vec3 Eye,Fwd,Right,Up;
uniform vec2 Fr,Planes;
uniform float Shift;
vec3 toEye(vec3 p){vec3 q=p-Eye;return vec3(dot(q,Right),dot(q,Up),dot(q,Fwd));}
vec4 clipCamera(vec3 p){
 vec3 d=toEye(p);float n=Planes.x;float f=Planes.y;
 return vec4(d.xy/Fr-vec2(0.,Shift*d.z),((f+n)*d.z-2.*f*n)/(f-n),d.z);
}
vec3 direction(vec2 uv){vec2 st=(uv*2.-1.+vec2(0.,Shift))*Fr;return Fwd+Right*st.x+Up*st.y;}
float rangeTo(float depth){return Planes.x/(1.-depth*(1.-Planes.x/Planes.y));}
`;
const sunGL=`
uniform vec3 Sun,SR,SU;
uniform vec4 Wide,Close;
vec3 inLight(vec3 world,vec4 pass){
 vec3 q=world-pass.xyz;
 return vec3(dot(SR,q)/pass.w,dot(SU,q)/pass.w,-dot(Sun,q)/4850.);
}
`;
const meshGL=`
layout(location=0) in vec4 encoded;
layout(location=1) in vec4 RowX;
layout(location=2) in vec4 RowY;
layout(location=3) in vec4 RowZ;
uniform vec3 MinP,Span;
vec3 worldP(){
 vec4 a=vec4(MinP+encoded.xyz*(Span/65535.),1.);
 return vec3(dot(RowX,a),dot(RowY,a),dot(RowZ,a));
}
`;
const shadowGL=meshGL+sunGL+`
uniform vec4 Pass;
void main(){gl_Position=vec4(inLight(worldP(),Pass),1.);}
`;
const emptyFrag=`void main(){}`;
const cityGL=meshGL+camGL+`
out vec3 P;
out vec4 Metric;
layout(location=4) in vec3 rockProfile;
out vec3 geoN;
flat out float identity;
flat out int m;
uniform float Reflect;
void main(){
 P=worldP();
 geoN=vec3(0.);
 if(dot(rockProfile,rockProfile)>.24){
  vec3 nx=cross(RowY.xyz,RowZ.xyz),ny=cross(RowZ.xyz,RowX.xyz),nz=cross(RowX.xyz,RowY.xyz);
  geoN=normalize(vec3(dot(rockProfile,nx),dot(rockProfile,ny),dot(rockProfile,nz)));
 }
 int attr=int(encoded.w+.5);
 m=attr&255;
 // Relative coordinates keep texture derivatives stable even a kilometer away
 // from the origin. The second byte stores local ambient visibility loss.
 vec4 a=vec4((encoded.xyz/65535.-.5)*Span,0.);
 Metric=vec4(dot(RowX,a),dot(RowY,a),dot(RowZ,a),float(attr>>8)/255.);
 identity=fract(RowX.w*.24167+RowY.w*.1432);
 gl_Position=clipCamera(P);
}
`;
const commonGL=`
uniform vec3 SkyTint,Haze,Key,Ambient;
uniform vec4 Mood; // air density, lamps, sky strength, exposure
uniform sampler2D Environment,Grain;
uniform float Bearing;
const float tau=6.28318530718;
float hash(vec2 p){vec3 a=fract(p.xyx*vec3(.1031,.103,.0973));a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
float noise1(vec2 p){return texture(Grain,p/256.).r;}
float clouds(vec2 x){return noise1(x)*.58+noise1(2.56*x)*.27+noise1(5.14*x)*.15;}
vec3 film(vec3 x){
 x=max(vec3(0.),x*Mood.w);vec3 a=x*(x*1.76+.052)/(x*(x*1.64+.704)+.176);
 a=pow(clamp(a,0.,1.),vec3(.45455));
 float l=dot(a,vec3(.2126,.7152,.0722));
 a=mix(vec3(l),a,.985);
 // Softer film toe preserves shaded brick, wood and cotton in recessed arcades.
 vec3 tone=(a-.441)*1.089+.411;
 vec3 toe=vec3(.078,.081,.089)*exp(-max(a,vec3(0.))*5.7);
 return clamp(tone+toe,0.,1.);
}
vec3 skyColor(vec3 d){
 float tower=atan(d.y,d.x)/tau;
 vec2 uv=vec2(Bearing-tower,.5-asin(clamp(d.z,-1.,1.))/3.1415926);
 vec3 sky=textureLod(Environment,uv,0.).rgb;
 vec3 a=pow(sky,vec3(1.991))*8.67*SkyTint*Mood.z;
 a*=.956+.101*clouds(d.xy*18.+d.z*21.);
 a*=mix(vec3(.96,.982,1.06),vec3(.697,.856,1.11),smoothstep(.061,.587,d.z));
 float s=max(0.,dot(Sun,d));
 a+=Key*(.373*pow(s,53.)+.607*pow(s,537.)+9.72*pow(s,79640.));
 float q=smoothstep(-.034,.152,d.z);
 vec3 rgb=mix(Haze,a,q);
 float l=dot(rgb,vec3(.234,.614,.152));
 return max(vec3(0.),mix(vec3(l),rgb,.914));
}
vec3 fogMix(vec3 c,float dist){
 float q=1.-exp(-dist*Mood.x*(.774+smoothstep(0.,4540.,dist)*.517));
 return mix(c,Haze,q);
}
`;
const cityFrag=camGL+sunGL+commonGL+`
precision highp sampler2DShadow;
precision highp sampler2DArray;
in vec3 P;
in vec4 Metric;
in vec3 geoN;
flat in int m;flat in float identity;
uniform sampler2D Palette;
uniform sampler2DArray Surface;
uniform sampler2DShadow SunWide,SunClose,SunMiddle;
uniform highp sampler2DArray SurfaceData;
uniform vec4 Middle;
uniform float Reflect,Simple,ShadowTexel,Detail;
out vec4 color;
vec2 surfaceUV(vec3 a){
 vec3 i=abs(a);
 return i.z>.648?P.xy:(i.x>i.y?P.yz:P.xz);
}
uniform highp sampler2D Blockers;
uniform sampler2D Lapping;
uniform vec2 ImageStep;
uniform float LocalWater;
float sunVis(vec3 p,vec3 n,float ndl){
 float bias=.592+.755*(1.-ndl);
 vec3 r=inLight(p+n*(Wide.w*ShadowTexel*.672),Wide);
 vec3 sc=r*.5+.5;sc.z-=.0000143*bias;
 float v=texture(SunWide,sc);
 if(max(abs(r.x),abs(r.y))>.986)v=1.;
 if(Detail>.1){
  float t=1./float(textureSize(SunMiddle,0).x);
  float pitch=2.*Middle.w*t;
  vec3 a=inLight(p+n*(pitch*.405+.009),Middle);
  float d=max(abs(a.x),abs(a.y));
  if(d<.997){
   vec3 f=a*.5+.5;
   f.z-=(.008+.065*pitch*bias)/9700.;
   vec2 slope=vec2(dot(n,SR),dot(n,SU))*2.*Middle.w/(9700.*max(.18,dot(n,Sun)));
   vec2 j=t*vec2(.608,.252),k=vec2(-j.y,j.x);
   vec3 A=vec3(j,dot(slope,j)),B=vec3(k,dot(slope,k));
   float shade=.36*texture(SunMiddle,f)+.16*(texture(SunMiddle,f+A)+texture(SunMiddle,f-A)+
     texture(SunMiddle,f+B)+texture(SunMiddle,f-B));
   v=mix(shade,v,smoothstep(.782,.988,d));
  }
 }
 float texel=1./float(textureSize(Blockers,0).x);
 float stepM=2.*Close.w*texel;
 vec3 q=inLight(p+n*(stepM*.436+.0024),Close);
 float Q=max(abs(q.x),abs(q.y));
 if(Q<.996&&Detail>.8){
  vec3 f=q*.5+.5;
  f.z-=(.004+stepM*.071*bias)/9700.;
  // Receiver plane depth gradients projected along the two shadow map axes.
  vec2 slope=vec2(dot(n,SR),dot(n,SU))*2.*Close.w/(9700.*max(.135,dot(n,Sun)));
  float maxR=clamp(.74/stepM,1.12,8.5);
  const vec2 ring[8]=vec2[8](vec2(.14,.13),vec2(-.33,.29),vec2(.02,-.62),vec2(.54,.39),
    vec2(-.789,.08),vec2(.61,-.65),vec2(.06,.91),vec2(-.79,-.53));
  float spread=1.05;
  if(Simple<.5&&stepM<.356){
   float sums=0.,weights=0.;
   // Sample the unfiltered depth of nearby casters. Separate samplers share
   // the same high-resolution light-space texture for blocker search and PCF.
   float a=hash(gl_FragCoord.xy*.173)*6.283185;
   mat2 twist=mat2(cos(a),sin(a),-sin(a),cos(a));
   for(int i=0;i<8;i++){
    vec2 b=twist*ring[i]*texel*maxR;
    float z=textureLod(Blockers,f.xy+b,0.).r;
    float d=9700.*(f.z+dot(slope,b)-z);
    if(d>.027+stepM*.9){
     sums+=min(212.,d);weights+=1.;
    }
   }
   spread=clamp(.745+.00543*(sums/max(weights,1.))/stepM,.78,maxR);
   float sum=0.;
   for(int i=0;i<8;i++){
    vec2 b=twist*ring[i]*texel*spread;
    sum+=texture(SunClose,f+vec3(b,dot(slope,b)));
   }
   v=mix(sum*.125,v,smoothstep(.81,.99,Q));
  }else{
   vec2 a=vec2(.24,.634)*texel;vec2 b=vec2(a.y,-a.x);
   float s=.25*(texture(SunClose,f+vec3(a,0))+texture(SunClose,f-vec3(a,0))+
               texture(SunClose,f+vec3(b,0))+texture(SunClose,f-vec3(b,0)));
   v=mix(s,v,smoothstep(.81,.99,Q));
  }
 }
 return v;
}
uniform highp sampler2D Elevations;
uniform highp sampler2D LightPoints;
uniform highp usampler2D LightCells;
float shelter(vec3 pos,vec3 n){
 // Four pairs of samples toward the open hemisphere, from the city roof survey.
 vec2 q=(pos.xy-vec2(-740.,487.))*(1./2368.)+.5;
 if(any(lessThan(q,vec2(.008)))||any(greaterThan(q,vec2(.992))))return 1.;
 float sum=0.;
 vec2 v=normalize(vec2(.11,.98)+vec2(clouds(pos.xy*.164),.017));
 for(int i=0;i<10;i++){
  v=mat2(-.73737,.67549,-.67549,-.73737)*v;
  float d=1.1+float(i)*(.36+.127*float(i));
  vec2 off=v*d+n.xy*(1.09+.689*d);
  float z=(.5-textureLod(Elevations,q+off*(1./2368.),0.).r)*9700.;
  float diff=z-pos.z-.47;
  float blocking=smoothstep(.0,d*1.3,diff);
  sum+=blocking*(1.03-.044*float(i))*(.61+.37*clamp(dot(normalize(off),n.xy),0.,1.));
 }
 return 1.-clamp(sum*.139,0.,.61);
}
vec3 firelight(vec3 p,vec3 n){
 ivec3 cell=ivec3(floor((p+vec3(1920.,240.,0.))*.0625));
 if(any(lessThan(cell,ivec3(0)))||any(greaterThanEqual(cell,ivec3(144,96,16))))return vec3(0.);
 uvec4 ids=texelFetch(LightCells,ivec2(cell.x,cell.y+cell.z*96),0);
 float E=0.;
 for(int i=0;i<4;++i){
  if(ids[i]>=258u)break;
  vec4 point=texelFetch(LightPoints,ivec2(int(ids[i]),0),0);
  vec3 ray=point.xyz-p;
  float d=dot(ray,ray);
  if(d>961.)continue;
  float f=smoothstep(0.,1.,clamp((961.-d)/892.,0.,1.));
  E+=point.w*(.11+.89*max(0.,dot(n,normalize(ray))))*f/(d+1.08);
 }
 return vec3(1.,.382,.128)*E*.0572;
}
// Blend three meter-scale projections of the scanned stone. The horizontal
// layers on a stack stay horizontal around a turn in the coast.
vec3 cliffPlane(vec2 uv,vec2 dx,vec2 dy){
 return textureGrad(Surface,vec3(uv,3.),dx,dy).rgb;
}
vec2 cliffGrade(vec2 uv,vec2 dx,vec2 dy){
 vec3 q=vec3(uv,3.);
 float a=textureGradOffset(SurfaceData,q,dx,dy,ivec2(1,0)).r;
 float b=textureGradOffset(SurfaceData,q,dx,dy,ivec2(-1,0)).r;
 float c=textureGradOffset(SurfaceData,q,dx,dy,ivec2(0,1)).r;
 float d=textureGradOffset(SurfaceData,q,dx,dy,ivec2(0,-1)).r;
 return vec2(a-b,c-d)*.5;
}
void limestone(vec3 dx,vec3 dy,float dist,float variation,inout vec3 n,inout vec3 dye,inout float sheen){
 vec3 strength=abs(n);strength*=strength;strength*=strength;
 strength/=max(.00001,dot(strength,vec3(1.)));
 vec3 period=m==53?vec3(9.17,9.17,5.33):vec3(7.61,7.61,7.28);
 vec3 coord=P/period+identity*vec3(.46,.83,.73);
 coord.z+=.097*noise1(P.xy*.072+P.z*.021);
 vec3 a=dx/period,b=dy/period;
 vec3 detail=cliffPlane(coord.yz,a.yz,b.yz)*strength.x+
             cliffPlane(coord.xz+.13,a.xz,b.xz)*strength.y+
             cliffPlane(coord.xy+.27,a.xy,b.xy)*strength.z;
 float grade=dot(detail,vec3(.251,.644,.105));
 float sediment=clouds(P.xy*.11+vec2(P.z*.043,P.z*.497));
 float wet=1.-smoothstep(1.23,3.582+1.53*sediment,P.z);
 float edge=1.-smoothstep(1004.,2431.,dist);
 float vein=clamp(1.+(grade-.488)*4.04,.36,1.63);
 float band=.674+.47*sediment+.222*variation;
 float type=m==53?1.:0.;
 dye*=mix(vec3(1.),detail/max(.014,grade),.377+.169*type);
 dye*=mix(1.,vein,.94*edge)*band*mix(.93,1.1,identity);
 dye*=1.-.442*wet;
 dye=mix(dye,dye*vec3(.722,.887,.663),smoothstep(.51,.8,variation)*.58);
 if(dist<1762.){
  vec2 gy=cliffGrade(coord.yz,a.yz,b.yz)*strength.x;
  vec2 gx=cliffGrade(coord.xz+.13,a.xz,b.xz)*strength.y;
  vec2 gz=cliffGrade(coord.xy+.27,a.xy,b.xy)*strength.z;
  vec3 slope=vec3(gx.x+gz.x,gy.x+gz.y,gy.y+gx.y);
  slope-=n*dot(n,slope);
  n=normalize(n-slope*3.92*(1.-smoothstep(663.,1762.,dist)));
 }
 sheen=.004+.067*wet;
}
void main(){
 vec3 dx=dFdx(Metric.xyz),dy=dFdy(Metric.xyz);
 vec3 n=normalize(cross(dx,dy));
 if(Reflect>.5)n=-n;
 if(P.z<-.43||(Reflect>1.5&&P.z<65.922))discard;
 vec3 ray=P-Eye;float dist=length(ray);ray=ray/max(.0001,dist);
 if(dot(n,ray)>0.)n=-n;
 vec3 faceN=n;
 // Preserve abrupt fracture edges and soften only neighboring sloping faces.
 if(dot(geoN,geoN)>.17){
  vec3 grain=normalize(geoN);
  if(dot(n,grain)<0.)grain=-grain;
  float soften=.741*smoothstep(.402,.947,dot(n,grain));
  n=normalize(mix(n,grain,soften));
 }
 vec4 pal=texelFetch(Palette,ivec2(m,0),0);
 int kind=int(pal.w*255.+.5);vec3 albedo=pal.rgb*pal.rgb;
 vec2 st=surfaceUV(n);
 float keymix=identity*.263+.864;
 float cavity=smoothstep(.17,1.,Metric.w);
 if(kind==5&&m!=11){
  // Brick, old terracotta, and pale fired clay, in the scale of the stills.
  vec3 clay=albedo*vec3(.863,.868,.962);
  float luma=dot(clay,vec3(.282,.595,.123));
  albedo=mix(clay,vec3(luma),.135);
  albedo*=.797+.373*noise1(P.xy*.215+vec2(P.z*.231,identity*7.9));
 }
 float v=1.;float gloss=0.;float emit=0.;float occ=1.;float roughSurface=.58;
 float large=clouds(P.xy*.0061+P.z*.0068);
 float clear=1.-smoothstep(230.,1130.,dist);
 bool full=Simple<.5;
 if(kind==1){
  // A frayed silhouette and transmitted light soften the outer leaves.
  float l=noise1(st*4.15+P.z*.314);
  float mottle=noise1(P.xy*.75+P.z*.718);
  float facing=dot(-ray,n);
  if(full&&((facing<.47&&mottle*.39+l*.61>.61)||(mottle<.226&&l<.267)))discard;
  float weight=.214+.831*mottle+.116*abs(n.z)+.405*l;
  float flicker=clouds(vec2(P.x-P.y,P.z+P.y*.69)*6.915);
  weight*=.614+.715*flicker+.082*noise1(st*2.23);
  if(full&&dist<96.){
   float veins=clouds(vec2(dot(P,vec3(.8,.7,.31)),P.z+.315*st.x)*16.76);
   weight*=mix(.487+1.108*veins,1.,smoothstep(46.,96.,dist));
  }
  albedo*=keymix*weight*vec3(1.006,.936,.822);
  n=normalize(n*.604+vec3(0,0,.744)+vec3(l-.5,mottle-.5,.0)*1.243);
 }else if(kind==2){
  float grass=smoothstep(.18,.792,clouds(P.xy*.0089+vec2(.1,-.7)));
  albedo=mix(vec3(.048,.068,.033),vec3(.191,.182,.089),grass);
  albedo=mix(albedo,vec3(.195,.159,.126),smoothstep(.37,.71,1.-n.z));
  albedo*=.47+.85*clouds(P.xy*.027)+.31*noise1(P.xy*.27);
  if(full&&dist<812.)albedo*=.651+.88*texture(Surface,vec3(P.xy/6.4,4.)).rgb;
 }else if(kind==3&&full){
  limestone(dx,dy,dist,large,n,albedo,gloss);
 }else if(kind==7||kind==13){
  float fleck=clouds(vec2(st.x*.422,P.z*.7));
  float area=(kind==13?1.:0.);
  if(m==102||m==190||m==130)area=1.38;
  if(m==77||m==87||m==88||m==187||m==188||m==189){
   area=kind==13?.751:.098;
   albedo*=vec3(.82,1.21,1.378);
  }
  albedo*=.805+.53*fleck;
  emit=Mood.y*area*(.428+1.25*fleck);gloss=.054;
  if(m==17||m==14||m==184||m==185)gloss=.011;
 }else if(kind==10){
  gloss=(m==58||m==59)?.291:.179;
  float copper=clouds(st*.735+vec2(.75,P.z*.043));
  albedo*=.599+.477*copper;
  gloss*=1.22-copper*.43;
 }
 else if(kind==11){
  albedo*=.876+.212*noise1(st*3.13);
  // At eye level use the woven surface from the actual sailcloth or tunic.
  if(full&&dist<63.&&(m==41||m==50||m==60||m>=72&&m<=76||m==94||m==99||
    m==100||m>=113&&m<=117||m==126||m==127||m>=144&&m<=179||m>=200&&m<=246)){
   bool linen=(m<113||m==126||m==127);
   float scale=linen?1.43:.74,layer=linen?19.:20.;
   vec3 t=abs(n.z)<.65?normalize(vec3(-n.y,n.x,0.)):vec3(1.,0.,0.);
   vec3 b=normalize(cross(n,t));
   vec2 u=vec2(dot(t,Metric.xyz),dot(b,Metric.xyz))/scale;
   vec2 a=vec2(dot(t,dx),dot(b,dx))/scale,d=vec2(dot(t,dy),dot(b,dy))/scale;
   vec3 map=vec3(u,layer);
   float l=textureGrad(Surface,map,a,d).g;
   vec2 cg=textureGrad(SurfaceData,map,a,d).rg;
   float fine=1.-smoothstep(16.,63.,dist);
   albedo*=1.+clamp((l-(linen?.657:.463))*1.59+.391*(cg.r-.454),-.241,.23)*fine;
   gloss=.014*pow(1.-clamp(dot(-ray,n),0.,1.),1.87)*fine;
   roughSurface=cg.g;
  }
 }
 else if(kind==12||m==68){
  gloss=(m==67?.886:.43);
  if(m==66)albedo=vec3(.037,.212,.206);
  if(m==67)albedo=mix(vec3(.141,.257,.25),vec3(.681,.847,.911),.72*clouds(P.xy*4.74+P.z*2.73));
  n=normalize(n+vec3(.091*noise1(st*6.176)-.041,.106*noise1(st*2.43)-.051,.0));
 }
 else{
  int layer=1;float mid=.492;float size=5.18;float contrast=.792;float relief=.936;
  vec3 t=abs(n.z)>.756?vec3(1.,0.,0.):(abs(n.x)>abs(n.y)?vec3(0.,1.,0.):vec3(1.,0.,0.));
  vec3 b=abs(n.z)>.756?vec3(0.,1.,0.):vec3(0.,0.,1.);
  if(abs(n.z)<.18&&(kind==8||kind==9||kind==6)){
   // Masonry coursing in true scale on rotated walls and watchtowers.
   t=normalize(vec3(-n.y,n.x,0.));b=vec3(0.,0.,1.);
   st=vec2(dot(Metric.xyz,t),P.z);
  }
  if(kind==3){
   layer=3;size=7.67;mid=.48;contrast=1.147;relief=2.07;albedo*=.687+.321*noise1(P.xy*.23)+.187*noise1(P.yz*.609);
   albedo*=.609+.391*smoothstep(-.05,5.39,P.z);
   albedo=mix(albedo,albedo*vec3(.762,.87,.691),.5*smoothstep(.49,.82,large));
  }
  if(kind==4){
   if(m==54||m==55||m==104||m==109){layer=6;size=7.23;mid=.357;contrast=.685;albedo*=.98+noise1(P.xy*.24)*.354;}
   else if(m==92||m==93||m==84){layer=7;size=4.18;mid=.346;contrast=.63;albedo*=.876;}
   else{layer=10;size=5.63;mid=.501;contrast=.794;}
  }
  if(kind==5){
   if(m==11){layer=8;size=4.07;mid=.439;contrast=.81;relief=6.2;}
   else{layer=0;size=3.658;mid=.232;contrast=.842;albedo*=.887;relief=1.73;gloss=.009;}
   if(abs(n.z)<.991&&abs(n.z)>.211){
    t=normalize(vec3(-n.y,n.x,0.));b=normalize(cross(n,t));
    st=vec2(dot(Metric.xyz,t),dot(Metric.xyz,b));
   }
  }
  if(kind==6){layer=5;size=3.27;mid=.415;contrast=.852;}
  if(kind==8&&(m==61||m==62||m==70||m==71)){layer=2;mid=.412;size=4.67;contrast=.846;}
  if(m==13||m==25){layer=12;size=6.13;mid=.439;contrast=.93;relief=1.44;}
  if(m==63||m==64||m==65||m==80||m==85){layer=11;size=2.364;mid=.714;contrast=.51;relief=.49;gloss=.061;}
  if(kind==9&&m!=13){layer=9;size=5.76;mid=.529;contrast=.742;}
  if(kind==0)contrast=.415;
  // Photography, physical repeat and material assignment match the Cycles
  // surfaces. Project in meters rather than re-scaling to the size of a wall.
  if(m==25||m==61||m==86){
   layer=13;size=m==25?6.7:m==61?6.:5.86;mid=.491;
   contrast=m==86?.635:.784;relief=m==86?1.78:3.09;
   if(m==61)albedo*=vec3(.968,1.008,1.027);
  }
  if(m==16||m==70||m==79||m==106||m==109){
   layer=12;mid=.423;size=m==16?3.36:m==70?4.8:m==79?3.73:m==106?3.825:3.716;
   contrast=.91;relief=m==106?2.:1.52;
  }
  if(m==62||m==13){
   layer=1;size=3.84;mid=.491;contrast=.218;relief=.249;
  }
  if(m==4||m==105){layer=16;size=m==4?6.4:5.884;mid=.42;contrast=1.195;relief=5.28;}
  if(m==107){layer=18;size=4.75;mid=.709;contrast=1.391;relief=1.72;}
  if(m==108){layer=3;size=3.38;mid=.493;contrast=1.29;relief=2.77;}
  if(m==54||m==57){layer=17;size=m==54?6.:4.;mid=.441;contrast=.937;relief=1.62;}
  if(m==78||m==92||m==93){
   layer=14;size=m==78?5.09:m==92?5.21:4.68;mid=.488;contrast=.856;relief=m==92?1.19:1.486;
  }
  if(m==84||m==65){layer=15;size=m==84?4.67:2.32;mid=.624;contrast=1.138;relief=.697;gloss=.019;}
  if(m==63||m==64||m==80||m==85){
   layer=11;size=m==63?3.07:m==64?2.1:m==80?4.16:5.76;mid=.712;contrast=m==85?.49:.858;
   relief=m==85?.216:.519;gloss=m==85?.023:.052;
  }
  if(m==104)size=4.575;
  if(m==118){layer=11;size=3.01;mid=.712;contrast=.482;relief=.517;gloss=.018;}
  if(m==23)size=4.8;
  if(m==71)size=4.5;
  if(m==92||m==93)albedo*=1.129;
  if(m==15)size=3.2;
  if(dist<1986.&&Simple<1.5){
   vec2 uv=st/size+vec2(identity,.439*identity);
   // Explicit differentials avoid spurious mip levels on the ridge between
   // slopes and prevent a rotated roof from losing its tile grain.
   vec2 ux=vec2(dot(dx,t),dot(dx,b))/size,uy=vec2(dot(dy,t),dot(dy,b))/size;
   vec3 map=textureGrad(Surface,vec3(uv,float(layer)),ux,uy).rgb;
   float gray=dot(map,vec3(.271,.631,.098));
   float shade=clamp(1.+(gray/mid-1.)*contrast*1.51,.233,1.75);
   v=mix(shade,1.,smoothstep(553.,1982.,dist));
   if(clear>0.){
    albedo*=mix(vec3(1.),map/max(.01,gray),(kind==5?.128:.287)*clear);
    vec3 at=vec3(uv,float(layer));
    vec2 sampleData=textureGrad(SurfaceData,at,ux,uy).rg;
    float u0=sampleData.r;
    float finish=m==63||m==80?.371:m==64||m==85?.519:kind==6?.625:.805;
    roughSurface=clamp(mix(finish,sampleData.g,.49),.164,1.);
    float dry=1.-roughSurface;
    gloss+=clear*(.0059+.096*dry*dry);
    gloss*=clamp(1.099-.165*sampleData.g+.24*(u0-.57),.58,1.29);
    vec2 grad=vec2(textureGradOffset(SurfaceData,at,ux,uy,ivec2(1,0)).r-textureGradOffset(SurfaceData,at,ux,uy,ivec2(-1,0)).r,
                   textureGradOffset(SurfaceData,at,ux,uy,ivec2(0,1)).r-textureGradOffset(SurfaceData,at,ux,uy,ivec2(0,-1)).r)*.5;
    n=normalize(n-(t*grad.x+b*grad.y)*relief*clear);
    if(kind==5)v*=.788+.329*u0;
    if(kind==3||kind==8)v*=.86+.182*u0;
   }
  }
  albedo*=v*keymix;
 }
 if(kind==6||kind==8||kind==9||kind==0){
  float stains=clouds(vec2(st.x*.17,P.z*.041));
  float weather=.674+.483*stains+noise1(st*1.61)*.124;
  albedo*=weather;
 }
 float ndl=max(0.,dot(n,Sun));float visibility=0.;
 if(ndl>0.)visibility=sunVis(P,faceN,ndl);
 if(full&&dist<2805.)occ=shelter(P,faceN);
 // The static bake resolves sheltered edges, window trim and the underside of
 // stone cornices at sub-meter scales. The roof survey handles neighboring lots.
 if(full){
  float aoGain=mix(.607,.454,smoothstep(285.,1596.,dist));
  if(kind==5||kind==11)aoGain*=.58;
  occ*=1.-cavity*aoGain;
  albedo*=1.-cavity*.048;
 }
 vec3 skyBounce=Ambient*mix(.609,1.287,clamp(n.z*.71+.446,0.,1.));
 vec3 reflected=Ambient*vec3(.369,.251,.151)*(1.-n.z);
 float honey=kind==1?.111:.0;
 if(m==92||m==85){
  // Sunlit pale treads scatter light back onto the vertical riser above.
  reflected+=vec3(.207,.181,.133)*Key*(1.-abs(n.z))*(.63+.36*large);
 }
 // Indirect light from limestone paving and the opposite frontage. Use
 // the surveyed sky opening to modulate bounce in narrow streets.
 float court=1.-smoothstep(38.,122.,dist);
 float enclosure=clamp(1.-occ,.0,1.);
 float upright=1.-abs(n.z);
 if(full&&court>.001){
  vec3 sand=Key*vec3(.143,.111,.086);
  float returns=clamp(.44+enclosure*1.7,0.,1.);
  vec3 soft=sand*returns*(.66+.32*large)+Ambient*.106;
  reflected+=soft*court*(.72+.25*upright)*(1.-.73*ndl*visibility);
  if(m==54||m==57)reflected+=vec3(.163,.137,.119)*Key*court*(1.-.78*visibility);
 }
 vec3 lit=Key*(.78+.473*large)*visibility;
 // Limestone under direct light is rough. A small diffuse grazing
 // response keeps carving legible when the key turns behind the ridge.
 float grazing=1.-max(0.,dot(n,-ray));
 float dry=kind==3||kind==4||kind==8||kind==9||kind==0?1.:0.;
 vec3 weatherLight=vec3(1.,.957,.912)*dry*.051*pow(grazing,3.)*ndl;
 vec3 c=albedo*(lit*(ndl+weatherLight)*(.803+.197*occ)+(skyBounce+reflected)*occ+honey*Key*.4);
 if(gloss>0.){
  float h=max(0.,dot(n,normalize(Sun-ray)));
  vec3 ref=reflect(ray,n);
  float f=1.-clamp(dot(-ray,n),0.,1.);
  c+=lit*gloss*pow(h,clamp(.7+6./pow(roughSurface,.37+3.63),7.,160.))+gloss*Ambient*.317;
  if(full)c+=min(vec3(1.),skyColor(ref))*gloss*f*f*.35*occ;
 }
 if(full&&(m==77||m==87||m==88||m==187||m==188||m==189)){
  // The curved blue and amber lancets return a narrow sky reflection.
  // Broken panes vary in alignment. Geometry supplies the leading.
  vec3 tint=(m==88||m==189)?vec3(1.114,.71,.44):vec3(.697,.973,1.095);
  vec2 pane=floor(vec2(st.x*2.3,P.z*2.51));
  vec3 glass=normalize(n+.021*vec3(hash(pane)-.5,hash(pane+1.3)-.5,hash(pane+.46)-.5));
  vec3 horizon=reflect(ray,glass);
  float lobe=pow(clamp(dot(horizon,Sun),0.,1.),374.);
  float fresnel=.123+.291*pow(1.-max(0.,dot(-ray,glass)),3.);
  c+=tint*(min(vec3(1.28),skyColor(horizon))*fresnel*occ+lit*(.033+2.385*lobe));
 }
 if(Mood.y>.0001&&full)c+=albedo*firelight(P,n)*Mood.y*(1.-.32*cavity);
 if(emit>0.)c+=(m==189?vec3(.438,.639,1.):vec3(1.12,.351,.064))*emit;
 // The parterre's lowest basin has its own reflected camera at the waterline.
 // Fine ripples follow the projected position of the twelve falling streams.
 if(m==66&&full&&abs(P.z-65.91)<.018&&LocalWater>.5){
  vec2 xy=P.xy-vec2(-102.5914,13.9624);
  float theta=atan(xy.y,xy.x)+.176+tau*.25/12.;
  float sector=round(theta*12./tau);
  float phi=sector*tau/12.-.176-tau*.25/12.;
  float a=hash(vec2(sector,3.));
  vec2 hit=vec2(cos(phi),sin(phi))*(4.30+a*.244);
  vec2 vec=xy-hit;
  float d=length(vec);
  float zeta=sin(d*27.+sector)*.43+cos(46.*d-.132*sector)*.29;
  vec2 wave=vec/max(d,.001)*zeta*.084*exp(-d*1.57);
  wave+=vec2(noise1(P.xy*9.3)-.5,noise1(P.xy*8.9+1.53)-.5)*.066;
  wave+=vec2(cos(xy.y*8.1+sin(xy.x*6.14)),sin(xy.x*5.9+.65*cos(xy.y*17.1)))*.0094;
  vec3 wn=normalize(vec3(wave,1.));
  float inc=clamp(-dot(wn,ray),.01,1.);
  float fresnel=.024+.976*pow(1.-inc,5.);
  vec3 dref=reflect(ray,wn);
  vec2 drift=vec2(dot(Right,vec3(wave,0.)),dot(Up,vec3(wave,0.)));
  vec2 uv=clamp(gl_FragCoord.xy*ImageStep+drift*.31,.0001,.9999);
  vec3 stroke=texture(Lapping,uv).rgb;
  if(dot(stroke,stroke)<.0002)stroke=film(skyColor(dref));
  float fire=pow(max(dot(dref,Sun),0.),1960.)*visibility;
  vec3 basin=film(fogMix(c*vec3(.95,.81,.774)+vec3(.012,.034,.034)*occ,dist));
  basin=mix(basin,stroke*(.84+.16*occ),.137+fresnel*.831);
  color=vec4(basin+Key*fire*.46,.33);
  return;
 }
 if((m==67||m==68)&&full&&distance(P.xy,vec2(-102.59,13.96))<6.7){
  // Reserve the alpha value 201 for the refraction composite in the final pass.
  float rim=pow(1.-max(0.,dot(n,-ray)),2.1);
  float flash=pow(max(0.,dot(reflect(ray,n),Sun)),69.);
  vec3 silver=min(skyColor(reflect(ray,n)),vec3(1.8))*mix(.265,1.5,rim);
  c=.38*c+.47*silver+flash*Key*.739*visibility;
  color=vec4(film(fogMix(c,dist)),201./255.);
  return;
 }
 color=vec4(film(fogMix(c,dist)),clamp(visibility*.51+emit,0.,1.));
}

`;
const postFrag=camGL+sunGL+commonGL+`
in vec2 vUV;
uniform highp sampler2D SceneBuffer,Depth,Reflected,RefDepth,Heights;
uniform float SeaMirror;
uniform vec2 Pixel;
uniform float Simple;
out vec4 color;
float shore(vec2 pt){
 vec2 p=((pt-vec2(-3160.,-880.))*(2047./4096.)+.5)/2048.;
 if(any(lessThan(p,vec2(0.)))||any(greaterThan(p,vec2(1.))))return -50.;
 return texture(Heights,p).r*255.-36.;
}
float ao(vec2 uv,vec3 p,float d){
 vec3 n=normalize(cross(dFdx(p),dFdy(p)));
 n=dot(n,-p)<0.?-n:n;
 float radius=clamp(.01279*d,.537,17.);
 float scale=clamp(radius/max(.1,d)/(2.*Fr.y),.003,.097);
 float k=hash(gl_FragCoord.xy)*tau;
 vec2 v=vec2(cos(k),sin(k));float sum=0.;
 for(int i=0;i<21;++i){
  v=mat2(-.73737,.67549,-.67549,-.73737)*v;
  vec2 a=uv+v*scale*(.055+.0446*float(i))*vec2(Fr.y/Fr.x,1.);
  float z=rangeTo(texture(Depth,a).x);
  vec3 u=direction(a)*z-p;
  float side=length(u);
  float h=clamp(dot(n,u)/max(.0001,side)-.092,0.,1.);
  sum+=h*(1.-smoothstep(.2*radius,1.51*radius,side));
 }
 return clamp(sum*.090,0.,.46);
}
uniform sampler2D Swell,Tracks;
precision highp sampler2DShadow;
uniform sampler2DShadow SunWide;
vec3 water(vec3 d,float t,float depth){
 vec3 p=Eye+d*t;
 float dist=length(d)*t;vec3 v=normalize(d);
 // Screen footprint in meters. The coarser lobes survive the shallow angle
 // of grazing views while distant ripples are integrated over their pixel.
 float px=max(.013,2.*Fr.y*Pixel.y*dist)*mix(2.12,1.22,smoothstep(.0,.91,-v.z));
 float mip=clamp(log2(max(.99,px*5.94)),0.,8.);
 float m=1.-smoothstep(131.,3210.,dist);
 vec2 a=p.xy*(1./92.16);
 mat2 r=mat2(.894427,.447214,-.447214,.894427);
 vec3 b0=textureLod(Swell,a,mip).rgb;
 vec3 b1=textureLod(Swell,r*a*.421+.157,max(0.,mip-1.194)).rgb;
 vec2 b2=textureLod(Swell,vec2(a.y,-a.x)*2.36+.207,min(8.,mip+1.173)).rg;
 vec2 grad=(b0.xy+transpose(r)*(b1.xy-.50196)*.591+vec2(-b2.y+.50196,b2.x-.50196)*.414-.50196)*.22135;
 float flicker=noise1(p.xy*vec2(1.662,3.274)+.4);
 vec2 tuv=(p.xy+vec2(1699.,675.))*vec2(2.47/6656.,2.47/3840.);
 tuv.y=1.-tuv.y;
 vec2 wake=vec2(0.);
 if(all(greaterThan(tuv,vec2(.001)))&&all(lessThan(tuv,vec2(.999)))){
  float wl=max(.0,mip-2.6);
  wake=textureLod(Tracks,tuv,wl).rg;
  grad+=vec2(.061,.12)*(flicker-.5)*wake.g;
 }
 vec2 q=-grad*(.459+.422*m);
 vec3 normal=normalize(vec3(q,1.));
 vec3 bounce=reflect(v,normal);
 vec3 sky=skyColor(bounce);
 // Project the perturbation onto the camera's axes for the reflection buffer.
 vec3 delta=reflect(v,vec3(0.,0.,1.))-bounce;
 vec2 warp=vec2(dot(Right,delta),dot(Up,delta))*(.196/sqrt(max(.142,Fr.y*1.86)));
 vec3 ls=inLight(p,Wide);
 float sun=1.;
 if(max(abs(ls.x),abs(ls.y))<.983)sun=texture(SunWide,ls*.5+.5-vec3(0.,0.,.000059));
 float h=max(0.,dot(Sun,bounce));
 float glint=(pow(h,681.)*1.16+pow(h,73.)*.062)*sun;
 float coastal=1.-smoothstep(.0,10.34,max(.0,-shore(p.xy)));
 float close=1.-smoothstep(.0,5.55,max(.0,depth-t));
 float f=.032+.968*pow(1.-clamp(dot(-v,normal),0.,1.),4.72);
 float crest=clamp((max(coastal,close)-.607)*1.23+(b0.z-.48)*.41,0.,1.);
 float line=clamp((.173+1.19*flicker)*wake.r,0.,1.);
 float foam=clamp(crest*(.206+.725*flicker)+line,0.,1.);
 vec3 bottom=mix(vec3(.032,.088,.121),vec3(.077,.265,.245),coastal);
 vec3 base=bottom*(.249*Key*sun+Ambient*1.184);
 base*=.75+.45*clouds(p.xy*.018+vec2(.45,.05))+.124*(b1.z-.5);
 base+=glint*Key;
 base=mix(base,vec3(.413,.515,.517)*(.436*Key*sun+Ambient*.829),foam);
 vec3 env=film(sky*vec3(.834,.906,.96)),below=film(fogMix(base,dist*.394));
 vec2 suv=vUV+warp*(.69+.26*m);
 if(SeaMirror>.5&&all(greaterThan(suv,vec2(0.)))&&all(lessThan(suv,vec2(1.)))){

  vec2 blur=vec2(.00057,.0016)+vec2(.00102,.00372)*m;
  // A soft angular footprint rather than a binary reflection mask on the horizon.
  vec3 reflected=vec3(0.);float alpha=0.;
  for(int i=-3;i<=3;i++){
   float fi=float(i),w=4.-abs(fi);
   vec2 uv2=suv+blur*vec2(fi*.415,fi*.827);
   float dp=texture(RefDepth,uv2).x;
   float k=w*float(dp<.9999997)*smoothstep(.61,.943,rangeTo(dp)/max(.01,t));
   reflected+=texture(Reflected,uv2).rgb*k;alpha+=k;
  }
  env=mix(env,reflected/max(.00001,alpha),alpha*(.899/16.));
 }
 vec3 rgb=mix(below,env,min(.895,.782*f+.054)*(1.-foam*.868));
 rgb=mix(rgb,film(Haze),smoothstep(3774.,18364.,dist));
 return rgb;
}
void main(){
 vec3 d=direction(vUV);
 float depth=texture(Depth,vUV).x;
 float z=rangeTo(depth);
 vec4 base=texture(SceneBuffer,vUV);vec3 rgb=base.rgb;
 bool sea=d.z<-.0002&&Eye.z>.0;
 float t=sea?(-Eye.z/d.z):1.e7;
 if(z>t&&t<24790.)rgb=water(d,t,z);
 else if(depth>=.99999995)rgb=film(skyColor(normalize(d)));
 else if(Simple<.5){
  // Only the jets and the spindrift carry this alpha in the fountain court.
  if(abs(base.a-201./255.)<.00199&&z<140.&&distance(Eye.xy+d.xy*z,vec2(-102.59,13.96))<6.7){
   float a=hash(gl_FragCoord.xy);
   float b=hash(gl_FragCoord.yx*.71+.026);
   float rad=clamp(.064/(max(z,1.)*Fr.y),Pixel.y*2.,.028);
   float phi=(a+b*.693)*6.283185;
   vec2 q=vec2(cos(phi),sin(phi))*(.5+a)*rad*vec2(Fr.y/Fr.x,1.);
   vec4 left=texture(SceneBuffer,vUV+q),right=texture(SceneBuffer,vUV-q);
   vec3 plate=(left.rgb+right.rgb)*.5;
   if(texture(Depth,vUV+q).r>.9999995)plate+=.35*film(skyColor(normalize(d)));
   rgb=mix(rgb,plate*vec3(.89,.997,1.016),.43+.224*b);
  }
  float oc=ao(vUV,d*z,z);
  rgb*=1.-oc*(.863-.557*base.a);
  if(Mood.y>.01){
   vec3 light=vec3(0.);
   vec2 v=vec2(.984,.192);
   for(int i=0;i<24;i++){
    v=mat2(-.73737,.67549,-.67549,-.73737)*v;
    vec2 a=vUV+v*(.6+.6*float(i))*Pixel;
    vec4 l=texture(SceneBuffer,a);
    light+=max(vec3(.0),l.rgb-vec3(.201,.127,.053))*smoothstep(.573,.99,l.a)*(1.-float(i)*.0356);
   }
   rgb+=light*.036*vec3(1.344,1.052,1.);
  }
 }
 vec2 k=vUV*(1.-vUV.yx);
 float edge=clamp(1.-pow(length((vUV-.5)*vec2(1.13,.846)),2.)*.198,.84,1.);
 float grain=(hash(gl_FragCoord.xy)-.5)*.0063;
 color=vec4(rgb*edge+grain,1.);
}
`;
const panoFrag=`
in vec2 vUV;
uniform sampler2D Image;
uniform vec2 Fr;
uniform vec3 Right,Fwd,Up;
out vec4 color;
void main(){
 vec2 uv=(vUV*2.-1.)*Fr;
 vec3 v=normalize(Fwd+uv.x*Right+uv.y*Up);
 float x=atan(v.x,v.y)/6.28318530718+.5;
 float y=.5-asin(clamp(v.z,-1.,1.))/3.14159265359;
 vec2 coords=vec2(x,y);
 vec2 gx=dFdx(coords),gy=dFdy(coords);
 gx.x-=round(gx.x);gy.x-=round(gy.x);
 color=vec4(textureGrad(Image,coords,gx,gy).rgb,1.);
}
`;
const movingFrag=sunGL+commonGL+`
precision highp sampler2DShadow;
precision highp sampler2DArray;
in vec3 P;
flat in int m;
flat in float identity;
uniform sampler2D Palette;
uniform sampler2DShadow SunWide,SunClose,SunMiddle;
uniform float NearStreet,ReuseShadows,RoadCut;
uniform vec4 Middle;
in vec4 Metric;
uniform sampler2DArray Surface;
uniform highp sampler2D Elevations;
uniform vec3 Eye;
out vec4 color;
void main(){
 vec3 n=normalize(cross(dFdx(P),dFdy(P)));
 vec4 pal=texelFetch(Palette,ivec2(m,0),0);
 int kind=int(pal.w*255.+.5);
 vec3 alb=pal.rgb*pal.rgb;
 vec3 sc=inLight(P+n*.516,Wide);
 float vis=max(abs(sc.x),abs(sc.y))>.99?1.:texture(SunWide,sc*.5+.5-vec3(0.,0.,.000047));
 if(ReuseShadows>.5){
  vec3 c=inLight(P+n*.087,Middle);
  float edge=max(abs(c.x),abs(c.y));
  if(edge<.99)vis=mix(texture(SunMiddle,c*.5+.5-vec3(0.,0.,.0000047)),vis,smoothstep(.78,.99,edge));
  c=inLight(P+n*.022,Close);
  edge=max(abs(c.x),abs(c.y));
  if(edge<.99)vis=mix(texture(SunClose,c*.5+.5-vec3(0.,0.,.0000016)),vis,smoothstep(.78,.99,edge));
 }
 float d=distance(Eye,P);
 // Keep the local faceted road at its actual elevation. The broad
 // distant mesh is only a few triangles per block and obscures footsteps.
 if(RoadCut>.5&&d<84.&&(m==3||m==54||m==55))discard;
 vec2 st=abs(n.z)>.648?P.xy:abs(n.x)>abs(n.y)?P.yz:P.xz;
 if(kind==1){
  float j=noise1(P.xy*.816+P.z);
  alb*=.563+.9*j;n=normalize(n*.676+vec3(j-.5,0.,.76));
 }else if(kind==2){
  alb=mix(vec3(.043,.063,.025),vec3(.151,.146,.066),noise1(P.xy*.0138));
 }else if((kind>=3&&kind<=6)||kind==8||kind==9){
  int layer=kind==9?9:kind==3?3:kind==6?5:kind==5?(m==11?8:0):kind==4?6:(m==61||m==62||m==70||m==71)?2:1;
  float size=layer==3||layer==6?7.39:layer==0?3.43:layer==5?3.27:5.18;
  float mid=layer==0?.232:layer==2?.412:layer==5?.415:layer==6?.357:.48;
  if(NearStreet>.5){
   if(m==54||m==57){layer=17;size=m==54?6.:4.;mid=.441;}
   if(m==4||m==105){layer=16;size=m==4?6.4:5.884;mid=.42;}
   if(m==61||m==25||m==86){layer=13;size=m==25?6.7:m==61?6.:5.86;mid=.491;}
   if(m==84||m==65){layer=15;size=m==84?4.67:2.32;mid=.624;}
   if(m==78||m==92||m==93){layer=14;size=m==78?5.09:m==92?5.21:4.68;mid=.488;}
  }
  float v=dot(texture(Surface,vec3(st/size+vec2(identity,.439*identity),float(layer))).rgb,vec3(.271,.631,.098));
  alb*=mix(clamp(v/mid,.3,1.63),1.,smoothstep(423.,1800.,d));
  if(kind==5&&m!=11)alb*=vec3(.686,.761,.831);
  if(kind==3)alb*=.743+.417*noise1(P.xy*.285);
  if(kind==9&&identity>.001&&abs(n.z)<.07&&(NearStreet<.5||d>54.)){
   vec2 a=abs(fract(st*vec2(.301,.315)+identity)-.5);
   if(a.x<.15&&a.y<.214)alb*=.09;
  }
 }
 vec2 at=(P.xy+n.xy*1.712-vec2(-740.,487.))*(1./2368.)+.5;
 float o=1.;
 if(all(greaterThan(at,vec2(0.)))&&all(lessThan(at,vec2(1.)))){
  float z=(.5-textureLod(Elevations,at,0.).r)*9700.;
  o-=smoothstep(1.6,12.6,z-P.z)*.392;
 }
 float ndl=max(0.,dot(n,Sun));
 float crevice=smoothstep(.17,1.,Metric.w);
 o*=1.-.59*crevice;
 alb*=1.-.17*crevice;
 vec3 c=alb*(Key*(ndl*vis*.924)+Ambient*(.987+.256*n.z)*o)*(.886+.217*identity);
 if(kind==13)c+=Mood.y*vec3(1.,.34,.098);
 color=vec4(film(fogMix(c,d)),1.);
}`;
