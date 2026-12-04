
(()=>{'use strict';
const R=window.RoyalNoel;if(!R)return;
const $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const panel=$('#royal-helper-panel'), fab=$('#royal-helper-fab');
if(!panel||!fab)return;
const feed=$('#royal-helper-feed'), input=$('#royal-helper-input');
const labelTime=()=>new Intl.DateTimeFormat('pt-BR',{hour:'2-digit',minute:'2-digit'}).format(new Date());
const state={open:false};
function escapeHtml(v){return String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function open(){panel.hidden=false;state.open=true;fab.setAttribute('aria-expanded','true');setTimeout(()=>input?.focus(),40)}
function close(){panel.hidden=true;state.open=false;fab.setAttribute('aria-expanded','false')}
function toggle(){state.open?close():open()}
function addMsg(kind,text,actions=[]){const row=document.createElement('div');row.className='helper-msg '+kind;row.innerHTML=`<div class="bubble">${text}</div><div class="meta">${kind==='bot'?'Floquinho IA':'Você'} · ${labelTime()}</div>`; if(actions.length){const box=document.createElement('div');box.className='helper-actions';actions.forEach(a=>{const b=document.createElement('button');b.type='button';b.textContent=a.label;b.dataset.action=a.action||''; if(a.hash)b.dataset.hash=a.hash; if(a.radio)b.dataset.radio='1'; if(a.search)b.dataset.search=a.search; box.appendChild(b)});row.appendChild(box)}; feed.appendChild(row); feed.scrollTop=feed.scrollHeight; return row}
function go(hash){location.hash=hash;open();}
function pulse(text, actions){addMsg('bot', text, actions)}
function intro(){if(feed.dataset.ready)return;feed.dataset.ready='1';pulse('Oi! Eu sou o <b>Floquinho IA</b>. Posso te ajudar com cartinhas, Lucky Blocks, música de Natal, perfis e atalhos do portal.',[
  {label:'Abrir correio',hash:'#cartoes'},
  {label:'Tocar lo-fi',radio:true, action:'radio'},
  {label:'Ver Lucky Blocks',hash:'#lucky'}
]);}
function answer(q){const t=q.toLowerCase().normalize('NFD').replace(/\p{Diacritic}/gu,'');
  if(/(musica|radio|lofi|som)/.test(t)) return {text:'Quer um clima mais aconchegante? A <b>Rádio Royal</b> agora está com faixas em estilo <b>Christmas lo-fi</b>. Posso ligar agora ou te levar para explorar a Vila.', actions:[{label:'Ligar rádio',radio:true,action:'radio'},{label:'Ir para a Vila',hash:'#natal'}]};
  if(/(carta|cartinha|cartao|correio)/.test(t)) return {text:'No <b>Correio Natalino</b> você pode escolher um modelo, gerar a imagem e até enviar a cartinha direto pelo Discord. Também adicionei mensagens num estilo mais Royal, com <b>></b>, listas e palavras que vocês usam bastante.', actions:[{label:'Abrir cartinhas',hash:'#cartoes'},{label:'Criar agora',hash:'#cartoes'}]};
  if(/(lucky|recompensa|premio|premiacao|caixa)/.test(t)) return {text:'O painel da <b>Lucky Block</b> continua com as recompensas separadas e organizadas. Posso te levar para a central pública ou para o painel privado.', actions:[{label:'Painel Lucky',hash:'#lucky'},{label:'Ganhos ao vivo',hash:'#ao-vivo'}]};
  if(/(perfil|identidade|conta|bio)/.test(t)) return {text:'Na área de <b>Perfil</b> você consegue personalizar cor, moldura, banner, links sociais e sua assinatura Royal. Se entrar com Discord, a prévia vai salvando quase em tempo real.', actions:[{label:'Abrir perfil',hash:'#meu-perfil'}]};
  if(/(evento|agenda|natal|vila|amigo secreto|arvore)/.test(t)) return {text:'A <b>Vila de Natal</b> concentra tudo: advento, amigo secreto, árvore, jogos e eventos. Também deixei um banner novo para dar mais presença ao portal.', actions:[{label:'Ir para a Vila',hash:'#natal'},{label:'Eventos',hash:'#eventos'}]};
  if(/(membro|familia|equipe|staff)/.test(t)) return {text:'Na aba <b>Família</b> você pode conhecer os membros, equipe e perfis públicos. Se quiser, eu também consigo te levar direto para o correio para mandar uma cartinha para alguém.', actions:[{label:'Ver membros',hash:'#membros'},{label:'Mandar cartinha',hash:'#cartoes'}]};
  if(/(discord|entrar|login)/.test(t)) return {text:'Se o objetivo é entrar ou autenticar, use o botão <b>Entrar com Discord</b>. Depois disso, as funções de perfil, envio de cartinhas e preferências ficam liberadas.', actions:[{label:'Ir para perfil',hash:'#meu-perfil'}]};
  return {text:'Posso te ajudar com <b>cartinhas</b>, <b>Lucky Blocks</b>, <b>música lo-fi</b>, <b>eventos</b>, <b>perfil</b> e <b>membros</b>. Me diz o que você quer fazer e eu te levo até lá.', actions:[{label:'Correio',hash:'#cartoes'},{label:'Lucky',hash:'#lucky'},{label:'Perfil',hash:'#meu-perfil'}]};
}
function runAction(el){if(el.dataset.hash){location.hash=el.dataset.hash;close();return} if(el.dataset.radio){window.RoyalNoel?.radio?.toggle?.(); const on=window.RoyalNoel?.radio?.on; pulse(on?'Rádio ligada! Aproveita o clima natalino.':'Rádio pausada. Se quiser, eu ligo de novo depois.'); return} if(el.dataset.search){$('#search-open')?.click(); return}}
$('#royal-helper-close')?.addEventListener('click',close);
fab.addEventListener('click',toggle);
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&state.open)close()});
document.addEventListener('click',e=>{const btn=e.target.closest('.helper-actions button,.helper-chip,[data-open-helper]'); if(!btn)return; if(btn.matches('[data-open-helper]')) return open(); if(btn.classList.contains('helper-chip')){const q=btn.dataset.prompt||btn.textContent.trim(); addMsg('user', escapeHtml(q)); const res=answer(q); pulse(res.text,res.actions); return;} runAction(btn)});
$('#royal-helper-form')?.addEventListener('submit',e=>{e.preventDefault(); const q=(input?.value||'').trim(); if(!q)return; addMsg('user', escapeHtml(q)); input.value=''; const res=answer(q); setTimeout(()=>pulse(res.text,res.actions),120)});
$$('#helper-open,[data-open-helper]').forEach(b=>b.addEventListener('click',e=>{e.preventDefault();open()}));
R.onRoute(()=>{intro()});
intro();
})();
