(() => {
  'use strict';

  const $ = (s, r=document) => r.querySelector(s);
  const $$ = (s, r=document) => [...r.querySelectorAll(s)];
  const nav = $('#site-nav');
  const navToggle = $('#nav-toggle');
  navToggle?.addEventListener('click', () => nav.classList.toggle('open'));
  nav?.addEventListener('click', (e) => { if (e.target.closest('a')) nav.classList.remove('open'); });

  window.addEventListener('load', () => {
    setTimeout(() => $('#loading-screen')?.classList.add('hidden'), 500);
  });

  const quickLinks = [
    { id:'membros', icon:'family', title:'Família', text:'Conheça integrantes, clima e história da Royal.' },
    { id:'lucky', icon:'lucky', title:'Lucky Blocks', text:'Painéis, prêmios e destaques da sorte natalina.' },
    { id:'cartoes', icon:'cards', title:'Cartinhas', text:'Envie cartas pelo site para o canal ou por DM.' },
    { id:'royal-tv', icon:'tv', title:'Royal TV', text:'Destaques, conteúdos e bastidores da temporada.' },
    { id:'galeria', icon:'gallery', title:'Galeria', text:'Arte, banners e momentos da Família no Natal.' },
    { id:'eventos', icon:'events', title:'Eventos', text:'Acompanhe desafios, sorteios e encontros especiais.' },
    { id:'perfis', icon:'profile', title:'Perfis', text:'Veja títulos, estilos e informações dos membros.' },
    { id:'equipe', icon:'staff', title:'Equipe', text:'Liderança e cargos administrativos do servidor.' },
  ];
  const members = [
    ['Bruna','Rainha da Família','Carinhosa, forte e o centro da casa Royal.'],
    ['Sants','Fundador','Dono da Família e peça central da história Royal.'],
    ['Kananda','Voz da Royal','Tagarela, cantora e presença caótica do bem.'],
    ['Lívia','Madame ruiva','Elegante, ruiva e cheia de presença.'],
    ['Golgos','Influencer','Energia forte, gravações e presença marcante.'],
    ['Snow','Agente CGEX','Reservado, firme e estratégico.'],
    ['Mateus','Melhor vendedor','Admin geral do E.B e referência de vendas.'],
    ['Bebeca','Royal sweetheart','Esposa do Kiev, leve e acolhedora.'],
    ['Nayanna','Luxuosa','Loira e sempre no clima premium da Royal.'],
    ['Rafael','Membro oficial','Parte da nova fase da família.'],
    ['Ph','Membro oficial','Presença jovem e participativa.'],
    ['Pato','Off clássico','Mais quieto, mas parte da essência da casa.'],
  ];
  const staff = [
    {role:'Manager', icon:'role-manager', text:'Direção e organização geral', people:['Dezin Shoder','Kyra','Rafa']},
    {role:'Administrador', icon:'role-administrador', text:'Gestão e administração', people:['kananda']},
    {role:'Coordenador', icon:'role-coordenador', text:'Coordenação das equipes', people:['Hanz']},
    {role:'Supervisor', icon:'role-supervisor', text:'Acompanhamento operacional', people:[]},
    {role:'Moderador', icon:'role-moderador', text:'Segurança e convivência', people:[]},
    {role:'Estagiário', icon:'role-estagiario', text:'Formação e apoio à equipe', people:['elizzery']},
  ];
  const titles = [
    ['👑 Rainha da Casa','Bruna'],['🔥 Influencer Royal','Golgos'],['🛡️ Guarda da CGEX','Snow'],['🎤 Voz da Família','Kananda'],['💼 Vendedor Lendário','Mateus'],['🎀 Madame Royal','Lívia']
  ];
  const tvItems = [
    ['Clipes da semana','Trechos, novidades e cenas da temporada Royal.'],
    ['Making of dos banners','Veja como a identidade visual ganha vida.'],
    ['Highlights da Lucky','Conquistas e prêmios especiais da comunidade.']
  ];
  const eventItems = [
    ['Correio coletivo','Campanha para membros trocarem cartinhas e memórias.'],
    ['Festival de inverno Royal','Uma nova aba para atividades da temporada.'],
    ['Noite de revelações','Anúncios, ranking e destaques do servidor.']
  ];

  function createQuickCards(){
    const grid = $('#quick-grid'); if(!grid) return;
    grid.innerHTML = quickLinks.map(item => `
      <a class="quick-card" href="#${item.id}">
        <img src="/assets/royal-christmas/site-icons/${item.icon}.svg" alt="">
        <h4>${item.title}</h4>
        <p>${item.text}</p>
        <span>Abrir seção →</span>
      </a>`).join('');
  }
  function initials(name){return name.split(/\s+/).slice(0,2).map(s=>s[0]).join('').toUpperCase()}
  function createMembers(){
    const grid = $('#members-grid'); if(!grid) return;
    grid.innerHTML = members.map(([name, role, text]) => `
      <article class="member-card">
        <div class="member-head"><div class="avatar">${initials(name)}</div><div><h4>${name}</h4><div class="meta">${role}</div></div></div>
        <p>${text}</p>
        <div class="chips"><span class="chip">Família Royal</span><span class="chip">Natal 2026</span></div>
      </article>`).join('');
  }
  function createStaff(){
    const grid = $('#staff-grid'); if(!grid) return;
    grid.innerHTML = staff.map(item => `
      <article class="staff-card">
        <img src="/assets/royal-christmas/site-icons/${item.icon}.svg" alt="">
        <div>
          <h4>${item.role}</h4>
          <p>${item.text}</p>
          <ul>${(item.people.length ? item.people : ['Sem integrantes listados']).map(name => `<li>${name}</li>`).join('')}</ul>
        </div>
      </article>`).join('');
  }
  function createMiniLists(){
    $('#tv-grid').innerHTML = tvItems.map(([title,text],i) => `<article class="feature-card"><h4>${title}</h4><p>${text}</p><div class="chips"><span class="chip gold">Royal TV</span><span class="chip">Bloco ${i+1}</span></div></article>`).join('');
    $('#event-grid').innerHTML = eventItems.map(([title,text],i) => `<article class="feature-card"><h4>${title}</h4><p>${text}</p><div class="chips"><span class="chip gold">Evento</span><span class="chip">Temporada ${i+1}</span></div></article>`).join('');
    $('#title-grid').innerHTML = titles.map(([t,n]) => `<article class="title-card"><div class="chip gold">${t}</div><p>${n}</p></article>`).join('');
  }
  createQuickCards(); createMembers(); createStaff(); createMiniLists();

  // Active nav highlighting
  const navLinks = $$('#site-nav a');
  const sections = navLinks.map(a => $(a.getAttribute('href'))).filter(Boolean);
  const obs = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if(entry.isIntersecting){
        navLinks.forEach(a => a.classList.toggle('is-active', a.getAttribute('href') === '#' + entry.target.id));
      }
    });
  }, { rootMargin:'-40% 0px -45% 0px', threshold:0 });
  sections.forEach(s => obs.observe(s));

  // Card composer
  const canvas = $('#card-canvas');
  const ctx = canvas?.getContext('2d');
  const state = {
    template:'royal', mode:'canal', toName:'Família Royal', toId:'', signature:'Bruna', message:'Que o seu Natal seja leve, bonito e cheio de momentos especiais. A casa Royal deseja carinho, amizade e muita paz para você ❤️', anonymous:false
  };
  const templateBg = {
    royal:['#24131c','#822740','#f3d17d'],
    aurora:['#0e2a33','#294d58','#7cf2cf'],
    carta:['#3b1d18','#d9b26b','#fff0d1'],
    vila:['#17302e','#3b705f','#f7e7ba']
  };
  const fields = {
    template: $('#card-template'),
    mode: $('#card-mode'),
    search: $('#member-search'),
    to: $('#card-to'),
    signature: $('#card-signature'),
    message: $('#card-message'),
    anonymous: $('#card-anonymous'),
    resultBox: $('#search-results'),
    status: $('#card-status')
  };
  Object.entries({template:'template', mode:'mode', signature:'signature', message:'message'}).forEach(([id,key]) => fields[id].addEventListener('input',e=>{state[key]=e.target.value; renderCard();}));
  fields.anonymous.addEventListener('change', e => state.anonymous = e.target.checked);
  fields.mode.addEventListener('change', e => { state.mode = e.target.value; fields.search.closest('.field').classList.toggle('hidden', e.target.value !== 'dm'); });
  function wrapText(c,text,x,y,maxWidth,lineHeight,maxLines=7){
    const words=text.split(/\s+/); let line='', lines=[];
    for(const word of words){ const test=(line?line+' ':'')+word; if(c.measureText(test).width>maxWidth && line){ lines.push(line); line=word; if(lines.length===maxLines-1) break; } else line=test; }
    if(line) lines.push(line);
    lines.slice(0,maxLines).forEach((ln,i)=> c.fillText(ln,x,y+i*lineHeight));
  }
  function gradient(colors){ const g=ctx.createLinearGradient(0,0,canvas.width,canvas.height); g.addColorStop(0,colors[0]); g.addColorStop(.65,colors[1]); g.addColorStop(1,colors[2]); return g; }
  function drawStars(n=25){ for(let i=0;i<n;i++){ const x=Math.random()*canvas.width, y=Math.random()*canvas.height*.65, r=Math.random()*2.6+0.8; ctx.fillStyle='rgba(255,255,255,.75)'; ctx.beginPath(); ctx.arc(x,y,r,0,Math.PI*2); ctx.fill(); }}
  function drawCardFrame(){ ctx.fillStyle='rgba(255,255,255,.08)'; roundRect(40,40,canvas.width-80,canvas.height-80,42,true); ctx.strokeStyle='rgba(241,203,115,.5)'; ctx.lineWidth=3; roundRect(58,58,canvas.width-116,canvas.height-116,34,false); }
  function roundRect(x,y,w,h,r,fill){ ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); if(fill) ctx.fill(); else ctx.stroke(); }
  function renderCard(){
    if(!ctx) return;
    const colors = templateBg[state.template] || templateBg.royal;
    ctx.clearRect(0,0,canvas.width,canvas.height);
    ctx.fillStyle = gradient(colors); ctx.fillRect(0,0,canvas.width,canvas.height);
    drawStars();
    ctx.fillStyle='rgba(255,255,255,.08)';
    for(let i=0;i<6;i++){ ctx.beginPath(); ctx.arc(120+i*170,120+(i%2)*50,38,0,Math.PI*2); ctx.fill(); }
    drawCardFrame();
    ctx.fillStyle='#f5d98e'; ctx.font='700 30px Trebuchet MS'; ctx.fillText('Família ROYAL • Correio Natalino',92,108);
    ctx.fillStyle='#fff8ef'; ctx.font='700 56px Trebuchet MS'; ctx.fillText('Feliz Natal!',92,176);
    ctx.font='600 30px Trebuchet MS'; ctx.fillStyle='#f7ecdf'; ctx.fillText(`Para: ${state.toName || 'Família Royal'}`,92,230);
    ctx.font='28px Trebuchet MS'; ctx.fillStyle='#f5e2da'; wrapText(ctx,state.message,92,290,canvas.width-184,42,7);
    ctx.fillStyle='#f1cb73'; ctx.font='italic 600 42px Georgia'; ctx.fillText(state.anonymous ? 'Com carinho, alguém especial' : `Com carinho, ${state.signature || 'Família Royal'}`,92,canvas.height-110);
    ctx.fillStyle='rgba(255,255,255,.12)'; roundRect(canvas.width-270,90,170,170,28,true);
    ctx.fillStyle='#f1cb73'; ctx.font='700 84px Trebuchet MS'; ctx.fillText('R',canvas.width-204,198);
    ctx.font='600 18px Trebuchet MS'; ctx.fillStyle='#fff2cf'; ctx.fillText(state.template.toUpperCase(),canvas.width-242,236);
  }
  renderCard();

  let searchTimer = 0;
  fields.search?.addEventListener('input', () => {
    const q = fields.search.value.trim();
    state.toName = q || 'Família Royal'; state.toId=''; renderCard();
    clearTimeout(searchTimer);
    if(q.length < 2){ fields.resultBox.innerHTML=''; return; }
    searchTimer = setTimeout(async () => {
      try{
        const r = await fetch('/api/cartinhas/membros?q=' + encodeURIComponent(q), {credentials:'include'});
        if(!r.ok){ throw new Error('Faça login no portal para pesquisar membros.'); }
        const data = await r.json();
        fields.resultBox.innerHTML = (data.membros || []).map(m => `<button type="button" class="result-item" data-id="${m.id}" data-name="${m.nome}"><div><b>${m.nome}</b><span>@${m.usuario}</span></div><small>${m.dm ? 'DM disponível' : 'somente canal'}</small></button>`).join('') || '<div class="result-item"><div><b>Nada encontrado</b><span>Tente outro nome.</span></div></div>';
      }catch(err){ fields.resultBox.innerHTML = `<div class="result-item"><div><b>Aviso</b><span>${err.message}</span></div></div>`; }
    }, 320);
  });
  fields.resultBox?.addEventListener('click', e => {
    const btn = e.target.closest('[data-id]'); if(!btn) return;
    state.toId = btn.dataset.id; state.toName = btn.dataset.name; fields.search.value = btn.dataset.name; fields.resultBox.innerHTML = ''; renderCard();
  });

  async function blobToDataURL(blob){ return await new Promise(res => { const fr = new FileReader(); fr.onload = () => res(fr.result); fr.readAsDataURL(blob); }); }
  async function canvasDataURL(){ return await blobToDataURL(await new Promise(resolve => canvas.toBlob(resolve, 'image/png', 0.96))); }
  $('#download-card')?.addEventListener('click', () => {
    renderCard();
    const a = document.createElement('a'); a.href = canvas.toDataURL('image/png'); a.download = 'cartinha-royal-natal.png'; a.click();
  });
  $('#send-card')?.addEventListener('click', async () => {
    renderCard();
    fields.status.textContent = 'Enviando cartinha…';
    try{
      const image = await canvasDataURL();
      const payload = { modo: state.mode, imagem: image, mensagem: state.message, assinatura: state.signature, anonima: state.anonymous };
      if(state.mode === 'dm') payload.para = state.toId;
      const r = await fetch('/api/cartinhas/enviar', { method:'POST', credentials:'include', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload)});
      const data = await r.json().catch(() => ({}));
      if(!r.ok) throw new Error(data.detail || 'Não consegui enviar a cartinha agora.');
      fields.status.innerHTML = `✅ Cartinha enviada com sucesso${data.para ? ` para <b>${data.para}</b>` : ''}.`;
    }catch(err){ fields.status.textContent = '❌ ' + err.message; }
  });

  // try config load for cartinhas
  (async () => {
    try {
      const r = await fetch('/api/cartinhas/config', {credentials:'include'});
      if (!r.ok) throw new Error();
      const data = await r.json();
      $('#composer-note').textContent = data.canal ? `Canal conectado: ${data.canal_nome}. Você pode publicar no servidor ou mandar por DM.` : 'Você pode preparar sua cartinha e enviar assim que o canal for configurado.';
    } catch {
      $('#composer-note').textContent = 'Faça login no portal para pesquisar membros e enviar cartinhas pelo site.';
    }
  })();
})();