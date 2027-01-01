'use strict';
const el=id=>document.getElementById(id);
const slides=[
 ['art/dusk.webp','Blackwater Bay','The Red Keep above Blackwater Bay at sunset'],
 ['media/view-Raven-4b20696607a4.webp','Aegon’s High Hill','The Red Keep at first light'],
 ['media/view-Bells-c7cac0d0994e.webp','The Great Sept','Seven towers around the Great Sept'],
 ['media/view-Midnight-60320a16d051.webp','The sleeping city','The city lights across the bay']
];
const loop=el('loop'),screenDialog=el('screen'),movie=el('movie');
const ambience=new Audio();
ambience.loop=true;
ambience.volume=.38;
let selected=0,paused=false,visible=true,sound=false;
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
const small=matchMedia('(max-width:600px)');
const manual=reduced.matches||navigator.connection?.saveData||small.matches||
 ['slow-2g','2g','3g'].includes(navigator.connection?.effectiveType);
paused=manual;
function sync(){
 const active=!screenDialog.open&&visible&&!document.hidden;
 el('motion').hidden=selected!==0;
 const playing=active&&!paused&&!selected;
 if(playing){
  if(!loop.src)loop.src='harbor.mp4';
  loop.play().catch(err=>{if(err.name!=='AbortError'){paused=true;sync()}});
 }else loop.pause();
 el('motion').textContent=paused?'▷':'Ⅱ';
 el('motion').setAttribute('aria-label',paused?'Play background film':'Pause background film');
 if(active&&sound){
  if(!ambience.src)ambience.src='sound/quay.m4a';
  ambience.play().catch(err=>{if(err.name!=='AbortError'){sound=false;sync()}});
 }else ambience.pause();
 el('sound').setAttribute('aria-pressed',sound);
 el('sound').querySelector('span').textContent=sound?'Sound on':'Sound off';
 el('sound').setAttribute('aria-label',sound?'Mute harbor':'Play harbor sound');
}
loop.onplaying=()=>{if(!selected)loop.style.opacity=1};
loop.onended=()=>{
 paused=true;sync();
 el('motion').textContent='↻';
 el('motion').setAttribute('aria-label','Replay sunset');
};
loop.onerror=()=>{loop.style.opacity=0;el('motion').disabled=true};
el('motion').onclick=()=>{paused=!paused;sync()};
el('sound').onclick=()=>{sound=!sound;sync()};
function rotate(step){
 selected=(selected+step+slides.length)%slides.length;
 const [src,label,alt]=slides[selected];
 loop.style.opacity=0;
 Object.assign(el('plate'),{src,alt});
 el('sceneName').textContent=label;
 el('count').textContent='0'+(selected+1)+' / 04';
 sync();
}
el('prev').onclick=()=>rotate(-1);
el('next').onclick=()=>rotate(1);
new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;sync()}).observe(el('top'));
document.addEventListener('visibilitychange',sync);
reduced.onchange=()=>{if(reduced.matches){paused=true;sync()}};
function toggleMenu(open){
 el('nav').classList.toggle('open',open);
 el('menu').setAttribute('aria-expanded',open);
 el('menu').textContent=open?'Close':'Menu';
}
el('menu').onclick=()=>toggleMenu(!el('nav').classList.contains('open'));
el('nav').onclick=()=>toggleMenu(false);
document.addEventListener('keydown',e=>{if(e.key==='Escape')toggleMenu(false)});
function showFilm(){
 if(!screenDialog.open)screenDialog.showModal();
 sync();
 movie.play().catch(()=>{/* Native controls remain available if autoplay is blocked. */});
}
el('watch').onclick=showFilm;
el('closeFilm').onclick=()=>{movie.pause();screenDialog.close()};
screenDialog.onclose=()=>{
 movie.pause();
 if(location.hash==='#film')history.replaceState(null,'',location.pathname+location.search);
 sync();
};
function route(){
 if(location.hash==='#film')showFilm();
 else if(screenDialog.open)screenDialog.close();
}
window.addEventListener('hashchange',route);
route();
el('reveal').oninput=e=>e.target.parentElement.style.setProperty('--x',e.target.value+'%');
for(const button of document.querySelectorAll('[data-layer]')){
 button.onclick=()=>{
  const key=button.dataset.layer;
  for(const b of document.querySelectorAll('[data-layer]'))b.setAttribute('aria-pressed',b===button);
  el('layer').src='art/'+key+'.webp';
  el('layer').alt=button.textContent+' view of the waterfront';
  el('inspect').href='atlas.html?mode=model&studio=layers&layer='+key;
 };
}
