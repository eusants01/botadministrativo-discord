/* Cabeçalho v4: ícones ilustrados inline (para poderem animar), enfeites e trenó */
(()=>{'use strict';
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
function hydrate(root=document){
  $$('svg.ico',root).forEach(svg=>{
    if(svg.dataset.h||svg.closest('#theme-toggle'))return;
    const u=svg.querySelector('use'),id=u&&u.getAttribute('href');if(!id||!id.startsWith('#ic-'))return;
    const sym=document.getElementById(id.slice(1));if(!sym)return;
    svg.setAttribute('viewBox','0 0 48 48');svg.setAttribute('aria-hidden','true');svg.setAttribute('focusable','false');svg.innerHTML=sym.innerHTML;svg.dataset.h='1';
  });
}
function ornaments(){
  const h=$('#header');if(!h||$('.hdr-orn',h))return;
  const set=[['21%','#e0435a',0],['47%','#f6c244',-1.4],['73%','#2f9e7a',-2.6],['91%','#4a8fe0',-.7]];
  for(const [x,c,d] of set){const o=document.createElement('span');o.className='hdr-orn';o.style.left=x;o.style.setProperty('--oc',c);o.style.animationDelay=d+'s';o.setAttribute('aria-hidden','true');o.innerHTML='<i></i>';h.appendChild(o)}
}
function sleigh(){
  const f=$('#hdr-fly');if(!f||f.firstChild)return;
  const R=window.RoyalNoel,fq=R&&R.floq?R.floq.svg():'';
  f.innerHTML=`<span class="fly-trail"></span><div class="fly-in"><span class="fly-floq">${fq}</span><svg class="fly-sleigh" viewBox="0 0 120 56" aria-hidden="true"><path d="M8 50c-6 0-6-9 2-9h60" fill="none" stroke="#e8a91f" stroke-width="3.4" stroke-linecap="round"/><path d="M16 41c0-11 6-19 16-19h54c0 12-4 19-13 19z" fill="#e0435a" stroke="#3b1f27" stroke-width="2.4" stroke-linejoin="round"/><path d="M24 31h56" stroke="#f6c244" stroke-width="3" stroke-linecap="round"/><path d="M30 50h62" fill="none" stroke="#e8a91f" stroke-width="3.4" stroke-linecap="round"/><path d="M90 50c6 0 8-6 2-10" fill="none" stroke="#e8a91f" stroke-width="3.4" stroke-linecap="round"/><rect x="86" y="12" width="16" height="14" rx="3" fill="#2f9e7a" stroke="#3b1f27" stroke-width="2.2"/><path d="M94 12v14M86 19h16" stroke="#f6c244" stroke-width="2.4"/></svg></div>`;
}
function init(){hydrate();ornaments();sleigh()}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
addEventListener('load',()=>{hydrate();sleigh()});
window.RoyalIcons={hydrate};
})();
