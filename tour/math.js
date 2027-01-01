"use strict";
const $=id=>document.getElementById(id), pi=Math.PI, rad=pi/180, deg=180/pi;
function add(a,b){return [a[0]+b[0],a[1]+b[1],a[2]+b[2]]}
function sub(a,b){return [a[0]-b[0],a[1]-b[1],a[2]-b[2]]}
function mul(a,s){return [a[0]*s,a[1]*s,a[2]*s]}
function dot(a,b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]}
function cross(a,b){return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]}
function len(a){return Math.sqrt(dot(a,a))}
function unit(a){return mul(a,1/(len(a)||1))}
function clamp(x,a,b){return Math.max(a,Math.min(b,x))}
function basis(yaw,pitch){
 const a=yaw*rad,p=pitch*rad,f=[Math.sin(a)*Math.cos(p),Math.cos(a)*Math.cos(p),Math.sin(p)],r=[Math.cos(a),-Math.sin(a),0];
 return {f,r,u:cross(r,f)};
}
function logicalUV(x,y,rect){return [(x-rect.left)/rect.width,(y-rect.top)/rect.height]}
function source64(key){
 const tag=$('bin-'+key);
 if(!tag)throw Error('Missing resource '+key);
 return tag.textContent.trim();
}
function bytesFrom(key){
 const txt=source64(key);
 if(Uint8Array.fromBase64)return Uint8Array.fromBase64(txt);
 const s=atob(txt),buf=new Uint8Array(s.length);
 for(let i=0;i<s.length;i++)buf[i]=s.charCodeAt(i);
 return buf;
}
function mediaURL(key,type='image/webp'){
 const external=$('bin-'+key).dataset.url;
 if(external)return external;
 if(type==='image/svg+xml'||key.startsWith('thumb-'))return 'data:'+type+';base64,'+source64(key);
 return URL.createObjectURL(new Blob([bytesFrom(key)],{type}));
}
async function decompress(key){
 const external=$('bin-'+key).dataset.url;
 const response=external?await fetch(external):new Response(bytesFrom(key));
 if(!response.ok)throw Error('Could not load the city. Please refresh and try again.');
 if(!window.DecompressionStream)throw Error('This browser cannot unpack the city mesh. Open the viewer in a recent desktop browser.');
 return new Response(response.body.pipeThrough(new DecompressionStream('deflate'))).arrayBuffer();
}
async function loadBitmap(key){
 const url=mediaURL(key);
 try{
  const im=new Image();im.src=url;
  await im.decode();return im;
 }finally{URL.revokeObjectURL(url)}
}
function makeContext(canvas){
 const gl=canvas.getContext('webgl2',{alpha:false,antialias:false,stencil:false,depth:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
 if(!gl)throw Error('WebGL 2 is unavailable here. Open the viewer in a desktop browser with graphics acceleration enabled.');
 return gl;
}
function compile(gl,vert,frag){
 const p=gl.createProgram();
 for(const [src,kind] of [[vert,gl.VERTEX_SHADER],[frag,gl.FRAGMENT_SHADER]]){
  const s=gl.createShader(kind);gl.shaderSource(s,'#version 300 es\nprecision highp float;\nprecision highp int;\n'+src);gl.compileShader(s);
  if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error('Shader error '+gl.getShaderInfoLog(s));
  gl.attachShader(p,s);gl.deleteShader(s);
 }
 gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error('Link error '+gl.getProgramInfoLog(p));
 const loc={};const l=k=>loc[k]===undefined?(loc[k]=gl.getUniformLocation(p,k)):loc[k];
 const state={
  p,use(){gl.useProgram(p)},
  set(k,x){const q=l(k);if(q===null)return;if(typeof x=='number')gl.uniform1f(q,x);else if(x.length===2)gl.uniform2fv(q,x);else if(x.length===3)gl.uniform3fv(q,x);else gl.uniform4fv(q,x)},
  all(table){for(const k in table)this.set(k,table[k])},
  int(k,x){gl.uniform1i(l(k),x)},
  tex(k,i,img,target=gl.TEXTURE_2D){const q=l(k);if(q===null)return;gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(target,img);gl.uniform1i(q,i)}
 };
 return state;
}
function texture2d(gl,image,wrap=false,mipmap=true){
 const t=gl.createTexture(),T=gl.TEXTURE_2D;gl.bindTexture(T,t);
 gl.texImage2D(T,0,gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,image);
 gl.texParameteri(T,gl.TEXTURE_MIN_FILTER,mipmap?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);gl.texParameteri(T,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
 gl.texParameteri(T,gl.TEXTURE_WRAP_S,gl.REPEAT);gl.texParameteri(T,gl.TEXTURE_WRAP_T,wrap?gl.REPEAT:gl.CLAMP_TO_EDGE);
 if(mipmap)gl.generateMipmap(T);return t;
}
const quadVtx=`out vec2 vUV;
void main(){
 vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
 vUV=p;gl_Position=vec4(p*2.-1.,0.,1.);
}`;
function canvasSize(canvas,cap,ratio){
 const r=canvas.getBoundingClientRect(),a=Math.min(ratio,Math.max(.2,Math.sqrt(cap/Math.max(1,r.width*r.height))));
 const w=Math.max(1,Math.round(r.width*a)),h=Math.max(1,Math.round(r.height*a));
 return {w,h};
}
function uploadCanvas(canvas,cap=4.2e6,ratio=1.7){
 const {w,h}=canvasSize(canvas,cap,ratio);
 if(canvas.width!==w)canvas.width=w;if(canvas.height!==h)canvas.height=h;
 return {w,h};
}
function projectPt(v,fr,aspect,tanHalf){
 const d=dot(v,fr.f);if(d<.0001)return null;
 return [.5+.5*dot(v,fr.r)/(d*tanHalf*aspect),.5-.5*dot(v,fr.u)/(d*tanHalf)];
}
