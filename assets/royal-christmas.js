/* Royal Christmas: progressive enhancement; no writes to Discord or PostgreSQL. */
(() => {
  'use strict';
  const $ = (s, root = document) => root.querySelector(s);
  const $$ = (s, root = document) => Array.from(root.querySelectorAll(s));
  const scriptUrl = document.currentScript?.src || new URL('assets/royal-christmas.js', document.baseURI).href;
  const asset = name => new URL(`royal-christmas/${name}`, scriptUrl).href;
  const prefix = 'royal:christmas:2026:';
  const get = (key, fallback) => {try { const val = localStorage.getItem(prefix+key); return val === null ? fallback : JSON.parse(val); } catch { return fallback; }};
  const set = (key, value) => {try {localStorage.setItem(prefix+key, JSON.stringify(value));} catch { /* private browsing/storage disabled */ }};
  const daySP = () => {const parts = new Intl.DateTimeFormat('en-CA',{timeZone:'America/Sao_Paulo',year:'numeric',month:'numeric',day:'numeric',hour:'numeric',hourCycle:'h23'}).formatToParts(new Date());return Object.fromEntries(parts.map(p=>[p.type,Number(p.value)]));};
  const preview = document.body.dataset.royalPreview === 'true';
  const nav = $('#nav-links') || $('#menu-principal');
  const menu = $('#nav-toggle') || $('#menu-toggle');
  const header = menu?.parentElement;
  const closeMenu = () => {header?.classList.remove('royal-menu-open');menu?.setAttribute('aria-expanded','false');};
  if (menu && nav) {
    menu.addEventListener('click', () => { const open = header.classList.toggle('royal-menu-open');menu.setAttribute('aria-expanded',String(open)); });
    nav.addEventListener('click', e => { if (e.target.closest('a')) {closeMenu();$$('details[open]',nav).forEach(d=>d.open=false);} });
    document.addEventListener('click', e=>{if (!header.contains(e.target)) {closeMenu();$$('details[open]',nav).forEach(d=>d.open=false);}});
    document.addEventListener('keydown',e=>{if(e.key==='Escape'){closeMenu();$$('details[open]',nav).forEach(d=>d.open=false);}});
    const mark = () => { const hash=location.hash||'#inicio';$$('a',nav).forEach(a=>{if(a.hash===hash&&a.pathname===location.pathname)a.setAttribute('aria-current','true');else a.removeAttribute('aria-current');});};
    window.addEventListener('hashchange',mark);mark();
  }
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const motion = $('#christmas-motion');
  let effects = get('effects',!reduced.matches) === true;
  const hero = $('.christmas-hero');
  if(hero){
    const snow = document.createElement('div');snow.className='royal-snow';snow.setAttribute('aria-hidden','true');
    for(let i=0;i<26;i++){const flake=document.createElement('i');flake.style.setProperty('--x',`${(i*37)%100}%`);flake.style.setProperty('--s',`${3+i%4}px`);flake.style.setProperty('--o',String(.25+(i%5)*.12));flake.style.setProperty('--t',`${8+i%8}s`);flake.style.setProperty('--d',`${-(i*1.39)}s`);flake.style.setProperty('--dx',`${(i%2?1:-1)*(20+i*2)}px`);snow.append(flake);}hero.append(snow);
    const now=daySP(); hero.dataset.period = now.hour < 6 || now.hour >= 19 ? 'noite' : now.hour >= 17 ? 'entardecer' : 'dia';
  }
  function applyEffects(){document.body.classList.toggle('royal-no-motion',!effects||reduced.matches);motion?.setAttribute('aria-pressed',String(effects&&!reduced.matches));motion?.setAttribute('title',reduced.matches?'Movimento reduzido pelo sistema':effects?'Desativar efeitos':'Ativar efeitos');}
  applyEffects();motion?.addEventListener('click',()=>{effects=!effects;set('effects',effects);applyEffects();});reduced.addEventListener?.('change',applyEffects);
  // Personal preview only. Limits ensure untrusted localStorage is never rendered as HTML.
  const positions=[[49,36],[39,42],[57,43],[36,51],[49,53],[63,51],[29,62],[42,63],[57,63],[72,66],[22,77],[38,78],[51,76],[66,79],[80,78],[47,88]];
  const ornamentMap={bell:'🔔',star:'⭐',bow:'🎀',flake:'❄️'};
  const ornamentBox=$('#christmas-ornaments');
  const treeStatus=$('#christmas-tree-status');
  const saved=get('tree',[]);
  let ornaments=Array.isArray(saved)?saved.filter(v=>Object.hasOwn(ornamentMap,v)).slice(0,positions.length):[];
  function renderTree(){if(!ornamentBox)return;ornamentBox.replaceChildren();ornaments.forEach((v,i)=>{const item=document.createElement('span');item.className='royal-ornament';item.textContent=ornamentMap[v];item.style.left=positions[i][0]+'%';item.style.top=positions[i][1]+'%';ornamentBox.append(item);});if(treeStatus)treeStatus.textContent=`${ornaments.length} de ${positions.length} enfeites colocados na sua árvore pessoal.`;$$('[data-ornament]').forEach(b=>b.disabled=ornaments.length>=positions.length);}
  renderTree();$$('[data-ornament]').forEach(b=>b.addEventListener('click',()=>{if(!Object.hasOwn(ornamentMap,b.dataset.ornament)||ornaments.length>=positions.length)return;ornaments.push(b.dataset.ornament);set('tree',ornaments);renderTree();}));$('#christmas-reset-tree')?.addEventListener('click',()=>{ornaments=[];set('tree',ornaments);renderTree();});
  const notes=['O melhor presente é estar juntos.','Que hoje tenha um motivo para sorrir.','Compartilhe uma lembrança da Família.','Pequenos gestos fazem grandes histórias.','Que a nossa união cresça a cada dia.','Um bilhete carinhoso pode mudar o dia de alguém.','Agradeça a quem esteve ao seu lado.','Hoje é dia de criar novas memórias.','A música deixa a festa ainda mais bonita.','Celebre a criatividade de alguém.','Um abraço, mesmo virtual, faz diferença.','Que a luz do Natal chegue a todos.','A Royal é feita de pessoas, não de títulos.','Reserve um momento para descansar.','Cada integrante deixa sua marca.','Que a amizade seja sempre bem-vinda.','Compartilhe sua arte ou uma história.','Que nunca falte espaço para novas ideias.','Lembre de uma conquista deste ano.','Uma boa conversa já é um presente.','Que as diferenças sejam respeitadas.','Prepare uma mensagem para alguém especial.','Amanhã é tempo de celebrar juntos.','Feliz Natal! Com carinho, Família Royal.'];
  const calendar=$('#christmas-calendar'), note=$('#christmas-calendar-note');
  const openedRaw=get('calendar',[]);let opened=Array.isArray(openedRaw)?new Set(openedRaw.filter(n=>Number.isInteger(n)&&n>=1&&n<=24)):new Set();
  function renderCalendar(){if(!calendar)return;const now=daySP(),limit=now.year>2026?24:now.year<2026||now.month<12?0:Math.min(24,now.day);calendar.replaceChildren();for(let d=1;d<=24;d++){const btn=document.createElement('button');btn.type='button';btn.disabled=d>limit;btn.setAttribute('aria-label',`${d} de dezembro${d>limit?', ainda fechado':''}`);btn.setAttribute('aria-pressed',String(opened.has(d)));btn.append(document.createTextNode(String(d)));const icon=document.createElement('small');icon.setAttribute('aria-hidden','true');icon.textContent=d>limit?'🔒':opened.has(d)?'✓':'🎁';btn.append(icon);btn.addEventListener('click',()=>{opened.add(d);set('calendar',[...opened]);btn.setAttribute('aria-pressed','true');icon.textContent='✓';if(note)note.textContent=`${d}/12 · ${notes[d-1]}`;});calendar.append(btn);}}
  renderCalendar();
  // Native gallery with keyboard and Escape support.
  const dialog=$('#christmas-gallery-dialog'),photo=$('#christmas-gallery-image'),caption=$('#christmas-gallery-caption');
  const allowedImages=new Set(['familia.webp','lucky.webp','premiacao.webp']);
  $$('[data-gallery]').forEach(b=>b.addEventListener('click',()=>{if(!dialog||!photo||!caption||!allowedImages.has(b.dataset.gallery))return;photo.src=asset(b.dataset.gallery);photo.alt=b.dataset.caption||'Arte da Família Royal';caption.textContent=photo.alt;if(typeof dialog.showModal==='function')dialog.showModal();else dialog.setAttribute('open','');}));
  $('[data-christmas-close]')?.addEventListener('click',()=>{if(dialog?.open)dialog.close();});
  dialog?.addEventListener('click',e=>{if(e.target===dialog)dialog.close();});
  // Curated public video list. No third-party iframe or auto-play, URLs validated.
  async function videos(){const target=$('#christmas-videos');if(!target||location.protocol==='file:')return;try{const r=await fetch(asset('conteudo.json'),{credentials:'same-origin'});if(!r.ok)return;const data=await r.json();if(!Array.isArray(data.videos))return;const items=[];for(const v of data.videos.slice(0,12)){try{const u=new URL(v.url);if(u.protocol!=='https:'||!['youtube.com','www.youtube.com','youtu.be','twitch.tv','www.twitch.tv'].includes(u.hostname)||typeof v.titulo!=='string')continue;const a=document.createElement('a');a.href=u.href;a.target='_blank';a.rel='noopener noreferrer';a.textContent='▶ '+v.titulo.slice(0,120)+' ↗';items.push(a);}catch{}}if(items.length)target.replaceChildren(...items);}catch{}}
  videos();
  // In a standalone preview, show truthful offline states instead of fake data or login.
  if(preview){
    const unavailable={'#member-status':'Prévia local · sem sincronização','#members-grid':'A lista do Discord aparece quando o portal estiver conectado. Veja os personagens abaixo.','#badges-grid':'As insígnias serão carregadas pelo portal conectado.','#podium':'Ranking indisponível nesta prévia local.','#ranking-list':'Sem dados do servidor.','#benefits-grid':'Benefícios oficiais serão carregados pelo portal.','#calendar-grid':'A agenda de eventos depende do servidor.','#event-grid':'Nenhum evento consultado nesta prévia.','#posts-grid':'O diário será preenchido pelas publicações da equipe.','#talents-grid':'Talentos são carregados do portal conectado.','#team-groups':'A equipe depende dos dados do Discord.','#official-creators':'Criadores oficiais serão carregados no site conectado.','#oauth-note':'O login exige a implantação no servidor original.'};
    Object.entries(unavailable).forEach(([id,msg])=>{const e=$(id);if(e){e.textContent=msg;if(id!=='#member-status'&&id!=='#oauth-note')e.classList.add('empty');}});
    $$('[data-preview-link]').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();$('#meu-perfil')?.scrollIntoView();}));
    $('#open-talent')?.addEventListener('click',()=>{const e=$('#talent-modal');if(e){e.hidden=false;const form=$('#talent-form');if(form)form.querySelectorAll('input,button,select').forEach(el=>el.disabled=true);}});
    $$('[data-close]').forEach(b=>b.addEventListener('click',()=>{const m=b.closest('.modal');if(m)m.hidden=true;}));
    for(const id of ['notifications-toggle','sound-toggle','cal-prev','cal-next','search-members','role-filter']){const e=$('#'+id);if(e){e.disabled=true;e.title='Disponível no portal conectado';}}
  }
  if (!preview && document.body.dataset.royalPage !== 'admin') {
    // Legacy frontend scripts can be absent from a deployment. No guessed endpoints.
    // If they remain unavailable, replace only unchanged loading messages after 12 s.
    window.addEventListener('load',()=>{setTimeout(()=>{$$('.empty,.empty-state').forEach(e=>{if(/^(Carregando|Sincronizando|Buscando|Preparando|Conectando)/i.test(e.textContent.trim()))e.textContent='Não foi possível carregar os dados. Verifique a conexão do portal e tente atualizar a página.';});},12000);});
  }
})();
