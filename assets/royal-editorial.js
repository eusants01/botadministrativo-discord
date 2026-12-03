/* Royal Editorial — progressive, no replacement of existing portal routes. */
(()=>{'use strict';
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>Array.from(r.querySelectorAll(s));
const iconBase='/assets/royal-studio-icons/', art='/assets/royal-studio-art/';
const iconMap=new Set('inicio membros personagens equipe circulo historia natal advento amigo-secreto revelar cartoes arvore jogos eventos mural talentos lucky ao-vivo galeria royal-tv meu-perfil administracao contagem entrar discord floquinho'.split(' '));
function icon(name,cl='royal-nav-art'){const x=document.createElement('img');x.src=iconBase+name+'.svg';x.alt='';x.setAttribute('aria-hidden','true');x.className=cl;x.decoding='async';return x}
function iconName(a){const href=a.getAttribute('href')||'';if(href.startsWith('#'))return href.slice(1);if(href.includes('discord.gg/'))return 'discord';return ''}
function decorate(){
 for(const a of $$('#nav-links a, .side-rail a, .quick-card, .band-card, .house, .footer-nav a')){
  const name=iconName(a);if(!iconMap.has(name)||a.dataset.royalIcon)continue;
  a.dataset.royalIcon=name;const holder=$('.q-icon,.h-icon',a);if(holder){holder.replaceChildren(icon(name));continue}
  const first=Array.from(a.children).find(x=>x.tagName.toLowerCase()==='svg'&&!x.classList.contains('q-arrow'));if(first)first.replaceWith(icon(name));else a.prepend(icon(name));
 }
 const map={familia:'membros',natal:'natal',comunidade:'eventos'};
 for(const x of $$('#nav-links summary')){const key=map[x.dataset.tab];if(key&&!x.dataset.royalIcon){x.prepend(icon(key));x.dataset.royalIcon=key}}
 for(const section of $$('main > section')){if(!iconMap.has(section.id))continue;const head=$('.page-head',section);if(head&&!head.querySelector('.royal-section-icon'))head.prepend(icon(section.id,'royal-section-icon'))}
 for(const el of $$('[data-pixel="floquinho"]')){el.removeAttribute('data-pixel');el.replaceChildren(icon('floquinho','royal-mascot'))}
 for(const el of $$('[data-pixel="land"]')){el.removeAttribute('data-pixel');el.replaceChildren();el.classList.add('royal-land')}
 const hero=$('.hero-frame img');if(hero){hero.src=art+'bruna.webp';hero.removeAttribute('width');hero.removeAttribute('height')}
 const tv=$('.tv-inner');if(tv){tv.replaceChildren();tv.classList.add('royal-tv-illustration')}
 // Distinct gallery and TV entries in the existing dropdown (preserve hash routes).
 const gallery=$('#nav-links a[href="#galeria"]');if(gallery&&!$('#nav-links a[href="#royal-tv"]')){const b=$('b',gallery);if(b)b.textContent='Galeria';const sm=$('small',gallery);if(sm)sm.textContent='Artes e memórias';const link=document.createElement('a');link.href='#royal-tv';link.append(icon('royal-tv'));const span=document.createElement('span'),bold=document.createElement('b'),small=document.createElement('small');bold.textContent='Royal TV';small.textContent='Vídeos e bastidores';span.append(bold,small);link.append(span);gallery.after(link)}
}
function entrance(){let seen=false;try{seen=sessionStorage.getItem('royal-editorial-intro')==='1';sessionStorage.setItem('royal-editorial-intro','1')}catch{}if(seen||matchMedia('(prefers-reduced-motion: reduce)').matches)return;const el=document.createElement('div');el.className='royal-curtain';el.setAttribute('aria-hidden','true');const emblem=document.createElement('img');emblem.src='/assets/royal-christmas/royal-crest-natal.svg';emblem.alt='';const label=document.createElement('span');label.textContent='FAMÍLIA ROYAL';const sub=document.createElement('small');sub.textContent='A casa está aberta. Feliz Natal!';el.append(emblem,label,sub);document.body.append(el);setTimeout(()=>el.classList.add('royal-curtain-out'),850);setTimeout(()=>el.remove(),1500)}
function boot(){document.body.classList.add('royal-editorial');decorate();entrance();const root=$('main');if(root&&'MutationObserver'in window){let pending=false;new MutationObserver(()=>{if(pending)return;pending=true;requestAnimationFrame(()=>{pending=false;for(const e of $$('.member-pass'))if(!e.dataset.royalStyled){e.dataset.royalStyled='1';e.style.setProperty('--pass-index',String([...e.parentNode.children].indexOf(e)%4))}})}).observe(root,{childList:true,subtree:true})}}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot,{once:true});else boot();
})();
