/* Família Royal · Vila de Natal 2026 — núcleo do portal.
   Abas (rotas por hash), integração com as APIs existentes do bot
   (/api/royal, /api/kingdom/*, /api/royal/lucky-live), perfil, recados e administração.
   As funções natalinas ficam em royal-noel-fun.js e usam window.RoyalNoel. */
(()=>{'use strict';
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const AV='/assets/royal-christmas/royal-crest-natal.svg',ART='/assets/royal-christmas/';
const media=id=>Number.isSafeInteger(Number(id))&&Number(id)>0?`/api/kingdom/media/${Number(id)}`:null;
const safeUrl=v=>{try{const u=new URL(String(v));return u.protocol==='https:'?u.href:null}catch{return null}};
const avatar=v=>safeUrl(v)||AV;
const empty=s=>`<p class="empty wide">${esc(s)}</p>`;
const set=(sel,v)=>{const e=$(sel);if(e)e.textContent=v};
const store={get(k,d=null){try{return JSON.parse(localStorage.getItem('royal:noel:'+k))??d}catch{return d}},set(k,v){try{localStorage.setItem('royal:noel:'+k,JSON.stringify(v))}catch{}}};
const reduce=matchMedia('(prefers-reduced-motion: reduce)');
const preview=location.protocol==='file:'||document.body.dataset.royalPreview==='true';
const state={me:null,community:null,communityPromise:null,membersShown:12,events:[],joined:[],liked:[],banner:null,saveTimer:null,saveQueue:Promise.resolve(),modalMember:null,modalFocus:null,loaded:new Set()};
let alerts=store.get('live-alerts',true);

async function api(url,opts={}){
  if(preview)throw Error('Prévia local: sem conexão com o Discord.');
  const r=await fetch(url,{credentials:'same-origin',cache:'no-store',...opts});
  let d;try{d=await r.json()}catch{throw Error(`Resposta inválida (HTTP ${r.status})`)}
  if(!r.ok)throw Error(typeof d.detail==='string'?d.detail:`HTTP ${r.status}`);
  return d;
}
const put=(url,d,method='POST')=>api(url,{method,headers:{'Content-Type':'application/json'},body:JSON.stringify(d)});
function dateText(v){const d=new Date(v);return Number.isNaN(+d)?'Data a confirmar':new Intl.DateTimeFormat('pt-BR',{dateStyle:'short',timeStyle:'short',timeZone:'America/Sao_Paulo'}).format(d)}
function toast(title,detail=''){const box=document.createElement('div');box.className='toast';box.setAttribute('role','status');box.innerHTML=`<strong>${esc(title)}</strong>${detail?`<p>${esc(detail)}</p>`:''}`;$('#toast-stack')?.append(box);setTimeout(()=>box.remove(),4800)}

/* ------------------------------------------------------------------ Abas */
const groups={
  inicio:['inicio','contagem','home-live','entrar'],
  familia:['membros'],personagens:['personagens'],equipe:['equipe','circulo'],historia:['historia'],
  natal:['natal'],advento:['advento'],amigo:['amigo-secreto'],revelar:['revelar'],cartoes:['cartoes'],arvore:['arvore'],jogos:['jogos'],
  eventos:['eventos'],mural:['mural'],talentos:['talentos'],live:['lucky','ao-vivo'],galeria:['galeria','royal-tv'],
  perfil:['meu-perfil','administracao']
};
const tabOf={inicio:'inicio',familia:'familia',equipe:'familia',historia:'familia',natal:'natal',advento:'natal',amigo:'natal',revelar:'natal',cartoes:'cartoes',arvore:'natal',jogos:'natal',personagens:'comunidade',eventos:'comunidade',mural:'comunidade',talentos:'comunidade',live:'comunidade',galeria:'comunidade',perfil:'perfil'};
const aliases={'explorar-natal':'natal','bastidores':'talentos','tv':'royal-tv','principal':'inicio'};
const titles={inicio:'Família ROYAL · Vila de Natal',familia:'Integrantes',equipe:'Equipe',personagens:'Personagens',historia:'Nossa história',natal:'Vila de Natal',advento:'Calendário do Advento',amigo:'Amigo secreto',revelar:'Seu amigo secreto',cartoes:'Cartões de Natal',arvore:'Minha árvore',jogos:'Jogos',eventos:'Eventos',mural:'Diário da Família',talentos:'Talentos',live:'Lucky ao vivo',galeria:'Galeria',perfil:'Meu perfil'};
const allIds=new Set(Object.values(groups).flat());
const groupOf=id=>Object.keys(groups).find(g=>groups[g].includes(id))||'inicio';
let currentGroup=null;const routeListeners=[];
function hashId(){let raw;try{raw=decodeURIComponent(location.hash.slice(1))}catch{raw=''}let id=(raw.split(/[=?&/]/)[0]||'inicio').toLowerCase();id=aliases[id]||id;return allIds.has(id)?id:'inicio'}
function route(initial=false){
  let id=hashId();
  if(initial&&location.pathname.startsWith('/membro/')&&!location.hash)id='membros';
  const g=groupOf(id),changed=g!==currentGroup;currentGroup=g;
  const allowed=new Set(groups[g]);
  $$('main > section').forEach(s=>{s.toggleAttribute('data-route-hidden',!allowed.has(s.id));if(changed)s.classList.remove('route-enter')});
  const tab=tabOf[g];
  $$('#nav-links [data-tab]').forEach(a=>a.toggleAttribute('aria-current',a.dataset.tab===tab));$$('#nav-links [aria-current]').forEach(a=>a.setAttribute('aria-current','true'));
  $$('.side-rail a').forEach(a=>{const on=a.hash&&groupOf(a.hash.slice(1))===g;a.toggleAttribute('aria-current',on);if(on)a.setAttribute('aria-current','true')});
  document.title=g==='inicio'?'Família ROYAL · Christmas Studio':`${titles[g]} · Família ROYAL`;
  const target=document.getElementById(id);
  if(changed&&!reduce.matches){const first=$(`#${groups[g][0]}`);if(first){void first.offsetWidth;first.classList.add('route-enter')}}
  if(!initial||location.hash){requestAnimationFrame(()=>{if(!target||target.id===groups[g][0])window.scrollTo({top:0,behavior:'instant'});else target.scrollIntoView({behavior:'instant',block:'start'})})}
  loadGroup(g);routeListeners.forEach(fn=>{try{fn(g,id)}catch(e){console.error(e)}});
}
function loadGroup(g){
  if(['inicio','familia','equipe','talentos','personagens'].includes(g))loadCommunity();
  if(g==='eventos')once('events',loadEvents);
  if(g==='mural')once('posts',loadPosts);
  if(g==='talentos')once('talents',loadTalents);
  if(g==='galeria')once('videos',loadVideos);
  if(g==='perfil')once('me',loadMe);
}
function once(key,fn){if(state.loaded.has(key))return;state.loaded.add(key);Promise.resolve(fn()).catch(()=>state.loaded.delete(key))}

/* ------------------------------------------------------------- Tema/neve */
function applyTheme(t){document.documentElement.dataset.theme=t;const b=$('#theme-toggle');if(b){b.setAttribute('aria-pressed',String(t==='noite'));b.querySelector('use')?.setAttribute('href',t==='noite'?'#i-sun':'#i-moon');b.title=t==='noite'?'Voltar para o dia':'Modo Noite Feliz'}$('meta[name=theme-color]')?.setAttribute('content',t==='noite'?'#18121f':'#fff7ef')}
function snow(){const host=$('#snowfall');if(!host||reduce.matches)return;const n=innerWidth<700?16:30;for(let i=0;i<n;i++){const f=document.createElement('i');f.style.setProperty('--x',`${(i*37+11)%100}%`);f.style.setProperty('--s',`${3+i%5}px`);f.style.setProperty('--t',`${10+i%9}s`);f.style.setProperty('--d',`${-i*1.3}s`);f.style.setProperty('--dx',`${i%2?40:-46}px`);host.append(f)}}
function applyMotion(){document.body.classList.toggle('no-motion',reduce.matches)}

/* ------------------------------------------------------------ Comunidade */
const passColors=['#e0435a','#1f6b4c','#3c7ed6','#b07a1c','#8a5cd6','#d6577e'],glyphs=['✦','♥','❄','★','✧','♫'];
function loadCommunity(force=false){
  if(state.communityPromise&&!force)return state.communityPromise;
  state.communityPromise=(async()=>{try{state.community=await api('/api/royal')}catch{state.community={online:false,membros:[],staff:[],apoio:[],influencers:[],beneficios:[]}}drawCommunity();if(!state.community.online)setTimeout(()=>{state.communityPromise=null},15000);return state.community})();
  return state.communityPromise;
}
function drawCommunity(){
  const c=state.community||{},mem=c.membros||[],staff=(c.staff||[]).flatMap(g=>g.pessoas||[]);
  set('#stat-members',c.online?mem.length:'—');set('#stat-staff',c.online?new Set(staff.map(m=>m.id)).size:'—');set('#member-count',c.online?mem.length:'—');
  set('#member-status',c.online?'Sincronizado com o Discord':'Discord temporariamente indisponível');
  $('#benefits-grid').innerHTML=(c.beneficios||[]).map(x=>`<article class="benefit"><span>${esc(x.emoji)}</span><h3>${esc(x.nome)}</h3><p>${esc(x.descricao)}</p></article>`).join('')||empty('Benefícios indisponíveis no momento.');
  $('#team-groups').innerHTML=[['Equipe administrativa',c.staff||[]],['Funções especializadas',c.apoio||[]]].map(([title,roles])=>`<div class="team-group card-soft"><h3>${title}</h3>${roles.map(r=>`<div class="team-role"><div class="team-role-head"><span>${esc(r.simbolo)}</span><div><h4>${esc(r.nome)}</h4><small>${esc(r.descricao)}</small></div></div><div class="team-people">${(r.pessoas||[]).map(m=>`<button type="button" class="team-person" data-member="${esc(m.id)}"><img src="${esc(avatar(m.avatar))}" loading="lazy" alt="">${esc(m.nome)}</button>`).join('')||'<span class="subtle">Sem integrantes listados</span>'}</div></div>`).join('')||'<p class="subtle">A lista aparece quando o Discord sincronizar.</p>'}</div>`).join('');
  $('#official-creators').innerHTML=(c.influencers||[]).map(m=>`<button type="button" data-member="${esc(m.id)}"><img src="${esc(avatar(m.avatar))}" alt="" loading="lazy">${esc(m.nome)}</button>`).join('')||'<span class="subtle">Criadores serão sincronizados pelo Discord.</span>';
  drawMembers();
}
function drawMembers(){
  const c=state.community||{},staffIds=new Set((c.staff||[]).flatMap(g=>(g.pessoas||[]).map(m=>m.id))),creators=new Set((c.influencers||[]).map(m=>m.id));
  const filter=$('#role-filter').value,q=($('#search-members').value||'').toLocaleLowerCase('pt-BR').trim();
  let members=(c.membros||[]).map((m,i)=>({...m,position:i+1}));
  if(filter==='staff')members=members.filter(m=>staffIds.has(m.id));
  if(filter==='criadores')members=members.filter(m=>creators.has(m.id));
  if(q)members=members.filter(m=>`${m.nome} ${m.usuario}`.toLocaleLowerCase('pt-BR').includes(q));
  $('#members-grid').innerHTML=members.slice(0,state.membersShown).map(m=>{const i=(m.position-1)%passColors.length,role=staffIds.has(m.id)?'Equipe Royal':creators.has(m.id)?'Criador de conteúdo':'Membro oficial';return `<button type="button" class="member-pass" data-member="${esc(m.id)}" style="--pass:${passColors[i]}"><span class="pass-glyph" aria-hidden="true">${glyphs[i]}</span><span class="pass-index">#${String(m.position).padStart(2,'0')}</span><img src="${esc(avatar(m.avatar))}" alt="" loading="lazy" width="92" height="92"><span class="pass-name">${esc(m.nome)}</span><span class="pass-user">@${esc(m.usuario)}</span><span class="pass-role">${role}</span><span class="pass-action">Conhecer perfil →</span></button>`}).join('')||empty(c.online?'Ninguém corresponde ao filtro.':'Aguardando sincronização com o Discord.');
  $('#more-members').hidden=members.length<=state.membersShown;
}

/* ------------------------------------------------------- Lucky ao vivo */
const raritySet=new Set(['rare','epic','legendary','secret']);let liveBaseline=null,liveRunning=false,liveTimer=null,liveSignature='',liveHadSuccess=false;
const validWin=w=>w&&/^\d{1,22}$/.test(String(w.id))&&typeof w.winner==='string'&&typeof w.reward==='string'&&raritySet.has(w.rarity);
function newer(a,b){a=String(a);b=String(b);return a.length>b.length||(a.length===b.length&&a>b)}
function showWin(w){const host=$('#studio-announcements');if(!host)return;while(host.children.length>=3)host.firstElementChild.remove();const e=document.createElement('div');e.className=`studio-alert ${w.rarity}`;e.innerHTML=`<img src="${esc(avatar(w.avatar))}" alt=""><div><b>🎁 Nova conquista Royal!</b><p>${esc(w.winner)} encontrou ${esc(w.reward)}.</p><a href="#ao-vivo">Ver mural →</a></div><button type="button" aria-label="Dispensar aviso">×</button>`;e.querySelector('button').addEventListener('click',()=>e.remove());host.append(e);setTimeout(()=>e.remove(),8500)}
function drawLive(wins){const sig=JSON.stringify(wins);if(sig===liveSignature)return;liveSignature=sig;$('#live-feed').innerHTML=wins.map(w=>`<article class="live-row ${esc(w.rarity)}"><img src="${esc(avatar(w.avatar))}" alt="" loading="lazy"><div class="live-info"><strong>${esc(w.winner)}</strong><b>${esc(w.reward)}</b><time datetime="${esc(w.created_at)}">${esc(dateText(w.created_at))}</time></div><span class="rarity-tag">${esc(w.rarity_label)}</span></article>`).join('')||empty('Nenhuma premiação pública registrada ainda.');$('#home-live-items').innerHTML=wins.slice(0,2).map(w=>`<div class="mini-win"><img src="${esc(avatar(w.avatar))}" alt=""><div><strong>${esc(w.winner)}</strong><small>${esc(w.reward)}</small></div></div>`).join('')}
async function pollLive(force=false){
  if(liveRunning||(document.hidden&&!force)||preview)return;liveRunning=true;
  try{const data=await api('/api/royal/lucky-live');const wins=(Array.isArray(data.wins)?data.wins:[]).filter(validWin).sort((a,b)=>newer(a.id,b.id)?-1:newer(b.id,a.id)?1:0);const newest=wins[0]?.id||'0';
    if(liveBaseline!==null&&alerts&&!document.hidden){const fresh=wins.filter(w=>newer(w.id,liveBaseline));fresh.slice(0,3).reverse().forEach(showWin);if(fresh.length>3)toast('Mais conquistas Royal',`${fresh.length} novos anúncios no mural.`)}
    if(liveBaseline===null||newer(newest,liveBaseline))liveBaseline=newest;
    drawLive(wins);liveHadSuccess=true;set('#live-status','Sincronizado agora');set('#home-live-status',wins.length?'Últimas conquistas públicas do servidor.':'Nenhuma conquista pública registrada ainda.');
  }catch{set('#live-status','Conexão indisponível · tentando de novo');set('#home-live-status','Mural temporariamente indisponível.');if(!liveHadSuccess)$('#live-feed').innerHTML=empty('Não foi possível conectar ao Lucky Block. Tentaremos novamente.')}
  finally{liveRunning=false;clearTimeout(liveTimer);if(!document.hidden)liveTimer=setTimeout(pollLive,20000)}
}
function updateAlerts(){const b=$('#live-alert-toggle');b.textContent=alerts?'Avisos ligados':'Avisos silenciados';b.setAttribute('aria-pressed',String(alerts))}

/* ----------------------------------------------- Eventos, diário, talentos */
async function loadEvents(){
  try{const d=await api('/api/kingdom/events');state.events=d.events||[];state.joined=d.joined||[]}catch{state.events=[];$('#event-grid').innerHTML=empty('Eventos temporariamente indisponíveis.');throw Error('events')}
  const now=new Date();
  $('#event-grid').innerHTML=state.events.slice().sort((a,b)=>{const fa=new Date(a.starts_at)>now,fb=new Date(b.starts_at)>now;if(fa!==fb)return fa?-1:1;return fa?new Date(a.starts_at)-new Date(b.starts_at):new Date(b.starts_at)-new Date(a.starts_at)}).map(e=>{const future=new Date(e.starts_at)>now,joined=state.joined.includes(e.id);return `<article class="event-card ${future?'':'past'}"><div><span class="pill">${future?'Próximo evento':'Já aconteceu'}</span></div>${media(e.image_id)?`<div class="event-visual"><img src="${media(e.image_id)}" alt="" loading="lazy"></div>`:''}<h3>${esc(e.title)}</h3><p>${esc(e.description)}</p><div class="attendee-row">${(e.attendee_list||[]).map(m=>`<img src="${esc(avatar(m.avatar))}" alt="${esc(m.nome)}" title="${esc(m.nome)}" loading="lazy">`).join('')}</div><div class="event-footer"><div><time>${esc(dateText(e.starts_at))}</time><br><span>${esc(e.attendees)} confirmado(s)</span></div><button class="btn ${joined?'btn-line':'btn-red'}" type="button" data-rsvp="${esc(e.id)}" ${future?'':'disabled'}>${joined?'✓ Confirmado':'Vou participar'}</button></div></article>`}).join('')||empty('A equipe ainda não anunciou o próximo encontro.');
}
async function loadPosts(){
  try{const d=await api('/api/kingdom/posts');$('#posts-grid').innerHTML=(d.posts||[]).map(p=>`<article class="post-card"><small>${esc(p.kind)} · ${esc(dateText(p.created_at))}</small><h3>${esc(p.title)}</h3><p>${esc(p.body)}</p></article>`).join('')||empty('O próximo capítulo será publicado aqui.')}catch{$('#posts-grid').innerHTML=empty('Diário indisponível.')}
  try{const d=await api('/api/kingdom/birthdays');$('#birthdays').innerHTML=(d.birthdays||[]).map(b=>`<div class="birthday-item"><span>🎂 ${esc(b.name||'Membro')}</span><b>dia ${esc(b.day)}</b></div>`).join('')||'Nenhum aniversário divulgado neste mês.'}catch{set('#birthdays','Aniversários indisponíveis.')}
}
async function loadTalents(){
  try{const d=await api('/api/kingdom/talents');state.liked=d.liked||[];$('#talents-grid').innerHTML=(d.talents||[]).map(t=>`<article class="talent-card"><div class="talent-media">${media(t.image_id)?`<img src="${media(t.image_id)}" alt="${esc(t.title)}" loading="lazy">`:'<span>✦</span>'}</div><div class="talent-body"><h3>${esc(t.title)}</h3><small>${esc(t.category)}</small><div class="talent-bottom"><button class="mini-button" type="button" data-like="${esc(t.id)}" aria-label="Curtir criação">${state.liked.includes(t.id)?'♥':'♡'} ${esc(t.likes)}</button>${safeUrl(t.url)?`<a href="${esc(safeUrl(t.url))}" target="_blank" rel="noopener noreferrer">Ver ↗</a>`:''}</div></div></article>`).join('')||empty('Nenhuma criação publicada ainda.')}catch{$('#talents-grid').innerHTML=empty('Talentos temporariamente indisponíveis.')}
}
async function loadVideos(){
  if(preview)return;
  try{const d=await api(ART+'conteudo.json');const nodes=[];for(const v of (d.videos||[]).slice(0,12)){const u=safeUrl(v.url);if(!u||!['youtube.com','www.youtube.com','youtu.be','twitch.tv','www.twitch.tv'].includes(new URL(u).hostname))continue;const a=document.createElement('a');a.href=u;a.target='_blank';a.rel='noopener noreferrer';a.textContent='▶ '+String(v.titulo||'Vídeo').slice(0,120)+' ↗';nodes.push(a)}if(nodes.length)$('#christmas-videos').replaceChildren(...nodes)}catch{}
}

/* ------------------------------------------------------------------ Perfil */
const socialFields=['instagram','github','roblox','youtube','tiktok','twitch'],editFields=['display_name','title','motto','bio','games','birthday','color','frame','fx','link','signature'];
async function loadMe(){
  try{state.me=await api('/api/kingdom/me')}catch{state.me={authenticated:false}}
  const m=state.me;$('#login-gate').hidden=!!m.authenticated;$('#profile-studio').hidden=!m.authenticated;$('#administracao').hidden=!m.staff;
  const login=$('#nav-login');
  if(m.authenticated){login.textContent=(m.perfil?.display_name||m.nome||'Meu perfil');login.href='#meu-perfil';state.banner=m.perfil?.banner_id||null;fillEditor(m);refreshPreview();loadPending();if(m.staff)loadAdmin();drawNotifications()}
  else{try{const d=await api('/api/royal/oauth-status');if(!d.ready)set('#oauth-note','Login temporariamente indisponível. A equipe precisa conferir a configuração OAuth.')}catch{}}
  if(location.pathname.startsWith('/membro/'))openMember(location.pathname.split('/').pop());
}
function fillEditor(m){const f=$('#profile-form'),p=m.perfil||{};editFields.forEach(k=>{const el=f.elements.namedItem(k);if(el&&p[k]!=null)el.value=p[k]});socialFields.forEach(k=>f.elements.namedItem(k).value=p.socials?.[k]||'');f.elements.namedItem('color').value=['gold','crimson','amethyst','ice','emerald'].includes(p.color)?p.color:'gold';f.elements.namedItem('frame').value=p.frame||'gold';f.elements.namedItem('fx').value=p.fx||'none';f.elements.namedItem('is_public').checked=p.is_public!==false;$('#save-profile').disabled=!!p.suspended;set('#save-indicator',p.suspended?'Edição suspensa':'Alterações salvas')}
function payload(){const f=$('#profile-form'),d={};editFields.forEach(k=>d[k]=String(f.elements.namedItem(k).value||''));d.socials={};socialFields.forEach(k=>{const v=f.elements.namedItem(k).value.trim();if(v)d.socials[k]=v});d.banner_id=state.banner;d.is_public=f.elements.namedItem('is_public').checked;d.badge_slots=Array.isArray(state.me?.perfil?.badge_slots)?state.me.perfil.badge_slots:[];return d}
function refreshPreview(){
  if(!state.me?.authenticated)return;const m=state.me,p=payload(),card=$('#identity-card');
  card.dataset.color=p.color;card.dataset.frame=p.frame;card.dataset.fx=p.fx;
  set('#identity-name',p.display_name||m.nome);set('#identity-title',p.title||'Integrante da Família');set('#identity-motto',p.motto?'“'+p.motto+'”':'');set('#identity-bio',p.bio||'Sua história começa aqui.');
  $('#identity-avatar').src=avatar(m.avatar);$('#identity-banner').style.backgroundImage=media(state.banner)?`url("${media(state.banner)}")`:'';
  set('#identity-joined',m.perfil?.joined_at?'Na comunidade desde '+new Date(m.perfil.joined_at).toLocaleDateString('pt-BR'):'Integrante da Família Royal');
  const count=['display_name','title','motto','bio','games','signature','link'].filter(k=>p[k].trim()).length+Object.keys(p.socials).length+(p.banner_id?1:0),pct=Math.min(100,Math.round(count/14*100));
  set('#profile-completion',pct+'%');$('#completion-fill').style.width=pct+'%';
  const share=$('#share-profile');share.hidden=!m.perfil?.slug||!p.is_public;if(m.perfil?.slug)share.href='/membro/'+encodeURIComponent(m.perfil.slug);
}
function saveMe(e){e?.preventDefault();clearTimeout(state.saveTimer);if(!state.me?.authenticated||state.me.perfil?.suspended)return;const d=payload();state.saveQueue=state.saveQueue.catch(()=>{}).then(async()=>{set('#save-indicator','Salvando…');try{const out=await put('/api/kingdom/me',d,'PUT');state.me.perfil=Object.assign(state.me.perfil||{},d,{slug:out.slug});set('#save-indicator','✓ Perfil salvo');set('#profile-save-note','Seu perfil foi atualizado no portal.');refreshPreview()}catch(err){set('#save-indicator','Erro ao salvar');toast('Não foi possível salvar',err.message)}});return state.saveQueue}
function scheduleSave(){if(!state.me?.authenticated||state.me.perfil?.suspended)return;clearTimeout(state.saveTimer);set('#save-indicator','Alterações não salvas');state.saveTimer=setTimeout(saveMe,1800)}
async function upload(file,kind){if(!file)return null;if(file.size>4000000||!['image/jpeg','image/png','image/webp'].includes(file.type))throw Error('Envie JPG, PNG ou WebP de até 4 MB.');return api('/api/kingdom/media?kind='+kind,{method:'POST',headers:{'Content-Type':file.type},body:file})}
async function loadPending(){try{const d=await api('/api/kingdom/recados-pendentes');$('#pending-messages').innerHTML=(d.messages||[]).length?'<h3>Recados para aprovar</h3>'+(d.messages||[]).map(r=>`<div class="pending-msg"><p>${esc(r.body)}</p><div><button class="btn btn-red" type="button" data-recado="${esc(r.id)}" data-approve="true">Aprovar</button><button class="btn btn-line" type="button" data-recado="${esc(r.id)}" data-approve="false">Recusar</button></div></div>`).join(''):''}catch{}}
function drawNotifications(){const notes=state.me?.notifications||[],unread=notes.filter(n=>!n.seen).length,c=$('#notif-count');c.hidden=!unread;c.textContent=unread;$('#notifications-panel').innerHTML=notes.map(n=>`<div class="notification-item ${n.seen?'':'unread'}">${esc(n.message)}<small>${esc(dateText(n.created_at))}</small></div>`).join('')||'<p class="subtle">Sem notificações por enquanto.</p>'}

/* ------------------------------------------------------------------ Modais */
function showModal(id){const e=document.getElementById(id);if(!e)return;state.modalFocus=document.activeElement;e.hidden=false;document.body.classList.add('modal-open');(e.querySelector('input')||e.querySelector('[data-close][type=button]'))?.focus()}
function closeModal(){const open=$$('.modal:not([hidden])');if(!open.length)return false;open.forEach(x=>x.hidden=true);document.body.classList.remove('modal-open');state.modalFocus?.focus?.();if(location.pathname.startsWith('/membro/'))history.replaceState(null,'','/#membros');return true}
let memberRequest=0;
async function openMember(uid){
  const seq=++memberRequest;state.modalMember=uid;showModal('member-modal');$('#member-detail').innerHTML=empty('Abrindo perfil…');
  try{const m=await api('/api/kingdom/membro/'+encodeURIComponent(uid)),p=m.perfil||{};if(seq!==memberRequest)return;state.modalMember=m.id;
    const cover=media(p.banner_id),socials=Object.entries(p.socials||{}).filter(([,v])=>safeUrl(v)).map(([k,v])=>`<a href="${esc(safeUrl(v))}" target="_blank" rel="noopener noreferrer">${esc(k)} ↗</a>`).join(''),link='/membro/'+encodeURIComponent(p.slug||m.id);
    $('#member-detail').innerHTML=`<div class="public-card"><div class="public-cover" ${cover?`style="background-image:url('${cover}')"`:''}></div><img src="${esc(avatar(m.avatar))}" alt=""><span class="kicker">Perfil Royal</span><h3 id="modal-title">${esc(p.display_name||m.nome)}</h3><small>@${esc(m.usuario)} · ${m.oficial?'Membro oficial':'Integrante'}</small><p><strong>${esc(p.title||'Integrante da comunidade')}</strong></p>${p.motto?`<p class="hand" style="font-size:1.4rem">“${esc(p.motto)}”</p>`:''}<p>${esc(p.bio||'')}</p>${p.games?`<p class="subtle">🎮 ${esc(p.games)}</p>`:''}<div class="social-links">${socials}${safeUrl(p.link)?`<a href="${esc(safeUrl(p.link))}" target="_blank" rel="noopener noreferrer">site ↗</a>`:''}</div><div class="reactions">${['👑','🔥','⚔️'].map(emoji=>`<button type="button" data-react="${emoji}">${emoji} ${esc(p.reactions?.[emoji]||0)}</button>`).join('')}</div><div class="modal-actions"><button class="btn btn-line" id="follow-member" type="button" data-follow="${!m.following}">${m.following?'✓ Seguindo':'Seguir'}</button><button class="btn btn-line" id="copy-member" type="button" data-link="${esc(link)}">Copiar link</button><a class="btn btn-red" href="#cartoes" data-card-to="${esc(p.display_name||m.nome)}">Mandar cartão ♥</a></div><div class="guestbook"><h3>Recados</h3><div>${(m.recados||[]).map(r=>`<p class="guestbook-item">${esc(r.body)}</p>`).join('')||'<p class="subtle">Este perfil ainda não tem recados públicos.</p>'}</div><form id="send-recado"><label>Deixe um recado (sujeito à aprovação)<textarea name="body" maxlength="300" required rows="2"></textarea></label><button class="btn btn-red" type="submit">Enviar recado</button></form></div></div>`;
  }catch(err){if(seq===memberRequest)$('#member-detail').innerHTML=empty(err.message)}
}
async function loadAdmin(){
  try{const d=await api('/api/kingdom/admin');
    $('#admin-stats').innerHTML=[['Perfis',d.stats.profiles],['Visitas',d.stats.visits],['Eventos',d.stats.events],['Talentos pendentes',d.stats.pending_talents]].map(([n,v])=>`<div><strong>${esc(v)}</strong><small>${n}</small></div>`).join('');
    $('#pending-talents').innerHTML=(d.pending_talents||[]).map(t=>`<div class="pending-talent"><strong>${esc(t.title)}</strong><div><button class="mini-button" type="button" data-modtalent="${esc(t.id)}" data-approve="true" aria-label="Aprovar">✓</button><button class="mini-button" type="button" data-modtalent="${esc(t.id)}" data-approve="false" aria-label="Recusar">×</button></div></div>`).join('')||'<p class="subtle">Sem envios pendentes.</p>';
    const growth=d.growth||[],max=Math.max(1,...growth.map(x=>x.members));$('#admin-growth').innerHTML=growth.map(x=>`<span style="height:${Math.max(3,Number(x.members)/max*100)}%" title="${esc(x.day)}: ${esc(x.members)} membros"></span>`).join('')||'<p class="subtle">Sem registros.</p>';
    $('#admin-popular').innerHTML='<h3>Perfis mais visitados</h3>'+(d.popular||[]).map((x,i)=>`<div class="audit-line">#${i+1} · ${esc(x.visits)} visitas</div>`).join('');
    $('#audit-list').innerHTML=(d.audit||[]).map(x=>`<div class="audit-line">${esc(x.action)} · ${esc(x.detail)} · ${esc(dateText(x.created_at))}</div>`).join('');
  }catch(err){toast('Administração indisponível',err.message)}
}
function needLogin(){if(state.me?.authenticated)return false;closeModal();location.hash='#meu-perfil';toast('Entre com Discord','Conecte sua conta para continuar.');return true}

/* ------------------------------------------------------------------ Eventos */
function bind(){
  document.addEventListener('error',e=>{const img=e.target;if(img instanceof HTMLImageElement&&/^https:\/\//i.test(img.src)&&!img.dataset.fallback){img.dataset.fallback='1';img.src=AV}},true);
  const nav=$('#nav-links'),toggle=$('#nav-toggle');
  const closeNav=()=>{nav.classList.remove('open');toggle.setAttribute('aria-expanded','false');$$('details[open]',nav).forEach(d=>d.open=false)};
  toggle.addEventListener('click',e=>{e.stopPropagation();const open=nav.classList.toggle('open');toggle.setAttribute('aria-expanded',String(open))});
  nav.addEventListener('click',e=>{if(e.target.closest('a'))closeNav()});
  $$('.nav-drop',nav).forEach(d=>d.addEventListener('toggle',()=>{if(d.open)$$('.nav-drop',nav).forEach(o=>{if(o!==d)o.open=false})}));
  document.addEventListener('click',e=>{if(!nav.contains(e.target)&&e.target!==toggle)closeNav();const p=$('#notifications-panel');if(!p.hidden&&!e.target.closest('.notif-wrap'))p.hidden=true});
  window.addEventListener('hashchange',()=>route());
  $('#theme-toggle').addEventListener('click',()=>{const t=document.documentElement.dataset.theme==='noite'?'dia':'noite';store.set('theme',t);applyTheme(t)});
  reduce.addEventListener?.('change',applyMotion);
  $('#notifications-toggle').addEventListener('click',async e=>{e.stopPropagation();if(needLogin())return;const p=$('#notifications-panel');p.hidden=!p.hidden;if(!p.hidden){try{await put('/api/kingdom/notifications/read',{});(state.me.notifications||[]).forEach(n=>n.seen=true);drawNotifications()}catch{}}});
  $('#search-members').addEventListener('input',()=>{state.membersShown=12;drawMembers()});$('#role-filter').addEventListener('change',()=>{state.membersShown=12;drawMembers()});$('#more-members').addEventListener('click',()=>{state.membersShown+=12;drawMembers()});
  $('#live-alert-toggle').addEventListener('click',()=>{alerts=!alerts;store.set('live-alerts',alerts);updateAlerts()});$('#live-refresh').addEventListener('click',()=>pollLive(true));
  const pf=$('#profile-form');pf.addEventListener('input',()=>{refreshPreview();scheduleSave()});pf.addEventListener('change',()=>{refreshPreview();scheduleSave()});pf.addEventListener('submit',saveMe);
  $('#banner-file').addEventListener('change',async e=>{try{const d=await upload(e.target.files[0],'banner');if(d){state.banner=d.id;refreshPreview();scheduleSave()}}catch(err){toast('Banner não enviado',err.message)}e.target.value=''});
  $('#logout').addEventListener('click',async()=>{try{await put('/auth/logout',{});location.assign('/')}catch(err){toast('Não foi possível sair',err.message)}});
  $('#open-talent').addEventListener('click',()=>{if(!needLogin())showModal('talent-modal')});
  document.addEventListener('click',async e=>{const t=e.target.closest('button, a, [data-close]');if(!t)return;try{
    if(t.matches('[data-member]'))return openMember(t.dataset.member);
    if(t.matches('[data-close]'))return closeModal();
    if(t.matches('[data-card-to]')){closeModal();window.RoyalNoel.cardTo=t.dataset.cardTo;return}
    if(t.matches('[data-rsvp]')){if(needLogin())return;const id=Number(t.dataset.rsvp);t.disabled=true;try{await put(`/api/kingdom/events/${id}/rsvp`,{join:!state.joined.includes(id)});state.loaded.delete('events');await loadEvents();toast(state.joined.includes(id)?'Presença confirmada!':'Presença cancelada')}finally{t.disabled=false}}
    else if(t.matches('[data-like]')){if(needLogin())return;await put(`/api/kingdom/talents/${t.dataset.like}/like`,{});await loadTalents()}
    else if(t.matches('[data-react]')){if(needLogin())return;await put(`/api/kingdom/member/${state.modalMember}/react`,{emoji:t.dataset.react});await openMember(state.modalMember)}
    else if(t.id==='follow-member'){if(needLogin())return;await put(`/api/kingdom/member/${state.modalMember}/follow`,{follow:t.dataset.follow==='true'});await openMember(state.modalMember)}
    else if(t.id==='copy-member'){const url=location.origin+t.dataset.link;try{await navigator.clipboard.writeText(url);toast('Link copiado')}catch{toast('Compartilhar perfil',url)}}
    else if(t.matches('[data-recado]')){await put(`/api/kingdom/recados/${t.dataset.recado}`,{approve:t.dataset.approve==='true'});await loadPending()}
    else if(t.matches('[data-modtalent]')){await put(`/api/kingdom/admin/talent/${t.dataset.modtalent}`,{approve:t.dataset.approve==='true'});await loadAdmin();await loadTalents()}
  }catch(err){toast('Ação não concluída',err.message)}});
  document.addEventListener('submit',async e=>{const f=e.target;if(!['send-recado','talent-form','admin-post','admin-event','admin-moderate'].includes(f.id))return;e.preventDefault();if(needLogin())return;const b=f.querySelector('button[type=submit]');if(b)b.disabled=true;try{
    const d=Object.fromEntries(new FormData(f));
    if(f.id==='send-recado'){await put(`/api/kingdom/member/${state.modalMember}/recado`,{body:d.body});f.reset();toast('Recado enviado','Aguardando aprovação do destinatário.');return}
    if(f.id==='talent-form'){const img=await upload($('#talent-image').files[0],'talent');await put('/api/kingdom/talents',{title:d.title,category:d.category,url:d.url,image_id:img?.id||null});f.reset();closeModal();toast('Talento enviado','A equipe vai analisar sua criação.');return}
    if(!state.me.staff)return;
    if(f.id==='admin-post'){await put('/api/kingdom/admin/post',d);state.loaded.delete('posts')}
    if(f.id==='admin-event'){const img=await upload($('#event-image').files[0],'event');const body={title:d.title,description:d.description,starts_at:new Date(d.starts_at).toISOString(),image_id:img?.id||null};if(d.id)body.id=Number(d.id);await put('/api/kingdom/admin/event',body);state.loaded.delete('events')}
    if(f.id==='admin-moderate')await put('/api/kingdom/admin/profile/'+encodeURIComponent(d.user_id),{action:d.action});
    f.reset();await loadAdmin();toast('Operação registrada');
  }catch(err){toast('Ação não concluída',err.message)}finally{if(b)b.disabled=false}});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'){closeNav();closeModal()}});
  const dialog=$('#gallery-dialog'),okArt=['familia.webp','lucky.webp','premiacao.webp','natal.webp','bruna-hero.webp'];
  $$('[data-gallery]').forEach(b=>b.addEventListener('click',()=>{if(!okArt.includes(b.dataset.gallery))return;$('#gallery-image').src=ART+b.dataset.gallery;$('#gallery-image').alt=b.dataset.caption||'Arte Royal';set('#gallery-caption',b.dataset.caption||'');dialog.showModal()}));
  $('[data-gallery-close]').addEventListener('click',()=>dialog.close());dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close()});
  document.addEventListener('visibilitychange',()=>{if(document.hidden)clearTimeout(liveTimer);else{pollLive();if(currentGroup==='eventos'){state.loaded.delete('events');once('events',loadEvents)}}});
}

/* API pública para royal-noel-fun.js */
window.RoyalNoel={toast,store,esc,avatar,api,preview,reduce,showModal,closeModal,openMember,get community(){return state.community},loadCommunity,onRoute(fn){routeListeners.push(fn)},get group(){return currentGroup},cardTo:null};

function init(){
  set('#year',new Date().getFullYear());
  applyTheme(store.get('theme',matchMedia('(prefers-color-scheme: dark)').matches?'noite':'dia'));
  applyMotion();snow();bind();updateAlerts();route(true);once('me',loadMe);
  if(preview){set('#live-status','Prévia local');set('#home-live-status','O mural será preenchido pelo servidor.');$('#live-feed').innerHTML=empty('Sem conexão com o bot nesta prévia.')}else pollLive();
}
try{init()}catch(err){console.error('Royal Noel',err);toast('Portal','Uma parte da interface não carregou.')}
})();
