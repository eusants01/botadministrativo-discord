/* Família Royal · Vila de Natal · camada v3 (JS)
   Tela de carregamento, menu flutuante com mega painéis, guirlanda, animações
   (GSAP + ScrollTrigger + canvas-confetti, todos autohospedados em /assets/noel/vendor).
   Se algum vendor não carregar, tudo continua funcionando só com CSS. */
(()=>{'use strict';
const R=window.RoyalNoel;
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const root=document.documentElement,body=document.body;
const reduce=matchMedia('(prefers-reduced-motion: reduce)');
const fine=matchMedia('(hover:hover) and (pointer:fine)');
const G=window.gsap||null,ST=window.ScrollTrigger||null;
try{if(G&&ST)G.registerPlugin(ST)}catch{}
const rnd=(seed=>()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296});
const BULBS=['#ffd86b','#ff6b81','#7fd1ff','#9bffb0','#ffa45c','#c9a0ff'];
let animReady=false;

/* =============================================================== Tela de carregamento */
const loader=$('#royal-loader');
function initLoader(){
  if(!loader){root.classList.remove('is-loading');body.classList.remove('is-loading');return}
  let seen=false;try{seen=sessionStorage.getItem('royal:loaded')==='1'}catch{}
  const rm=reduce.matches,MIN=rm?350:seen?1100:3000;
  // título letra a letra
  const title=$('#ld-title');
  if(title&&!rm){const txt='Família Royal';title.innerHTML=[...txt].map((ch,i)=>ch===' '?'<span class="ch sp" aria-hidden="true"></span>':`<span aria-hidden="true" class="ch${i>=8?' red':''}" style="animation-delay:${.25+i*.055}s">${ch}</span>`).join('')}
  // luzinhas
  const N=15,box=$('#ld-lights');
  if(box)box.innerHTML=Array.from({length:N},(_,i)=>`<i class="ld-bulb" style="--bc:${BULBS[i%BULBS.length]};animation-delay:${(i%5)*.25}s"></i>`).join('');
  const bulbs=$$('.ld-bulb',loader);
  // colinas de pinheiros
  const hills=$('#ld-hills');
  if(hills){const mk=(cls,col,seed,count,hmin,hmax,y)=>{const r=rnd(seed);let p='';for(let i=0;i<count;i++){const x=(i+.5)*(1600/count)+(r()-.5)*40,h=hmin+r()*(hmax-hmin),w=h*.5;for(let k=0;k<3;k++){const yy=y-h+k*h*.27,tw=w*(.5+.25*k);p+=`M${x} ${yy-h*.2}L${x+tw/2} ${yy+h*.2}L${x-tw/2} ${yy+h*.2}Z`}p+=`M${x-3} ${y}h6v-10h-6z`}return `<svg class="${cls}" viewBox="0 0 1600 300" preserveAspectRatio="none" aria-hidden="true"><path d="${p}" fill="${col}"/></svg>`};
    hills.innerHTML=mk('l1','#2a1f5c',3,22,70,130,255)+mk('l2','#1b1445',7,16,90,170,275)+`<svg class="l3" viewBox="0 0 1600 300" preserveAspectRatio="none" aria-hidden="true"><path d="M0 300V250Q200 225 420 248T860 240Q1100 226 1300 250T1600 238V300Z" fill="#ece8ff"/><path d="M0 300V272Q300 255 600 270T1200 265Q1450 258 1600 268V300Z" fill="#fff"/></svg>`}
  // neve
  const cv=$('#ld-snow'),ctx=cv?.getContext('2d');let flakes=[],raf=0,W=0,H=0;
  const size=()=>{if(!cv)return;const d=Math.min(devicePixelRatio||1,2);W=cv.width=innerWidth*d;H=cv.height=innerHeight*d;flakes=Array.from({length:rm?0:Math.round(innerWidth/14)},()=>({x:Math.random()*W,y:Math.random()*H,r:(.6+Math.random()*2.4)*d,v:(25+Math.random()*60)*d,s:Math.random()*6}))};
  size();addEventListener('resize',size);
  let last=performance.now();const tick=t=>{if(!ctx)return;const dt=Math.min(.05,(t-last)/1000);last=t;ctx.clearRect(0,0,W,H);ctx.fillStyle='rgba(255,255,255,.85)';for(const f of flakes){f.y+=f.v*dt;f.x+=Math.sin(t/900+f.s)*14*dt;if(f.y>H+6){f.y=-6;f.x=Math.random()*W}ctx.beginPath();ctx.arc(f.x,f.y,f.r,0,6.3);ctx.fill()}raf=requestAnimationFrame(tick)};
  if(!rm)raf=requestAnimationFrame(tick);
  // progresso
  const tips=['Acendendo as luzinhas…','Embrulhando os presentes…','Chamando o Floquinho…','Esquentando o chocolate quente…','Pendurando as meias na lareira…','Quase pronto, pode entrar!'];
  const pctEl=$('#ld-pct'),tipEl=$('#ld-tip');
  let shown=0,cap=40,ready={dom:document.readyState!=='loading',fonts:false,load:document.readyState==='complete'},start=performance.now(),finished=false,tipI=0;
  document.addEventListener('DOMContentLoaded',()=>ready.dom=true);
  addEventListener('load',()=>ready.load=true);
  (document.fonts?.ready||Promise.resolve()).then(()=>ready.fonts=true,()=>ready.fonts=true);
  const tipT=setInterval(()=>{if(finished)return;tipI=Math.min(tipI+1,tips.length-2);tipEl.textContent=tips[tipI]},760);
  const step=()=>{
    if(finished)return;
    const el=performance.now()-start;
    cap=ready.load&&ready.fonts?100:ready.fonts?88:ready.dom?66:40;
    const timeP=Math.min(100,el/MIN*100);
    const target=Math.min(cap,timeP);
    shown+=(target-shown)*.12;
    if(target-shown<.4)shown=target;
    const p=Math.round(shown);pctEl.textContent=p;
    bulbs.forEach((b,i)=>b.classList.toggle('on',p>=(i+1)/bulbs.length*100-4));
    if(shown>=99.5&&el>=MIN)return finish();
    requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
  function finish(){
    if(finished)return;finished=true;clearInterval(tipT);
    pctEl.textContent='100';bulbs.forEach(b=>b.classList.add('on'));tipEl.textContent='Feliz Natal! Pode entrar.';
    try{sessionStorage.setItem('royal:loaded','1')}catch{}
    if(!rm){const ring=document.createElement('span');ring.className='ld-ring-burst';document.body.append(ring);setTimeout(()=>ring.remove(),1100);
      if(window.confetti)confetti({particleCount:90,spread:100,startVelocity:38,origin:{x:.5,y:.45},colors:['#ffd86b','#ff6b81','#ffffff','#7fd1ff','#9bffb0'],zIndex:1002})}
    loader.classList.add('exit');
    const done=()=>{cancelAnimationFrame(raf);removeEventListener('resize',size);loader.classList.add('gone');root.classList.remove('is-loading');body.classList.remove('is-loading')};
    if(rm){done();return}
    let introDone=false;const once=()=>{if(!introDone){introDone=true;introSite()}};
    setTimeout(()=>{root.classList.remove('is-loading');body.classList.remove('is-loading')},600);
    setTimeout(once,1000);
    if(G)G.to(loader,{clipPath:'circle(0% at 50% 45%)',duration:1,ease:'power3.inOut',delay:.55,onComplete:done});
    else{loader.style.transition='clip-path 1s cubic-bezier(.6,0,.2,1) .55s';requestAnimationFrame(()=>loader.style.clipPath='circle(0% at 50% 45%)');setTimeout(done,1700)}
  }
  $('#ld-skip')?.addEventListener('click',()=>{ready.load=ready.fonts=true;shown=100;start-=MIN;});
  setTimeout(()=>{if(!finished){ready.load=ready.fonts=true;start-=MIN}},8000);
  setTimeout(()=>{if(!loader.classList.contains('gone')){loader.classList.add('gone');root.classList.remove('is-loading');body.classList.remove('is-loading')}},14000);
}

/* =============================================================== Guirlanda */
function buildGarland(){
  const g=$('#garland');if(!g)return;const w=Math.max(320,innerWidth),swag=innerWidth<900?110:170,n=Math.ceil(w/swag),sw=w/n,sag=innerWidth<900?20:28;
  let path=`M0 2`,bulbs='',k=0;
  for(let i=0;i<n;i++){const x0=i*sw,x1=(i+1)*sw,mx=(x0+x1)/2;path+=`Q${mx} ${2+sag*2} ${x1} 2`;
    const per=Math.max(3,Math.round(sw/46));for(let j=1;j<=per;j++){const t=j/(per+1),x=(1-t)*(1-t)*x0+2*(1-t)*t*mx+t*t*x1,y=(1-t)*(1-t)*2+2*(1-t)*t*(2+sag*2)+t*t*2,c=BULBS[k%BULBS.length];bulbs+=`<g class="bulb" style="color:${c};animation-delay:${(k%7)*.37}s" transform="translate(${x.toFixed(1)} ${y.toFixed(1)})"><rect x="-2" y="-1" width="4" height="5" rx="1" fill="#233"/><ellipse cx="0" cy="9" rx="4.2" ry="6.4" fill="currentColor"/><ellipse cx="-1.4" cy="7" rx="1.2" ry="1.8" fill="#fff" opacity=".6"/></g>`;k++}}
  g.innerHTML=`<svg viewBox="0 0 ${w} 78" preserveAspectRatio="none" aria-hidden="true"><path class="wire" d="${path}"/>${bulbs}</svg>`;
}

/* =============================================================== Menu */
const nav=$('#nav-links'),mega=$('#mega'),dockM=$('#mobile-dock');
function placeInd(el,ind,pad=0){if(!ind)return;if(!el||!el.offsetWidth){ind.classList.remove('on');return}ind.style.width=el.offsetWidth+'px';ind.style.transform=`translateX(${el.offsetLeft}px)`;ind.classList.add('on')}
function syncNav(){
  const cur=$('[aria-current=true]',nav);
  placeInd(cur,$('#nav-ind'));
  const tab=cur?.dataset.tab;
  $$('[data-tab]',dockM).forEach(b=>{const on=b.dataset.tab===tab||(b.dataset.mega==='all'&&(tab==='comunidade'||tab==='perfil'));b.toggleAttribute('aria-current',on);if(on)b.setAttribute('aria-current','true')});
  placeInd($('[aria-current=true]',dockM),$('#dock-ind'));
}
let scrim=null;
function closeMega(){if(!mega||mega.hidden)return;mega.hidden=true;mega.dataset.open='';scrim?.remove();scrim=null;$$('[data-mega]').forEach(b=>b.setAttribute('aria-expanded','false'))}
function openMega(key,btn){
  if(!mega)return;
  if(!mega.hidden&&mega.dataset.open===key)return closeMega();
  mega.dataset.open=key;
  if(mega.hidden){mega.hidden=false;scrim=document.createElement('div');scrim.className='mega-scrim';scrim.addEventListener('click',closeMega);mega.parentElement.insertBefore(scrim,mega)}
  else{mega.style.animation='none';void mega.offsetWidth;mega.style.animation=''}
  $$('[data-mega]').forEach(b=>b.setAttribute('aria-expanded',String(b.dataset.mega===key)));
  mega.scrollTop=0;
  // reanima os cartões
  $$('.mtile',mega).forEach(t=>{t.style.animation='none';void t.offsetWidth;t.style.animation=''});
}
function initNav(){
  document.addEventListener('click',e=>{
    const b=e.target.closest('[data-mega]');
    if(b){e.preventDefault();e.stopPropagation();openMega(b.dataset.mega,b);return}
    if(mega&&!mega.hidden){if(e.target.closest('.mtile')||!e.target.closest('#mega'))closeMega()}
  },true);
  document.addEventListener('keydown',e=>{if(e.key==='Escape')closeMega()});
  addEventListener('hashchange',closeMega);
  new MutationObserver(syncNav).observe(nav,{attributes:true,attributeFilter:['aria-current'],subtree:true});
  addEventListener('resize',()=>{syncNav();buildGarlandSoon()});
  (document.fonts?.ready||Promise.resolve()).then(syncNav);
  syncNav();setTimeout(syncNav,300);setTimeout(syncNav,1200);
  // barra de luz e estado rolado
  const line=$('#scroll-line'),head=$('#header');let tick=false;
  const upd=()=>{tick=false;const y=scrollY,max=document.documentElement.scrollHeight-innerHeight;head.classList.toggle('scrolled',y>10);if(line)line.style.transform=`scaleX(${max>0?Math.min(1,y/max):0})`};
  addEventListener('scroll',()=>{if(!tick){tick=true;requestAnimationFrame(upd)}},{passive:true});upd();
}
let gT=0;const buildGarlandSoon=()=>{clearTimeout(gT);gT=setTimeout(buildGarland,200)};

/* =============================================================== Animações */
const REVEAL='.page-head,.card-soft,.house,.quick-card,.band-card,.team-group,.cast-card,.polaroid,.mtile-none,.join-card,.lucky-split>*,.tv-layout,.home-live-inner,.history-layout>*,.ss-layout>*,.tree-layout>*,.countdown>div,.mail-preview,.mail-badges span';
let io=null;const seen=new WeakSet();
function revealEl(el,delay){if(!el.isConnected||el.classList.contains('rv-in'))return;el.style.setProperty('--d',(delay||0)+'s');el.classList.add('rv-in');setTimeout(()=>{el.removeAttribute('data-reveal');el.classList.remove('rv-in');el.style.removeProperty('--d')},delay*1000+1100)}
function scanReveal(){
  if(!animReady||reduce.matches)return;
  if(!io)io=new IntersectionObserver(es=>{const vis=es.filter(e=>e.isIntersecting).sort((a,b)=>a.boundingClientRect.top-b.boundingClientRect.top||a.boundingClientRect.left-b.boundingClientRect.left);vis.forEach((e,i)=>{io.unobserve(e.target);revealEl(e.target,Math.min(i,7)*.06)})},{rootMargin:'0px 0px -6% 0px',threshold:.05});
  $$(REVEAL).forEach(el=>{if(seen.has(el)||el.closest('[data-route-hidden]')||el.closest('#mega')||el.closest('.loader'))return;seen.add(el);el.setAttribute('data-reveal','');io.observe(el)});
}
let scanT=0;const scanSoon=()=>{clearTimeout(scanT);scanT=setTimeout(scanReveal,120)};
function introSite(){
  if(reduce.matches||!G){return}
  const q=s=>$$(s).filter(Boolean);
  const t=G.timeline({defaults:{ease:'power3.out'}});
  t.from('.hero .hello',{y:20,opacity:0,duration:.6})
   .from('.hero h1 span',{y:60,opacity:0,rotate:3,duration:.8,stagger:.12},'-=.35')
   .from('.hero .tag-pill',{y:18,opacity:0,duration:.5},'-=.45')
   .from('.hero .hero-sub',{y:18,opacity:0,duration:.6},'-=.35')
   .from('.hero .hero-cta .btn',{y:18,opacity:0,scale:.92,duration:.55,stagger:.1},'-=.4')
   .from('.hero .hero-stats > div',{y:16,opacity:0,duration:.5,stagger:.08},'-=.3')
   .from('.hero-frame',{scale:.82,opacity:0,rotate:-9,duration:1,ease:'back.out(1.5)'},0.15)
   .from('.hero .sticky',{scale:0,rotate:-30,opacity:0,duration:.7,stagger:.15,ease:'back.out(2)'},.7)
   .from('.hero .hero-badge',{x:-30,opacity:0,duration:.6},.8)
   .from('.hero .hw',{y:34,opacity:0,scale:.9,duration:.8,stagger:.12,ease:'back.out(1.4)'},.9)
   .from('.hero .hero-floq',{y:40,opacity:0,duration:.7},1.1)
   .from('.hero .twinkle',{scale:0,opacity:0,duration:.5,stagger:.1},1.1);
  t.eventCallback('onComplete',()=>{G.set('.hero .hw,.hero .hero-frame,.hero h1 span,.hero .sticky',{clearProps:'opacity,scale,y,x'})});
}
function initAnim(){
  if(reduce.matches){root.classList.add('reduce-motion');return}
  root.classList.add('anim');animReady=true;
  scanReveal();new MutationObserver(ms=>{if(ms.some(m=>[...m.addedNodes].some(n=>n.nodeType===1)))scanSoon()}).observe($('main')||body,{childList:true,subtree:true});
  R?.onRoute?.(()=>{scanSoon();if(ST)setTimeout(()=>ST.refresh(),250)});
  // segurança: nada fica escondido
  setTimeout(()=>$$('[data-reveal]:not(.rv-in)').forEach(el=>{const r=el.getBoundingClientRect();if(r.top<innerHeight&&r.bottom>0&&r.width)revealEl(el,0)}),5000);
  if(!G)return;
  // parallax leve ao rolar
  if(ST){try{G.to('.hero-blob',{yPercent:-18,ease:'none',scrollTrigger:{trigger:'.hero',start:'top top',end:'bottom top',scrub:.6}});G.to('.hero .twinkle',{y:-60,ease:'none',scrollTrigger:{trigger:'.hero',start:'top top',end:'bottom top',scrub:.8}})}catch{}}
  // inclinação 3D do quadro do hero e botões magnéticos
  if(fine.matches){
    const frame=$('.hero-frame'),vis=$('.hero-visual');
    if(frame&&vis){const rx=G.quickTo(frame,'rotationX',{duration:.6,ease:'power3.out'}),ry=G.quickTo(frame,'rotationY',{duration:.6,ease:'power3.out'});vis.addEventListener('pointermove',e=>{const b=vis.getBoundingClientRect(),x=(e.clientX-b.left)/b.width-.5,y=(e.clientY-b.top)/b.height-.5;G.set(frame,{transformPerspective:900});ry(x*10);rx(-y*8)});vis.addEventListener('pointerleave',()=>{ry(0);rx(0)})}
    $$('.btn-lg,.hw-play').forEach(b=>{b.classList.add('magnetic');b.addEventListener('pointermove',e=>{const r=b.getBoundingClientRect();G.to(b,{x:(e.clientX-r.left-r.width/2)*.18,y:(e.clientY-r.top-r.height/2)*.28,duration:.3,ease:'power2.out'})});b.addEventListener('pointerleave',()=>G.to(b,{x:0,y:0,duration:.6,ease:'elastic.out(1,.4)'}))});
  }
}

/* =============================================================== Rastro de neve do cursor */
function initTrail(){
  if(!fine.matches||reduce.matches)return;
  const cv=document.createElement('canvas');cv.className='cursor-spark';cv.setAttribute('aria-hidden','true');document.body.append(cv);
  const ctx=cv.getContext('2d');let W,H,d=Math.min(devicePixelRatio||1,2);const size=()=>{W=cv.width=innerWidth*d;H=cv.height=innerHeight*d};size();addEventListener('resize',size);
  const ps=[];let lx=0,ly=0,on=true,running=false;const cols=['#fff','#ffd86b','#ff9fb0','#bfe3ff'];
  addEventListener('pointermove',e=>{if(e.pointerType==='touch')return;const dx=e.clientX-lx,dy=e.clientY-ly;if(dx*dx+dy*dy<180)return;lx=e.clientX;ly=e.clientY;if(ps.length<60)ps.push({x:e.clientX*d,y:e.clientY*d,vx:(Math.random()-.5)*30*d,vy:(14+Math.random()*30)*d,r:(2+Math.random()*4)*d,life:1,c:cols[Math.random()*4|0],rot:Math.random()*3});if(!running){running=true;requestAnimationFrame(loop)}},{passive:true});
  let last=performance.now();
  function loop(t){const dt=Math.min(.05,(t-last)/1000);last=t;ctx.clearRect(0,0,W,H);for(let i=ps.length-1;i>=0;i--){const p=ps[i];p.life-=dt*1.4;if(p.life<=0){ps.splice(i,1);continue}p.x+=p.vx*dt;p.y+=p.vy*dt;p.rot+=dt*2;ctx.save();ctx.translate(p.x,p.y);ctx.rotate(p.rot);ctx.globalAlpha=Math.max(0,p.life);ctx.fillStyle=p.c;ctx.shadowColor=p.c;ctx.shadowBlur=8*d;ctx.beginPath();const r=p.r*(.5+p.life*.5);for(let k=0;k<8;k++){const a=k*Math.PI/4,rr=k%2?r*.35:r;ctx.lineTo(Math.cos(a)*rr,Math.sin(a)*rr)}ctx.closePath();ctx.fill();ctx.restore()}
    if(ps.length)requestAnimationFrame(loop);else running=false}
}

/* =============================================================== Widgets do hero e extras */
function initWidgets(){
  // missão do dia (horário de Brasília)
  try{
    const parts=new Intl.DateTimeFormat('pt-BR',{timeZone:'America/Sao_Paulo',day:'numeric',month:'numeric'}).formatToParts(new Date()),day=+parts.find(p=>p.type==='day').value,month=+parts.find(p=>p.type==='month').value;
    const opened=(R?.store.get('advento-2026',[])||[]).filter(n=>Number.isInteger(n)).length;
    const t=$('#hw-quest-title'),s=$('#hw-quest-sub'),b=$('#hw-quest-bar');
    if(month===12&&day<=24){t.textContent=`Abra a janelinha ${day}`;s.textContent=`${opened} de 24 janelinhas abertas`;setTimeout(()=>b.style.width=Math.max(4,opened/24*100)+'%',900)}
    else if(month===12){t.textContent='Feliz Natal!';s.textContent='O Advento terminou. Volte em 2027.';b.style.width='100%'}
    else{t.textContent='Falta pouco!';s.textContent='O Advento começa em 1º de dezembro';b.style.width='6%'}
  }catch{}
  // rádio
  const hw=$('#hw-radio'),tog=$('#radio-toggle'),song=$('#radio-song'),name=$('#hw-radio-name');
  if(hw&&tog){hw.addEventListener('click',()=>tog.click());const sync=()=>{const on=tog.getAttribute('aria-pressed')==='true';hw.setAttribute('aria-pressed',String(on));hw.closest('.hw-radio').classList.toggle('on',on);hw.querySelector('use')?.setAttribute('href',on?'#i-pause':'#i-play');name.textContent=on?(song?.textContent||'Tocando').replace(/^♫\s*/,''):'Caixinha de música'};new MutationObserver(sync).observe(tog,{attributes:true,attributeFilter:['aria-pressed']});if(song)new MutationObserver(sync).observe(song,{childList:true,characterData:true,subtree:true})}
  // confete nas conquistas
  const stack=$('#toast-stack');
  if(stack&&window.confetti&&!reduce.matches)new MutationObserver(ms=>ms.forEach(m=>m.addedNodes.forEach(n=>{const t=(n.textContent||'').toLowerCase();if(/completa|recorde|gabarit|janelinha|sorteio feito|sorteado|mandou muito/.test(t))confetti({particleCount:60,spread:70,origin:{y:.8},colors:['#e0435a','#f2b544','#fff','#2f7a59'],zIndex:2000})}))).observe(stack,{childList:true});
}

/* =============================================================== Início */
try{initLoader()}catch(e){console.error('loader',e);root.classList.remove('is-loading');body.classList.remove('is-loading');loader?.classList.add('gone')}
try{buildGarland();initNav()}catch(e){console.error('nav',e)}
try{initAnim()}catch(e){console.error('anim',e)}
try{initTrail()}catch(e){console.error('trail',e)}
try{initWidgets()}catch(e){console.error('widgets',e)}
})();
