/* Floquinho v3 — mascote vetorial (SVG animado + desenho em canvas) */
(()=>{'use strict';
const R=window.RoyalNoel;if(!R)return;
const OUT='#c5d3ea';
/* partes: [id, path, fill, stroke, strokeWidth] — viewBox 0 0 120 124 */
const PARTS=[
 ['shadow','M28 116a32 5 0 1 0 64 0a32 5 0 1 0 -64 0Z','rgba(40,30,70,.16)'],
 ['armL','M26 76 Q10 74 6 62','none','#fff',7,OUT],
 ['body','M22 78a38 36 0 1 0 76 0a38 36 0 1 0 -76 0Z','#fff',OUT,2.6],
 ['shade','M27 92 Q60 120 93 92 Q92 110 60 114 Q29 110 27 92Z','#e4edf9'],
 ['feet','M32 112a11 6 0 1 0 22 0a11 6 0 1 0 -22 0ZM66 112a11 6 0 1 0 22 0a11 6 0 1 0 -22 0Z','#c8344b'],
 ['scarf','M29 88 Q60 104 91 88 L89 77 Q60 92 31 77Z','#2f7a59'],
 ['scarf2','M42 90 L50 94 L52 83 L44 80Z M70 94 L78 90 L76 80 L68 83Z','#e0435a'],
 ['tail','M76 94 L82 114 L93 110 L86 92Z','#e0435a'],
 ['tail2','M79 104 L89 101 L90 106 L81 109Z','#fff'],
 ['cheekL','M30 78a7 4 0 1 0 14 0a7 4 0 1 0 -14 0Z','#ff9fb0',null,0,null,.65],
 ['cheekR','M76 78a7 4 0 1 0 14 0a7 4 0 1 0 -14 0Z','#ff9fb0',null,0,null,.65],
 ['eyeL','M42.6 66a4.4 5 0 1 0 8.8 0a4.4 5 0 1 0 -8.8 0Z','#2a1620'],
 ['eyeR','M68.6 66a4.4 5 0 1 0 8.8 0a4.4 5 0 1 0 -8.8 0Z','#2a1620'],
 ['glintL','M45 64.2a1.5 1.7 0 1 0 3 0a1.5 1.7 0 1 0 -3 0Z','#fff'],
 ['glintR','M71 64.2a1.5 1.7 0 1 0 3 0a1.5 1.7 0 1 0 -3 0Z','#fff'],
 ['nose','M57 72 L69 74 L57 76.5Z','#f08a24'],
 ['smile','M50 79 Q60 88 70 79','none','#2a1620',2.8],
 ['hat','M30 46 C30 22 50 8 78 11 C92 13 96 32 91 46Z','#e0435a'],
 ['hatShade','M70 12 C90 14 96 32 91 46 L80 46 C86 32 82 18 70 12Z','#c8344b'],
 ['brim','M23 44 Q60 36 97 44 Q99 54 94 55 Q60 50 26 55 Q21 54 23 44Z','#fff',OUT,2.4],
 ['pom','M80 12a8 8 0 1 0 16 0a8 8 0 1 0 -16 0Z','#fff',OUT,2.4],
 ['armR','M94 76 Q108 72 112 58','none','#fff',7,OUT]
];
function pathAttr(p,anim){const [id,d,fill,stroke,sw,under,op]=p;
  const base=`<path d="${d}" fill="${fill}"${stroke?` stroke="${stroke}" stroke-width="${sw||0}" stroke-linecap="round" stroke-linejoin="round"`:' stroke="none"'}${op?` opacity="${op}"`:''}/>`;
  const wrap=under?`<path d="${d}" fill="none" stroke="${under}" stroke-width="${sw+3.6}" stroke-linecap="round"/>`+base:base;
  return `<g class="fq-${id}">${wrap}</g>`}
function svg(label){
  return `<svg class="floq" viewBox="0 0 120 124" xmlns="http://www.w3.org/2000/svg" ${label?`role="img" aria-label="${label}"`:'aria-hidden="true"'}><g class="fq-all">${PARTS.map(p=>pathAttr(p)).join('')}</g></svg>`}
// canvas
const cache=PARTS.map(p=>({p,path:new Path2D(p[1])}));
function draw(c,x,y,w,o={}){
  const s=w/120;c.save();c.translate(x,y);c.scale(s,s);
  for(const {p,path} of cache){const [id,,fill,stroke,sw,under,op]=p;if(o.blink&&(id==='eyeL'||id==='eyeR')){c.save();c.translate(0,66);c.scale(1,.15);c.translate(0,-66)}
    c.globalAlpha=op||1;
    if(under){c.strokeStyle=under;c.lineWidth=sw+3.6;c.lineCap='round';c.stroke(path)}
    if(fill&&fill!=='none'){c.fillStyle=fill;c.fill(path)}
    if(stroke){c.strokeStyle=stroke;c.lineWidth=sw||1;c.lineCap='round';c.lineJoin='round';c.stroke(path)}
    if(o.blink&&(id==='eyeL'||id==='eyeR'))c.restore()}
  c.globalAlpha=1;c.restore()}
function mount(){document.querySelectorAll('[data-floq]').forEach(e=>{if(e.firstChild)return;e.innerHTML=svg(e.dataset.floq==='label'?'Floquinho, o boneco de neve da Família Royal':'')})}
R.floq={svg,draw,mount,H:124/120};
mount();
})();
