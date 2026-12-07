/* ==========================================================================
   ROYAL CHRISTMAS WORLD 2026 · núcleo da Fase A
   - Loader “Portal de Inverno” com progresso real dos recursos críticos
   - Roteador de áreas (hash), com deep links, aliases antigos e voltar/avançar
   - Navegação agrupada (desktop), barra compacta e menu completo (celular)
   - Mundo Royal: mapa 2D da vila + lista acessível de destinos
   - Destaques reais da home (mural e próximo evento)
   Carregado antes de royal26.js. Não faz requisições próprias à API: a home
   recebe os dados que royal26.js já busca, via eventos “rw:data”.
   ========================================================================== */
(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const root = document.documentElement;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches || document.documentElement.classList.contains('rw-reduce');

  /* ------------------------------ preferências deste aparelho (Configurações) */
  const PREF_PADRAO = Object.freeze({ qualidade: 'auto', animacoes: true, neve: true, modo3d: false, intro: 'sessao' });
  const RoyalPrefs = window.RoyalPrefs = (() => {
    const ler = () => { try { return { ...PREF_PADRAO, ...(JSON.parse(localStorage.getItem('rw:prefs') || '{}') || {}) }; } catch { return { ...PREF_PADRAO }; } };
    let atual = ler();
    const aplicar = () => {
      const d = document.documentElement;
      d.classList.toggle('rw-reduce', atual.animacoes === false);
      let rwcNao = false; try { rwcNao = localStorage.getItem('rwc:animar') === 'nao'; } catch { /* */ }
      d.classList.toggle('rwc-static', atual.animacoes === false || rwcNao); // respeita também a escolha feita no editor de cosméticos
      d.classList.toggle('rw-sem-neve', atual.neve === false);
    };
    const salvar = () => { try { localStorage.setItem('rw:prefs', JSON.stringify(atual)); } catch { /* armazenamento indisponível */ } };
    return {
      padrao: PREF_PADRAO,
      get: (k) => (k ? atual[k] : { ...atual }),
      set(k, v) { if (!(k in PREF_PADRAO)) return; atual = { ...atual, [k]: v }; salvar(); aplicar(); dispatchEvent(new CustomEvent('rw:prefs', { detail: { ...atual, chave: k } })); },
      reset() { atual = { ...PREF_PADRAO }; try { localStorage.removeItem('rw:prefs'); } catch { /* */ } aplicar(); dispatchEvent(new CustomEvent('rw:prefs', { detail: { ...atual, chave: '*' } })); },
      /** qualidade pedida ao 3D: 'economico' | 'auto' | 'alta' */
      qualidade3d() {
        const q = atual.qualidade;
        if (q === 'economico' || (q === 'auto' && navigator.connection?.saveData)) return 'economico';
        return q === 'cinematografico' ? 'alta' : 'auto';
      },
    };
  })();
  const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const icon = (n, cls = 'rw-ic') => `<svg class="${cls}" aria-hidden="true"><use href="#rw-${n}"/></svg>`;
  const session = {
    get(k) { try { return sessionStorage.getItem(k); } catch { return null; } },
    set(k, v) { try { sessionStorage.setItem(k, v); } catch { /* modo privado */ } },
  };

  /* ---------------------------------------------------------- áreas */
  const AREAS = {
    inicio: { label: 'Início', icon: 'inicio', desc: 'A entrada da casa Royal' },
    mundo: { label: 'Mundo Royal', icon: 'mundo', desc: 'O mapa da vila de inverno' },
    membros: { label: 'Família', icon: 'familia', desc: 'Quem está na casa', group: 'familia' },
    equipe: { label: 'Equipe', icon: 'equipe', desc: 'O Conselho Royal', group: 'familia' },
    'meu-perfil': { label: 'Meu perfil', icon: 'perfil', desc: 'Sua vitrine na Família', group: 'familia' },
    notificacoes: { label: 'Notificações', icon: 'notificacoes', desc: 'Avisos que você recebe no Discord', group: 'familia' },
    lucky: { label: 'Lucky Blocks', icon: 'lucky', desc: 'Conquistas da câmara dos tesouros', group: 'temporada' },
    cartoes: { label: 'Correio', icon: 'correio', desc: 'Cartinhas para a Família', group: 'temporada' },
    eventos: { label: 'Eventos', icon: 'eventos', desc: 'O que acontece na praça', group: 'temporada' },
    arvore: { label: 'Árvore comunitária', icon: 'arvore', desc: 'Pendure seu enfeite', group: 'temporada' },
    jogos: { label: 'Royal Games', icon: 'jogos', desc: 'Memória natalina', group: 'temporada' },
    colecao: { label: 'Coleção', icon: 'colecao', desc: 'Suas lembranças da temporada', group: 'familia' },
    quarto: { label: 'Meu quarto', icon: 'quarto', desc: 'Seu cantinho na vila', group: 'familia' },
    configuracoes: { label: 'Configurações', icon: 'configuracoes', desc: 'Preferências deste aparelho', group: 'familia' },
    'royal-tv': { label: 'Royal TV', icon: 'royal-tv', desc: 'Vídeos e bastidores', group: 'memorias' },
    galeria: { label: 'Museu Royal', icon: 'galeria', desc: 'Artes e memórias da temporada', group: 'memorias' },
  };
  // Endereços antigos continuam funcionando.
  const ALIASES = { personagens: 'membros', talentos: 'membros', 'amigo-secreto': 'cartoes', advento: 'eventos', comunidade: 'membros', familia: 'membros', 'vila-de-natal': 'mundo', vila: 'mundo', mapa: 'mundo', correio: 'cartoes', agenda: 'eventos', tv: 'royal-tv', pings: 'notificacoes', avisos: 'notificacoes', museu: 'galeria', games: 'jogos', lembrancas: 'colecao', 'meu-quarto': 'quarto', config: 'configuracoes', preferencias: 'configuracoes', ajustes: 'configuracoes' };

  /* ---------------------------------------------------------- loader */
  const loader = (() => {
    const el = $('#loader');
    const finishPage = () => { document.body.classList.remove('rw-locked'); document.body.classList.add('is-ready'); };
    if (!el || root.classList.contains('rw-intro-seen') || getComputedStyle(el).display === 'none') {
      el?.remove(); finishPage();
      return { done: Promise.resolve() };
    }
    document.body.classList.add('rw-locked');
    const msg = $('#loader-msg', el); const arc = $('.rw-arc', el);
    const light = reduced || matchMedia('(max-width: 720px)').matches || navigator.connection?.saveData || (navigator.deviceMemory && navigator.deviceMemory < 4);
    if (light) el.classList.add('is-light');
    else {
      const sky = $('.rw-loader__sky', el); const sparks = $('.rw-loader__sparks', el);
      sky.innerHTML = Array.from({ length: 34 }, () => `<i style="--x:${(Math.random() * 100).toFixed(1)}%;--y:${(Math.random() * 90).toFixed(1)}%;--s:${(1 + Math.random() * 3).toFixed(1)}px;--o:${(.25 + Math.random() * .6).toFixed(2)};--d:${(3 + Math.random() * 4).toFixed(1)}s;--dl:${(-Math.random() * 4).toFixed(1)}s;--dx:${(Math.random() * 40 - 20).toFixed(0)}px"></i>`).join('');
      sparks.innerHTML = Array.from({ length: 16 }, (_, i) => { const a = (i / 16) * Math.PI * 2; const r = 160 + Math.random() * 120; return `<i style="--fx:${(Math.cos(a) * r).toFixed(0)}px;--fy:${(Math.sin(a) * r).toFixed(0)}px;--dl:${(Math.random() * .35).toFixed(2)}s"></i>`; }).join('');
    }
    const MSGS = ['Acendendo as luzes da Royal…', 'Preparando nossa casa…', 'Organizando os presentes…', 'Abrindo as portas da Família…', 'Seja bem-vindo ao nosso Natal!'];
    // Recursos críticos reais. Nada de API, modelos ou áudio: eles carregam depois.
    const hero = $('.hero__slide.is-active img');
    const tasks = [];
    const measurable = !!document.fonts?.load;
    if (measurable) {
      tasks.push(document.fonts.load('600 40px "Royal Display"'), document.fonts.load('400 16px "Royal Text"'));
    } else el.classList.add('is-indeterminate');
    tasks.push(hero && !hero.complete ? new Promise((r) => { hero.addEventListener('load', r, { once: true }); hero.addEventListener('error', r, { once: true }); }) : Promise.resolve());
    tasks.push(document.readyState === 'loading' ? new Promise((r) => document.addEventListener('DOMContentLoaded', r, { once: true })) : Promise.resolve());
    let done = 0; let finished = false;
    // Fase H: filme do Portal de Inverno (Blender) — só no computador, sem economia de dados nem movimento reduzido.
    // A vila acende e as portas da mansão se abrem; se o vídeo não começar logo, fica a animação do brasão.
    let filmP = Promise.resolve(); let filmMsg = null;
    if (!light && innerWidth > 720) {
      const film = document.createElement('video');
      film.className = 'rw-loader__film'; film.muted = true; film.playsInline = true; film.preload = 'auto'; film.setAttribute('aria-hidden', 'true');
      film.poster = '/assets/royal-world/heroi/intro-portal-poster.webp';
      film.innerHTML = '<source src="/assets/royal-world/heroi/intro-portal.mp4" type="video/mp4"><source src="/assets/royal-world/heroi/intro-portal.webm" type="video/webm">';
      el.prepend(film);
      filmMsg = document.createElement('p'); filmMsg.className = 'rw-loader__msg-film'; filmMsg.setAttribute('aria-hidden', 'true'); el.append(filmMsg);
      let fim; filmP = new Promise((r) => { fim = r; });
      film.addEventListener('playing', () => el.classList.add('has-film'), { once: true });
      film.addEventListener('ended', () => fim());
      film.addEventListener('timeupdate', () => { if (film.duration && film.currentTime > film.duration - 0.4) fim(); }); // a porta já está toda iluminada: a transição começa
      film.addEventListener('error', () => fim(), true);
      setTimeout(() => film.play().catch(() => fim()), 450); // primeiro o brasão desperta (cena A, em CSS)
      setTimeout(() => { if (!el.classList.contains('has-film')) { fim(); film.remove(); } }, 1700);
    }
    const show = (i) => { if (msg && msg.textContent !== MSGS[i]) msg.textContent = MSGS[i]; if (filmMsg) filmMsg.textContent = MSGS[i]; };
    show(0);
    tasks.forEach((t) => Promise.resolve(t).catch(() => {}).then(() => {
      done += 1;
      if (measurable && arc) arc.style.strokeDashoffset = String(578 - 578 * (done / tasks.length));
      show(Math.min(done, 3));
    }));
    let resolveDone; const doneP = new Promise((r) => { resolveDone = r; });
    function finish(skipped) {
      if (finished) return; finished = true;
      session.set('rw:intro', '1');
      const hadFocus = el.contains(document.activeElement);
      const cleanup = () => {
        el.remove(); finishPage(); resolveDone();
        if (hadFocus) $('#conteudo')?.focus({ preventScroll: true });
      };
      if (skipped || reduced) { el.classList.add('is-done'); setTimeout(cleanup, reduced ? 0 : 250); finishPage(); return; }
      show(4);
      el.classList.add('is-opening');
      setTimeout(() => { el.classList.add('is-done'); finishPage(); setTimeout(cleanup, 700); }, 420);
    }
    $('.rw-loader__skip', el)?.addEventListener('click', () => finish(true));
    el.addEventListener('keydown', (e) => { if (e.key === 'Escape') finish(true); });
    Promise.all([...tasks, filmP].map((t) => Promise.resolve(t).catch(() => {}))).then(() => finish(false));
    // nunca prende o visitante: no máximo 4 s desde o início da navegação (não desde que o JS chegou)
    setTimeout(() => finish(false), Math.max(300, 4000 - performance.now()));
    return { done: doneP };
  })();

  /* --------------------------------------------------------- roteador */
  root.classList.add('rw-router');
  const live = document.createElement('p'); live.className = 'rw-sr'; live.setAttribute('aria-live', 'polite'); document.body.append(live);
  const baseTitle = 'Família ROYAL · Natal 2026';
  let current = null;

  function resolve(hash) {
    let id = decodeURIComponent(hash.replace(/^#/, ''));
    if (ALIASES[id]) { id = ALIASES[id]; history.replaceState(history.state, '', '#' + id); }
    if (!id) return { area: 'inicio', target: null };
    const node = document.getElementById(id);
    if (!node) return { area: 'inicio', target: null };
    const owner = node.closest('[data-area]');
    const area = owner && owner.dataset.area !== '*' ? owner.dataset.area : 'inicio';
    return { area, target: owner === node || id === area ? null : node };
  }

  function show(area, target, user) {
    const changed = area !== current;
    current = area; root.dataset.area = area;
    $$('main > [data-area]').forEach((s) => s.classList.toggle('rw-off', s.dataset.area !== '*' && s.dataset.area !== area));
    // Estados de navegação
    $$('[data-rw-link]').forEach((a) => {
      const on = a.dataset.rwLink === area;
      if (on) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    });
    const group = AREAS[area]?.group;
    $$('[data-rw-group]').forEach((b) => b.classList.toggle('is-active', !!group && b.dataset.rwGroup === group));
    document.title = area === 'inicio' ? baseTitle : `${AREAS[area]?.label || 'Família'} · Família ROYAL`;
    if (target) requestAnimationFrame(() => target.scrollIntoView({ block: 'start' }));
    else if (changed || user) scrollTo({ top: 0, behavior: 'instant' });
    if (user && changed) {
      live.textContent = `${AREAS[area]?.label || ''} aberto`;
      const head = $(`[data-area="${area}"] h1, [data-area="${area}"] h2`);
      if (head) { head.setAttribute('tabindex', '-1'); head.focus({ preventScroll: true }); }
    }
    dispatchEvent(new CustomEvent('rw:area', { detail: { area } }));
  }
  const route = (user) => { const r = resolve(location.hash); show(r.area, r.target, user); };
  addEventListener('hashchange', () => route(true));
  route(false);

  /* --------------------------------------------- navegação: desktop */
  $$('[data-rw-group]').forEach((btn) => {
    const drop = document.getElementById(btn.getAttribute('aria-controls'));
    const close = (focus) => { btn.setAttribute('aria-expanded', 'false'); drop.hidden = true; if (focus) btn.focus(); };
    btn.addEventListener('click', (e) => {
      e.stopPropagation();
      const open = btn.getAttribute('aria-expanded') !== 'true';
      $$('[data-rw-group][aria-expanded="true"]').forEach((b) => { if (b !== btn) { b.setAttribute('aria-expanded', 'false'); document.getElementById(b.getAttribute('aria-controls')).hidden = true; } });
      btn.setAttribute('aria-expanded', String(open)); drop.hidden = !open;
      if (open && e.detail === 0) $('a', drop)?.focus(); // aberto pelo teclado
    });
    drop.addEventListener('keydown', (e) => {
      const items = $$('a', drop); const i = items.indexOf(document.activeElement);
      if (e.key === 'Escape') { e.preventDefault(); close(true); }
      else if (e.key === 'ArrowDown') { e.preventDefault(); items[(i + 1) % items.length].focus(); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); items[(i - 1 + items.length) % items.length].focus(); }
    });
    drop.addEventListener('click', (e) => { if (e.target.closest('a')) close(false); });
    btn.closest('.rw-nav__item').addEventListener('focusout', (e) => { if (!btn.closest('.rw-nav__item').contains(e.relatedTarget)) close(false); });
  });
  document.addEventListener('click', () => $$('[data-rw-group][aria-expanded="true"]').forEach((b) => { b.setAttribute('aria-expanded', 'false'); document.getElementById(b.getAttribute('aria-controls')).hidden = true; }));
  // Esc fecha o menu aberto mesmo com o foco no botão (antes só fechava com o foco dentro da lista)
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    $$('[data-rw-group][aria-expanded="true"]').forEach((b) => { b.setAttribute('aria-expanded', 'false'); document.getElementById(b.getAttribute('aria-controls')).hidden = true; b.focus(); });
  });
  $('#rw-more')?.addEventListener('click', () => $('#nav-burger')?.click());

  /* --------------------------------------------------- Mundo Royal */
  (function world() {
    const map = $('#rw-map'); const panel = $('#rw-place'); if (!map || !panel) return;
    const bs = $$('.rw-b', map);
    const local = { get(k) { try { return localStorage.getItem(k); } catch { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch { /* */ } } };
    // No celular a vila é mais larga que a tela: começa centralizada na Mansão.
    const center = () => { if (map.scrollWidth > map.clientWidth) map.scrollLeft = (map.scrollWidth - map.clientWidth) / 2; };
    function selectArea(area, focusPanel) {
      const b = bs.find((x) => x.dataset.go === area); if (!b) return;
      bs.forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
      const info = AREAS[area] || {};
      panel.innerHTML = `<div class="rw-place__ic">${icon(info.icon || 'mundo')}</div>
        <p class="eyebrow">${esc(b.dataset.place)}</p><h3>${esc(info.label || '')}</h3><p>${esc(b.dataset.desc)}</p>
        <a class="btn btn--gold" href="#${esc(area)}"><span>Entrar em ${esc(info.label || '')}</span><svg><use href="#i-arrow"/></svg></a>`;
      if (focusPanel) $('a', panel).focus();
      view3d?.select(area);
    }
    bs.forEach((b) => {
      b.addEventListener('click', () => selectArea(b.dataset.go, false));
      b.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); selectArea(b.dataset.go, e.key === 'Enter'); } });
    });

    /* ---- Vila 3D: aprimoramento progressivo (Three.js sob demanda) ---- */
    const box3d = $('#rw-3d'), host = $('#rw-3d-host'), st = $('#rw-3d-status'), note = $('#rw-3d-note');
    const toggles = $$('[data-view]');
    let view3d = null, mounting = null, mode = (RoyalPrefs.get('modo3d') || local.get('rw:mundo') === '3d') ? '3d' : '2d';
    const canGL = (() => { try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch { return false; } })();
    if (!canGL) { const b3 = toggles.find((b) => b.dataset.view === '3d'); b3.disabled = true; b3.setAttribute('aria-disabled', 'true'); note.textContent = 'Seu navegador não ativou 3D; o mapa 2D tem tudo.'; mode = '2d'; }
    function setButtons() { toggles.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.view === mode))); }
    function show2d(msg) {
      mode = '2d'; box3d.hidden = true; map.hidden = false; setButtons(); unmount();
      if (msg) note.textContent = msg;
    }
    function unmount() { if (view3d) { view3d.dispose(); view3d = null; } box3d.classList.remove('is-ready'); }
    async function show3d() {
      if (!canGL) return show2d();
      mode = '3d'; setButtons(); box3d.hidden = false; map.hidden = true; note.textContent = '';
      if (view3d || mounting) return;
      st.textContent = 'Carregando a vila 3D…'; box3d.classList.add('is-loading');
      mounting = (async () => {
        try {
          const mod = await import('/assets/royal-world/js/world3d.js?v=2026.12.20');
          const v = await mod.mountWorld(host, {
            reduced, quality: RoyalPrefs.qualidade3d(),
            onSelect: (area) => selectArea(area, false),
            onProgress: (f) => { st.textContent = f == null ? 'Carregando a vila 3D…' : `Carregando a vila 3D… ${Math.round(f * 100)}%`; },
            onLost: () => { view3d = null; show2d('O 3D foi interrompido pelo navegador. Voltamos ao mapa 2D.'); },
          });
          if (mode !== '3d' || root.dataset.area !== 'mundo') { v?.dispose(); return; }
          view3d = v; st.textContent = 'Vila 3D pronta.'; box3d.classList.add('is-ready');
          const sel = bs.find((x) => x.getAttribute('aria-pressed') === 'true'); if (sel) v.select(sel.dataset.go);
        } catch (err) {
          console.warn('Vila 3D indisponível', err);
          show2d('Não foi possível abrir a vila 3D agora. O mapa 2D continua com todos os destinos.');
        } finally { mounting = null; box3d.classList.remove('is-loading'); }
      })();
    }
    toggles.forEach((b) => b.addEventListener('click', () => {
      if (b.disabled) return;
      local.set('rw:mundo', b.dataset.view);
      if (b.dataset.view === '3d') show3d(); else show2d();
    }));
    $$('[data-cam]', box3d).forEach((b) => b.addEventListener('click', () => {
      if (!view3d) return;
      const a = b.dataset.cam;
      if (a === 'reset') view3d.reset(); else if (a === 'in') view3d.zoom(0.85); else if (a === 'out') view3d.zoom(1.18); else view3d.rotate(a === 'left' ? 0.25 : -0.25);
    }));
    addEventListener('rw:area', (e) => {
      if (e.detail.area === 'mundo') { requestAnimationFrame(center); if (mode === '3d') show3d(); }
      else unmount(); // libera a GPU ao sair do Mundo
    });
    setButtons();
    window.RoyalWorldDebug = { info: () => view3d?.info() || null, screenOf: (a) => view3d?.screenOf(a) || null };
  })();

  /* ------------------------------------------- Destinos da vila (home) */
  (() => {
    const lista = $('#rw-destinos'); if (!lista) return;
    const [ant, prox] = $$('[data-dest]');
    const passo = () => { const c = lista.querySelector('.rw-dest'); return c ? (c.getBoundingClientRect().width + 14) * 2 : 300; };
    const estado = () => { ant.disabled = lista.scrollLeft < 8; prox.disabled = lista.scrollLeft + lista.clientWidth > lista.scrollWidth - 8; };
    [ant, prox].forEach((b) => b.addEventListener('click', () => lista.scrollBy({ left: passo() * Number(b.dataset.dest), behavior: reduced ? 'auto' : 'smooth' })));
    lista.addEventListener('scroll', estado, { passive: true }); addEventListener('resize', estado); estado();
  })();

  /* ------------------------------------------- Configurações (área) */
  (() => {
    const form = $('#cfg-form'); if (!form) return;
    const st = $('#cfg-status'); const out = $('#cfg-vol-out');
    const VOL = 'royal26:volume';
    const lerVol = () => { try { const v = Number(JSON.parse(localStorage.getItem(VOL))); return Number.isFinite(v) ? Math.min(100, Math.max(0, v)) : 35; } catch { return 35; } };
    let aviso = 0;
    function avisar(msg) { st.textContent = msg; clearTimeout(aviso); aviso = setTimeout(() => { st.textContent = ''; }, 4000); }
    function preencher() {
      const p = RoyalPrefs.get();
      form.qualidade.value = p.qualidade; form.intro.value = p.intro;
      form.animacoes.checked = p.animacoes !== false; form.neve.checked = p.neve !== false; form.modo3d.checked = !!p.modo3d;
      const v = lerVol(); form.volume.value = String(v); out.textContent = `${v}%`;
    }
    const nomes = { qualidade: 'Qualidade', animacoes: 'Animações', neve: 'Neve', modo3d: 'Mundo em 3D', intro: 'Introdução' };
    form.addEventListener('change', (e) => {
      const el = e.target; const k = el.name; if (!k || k === 'volume') return;
      const v = el.type === 'checkbox' ? el.checked : el.value;
      RoyalPrefs.set(k, v);
      if (k === 'modo3d') { try { localStorage.setItem('rw:mundo', v ? '3d' : '2d'); } catch { /* */ } }
      const extra = k === 'qualidade' ? ' Vale na próxima vez que o 3D abrir.' : k === 'animacoes' && v ? ' Algumas animações voltam ao recarregar a página.' : '';
      avisar(`${nomes[k]} salva neste aparelho.${extra}`);
    });
    form.volume.addEventListener('input', () => {
      const v = Number(form.volume.value); out.textContent = `${v}%`;
      try { localStorage.setItem(VOL, JSON.stringify(v)); } catch { /* */ }
      dispatchEvent(new CustomEvent('rw:volume', { detail: { volume: v } }));
    });
    $('#cfg-reset').addEventListener('click', () => {
      RoyalPrefs.reset();
      try { localStorage.setItem(VOL, '35'); localStorage.removeItem('rw:mundo'); } catch { /* */ }
      dispatchEvent(new CustomEvent('rw:volume', { detail: { volume: 35 } }));
      preencher(); avisar('Padrões restaurados neste aparelho.');
    });
    addEventListener('rw:area', (e) => { if (e.detail.area === 'configuracoes') preencher(); });
    preencher();
  })();

  /* ----------------------------------------- destaques reais da home */
  const hl = { posts: null, events: null };
  function renderHighlights() {
    const box = $('#rw-highlights-list'); if (!box) return;
    if (hl.posts === null && hl.events === null) return;
    const items = [];
    const now = Date.now();
    const next = (hl.events || []).filter((e) => new Date(e.starts_at) >= now).sort((a, b) => new Date(a.starts_at) - new Date(b.starts_at))[0];
    if (next) {
      const when = new Date(next.starts_at).toLocaleString('pt-BR', { timeZone: 'America/Sao_Paulo', weekday: 'short', day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' });
      items.push(`<li><span>Próximo evento</span><b>${esc(next.title)}</b><small>${esc(when)} · Brasília</small></li>`);
    }
    (hl.posts || []).slice(0, next ? 2 : 3).forEach((p) => items.push(`<li><span>Mural</span><b>${esc(p.title)}</b><p>${esc(p.body)}</p></li>`));
    box.innerHTML = items.length ? items.join('')
      : (hl.posts === false && hl.events === false
        ? '<li class="rw-empty">As novidades aparecem aqui quando o portal estiver conectado ao Discord.</li>'
        : '<li class="rw-empty">A equipe ainda não publicou novidades. Fique de olho no Discord.</li>');
  }
  addEventListener('rw:data', (e) => {
    const { kind, data } = e.detail || {};
    if (kind === 'posts') hl.posts = data; else if (kind === 'events') hl.events = data; else return;
    renderHighlights();
  });

  /* ------------------------------------------- central de notificações */
  (function notifications() {
    const list = $('#notif-list'); if (!list) return;
    const guest = $('#notif-guest'), actions = $('#notif-actions'), st = $('#notif-status');
    let busy = false, loaded = false, data = null;
    async function call(method, body) {
      const res = await fetch('/api/notificacoes', { method, credentials: 'same-origin', headers: body ? { 'Content-Type': 'application/json' } : undefined, body: body ? JSON.stringify(body) : undefined });
      const json = await res.json().catch(() => ({}));
      if (!res.ok) { const e = new Error(typeof json.detail === 'string' ? json.detail : 'Não foi possível concluir agora.'); e.status = res.status; throw e; }
      return json;
    }
    function draw() {
      list.innerHTML = data.categorias.map((c) => `<li><span class="rw-notif__ic" aria-hidden="true">${esc(c.emoji)}</span><div><b id="nt-${esc(c.id)}">${esc(c.nome)}</b><small>${esc(c.descricao)}</small></div>
        <button type="button" class="rw-switch" role="switch" aria-checked="${c.ativa}" aria-labelledby="nt-${esc(c.id)}" data-notif="${esc(c.id)}" ${c.disponivel ? '' : 'disabled aria-disabled="true"'}><span></span></button></li>`).join('');
      list.hidden = false; actions.hidden = false; guest.hidden = true;
      if (!data.gerenciavel) st.textContent = 'O bot não consegue gerenciar os cargos agora. Avise a equipe.';
    }
    async function load() {
      try { data = await call('GET'); loaded = true; draw(); }
      catch (e) { if (e.status === 401) { guest.hidden = false; list.hidden = true; actions.hidden = true; } else st.textContent = e.message; }
    }
    async function change(body) {
      if (busy) return; busy = true; list.setAttribute('aria-busy', 'true'); $$('button', $('#notif-box')).forEach((b) => { b.dataset.was = b.disabled; b.disabled = true; });
      st.className = 'status'; st.textContent = 'Atualizando seus cargos no Discord…';
      try {
        const r = await call('POST', body);
        r.categorias.forEach((c) => { const x = data.categorias.find((y) => y.id === c.id); if (x) x.ativa = c.ativa; });
        const parts = [];
        if (r.ativadas.length) parts.push('Ativadas: ' + r.ativadas.join(', '));
        if (r.desativadas.length) parts.push('Desativadas: ' + r.desativadas.join(', '));
        if (r.falharam.length) parts.push('Falharam: ' + r.falharam.join(', '));
        if (r.indisponiveis.length) parts.push('Indisponíveis: ' + r.indisponiveis.join(', '));
        st.className = 'status ' + (r.ok ? 'ok' : 'err');
        st.textContent = (parts.join(' · ') || 'Suas preferências já estavam assim.') + (r.confirmado ? '' : ' Não consegui confirmar todos os cargos; recarregue para conferir.');
      } catch (e) { st.className = 'status err'; st.textContent = e.message; await load(); }
      finally { busy = false; list.removeAttribute('aria-busy'); draw(); }
    }
    list.addEventListener('click', (e) => { const b = e.target.closest('[data-notif]'); if (!b || b.disabled) return; change({ modo: 'definir', desejado: { [b.dataset.notif]: b.getAttribute('aria-checked') !== 'true' } }); });
    actions.addEventListener('click', (e) => { const b = e.target.closest('[data-notif-all]'); if (b) change({ modo: b.dataset.notifAll }); });
    addEventListener('rw:viewer', (e) => { if (e.detail.viewer) load(); });
    addEventListener('rw:area', (e) => { if (e.detail.area === 'notificacoes' && !loaded) load(); });
  })();

  window.RoyalWorld = { areas: AREAS, loader, current: () => current, icon };
})();
