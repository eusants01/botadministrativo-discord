/* ==========================================================================
   Família ROYAL · Portal de Natal 2026
   Front-end sem dependências. Usa as rotas já existentes do painel.py,
   royal_features.py, cogs/cartinhas.py e cogs/royal_portal.py.
   ========================================================================== */
(() => {
  'use strict';

  /* ---------------------------------------------------------------- base */
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const IMG = '/assets/royal26/img/';
  const INVITE = 'https://discord.gg/EfRaFAXgHb';
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches || document.documentElement.classList.contains('rw-reduce');
  const finePointer = matchMedia('(hover: hover) and (pointer: fine)').matches;
  const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const initials = (n) => String(n || '?').trim().split(/\s+/).slice(0, 2).map((s) => s[0] || '').join('').toUpperCase() || '?';
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const store = {
    get(k, d) { try { const v = localStorage.getItem('royal26:' + k); return v === null ? d : JSON.parse(v); } catch { return d; } },
    set(k, v) { try { localStorage.setItem('royal26:' + k, JSON.stringify(v)); } catch { /* armazenamento indisponível */ } },
  };

  async function api(path, { method = 'GET', body, timeout = 9000 } = {}) {
    const ctrl = new AbortController();
    const t = setTimeout(() => ctrl.abort(), timeout);
    try {
      const res = await fetch(path, {
        method, credentials: 'same-origin', signal: ctrl.signal,
        headers: body !== undefined ? { 'Content-Type': 'application/json' } : undefined,
        body: body !== undefined ? JSON.stringify(body) : undefined,
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        const err = new Error(typeof data.detail === 'string' ? data.detail : 'Não foi possível concluir agora.');
        err.status = res.status; throw err;
      }
      return data;
    } catch (e) {
      if (e.name === 'AbortError') { const err = new Error('O servidor demorou para responder.'); err.status = 0; throw err; }
      throw e;
    } finally { clearTimeout(t); }
  }

  function toast(msg, type = 'ok') {
    const box = $('#toasts'); if (!box) return;
    const el = document.createElement('div');
    el.className = 'toast' + (type === 'err' ? ' err' : '');
    el.innerHTML = `<span>${type === 'err' ? '⚠️' : '✨'}</span><span>${esc(msg)}</span>`;
    box.append(el);
    setTimeout(() => { el.classList.add('bye'); setTimeout(() => el.remove(), 400); }, 4200);
  }

  const MONTHS = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'];
  const tz = { timeZone: 'America/Sao_Paulo' };
  function ago(iso) {
    const d = new Date(iso); if (isNaN(d)) return '';
    const s = Math.round((Date.now() - d) / 1000);
    if (s < 60) return 'agora';
    if (s < 3600) return `há ${Math.floor(s / 60)} min`;
    if (s < 86400) return `há ${Math.floor(s / 3600)} h`;
    if (s < 86400 * 7) return `há ${Math.floor(s / 86400)} d`;
    return d.toLocaleDateString('pt-BR', { ...tz, day: '2-digit', month: 'short' });
  }

  /* -------------------------------------------------------------- estado */
  const state = {
    royal: null, me: null, viewer: null, oauthReady: true,
    members: [], influencers: [], contribs: [], staffFlat: [], tab: 'staff', filter: '', spot: null, spotPausedUntil: 0,
    byId: new Map(), wins: [], seenWins: new Set(),
  };

  /* O loader “Portal de Inverno” vive em assets/royal-world/js/royal-world.js. */

  /* --------------------------------------------------------------- neve */
  (function snow() {
    const c = $('#snow'); if (!c || reduced) return;
    const ctx = c.getContext('2d');
    let w = 0, h = 0, dpr = 1, flakes = [], wind = 0, targetWind = 0, running = true, lastY = scrollY;
    function size() {
      dpr = Math.min(devicePixelRatio || 1, 2);
      w = c.width = innerWidth * dpr; h = c.height = innerHeight * dpr;
      const n = Math.round(clamp((innerWidth * innerHeight) / 11000, 40, 150));
      flakes = Array.from({ length: n }, () => make(true));
    }
    function make(any) {
      const z = Math.random();
      return { x: Math.random() * w, y: any ? Math.random() * h : -10 * dpr, z, r: (0.6 + z * 2.4) * dpr, vy: (0.25 + z * 0.9) * dpr, sw: Math.random() * Math.PI * 2, ss: 0.004 + Math.random() * 0.012, a: 0.35 + z * 0.55 };
    }
    const semNeve = () => document.documentElement.classList.contains('rw-sem-neve');
    let parada = false;
    addEventListener('rw:prefs', () => { if (!semNeve() && parada) { parada = false; requestAnimationFrame(frame); } });
    function frame() {
      if (!running) return;
      if (semNeve()) { ctx.clearRect(0, 0, w, h); parada = true; return; } // Configurações: neve desligada
      wind += (targetWind - wind) * 0.02;
      ctx.clearRect(0, 0, w, h);
      for (const f of flakes) {
        f.sw += f.ss; f.y += f.vy; f.x += Math.sin(f.sw) * 0.4 * dpr + wind * (0.4 + f.z);
        if (f.y > h + 10) Object.assign(f, make(false));
        if (f.x > w + 10) f.x = -10; else if (f.x < -10) f.x = w + 10;
        ctx.globalAlpha = f.a;
        ctx.fillStyle = '#fff8ee';
        ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, 6.283); ctx.fill();
      }
      requestAnimationFrame(frame);
    }
    addEventListener('resize', size, { passive: true });
    addEventListener('pointermove', (e) => { targetWind = ((e.clientX / innerWidth) - 0.5) * 1.6; }, { passive: true });
    addEventListener('scroll', () => { const dy = scrollY - lastY; lastY = scrollY; targetWind = clamp(targetWind + dy * 0.01, -2, 2); }, { passive: true });
    document.addEventListener('visibilitychange', () => { running = !document.hidden; if (running) requestAnimationFrame(frame); });
    size(); requestAnimationFrame(frame);
  })();

  /* ------------------------------------------------------ varal de luzes */
  (function garland() {
    const box = $('#garland'); if (!box) return;
    const colors = ['#ff4d6d', '#ffd36b', '#7cf2cf', '#ff9f43', '#c792ff', '#7cc4ff'];
    function draw() {
      const W = box.clientWidth || innerWidth; const sag = 26; const spans = Math.max(3, Math.round(W / 360));
      const seg = W / spans; let d = 'M0 6'; const bulbs = [];
      for (let s = 0; s < spans; s++) {
        const x0 = s * seg, x1 = x0 + seg;
        d += ` Q${x0 + seg / 2} ${6 + sag * 2} ${x1} 6`;
        const n = Math.round(seg / 46);
        for (let k = 1; k < n; k++) {
          const t = k / n; const x = x0 + seg * t; const y = (1 - t) * (1 - t) * 6 + 2 * (1 - t) * t * (6 + sag * 2) + t * t * 6;
          bulbs.push([x, y, colors[(s * 7 + k) % colors.length]]);
        }
      }
      box.innerHTML = `<svg viewBox="0 0 ${W} 70" preserveAspectRatio="none"><path d="${d}" fill="none" stroke="rgba(30,20,20,.9)" stroke-width="1.6"/>${bulbs.map(([x, y, col], i) => `<g class="bulb" style="--c:${col};--t:${(1.6 + (i % 5) * 0.4).toFixed(1)}s;--d:${((i * 0.37) % 2).toFixed(2)}s"><rect x="${x - 2.5}" y="${y - 1}" width="5" height="4" rx="1" fill="#2b2b2b"/><ellipse cx="${x}" cy="${y + 9}" rx="4.4" ry="7" fill="${col}"/><ellipse cx="${x - 1.3}" cy="${y + 6.5}" rx="1.2" ry="2.2" fill="#fff" opacity=".6"/></g>`).join('')}</svg>`;
    }
    draw(); let t; addEventListener('resize', () => { clearTimeout(t); t = setTimeout(draw, 200); }, { passive: true });
  })();

  /* ----------------------------------------------- texto letra a letra */
  $$('[data-split]:not([data-split="pronto"])').forEach((root) => {
    let i = 0;
    const walk = (node) => {
      [...node.childNodes].forEach((n) => {
        if (n.nodeType === 3) {
          const frag = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach((word) => {
            if (!word) return;
            if (/^\s+$/.test(word)) { frag.append(document.createTextNode(' ')); return; }
            const w = document.createElement('span'); w.className = 'w';
            [...word].forEach((ch) => { const s = document.createElement('span'); s.className = 'ch'; s.textContent = ch; s.style.setProperty('--i', i++); w.append(s); });
            frag.append(w);
          });
          n.replaceWith(frag);
        } else if (n.nodeType === 1) walk(n);
      });
    };
    const txt = root.textContent.trim();
    walk(root);
    // letras escondidas do leitor de tela; o texto inteiro fica numa cópia invisível
    $$('.ch', root).forEach((c) => c.setAttribute('aria-hidden', 'true'));
    const sr = document.createElement('span'); sr.className = 'rw-sr'; sr.textContent = txt; root.append(sr);
  });
  // textos em gradiente com letras separadas precisam do gradiente em cada letra
  $$('.hero__title .gold-text .ch').forEach((c) => c.classList.add('gold-text'));
  $$('.hero__title em.gold-text').forEach((g) => g.classList.remove('gold-text'));

  /* ------------------------------------------------- revelar ao rolar */
  const revealIO = new IntersectionObserver((entries) => {
    entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('is-in'); revealIO.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
  function reveal(scope = document) {
    $$('[data-reveal]:not(.is-in)', scope).forEach((el) => {
      const sibs = [...el.parentElement.children].filter((c) => c.hasAttribute('data-reveal'));
      el.style.setProperty('--rd', `${Math.min(sibs.indexOf(el), 6) * 0.09}s`);
      revealIO.observe(el);
    });
  }
  reveal();

  /* ----------------------------------------------------------- topbar */
  (function topbar() {
    const bar = $('#topbar');
    let lastY = 0;
    const onScroll = () => {
      const y = scrollY;
      bar.classList.toggle('is-scrolled', y > 30);
      bar.classList.toggle('is-hidden', y > 500 && y > lastY + 4 && !document.body.classList.contains('menu-open'));
      if (y < lastY - 4) bar.classList.remove('is-hidden');
      lastY = y;
    };
    addEventListener('scroll', onScroll, { passive: true }); onScroll();

    // O estado ativo da navegação é aplicado pelo roteador (royal-world.js).

    // menu do celular
    const sheet = $('#mobile-menu'); const burger = $('#nav-burger');
    let opener = null;
    const open = (v) => {
      if (v) opener = document.activeElement;
      sheet.hidden = !v; burger.setAttribute('aria-expanded', String(v)); document.body.classList.toggle('menu-open', v);
      if (v) ($('[aria-current="page"]', sheet) || $('a', sheet))?.focus(); else if (opener && opener !== document.body) opener.focus();
    };
    burger?.addEventListener('click', () => open(sheet.hidden));
    sheet?.addEventListener('click', (e) => { if (e.target === sheet || e.target.closest('[data-close-sheet]') || e.target.closest('a')) open(false); });
    addEventListener('keydown', (e) => {
      if (sheet.hidden) return;
      if (e.key === 'Escape') { open(false); return; }
      if (e.key === 'Tab') { // mantém o foco dentro do menu aberto
        const f = $$('a,button', sheet); const first = f[0], last = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });
  })();

  /* ------------------------------------------------------ hero slides */
  (function hero() {
    const slides = $$('.hero__slide'); const thumbs = $('#hero-thumbs');
    const cap = $('#hero-caption'); const idx = $('#hero-index'); const DUR = 7000;
    $('#hero-total').textContent = String(slides.length).padStart(2, '0');
    thumbs.innerHTML = slides.map((s, i) => `<button type="button" aria-label="Cena ${i + 1}: ${esc(s.dataset.caption)}" style="--dur:${DUR}ms"><img src="${s.querySelector('img').dataset.thumb || s.querySelector('img').getAttribute('src')}" alt="" loading="lazy"/><i></i></button>`).join('');
    const btns = $$('button', thumbs);
    let cur = 0, timer = 0, paused = false;
    function go(n, user) {
      cur = (n + slides.length) % slides.length;
      slides.forEach((s, i) => { s.classList.toggle('is-active', i === cur); if (i === cur) { const im = $('img', s); im.loading = 'eager'; } });
      btns.forEach((b, i) => { b.classList.remove('is-active'); if (i === cur) { void b.offsetWidth; b.classList.add('is-active'); } b.setAttribute('aria-current', i === cur ? 'true' : 'false'); });
      idx.textContent = String(cur + 1).padStart(2, '0');
      cap.innerHTML = `<b>${esc(slides[cur].dataset.caption)}</b><span>${esc(slides[cur].dataset.sub)}</span>`;
      cap.classList.remove('swap'); void cap.offsetWidth; cap.classList.add('swap');
      schedule(user);
    }
    function schedule() { clearTimeout(timer); const home = !document.documentElement.dataset.area || document.documentElement.dataset.area === 'inicio'; if (!paused && !reduced && home) timer = setTimeout(() => go(cur + 1), DUR); }
    addEventListener('rw:area', () => schedule());
    btns.forEach((b, i) => b.addEventListener('click', () => go(i, true)));
    document.addEventListener('visibilitychange', () => { paused = document.hidden; schedule(); });
    // pré-carrega as próximas cenas depois que a página abre
    addEventListener('load', () => setTimeout(() => slides.forEach((s) => { $('img', s).loading = 'eager'; }), 1500));
    go(0);

    // leve paralaxe do conteúdo do hero
    if (!reduced) {
      const copy = $('.hero__inner'); const imgs = $('.hero__slides');
      addEventListener('scroll', () => {
        const y = scrollY; if (y > innerHeight * 1.2) return;
        copy.style.transform = `translate3d(0,${y * 0.18}px,0)`; copy.style.opacity = String(1 - y / (innerHeight * 0.95));
        imgs.style.transform = `translate3d(0,${y * 0.3}px,0)`;
      }, { passive: true });
    }
  })();

  /* ------------------------------------------------- contador animado */
  function countTo(el, n) {
    if (!el) return; n = Number(n) || 0;
    if (reduced || n < 3) { el.textContent = String(n); return; }
    const t0 = performance.now(); const D = 1400;
    const step = (t) => { const p = Math.min(1, (t - t0) / D); el.textContent = String(Math.round(n * (1 - Math.pow(1 - p, 4)))); if (p < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  }

  /* -------------------------------------------------------- benefícios */
  const PERKS = [
    ['Sorteios exclusivos', 'Premiações reservadas aos integrantes oficiais.', '🎁'],
    ['Indicações familiares', 'Recomende novos candidatos para avaliação.', '📜'],
    ['Perfil Royal', 'Trajetória, reconhecimentos e insígnias pessoais.', '👤'],
    ['Eventos privativos', 'Atividades e experiências exclusivas.', '🎭'],
    ['Conselho Royal', 'Propostas e votações consultivas dos membros.', '⚖️'],
    ['Call privada', 'Espaço de voz reservado aos integrantes oficiais.', '🎙️'],
  ];
  function renderPerks(list) {
    const items = (list && list.length ? list.map((b) => [b.nome, b.descricao, b.emoji]) : PERKS).slice(0, 8);
    $('#perks').innerHTML = items.map(([n, d, e]) => `<div class="perk" data-reveal><span class="perk__ic" aria-hidden="true">${esc(e)}</span><div><b>${esc(n)}</b><span>${esc(d)}</span></div></div>`).join('');
    reveal($('#perks'));
  }

  /* ---------------------------------------------------------- família */
  const ACCENTS = { gold: '#e7bf78', crimson: '#e0475f', amethyst: '#b98cff', ice: '#8fd6ff', emerald: '#5fd39a', ivory: '#f3e8d2', rose: '#ff8fae', onyx: '#9aa0a6' };
  const ROLE_ICON = {
    'Diretor Geral': 'diretor-geral', 'Administrador Geral': 'administrador-geral', 'Coordenador Executivo': 'coordenador-executivo',
    'Supervisor Interno': 'supervisor-interno', Moderador: 'moderador-staff', 'Auxiliar Administrativo': 'auxiliar-administrativo',
    'Analista Institucional': 'analista-institucional',
  };
  const roleImg = (name) => `${IMG}role-${ROLE_ICON[name] || 'moderador-staff'}.webp`;
  const TAB_LABEL = { staff: 'Staff', oficiais: 'Membro oficial', contribuidores: 'Contribuidor' };
  const TAB_ICON = { staff: 'ic2-equipe', oficiais: 'ic2-membros', contribuidores: 'ic2-amigosecreto' };
  function avatar(m, cls = '') {
    return m.avatar ? `<img class="${cls}" src="${esc(m.avatar)}" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer"/>` : `<span class="initials ${cls}">${esc(initials(m.nome))}</span>`;
  }
  const accentOf = (m) => ACCENTS[m.perfil?.color] || ACCENTS.gold;
  const nameOf = (m) => m.perfil?.display_name || m.nome;
  function currentList() {
    if (state.tab === 'staff') return state.staffFlat;
    if (state.tab === 'contribuidores') return state.contribs;
    return state.members;
  }
  function filtered() {
    const q = state.filter.trim().toLowerCase();
    const list = currentList();
    return q ? list.filter((m) => [m.nome, m.usuario, m.perfil?.display_name, m.perfil?.title, m.role].some((v) => String(v || '').toLowerCase().includes(q))) : list;
  }
  function ornament(m, i) {
    const sub = state.tab === 'staff' ? m.role : (m.perfil?.title || m.descricao || TAB_LABEL[state.tab]);
    const badge = state.tab === 'staff' ? `<img class="orn__badge" src="${roleImg(m.role)}" alt=""/>` : '';
    const on = state.spot && state.spot.key === m.key ? ' is-on' : '';
    return `<button type="button" class="orn${on}" style="--i:${i};--accent:${accentOf(m)}" data-key="${esc(m.key)}" aria-label="${esc(nameOf(m))}, ${esc(sub || '')}">
      <span class="orn__wrap"><span class="orn__cap"></span><span class="orn__ball">${avatar(m)}</span>${badge}</span>
      <b>${esc(nameOf(m))}</b><small>${esc(sub || '')}</small></button>`;
  }
  function renderMembers() {
    const grid = $('#members-grid'); if (!grid) return;
    if (!state.royal) { grid.innerHTML = Array.from({ length: 10 }, () => '<div class="orn-skel"></div>').join(''); renderSpot(); return; }
    const shown = filtered();
    if (!shown.length) {
      const q = state.filter.trim();
      grid.innerHTML = `<div class="empty"><img src="${IMG}ic2-floquinho.webp" alt=""/><b>${q ? 'Ninguém com esse nome' : 'Nenhum enfeite aqui ainda'}</b><span>${q ? 'Tente outro nome ou apelido.' : (state.royal.online ? 'Ninguém com esse cargo no momento.' : 'Assim que o Discord sincronizar, a árvore se enche.')}</span></div>`;
      renderSpot(); return;
    }
    let html = ''; let lastRole = '';
    shown.forEach((m, i) => {
      if (state.tab === 'staff' && m.role !== lastRole) { lastRole = m.role; html += `<div class="tree__group"><img src="${roleImg(m.role)}" alt=""/>${esc(m.role)}</div>`; }
      html += ornament(m, i);
    });
    grid.innerHTML = html;
    if (!state.spot || !shown.some((m) => m.key === state.spot.key)) setSpot(shown[0], false);
    else renderSpot();
  }
  function renderSpot() {
    const box = $('#spot'); if (!box) return;
    const m = state.spot;
    if (!m) {
      box.classList.add('is-empty'); box.style.removeProperty('--accent');
      box.innerHTML = `<div class="spot__in"><img src="${IMG}ic2-floquinho.webp" alt="" style="width:90px;border-radius:20px;margin-bottom:1rem"/><b style="font:600 1.3rem var(--f-display);color:var(--cream)">Escolha um enfeite</b><span>Toque em alguém da árvore para ver quem é.</span></div>`;
      return;
    }
    box.classList.remove('is-empty');
    box.style.setProperty('--accent', accentOf(m));
    const p = m.perfil || {};
    const tag = state.tab === 'staff' ? `<img src="${roleImg(m.role)}" alt=""/>${esc(m.role)}` : `<img src="${IMG}${TAB_ICON[state.tab]}.webp" alt=""/>${esc(TAB_LABEL[state.tab])}`;
    const since = m.ingresso_servidor ? new Date(m.ingresso_servidor).toLocaleDateString('pt-BR', { ...tz, month: 'short', year: 'numeric' }) : '—';
    const roles = (m.cargos || []).filter((c) => c !== m.role).slice(0, 2).join(' · ') || TAB_LABEL[state.tab];
    box.innerHTML = `<div class="spot__bg" style="${m.avatar ? `background-image:url('${esc(m.avatar)}')` : `background:${accentOf(m)}`}"></div>
      <div class="spot__in swap">
        <span class="spot__tag">${tag}</span>
        <div class="spot__hang"><span class="orn__wrap" style="transform-origin:50% -42px"><span class="orn__cap" style="top:-10px"></span><span class="orn__ball">${avatar(m)}</span></span></div>
        <h3>${esc(nameOf(m))}</h3>
        <span class="user">${m.usuario ? '@' + esc(m.usuario) : 'Família Royal'}</span>
        ${p.title && state.tab !== 'staff' ? `<span class="ttl">${esc(p.title)}</span>` : ''}
        ${p.motto || m.descricao ? `<blockquote>“${esc(p.motto || m.descricao)}”</blockquote>` : ''}
        <dl class="spot__facts"><div><dt>Na casa desde</dt><dd>${esc(since)}</dd></div><div><dt>Também é</dt><dd>${esc(roles)}</dd></div></dl>
        <div class="spot__acts">
          ${m.id ? `<button type="button" class="btn btn--gold btn--sm" data-spot="profile"><svg><use href="#i-users"/></svg><span>Ver perfil</span></button>` : ''}
          <button type="button" class="btn btn--ghost btn--sm" data-spot="card"><svg><use href="#i-send"/></svg><span>Mandar cartinha</span></button>
        </div>
      </div><span class="spot__timer" id="spot-timer"></span>`;
    restartSpotTimer();
  }
  function setSpot(m, user) {
    state.spot = m || null;
    $$('#members-grid .orn').forEach((o) => o.classList.toggle('is-on', !!m && o.dataset.key === m.key));
    if (user) state.spotPausedUntil = Date.now() + 25000;
    renderSpot();
  }
  // troca automática do destaque enquanto a seção está na tela
  let spotTimer = 0, spotVisible = false;
  function restartSpotTimer() {
    clearTimeout(spotTimer);
    const bar = $('#spot-timer');
    if (reduced || !spotVisible) return;
    if (bar) { bar.classList.remove('run'); void bar.offsetWidth; bar.classList.add('run'); }
    spotTimer = setTimeout(() => {
      if (document.hidden || Date.now() < (state.spotPausedUntil || 0)) { restartSpotTimer(); return; }
      const list = filtered(); if (list.length < 2) return;
      const i = list.findIndex((m) => m.key === state.spot?.key);
      setSpot(list[(i + 1) % list.length], false);
    }, 7000);
  }
  new IntersectionObserver((es) => es.forEach((e) => { spotVisible = e.isIntersecting; restartSpotTimer(); }), { threshold: 0.25 }).observe($('#membros'));
  $('#members-grid')?.addEventListener('click', (e) => {
    const o = e.target.closest('.orn'); if (!o) return;
    const m = filtered().find((x) => x.key === o.dataset.key); if (!m) return;
    if (state.spot?.key === m.key && m.id) { openProfile(m.id); return; }
    setSpot(m, true);
    if (matchMedia('(max-width:1020px)').matches) $('#spot').scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'center' });
  });
  $('#spot')?.addEventListener('click', (e) => {
    const b = e.target.closest('[data-spot]'); const m = state.spot; if (!b || !m) return;
    if (b.dataset.spot === 'profile') openProfile(m.id);
    else { card.setTarget(m.id || '', nameOf(m)); location.hash = '#cartoes'; }
  });
  $('#member-filter')?.addEventListener('input', (e) => { state.filter = e.target.value; renderMembers(); });
  const TABS = ['staff', 'oficiais', 'contribuidores'];
  $$('.cast-tab').forEach((t) => t.addEventListener('click', () => {
    state.tab = t.dataset.tab; state.spot = null;
    $$('.cast-tab').forEach((x) => { const on = x === t; x.classList.toggle('is-active', on); x.setAttribute('aria-selected', String(on)); });
    $('#cast-glider').style.transform = `translateX(${TABS.indexOf(state.tab) * 100}%)`;
    renderMembers();
  }));

  /* ------------------------------------------------------------- lucky */
  const RARITY = { rare: ['Rara', '#7cc4ff'], epic: ['Épica', '#c792ff'], legendary: ['Lendária', '#ffcd6b'], secret: ['Secreta', '#ff6b8b'] };
  const TICKER_FALLBACK = [
    'A lareira da Família ROYAL está acesa', 'Abra Lucky Blocks no Discord e apareça aqui', 'Mande uma cartinha de Natal para alguém da casa',
    'Raridades: Rara, Épica, Lendária e Secreta', 'Feliz Natal, Família!',
  ];
  function renderTicker() {
    const move = $('#ticker-move'); if (!move) return;
    const items = state.wins.length
      ? state.wins.slice(0, 14).map((w) => `<span class="ticker__item"><img src="${esc(w.avatar)}" alt="" loading="lazy" referrerpolicy="no-referrer"/><b>${esc(w.winner)}</b> tirou <b style="color:${(RARITY[w.rarity] || [])[1] || '#fff'}">${esc(w.reward)}</b> · ${esc(w.rarity_label || '')}</span>`)
      : TICKER_FALLBACK.map((t) => `<span class="ticker__item">${esc(t)}</span>`);
    const html = items.join('');
    move.innerHTML = html + html; // duplicado para o loop contínuo
    move.style.setProperty('--speed', `${Math.max(28, items.length * 7)}s`);
  }
  function renderFeed() {
    const list = $('#lucky-feed'); if (!list) return;
    if (!state.wins.length) {
      list.innerHTML = `<li><img src="${IMG}ic2-lucky.webp" alt="" style="border-radius:10px"/><div class="who"><b>Nenhuma raridade por enquanto</b><span>Quando alguém tirar algo raro no Discord, aparece aqui na hora.</span></div></li>`;
      return;
    }
    list.innerHTML = state.wins.slice(0, 12).map((w) => {
      const [label, color] = RARITY[w.rarity] || [w.rarity_label, '#fff'];
      const isNew = state.seenWins.size && !state.seenWins.has(w.id);
      return `<li class="${isNew ? 'is-new' : ''}"><img src="${esc(w.avatar)}" alt="" loading="lazy" referrerpolicy="no-referrer"/><div class="who"><b>${esc(w.winner)}</b><span>${esc(w.reward)}</span></div><span class="tag" style="color:${color}">${esc(label)}</span><time datetime="${esc(w.created_at)}">${ago(w.created_at)}</time></li>`;
    }).join('');
  }
  async function loadLucky() {
    let poll = 30;
    try {
      const data = await api('/api/royal/lucky-live');
      const wins = Array.isArray(data.wins) ? data.wins : [];
      const fresh = state.seenWins.size ? wins.filter((w) => !state.seenWins.has(w.id)) : [];
      state.wins = wins; renderFeed(); renderTicker();
      fresh.slice(0, 2).forEach((w) => toast(`${w.winner} tirou ${w.reward} (${w.rarity_label})!`));
      wins.forEach((w) => state.seenWins.add(w.id));
      $('#feed-updated').textContent = 'atualizado ' + new Date().toLocaleTimeString('pt-BR', { ...tz, hour: '2-digit', minute: '2-digit' });
      poll = clamp(Number(data.poll_seconds) || 20, 10, 120);
    } catch {
      if (!state.wins.length) { renderFeed(); renderTicker(); $('#feed-updated').textContent = 'aguardando o Discord'; }
      poll = 60;
    }
    setTimeout(() => { if (!document.hidden) loadLucky(); else document.addEventListener('visibilitychange', loadLucky, { once: true }); }, poll * 1000);
  }

  /* --------------------------------------------------- correio natalino */
  // 10 modelos desenhados em canvas. Cada um define cores, fundo e enfeites;
  // o texto é sempre composto pela mesma função para ficar legível em todos.
  const CardArt = (() => {
    const crest = new Image(); crest.src = IMG + 'crest-natal.webp';
    function rng(seed) { return () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }; }
    function rr(c, x, y, w, h, r, keep) { if (!keep) c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
    function lin(c, W, H, stops, x1 = W, y1 = H) { const g = c.createLinearGradient(0, 0, x1, y1); stops.forEach((s, i) => g.addColorStop(i / (stops.length - 1), s)); c.fillStyle = g; c.fillRect(0, 0, W, H); }
    function glow(c, x, y, r, col) { const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, col); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2); }
    function dots(c, R, W, H, n, col, max = 3.2, ymax = 1) { c.fillStyle = col; for (let k = 0; k < n; k++) { const x = R() * W, y = R() * H * ymax, r = 0.8 + R() * max; c.beginPath(); c.arc(x, y, r, 0, 6.283); c.fill(); } }
    function frame(c, W, H, col, alpha = 0.9) { c.save(); c.strokeStyle = col; c.globalAlpha = alpha; c.lineWidth = 3; rr(c, 34, 34, W - 68, H - 68, 30); c.stroke(); c.globalAlpha = alpha * 0.5; c.lineWidth = 1.5; rr(c, 48, 48, W - 96, H - 96, 22); c.stroke(); c.restore(); }
    function holly(c, x, y, sc, flip) {
      c.save(); c.translate(x, y); c.scale(flip ? -sc : sc, sc);
      const leaf = (rot) => { c.save(); c.rotate(rot); c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(20, -18, 52, -14, 74, 0); c.bezierCurveTo(52, 14, 20, 18, 0, 0); c.fillStyle = '#1f6b47'; c.fill(); c.strokeStyle = '#0f3d27'; c.lineWidth = 2; c.beginPath(); c.moveTo(4, 0); c.lineTo(68, 0); c.stroke(); c.restore(); };
      leaf(-0.35); leaf(0.55); leaf(1.4);
      [[10, -6], [24, 8], [6, 16]].forEach(([bx, by]) => { const g = c.createRadialGradient(bx - 3, by - 3, 1, bx, by, 11); g.addColorStop(0, '#ff8a9c'); g.addColorStop(1, '#b3142f'); c.fillStyle = g; c.beginPath(); c.arc(bx, by, 10, 0, 6.283); c.fill(); });
      c.restore();
    }
    function flake(c, x, y, r, col, lw = 2) {
      c.save(); c.translate(x, y); c.strokeStyle = col; c.lineWidth = lw; c.lineCap = 'round';
      for (let k = 0; k < 6; k++) { c.rotate(Math.PI / 3); c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -r); c.moveTo(0, -r * 0.55); c.lineTo(-r * 0.22, -r * 0.75); c.moveTo(0, -r * 0.55); c.lineTo(r * 0.22, -r * 0.75); c.stroke(); }
      c.restore();
    }
    function star4(c, x, y, r, col) { c.save(); c.fillStyle = col; c.beginPath(); c.moveTo(x, y - r); c.quadraticCurveTo(x, y, x + r, y); c.quadraticCurveTo(x, y, x, y + r); c.quadraticCurveTo(x, y, x - r, y); c.quadraticCurveTo(x, y, x, y - r); c.fill(); c.restore(); }
    function candy(c, x, y, r) {
      c.save(); c.translate(x, y);
      for (let k = 0; k < 12; k++) { c.beginPath(); c.moveTo(0, 0); c.arc(0, 0, r, (k * Math.PI) / 6, ((k + 1) * Math.PI) / 6); c.fillStyle = k % 2 ? '#fff' : '#d22a47'; c.fill(); }
      c.beginPath(); c.arc(0, 0, r * 0.3, 0, 6.283); c.fillStyle = '#fff'; c.fill(); c.lineWidth = 3; c.strokeStyle = 'rgba(120,10,30,.25)'; c.beginPath(); c.arc(0, 0, r, 0, 6.283); c.stroke();
      c.restore();
    }
    function sleigh(c, x, y, s, col) {
      c.save(); c.translate(x, y); c.scale(s, s); c.fillStyle = col; c.strokeStyle = col; c.lineWidth = 2;
      const deer = (dx) => { c.save(); c.translate(dx, 0); c.beginPath(); c.ellipse(0, 0, 16, 6, -0.15, 0, 6.283); c.fill(); c.beginPath(); c.moveTo(12, -3); c.lineTo(20, -14); c.lineTo(24, -12); c.lineTo(16, -1); c.fill(); c.beginPath(); c.moveTo(20, -14); c.lineTo(18, -22); c.moveTo(21, -15); c.lineTo(27, -21); c.stroke(); c.beginPath(); c.moveTo(-10, 3); c.lineTo(-16, 14); c.moveTo(8, 3); c.lineTo(14, 13); c.stroke(); c.restore(); };
      deer(60); deer(100); deer(140);
      c.beginPath(); c.moveTo(-40, -10); c.lineTo(10, -10); c.quadraticCurveTo(22, -10, 18, 4); c.lineTo(-30, 4); c.quadraticCurveTo(-46, 4, -40, -10); c.fill();
      c.beginPath(); c.moveTo(-44, 12); c.lineTo(18, 12); c.quadraticCurveTo(28, 12, 26, 4); c.stroke();
      c.beginPath(); c.moveTo(18, -4); c.lineTo(46, -2); c.stroke();
      c.restore();
    }
    function bow(c, x, y, s, col, dark) {
      c.save(); c.translate(x, y); c.scale(s, s); c.fillStyle = col; c.strokeStyle = dark; c.lineWidth = 3;
      [[-1], [1]].forEach(([d]) => { c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(d * 70, -70, d * 120, -10, d * 70, 20); c.bezierCurveTo(d * 40, 30, d * 15, 12, 0, 0); c.fill(); c.stroke(); });
      [[-1], [1]].forEach(([d]) => { c.beginPath(); c.moveTo(0, 6); c.lineTo(d * 40, 90); c.lineTo(d * 22, 84); c.lineTo(d * 10, 100); c.lineTo(d * 4, 8); c.closePath(); c.fill(); c.stroke(); });
      c.beginPath(); c.arc(0, 4, 16, 0, 6.283); c.fill(); c.stroke();
      c.restore();
    }
    function stocking(c, x, y, s, col) {
      c.save(); c.translate(x, y); c.scale(s, s);
      c.strokeStyle = 'rgba(255,230,190,.6)'; c.lineWidth = 2; c.beginPath(); c.moveTo(20, -40); c.lineTo(20, 0); c.stroke();
      c.fillStyle = col; c.beginPath(); c.moveTo(0, 0); c.lineTo(42, 0); c.lineTo(42, 70); c.quadraticCurveTo(44, 104, 10, 104); c.lineTo(-22, 104); c.quadraticCurveTo(-40, 104, -38, 88); c.quadraticCurveTo(-34, 74, 0, 72); c.closePath(); c.fill();
      c.fillStyle = '#fff6ec'; rr(c, -6, -6, 54, 22, 10); c.fill();
      c.fillStyle = 'rgba(255,255,255,.25)'; for (let k = 0; k < 3; k++) { c.beginPath(); c.arc(8 + k * 12, 40 + k * 10, 4, 0, 6.283); c.fill(); }
      c.restore();
    }
    function ginger(c, x, y, s) {
      c.save(); c.translate(x, y); c.scale(s, s);
      c.fillStyle = '#b8743c'; c.strokeStyle = '#b8743c'; c.lineCap = 'round';
      c.beginPath(); c.arc(0, -70, 30, 0, 6.283); c.fill();
      c.lineWidth = 30; c.beginPath(); c.moveTo(-40, -20); c.lineTo(40, -20); c.stroke();
      c.beginPath(); c.ellipse(0, 0, 34, 44, 0, 0, 6.283); c.fill();
      c.beginPath(); c.moveTo(-14, 30); c.lineTo(-28, 72); c.moveTo(14, 30); c.lineTo(28, 72); c.stroke();
      c.strokeStyle = '#fff'; c.lineWidth = 4; c.fillStyle = '#fff';
      c.beginPath(); c.arc(-10, -76, 4, 0, 6.283); c.arc(10, -76, 4, 0, 6.283); c.fill();
      c.beginPath(); c.arc(0, -64, 12, 0.3, Math.PI - 0.3); c.stroke();
      [[-50, -20], [50, -20], [-30, 74], [30, 74]].forEach(([a, b]) => { c.beginPath(); c.moveTo(a - 8, b - 6); c.lineTo(a, b + 4); c.lineTo(a + 8, b - 6); c.stroke(); });
      c.fillStyle = '#d22a47'; [-8, 8, 24].forEach((b) => { c.beginPath(); c.arc(0, b - 10, 5, 0, 6.283); c.fill(); });
      c.restore();
    }
    function globe(c, cx, cy, R) {
      c.save();
      // base
      c.fillStyle = '#7a1f2e'; c.beginPath(); c.moveTo(cx - R * 0.75, cy + R * 0.78); c.lineTo(cx + R * 0.75, cy + R * 0.78); c.lineTo(cx + R * 0.92, cy + R * 1.18); c.lineTo(cx - R * 0.92, cy + R * 1.18); c.closePath(); c.fill();
      c.fillStyle = '#e7bf78'; c.fillRect(cx - R * 0.85, cy + R * 0.92, R * 1.7, R * 0.08);
      // vidro
      c.beginPath(); c.arc(cx, cy, R, 0, 6.283); c.save(); c.clip();
      const g = c.createRadialGradient(cx - R * 0.3, cy - R * 0.4, R * 0.1, cx, cy, R); g.addColorStop(0, '#f4fbff'); g.addColorStop(1, '#a9cbee'); c.fillStyle = g; c.fillRect(cx - R, cy - R, R * 2, R * 2);
      c.fillStyle = '#fff'; c.beginPath(); c.ellipse(cx, cy + R * 0.75, R * 1.1, R * 0.35, 0, 0, 6.283); c.fill();
      // pinheirinho
      c.fillStyle = '#1f6b47'; [[0.55, 0.5], [0.42, 0.18], [0.3, -0.12]].forEach(([w, yy]) => { c.beginPath(); c.moveTo(cx, cy + R * (yy - 0.42)); c.lineTo(cx + R * w, cy + R * (yy + 0.08)); c.lineTo(cx - R * w, cy + R * (yy + 0.08)); c.closePath(); c.fill(); });
      c.fillStyle = '#5a3418'; c.fillRect(cx - R * 0.07, cy + R * 0.58, R * 0.14, R * 0.14);
      star4(c, cx, cy - R * 0.58, R * 0.12, '#f2cf88');
      [[-0.2, 0.3, '#d22a47'], [0.18, 0.05, '#f2cf88'], [-0.1, -0.05, '#7cc4ff'], [0.25, 0.42, '#f2cf88']].forEach(([a, b, col]) => { c.fillStyle = col; c.beginPath(); c.arc(cx + R * a, cy + R * b, R * 0.04, 0, 6.283); c.fill(); });
      const r2 = rng(42); c.fillStyle = 'rgba(255,255,255,.95)'; for (let k = 0; k < 40; k++) { c.beginPath(); c.arc(cx + (r2() * 2 - 1) * R, cy + (r2() * 2 - 1) * R, 1.5 + r2() * 2.5, 0, 6.283); c.fill(); }
      c.restore();
      c.strokeStyle = 'rgba(255,255,255,.9)'; c.lineWidth = 6; c.beginPath(); c.arc(cx, cy, R * 0.82, Math.PI * 1.1, Math.PI * 1.45); c.stroke();
      c.strokeStyle = 'rgba(30,60,100,.35)'; c.lineWidth = 3; c.beginPath(); c.arc(cx, cy, R, 0, 6.283); c.stroke();
      c.restore();
    }
    function bricks(c, W, H, y0) {
      c.save(); c.globalAlpha = 0.18; c.strokeStyle = '#ff9a5a'; c.lineWidth = 2;
      for (let y = y0, row = 0; y < H; y += 34, row++) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); for (let x = (row % 2) * 40; x < W; x += 80) { c.beginPath(); c.moveTo(x, y); c.lineTo(x, y + 34); c.stroke(); } }
      c.restore();
    }
    function garlandTop(c, W, R) {
      c.save(); c.strokeStyle = '#1f5641'; c.lineWidth = 14; c.lineCap = 'round';
      c.beginPath(); c.moveTo(40, 60); c.quadraticCurveTo(W / 4, 120, W / 2, 62); c.quadraticCurveTo(W * 0.75, 120, W - 40, 60); c.stroke();
      const cols = ['#ff4d6d', '#ffd36b', '#7cf2cf', '#ff9f43', '#c792ff'];
      for (let k = 0; k < 18; k++) {
        const t = (k + 0.5) / 18; const seg = t < 0.5 ? t * 2 : (t - 0.5) * 2; const x0 = t < 0.5 ? 40 : W / 2; const x2 = t < 0.5 ? W / 2 : W - 40;
        const x = (1 - seg) ** 2 * x0 + 2 * (1 - seg) * seg * ((x0 + x2) / 2) + seg * seg * x2; const y = (1 - seg) ** 2 * 61 + 2 * (1 - seg) * seg * 120 + seg * seg * 61;
        glow(c, x, y + 10, 22, cols[k % 5] + '88'); c.fillStyle = cols[k % 5]; c.beginPath(); c.ellipse(x, y + 10, 6, 9, 0, 0, 6.283); c.fill();
      }
      c.restore();
    }

    const BASE_TPL = [
      { k: 'royal', n: 'Dourado Royal', d: 'Vinho, ouro e azevinho', extra: true, base: '#4a0f22', ink: '#fff4e2', soft: '#f3dcc8', acc: '#f2cf88',
        draw(c, W, H, R) { lin(c, W, H, ['#2a0716', '#6d1430', '#8f1d3b']); glow(c, W * 0.78, H * 0.2, W * 0.5, 'rgba(255,220,160,.24)'); dots(c, R, W, H, 70, 'rgba(255,240,220,.5)'); frame(c, W, H, '#e7bf78'); holly(c, 70, 70, 1); holly(c, W - 70, H - 70, 1, true); } },
      { k: 'aurora', n: 'Aurora de Natal', d: 'Céu polar com luzes dançando', layout: 'left', base: '#071a24', ink: '#effcff', soft: '#c9eef0', acc: '#7cf2cf',
        draw(c, W, H, R) {
          lin(c, W, H, ['#03101a', '#0b2d3b', '#174f5a']); dots(c, R, W, H, 120, 'rgba(255,255,255,.7)', 1.6, 0.7);
          for (let k = 0; k < 3; k++) { const a = c.createLinearGradient(0, 80 + k * 50, W, 220 + k * 40); a.addColorStop(0, 'rgba(124,242,207,0)'); a.addColorStop(0.5, `rgba(${k ? '150,120,255' : '124,242,207'},.2)`); a.addColorStop(1, 'rgba(124,242,207,0)'); c.fillStyle = a; c.beginPath(); c.moveTo(0, 160 + k * 40); c.bezierCurveTo(W * 0.3, 40 + k * 30, W * 0.6, 260, W, 90 + k * 40); c.lineTo(W, 200 + k * 40); c.bezierCurveTo(W * 0.6, 340, W * 0.3, 120 + k * 30, 0, 260 + k * 40); c.fill(); }
          c.fillStyle = '#04121a'; c.beginPath(); c.moveTo(0, H); for (let x = 0; x <= W; x += 60) c.lineTo(x, H - 40 - ((x * 7) % 50)); c.lineTo(W, H); c.fill();
          frame(c, W, H, '#9fe8ff', 0.7);
        } },
      { k: 'carta', n: 'Pergaminho', d: 'Papel antigo e selo de cera', extra: true, base: '#f6e6c6', ink: '#3a1a10', soft: '#5a3424', acc: '#8f1d3b', crestOff: true,
        draw(c, W, H, R) {
          lin(c, W, H, ['#fff6e4', '#f6e6c6', '#ead2a6']); const v = c.createRadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, W * 0.7); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(120,70,20,.35)'); c.fillStyle = v; c.fillRect(0, 0, W, H);
          dots(c, R, W, H, 60, 'rgba(150,100,40,.12)', 5); frame(c, W, H, '#b5803d');
          // selo de cera
          const sx = W - 170, sy = 150; c.save(); c.fillStyle = '#9b1c34'; c.beginPath(); for (let k = 0; k <= 24; k++) { const a = (k / 24) * 6.283; const rr2 = 78 + (k % 2 ? 6 : -2); c.lineTo(sx + Math.cos(a) * rr2, sy + Math.sin(a) * rr2); } c.fill();
          c.fillStyle = '#7c1428'; c.beginPath(); c.arc(sx, sy, 58, 0, 6.283); c.fill(); c.restore();
          if (crest.complete && crest.naturalWidth) c.drawImage(crest, sx - 44, sy - 48, 88, 94);
          c.strokeStyle = '#b5803d'; c.lineWidth = 3; c.beginPath(); c.moveTo(sx - 30, sy + 70); c.lineTo(sx - 60, sy + 150); c.moveTo(sx + 30, sy + 70); c.lineTo(sx + 50, sy + 160); c.stroke();
        } },
      { k: 'vila', n: 'Vila Nevada', d: 'Pinheiros e casinhas acesas', base: '#0d2a1d', ink: '#fff8ea', soft: '#e7efe0', acc: '#f3d48e',
        draw(c, W, H, R) {
          lin(c, W, H, ['#06180f', '#123528', '#1f5641']); dots(c, R, W, H, 80, 'rgba(255,255,255,.6)');
          c.fillStyle = 'rgba(255,255,255,.07)'; for (let x = 0; x < W; x += 150) { c.beginPath(); c.moveTo(x, H); c.lineTo(x + 75, H - 170 - (x % 3) * 30); c.lineTo(x + 150, H); c.fill(); }
          [[W - 300, 0.9], [W - 190, 1.1], [W - 420, 0.75]].forEach(([x, s]) => { c.fillStyle = '#0c2219'; c.fillRect(x, H - 120 * s, 70 * s, 80 * s); c.beginPath(); c.moveTo(x - 10 * s, H - 118 * s); c.lineTo(x + 35 * s, H - 170 * s); c.lineTo(x + 80 * s, H - 118 * s); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.moveTo(x - 10 * s, H - 118 * s); c.lineTo(x + 35 * s, H - 172 * s); c.lineTo(x + 80 * s, H - 118 * s); c.lineTo(x + 70 * s, H - 122 * s); c.lineTo(x + 35 * s, H - 160 * s); c.lineTo(x, H - 122 * s); c.fill(); c.fillStyle = '#ffd36b'; c.fillRect(x + 12 * s, H - 100 * s, 16 * s, 16 * s); c.fillRect(x + 42 * s, H - 100 * s, 16 * s, 16 * s); glow(c, x + 35 * s, H - 92 * s, 50 * s, 'rgba(255,211,107,.25)'); });
          c.fillStyle = 'rgba(255,255,255,.92)'; c.beginPath(); c.moveTo(0, H - 40); c.bezierCurveTo(W * 0.3, H - 90, W * 0.6, H - 10, W, H - 60); c.lineTo(W, H); c.lineTo(0, H); c.fill();
          frame(c, W, H, '#f3e6c4', 0.75);
        } },
      { k: 'bengala', n: 'Bengala Doce', d: 'Listras de doce de menta', extra: true, base: '#fdeee8', ink: '#5a1020', soft: '#6e2a35', acc: '#c8324f', crestOff: true, maxW: 760,
        draw(c, W, H) {
          lin(c, W, H, ['#fffaf3', '#fdeee8', '#fbe1dc']);
          c.save(); c.beginPath(); c.rect(0, 0, W, H); rr(c, 46, 46, W - 92, H - 92, 26, true); c.clip('evenodd');
          c.fillStyle = '#fff'; c.fillRect(0, 0, W, H); c.fillStyle = '#d22a47';
          for (let x = -H; x < W + H; x += 44) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x + 22, 0); c.lineTo(x + 22 + H, H); c.lineTo(x + H, H); c.fill(); }
          c.restore();
          c.strokeStyle = 'rgba(160,20,40,.35)'; c.lineWidth = 2; rr(c, 46, 46, W - 92, H - 92, 26); c.stroke();
          candy(c, W - 150, 150, 62); candy(c, W - 250, H - 150, 40); candy(c, W - 110, H - 230, 30);
          c.save(); c.translate(W - 140, 320); c.rotate(0.35); c.lineCap = 'round'; c.lineWidth = 26; c.strokeStyle = '#fff'; c.beginPath(); c.moveTo(0, 120); c.lineTo(0, 0); c.arc(-34, 0, 34, 0, Math.PI, true); c.stroke(); c.lineWidth = 26; c.setLineDash([16, 16]); c.strokeStyle = '#d22a47'; c.stroke(); c.restore();
        } },
      { k: 'noite', n: 'Noite Feliz', d: 'Lua cheia e o trenó no céu', extra: true, base: '#0d1a40', ink: '#eef2ff', soft: '#cdd6f6', acc: '#ffe7a8', crestOff: true, maxW: 600,
        draw(c, W, H, R) {
          lin(c, W, H, ['#040817', '#0d1a40', '#1d2c63'], 0, H); dots(c, R, W, H, 160, 'rgba(255,255,255,.8)', 1.4);
          for (let k = 0; k < 7; k++) star4(c, R() * W, R() * H * 0.6, 6 + R() * 8, 'rgba(255,240,200,.9)');
          const mx = W - 220, my = H - 250; glow(c, mx, my, 260, 'rgba(255,240,200,.35)'); c.fillStyle = '#fff4d6'; c.beginPath(); c.arc(mx, my, 140, 0, 6.283); c.fill();
          c.fillStyle = 'rgba(200,180,140,.35)'; [[-40, -30, 22], [30, 20, 30], [-10, 60, 14], [60, -50, 12]].forEach(([a, b, r]) => { c.beginPath(); c.arc(mx + a, my + b, r, 0, 6.283); c.fill(); });
          sleigh(c, mx - 40, my - 30, 0.95, '#0d1a40');
          c.fillStyle = '#0a1330'; c.beginPath(); c.moveTo(0, H); c.bezierCurveTo(W * 0.25, H - 90, W * 0.5, H - 40, W * 0.7, H - 80); c.bezierCurveTo(W * 0.85, H - 110, W, H - 60, W, H - 60); c.lineTo(W, H); c.fill();
          frame(c, W, H, '#ffe7a8', 0.55);
        } },
      { k: 'gengibre', n: 'Biscoito de Gengibre', d: 'Massa quentinha com glacê', extra: true, base: '#6b3a1c', ink: '#fff4e4', soft: '#f6dcc0', acc: '#ffd9a0', crestOff: true, maxW: 780,
        draw(c, W, H, R) {
          lin(c, W, H, ['#4a2610', '#6b3a1c', '#84502a']); dots(c, R, W, H, 50, 'rgba(255,220,180,.1)', 4);
          c.strokeStyle = '#fff'; c.lineWidth = 7; c.lineCap = 'round'; c.beginPath();
          const inset = 46, amp = 9, step = 36; const path = [];
          for (let x = inset; x <= W - inset; x += 4) path.push([x, inset + Math.sin(x / step * Math.PI) * amp]);
          for (let y = inset; y <= H - inset; y += 4) path.push([W - inset + Math.sin(y / step * Math.PI) * amp, y]);
          for (let x = W - inset; x >= inset; x -= 4) path.push([x, H - inset + Math.sin(x / step * Math.PI) * amp]);
          for (let y = H - inset; y >= inset; y -= 4) path.push([inset + Math.sin(y / step * Math.PI) * amp, y]);
          path.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.closePath(); c.stroke();
          c.fillStyle = '#fff'; for (let x = 70; x < W - 60; x += 72) { c.beginPath(); c.arc(x, 74, 3.5, 0, 6.283); c.arc(x, H - 74, 3.5, 0, 6.283); c.fill(); }
          ginger(c, W - 190, H - 250, 1.6); ginger(c, W - 330, H - 160, 0.9);
          c.save(); c.translate(W - 170, 140); c.rotate(-0.3); c.fillStyle = '#b8743c'; c.beginPath(); for (let k = 0; k < 10; k++) { const a = (k / 10) * 6.283 - Math.PI / 2; const r = k % 2 ? 26 : 60; c.lineTo(Math.cos(a) * r, Math.sin(a) * r); } c.closePath(); c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 4; c.stroke(); c.restore();
        } },
      { k: 'globo', n: 'Globo de Neve', d: 'Inverno guardado no vidro', extra: true, base: '#dcebfb', ink: '#13294b', soft: '#2a4268', acc: '#c8324f', crestOff: true, maxW: 720,
        draw(c, W, H, R) {
          lin(c, W, H, ['#f4f9ff', '#dcebfb', '#c4daf3']);
          for (let k = 0; k < 22; k++) flake(c, R() * W, R() * H, 8 + R() * 16, 'rgba(120,160,210,.35)', 2);
          globe(c, W - 200, 300, 140);
          frame(c, W, H, '#8fb4dd', 0.9);
        } },
      { k: 'lareira', n: 'Lareira Royal', d: 'Meias penduradas e brasa acesa', base: '#1d0b07', ink: '#fff1e0', soft: '#f3d6bd', acc: '#ffc46b', crestOff: true, maxW: 760,
        draw(c, W, H, R) {
          lin(c, W, H, ['#140806', '#2a0f08', '#3a170c'], 0, H); bricks(c, W, H, H - 150); glow(c, W * 0.35, H + 60, 520, 'rgba(255,140,50,.45)'); glow(c, W * 0.7, H + 40, 320, 'rgba(255,90,40,.3)');
          dots(c, R, W, H, 40, 'rgba(255,180,90,.5)', 2.2);
          garlandTop(c, W, R);
          stocking(c, W - 300, 150, 1, '#c8324f'); stocking(c, W - 200, 170, 1.05, '#1f6b47'); stocking(c, W - 100, 150, 0.95, '#c8324f');
          frame(c, W, H, '#ffc46b', 0.5);
        } },
      { k: 'presente', n: 'Presente Especial', d: 'Papel de presente e etiqueta', base: '#fff7ea', layout: 'tag', ink: '#3a1a10', soft: '#5a3424', acc: '#8f1d3b', crestOff: true, maxW: 700,
        draw(c, W, H, R) {
          lin(c, W, H, ['#8c1028', '#b31e3a', '#c8324f']);
          c.fillStyle = 'rgba(255,255,255,.08)'; for (let y = 20; y < H; y += 60) for (let x = (y / 60 % 2) * 30; x < W; x += 60) { c.save(); c.translate(x, y); c.rotate(Math.PI / 4); c.fillRect(-6, -6, 12, 12); c.restore(); }
          const rx = W - 250; c.fillStyle = '#e7bf78'; c.fillRect(rx - 30, 0, 60, H); c.fillStyle = 'rgba(255,255,255,.25)'; c.fillRect(rx - 30, 0, 8, H);
          c.fillStyle = '#e7bf78'; c.fillRect(rx, H - 200, W - rx, 46);
          // etiqueta
          c.save(); c.shadowColor = 'rgba(0,0,0,.35)'; c.shadowBlur = 30; c.shadowOffsetY = 10; c.fillStyle = '#fff7ea';
          c.beginPath(); c.moveTo(70, 60); c.lineTo(W - 360, 60); c.lineTo(W - 330, H / 2); c.lineTo(W - 360, H - 60); c.lineTo(70, H - 60); c.closePath(); c.fill(); c.restore();
          c.strokeStyle = '#d9b27a'; c.lineWidth = 2; c.setLineDash([8, 8]); c.beginPath(); c.moveTo(86, 76); c.lineTo(W - 368, 76); c.lineTo(W - 346, H / 2); c.lineTo(W - 368, H - 76); c.lineTo(86, H - 76); c.closePath(); c.stroke(); c.setLineDash([]);
          c.fillStyle = '#b31e3a'; c.beginPath(); c.arc(W - 372, H / 2, 12, 0, 6.283); c.fill(); c.strokeStyle = '#e7bf78'; c.lineWidth = 3; c.beginPath(); c.moveTo(W - 372, H / 2); c.quadraticCurveTo(W - 320, H / 2 - 90, rx - 10, 170); c.stroke();
          bow(c, rx, 150, 1.25, '#f2cf88', '#b98a42');
        } },
    ];
    /* ---- Fase B: enfeites dos modelos novos (desenho próprio em canvas) ---- */
    const bruna = new Image(); bruna.src = IMG + 'bruna-card.webp';
    function heart(c, x, y, s, col) { c.save(); c.translate(x, y); c.scale(s, s); c.fillStyle = col; c.beginPath(); c.moveTo(0, 12); c.bezierCurveTo(-26, -6, -14, -30, 0, -16); c.bezierCurveTo(14, -30, 26, -6, 0, 12); c.fill(); c.restore(); }
    function butterfly(c, x, y, s, a, b, rot = 0) {
      c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s);
      [-1, 1].forEach((d) => {
        const g = c.createLinearGradient(0, -40, d * 50, 30); g.addColorStop(0, a); g.addColorStop(1, b); c.fillStyle = g;
        c.beginPath(); c.moveTo(0, -2); c.bezierCurveTo(d * 18, -46, d * 62, -40, d * 50, -8); c.bezierCurveTo(d * 44, 6, d * 18, 4, 0, 0); c.fill();
        c.beginPath(); c.moveTo(0, 2); c.bezierCurveTo(d * 30, 6, d * 44, 34, d * 22, 40); c.bezierCurveTo(d * 10, 42, d * 4, 22, 0, 4); c.fill();
        c.fillStyle = 'rgba(255,255,255,.55)'; c.beginPath(); c.arc(d * 34, -22, 5, 0, 6.283); c.arc(d * 20, 26, 3.5, 0, 6.283); c.fill();
      });
      c.fillStyle = '#2a1830'; c.beginPath(); c.ellipse(0, 4, 3.5, 20, 0, 0, 6.283); c.fill();
      c.strokeStyle = '#2a1830'; c.lineWidth = 1.6; c.beginPath(); c.moveTo(0, -14); c.quadraticCurveTo(-6, -30, -12, -32); c.moveTo(0, -14); c.quadraticCurveTo(6, -30, 12, -32); c.stroke();
      c.restore();
    }
    function polaroid(c, x, y, w, rot, scene) {
      c.save(); c.translate(x, y); c.rotate(rot);
      c.shadowColor = 'rgba(0,0,0,.45)'; c.shadowBlur = 22; c.shadowOffsetY = 10; c.fillStyle = '#fbf7ef'; c.fillRect(-w / 2, -w / 2, w, w * 1.18); c.shadowColor = 'transparent';
      const iw = w - 24; c.save(); c.beginPath(); c.rect(-iw / 2, -w / 2 + 12, iw, iw); c.clip(); scene(c, -iw / 2, -w / 2 + 12, iw); c.restore();
      c.fillStyle = 'rgba(221,182,108,.85)'; c.save(); c.translate(0, -w / 2 - 6); c.rotate(-0.08); c.fillRect(-34, -10, 68, 20); c.restore();
      c.restore();
    }
    function stamp(c, x, y, w, h, col) {
      c.save(); c.translate(x, y); c.fillStyle = '#fff9ef';
      c.beginPath(); const r = 5; for (let k = 0; k <= w; k += 2 * r) { c.arc(k, 0, r, 0, Math.PI, true); } for (let k = 0; k <= h; k += 2 * r) { c.arc(w, k, r, -Math.PI / 2, Math.PI / 2, true); } for (let k = w; k >= 0; k -= 2 * r) { c.arc(k, h, r, 0, Math.PI, false); } for (let k = h; k >= 0; k -= 2 * r) { c.arc(0, k, r, Math.PI / 2, -Math.PI / 2, true); }
      c.fillRect(0, 0, w, h); c.fillStyle = col; c.fillRect(10, 10, w - 20, h - 20);
      if (crest.complete && crest.naturalWidth) c.drawImage(crest, w / 2 - (h - 34) / 2.1, 16, (h - 34) / 1.05, h - 34);
      c.restore();
    }
    function postmark(c, x, y, r, col) {
      c.save(); c.strokeStyle = col; c.lineWidth = 3; c.globalAlpha = 0.7; c.beginPath(); c.arc(x, y, r, 0, 6.283); c.stroke(); c.beginPath(); c.arc(x, y, r - 10, 0, 6.283); c.stroke();
      c.font = '600 15px "Royal Label", Georgia, serif'; c.fillStyle = col; c.textAlign = 'center'; c.fillText('ROYAL', x, y - 4); c.fillText('25·XII', x, y + 16);
      for (let k = 0; k < 4; k++) { c.beginPath(); c.moveTo(x + r + 8, y - 18 + k * 12); c.bezierCurveTo(x + r + 50, y - 30 + k * 12, x + r + 90, y - 6 + k * 12, x + r + 140, y - 18 + k * 12); c.stroke(); }
      c.restore();
    }
    function rays(c, x, y, r, n, col) { c.save(); c.translate(x, y); c.fillStyle = col; for (let k = 0; k < n; k++) { c.rotate((Math.PI * 2) / n); c.beginPath(); c.moveTo(-6, 0); c.lineTo(0, -r); c.lineTo(6, 0); c.fill(); } c.restore(); }
    function star5(c, x, y, R1, R2, col) { c.save(); c.beginPath(); for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + (k * Math.PI) / 5; const r = k % 2 ? R2 : R1; c.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r); } c.closePath(); c.fillStyle = col; c.fill(); c.restore(); }
    function corner(c, x, y, sx, sy, col) {
      c.save(); c.translate(x, y); c.scale(sx, sy); c.strokeStyle = col; c.lineWidth = 2.5; c.lineCap = 'round';
      c.beginPath(); c.moveTo(0, 90); c.lineTo(0, 12); c.quadraticCurveTo(0, 0, 12, 0); c.lineTo(90, 0); c.stroke();
      c.beginPath(); c.moveTo(14, 60); c.bezierCurveTo(14, 30, 30, 14, 60, 14); c.stroke();
      c.beginPath(); c.arc(26, 26, 7, 0, 6.283); c.stroke(); c.fillStyle = col; c.beginPath(); c.arc(26, 26, 2.5, 0, 6.283); c.fill();
      c.restore();
    }
    function crown(c, x, y, s, col) { c.save(); c.translate(x, y); c.scale(s, s); c.fillStyle = col; c.beginPath(); c.moveTo(-40, 20); c.lineTo(-46, -18); c.lineTo(-20, 2); c.lineTo(0, -28); c.lineTo(20, 2); c.lineTo(46, -18); c.lineTo(40, 20); c.closePath(); c.fill(); c.fillRect(-40, 24, 80, 9); [[-46, -18], [0, -28], [46, -18]].forEach(([a, b]) => { c.beginPath(); c.arc(a, b - 6, 6, 0, 6.283); c.fill(); }); c.restore(); }
    function mug(c, x, y, s, col) {
      c.save(); c.translate(x, y); c.scale(s, s); c.fillStyle = col; c.beginPath(); c.moveTo(-34, -40); c.lineTo(34, -40); c.lineTo(28, 30); c.quadraticCurveTo(26, 40, 14, 40); c.lineTo(-14, 40); c.quadraticCurveTo(-26, 40, -28, 30); c.closePath(); c.fill();
      c.strokeStyle = col; c.lineWidth = 10; c.beginPath(); c.arc(38, -6, 16, -1.2, 1.2); c.stroke();
      c.fillStyle = '#fff'; c.fillRect(-34, -40, 68, 10); heart(c, 0, 2, 0.7, '#fff');
      c.strokeStyle = 'rgba(255,255,255,.6)'; c.lineWidth = 3; [-12, 4].forEach((d) => { c.beginPath(); c.moveTo(d, -50); c.bezierCurveTo(d - 10, -64, d + 10, -74, d, -90); c.stroke(); });
      c.restore();
    }
    const NOVOS = [
      { k: 'bruna', n: 'Carta da Bruna', d: 'A rainha da casa entrega sua carta', ink: '#3b1220', soft: '#5a2a33', acc: '#831F35', crestOff: true, layout: 'left', maxW: 640, base: '#f7ead6',
        draw(c, W, H, R) {
          lin(c, W, H, ['#fff6e8', '#f6e6cc', '#efd9b6']); dots(c, R, W, H, 50, 'rgba(131,31,53,.08)', 5);
          const px = W - 420, py = 50, pw = 370, ph = H - 100;
          c.save(); c.shadowColor = 'rgba(80,20,30,.35)'; c.shadowBlur = 30; c.shadowOffsetY = 12; c.fillStyle = '#831F35'; rr(c, px - 10, py - 10, pw + 20, ph + 20, 28); c.fill(); c.restore();
          c.save(); rr(c, px, py, pw, ph, 22); c.clip();
          if (bruna.complete && bruna.naturalWidth) { const s = Math.max(pw / bruna.naturalWidth, ph / bruna.naturalHeight); const iw = bruna.naturalWidth * s, ih = bruna.naturalHeight * s; c.drawImage(bruna, px + (pw - iw) / 2 - 40, py, iw, ih); }
          else { lin(c, W, H, ['#831F35', '#4a0f1e']); }
          c.restore();
          c.strokeStyle = '#DDB66C'; c.lineWidth = 3; rr(c, px, py, pw, ph, 22); c.stroke();
          holly(c, px + 10, py + ph - 10, 0.9); c.strokeStyle = '#831F35'; c.globalAlpha = .5; c.lineWidth = 2; rr(c, 34, 34, W - 68, H - 68, 26); c.stroke(); c.globalAlpha = 1;
        } },
      { k: 'vila' },
      { k: 'imperial', n: 'Noite Imperial', d: 'Azul profundo, coroa e moldura de ouro', ink: '#fff3df', soft: '#e6dcc8', acc: '#DDB66C', crestOff: true, layout: 'center', maxW: 860, base: '#0c111c',
        draw(c, W, H, R) {
          lin(c, W, H, ['#070b14', '#0c111c', '#18233a']); glow(c, W / 2, 0, W * 0.6, 'rgba(221,182,108,.16)'); dots(c, R, W, H, 90, 'rgba(255,243,223,.55)', 1.6);
          c.strokeStyle = '#DDB66C'; c.lineWidth = 2; rr(c, 30, 30, W - 60, H - 60, 6); c.stroke(); c.globalAlpha = .45; rr(c, 44, 44, W - 88, H - 88, 4); c.stroke(); c.globalAlpha = 1;
          corner(c, 56, 56, 1, 1, '#DDB66C'); corner(c, W - 56, 56, -1, 1, '#DDB66C'); corner(c, 56, H - 56, 1, -1, '#DDB66C'); corner(c, W - 56, H - 56, -1, -1, '#DDB66C');
          crown(c, W / 2, 82, 0.62, '#DDB66C');
        } },
      { k: 'aurora' },
      { k: 'amizade', n: 'Cartinha da Amizade', d: 'Corações, chocolate quente e carinho', ink: '#4a1a26', soft: '#6b3440', acc: '#b3364f', crestOff: true, layout: 'right', maxW: 600, base: '#fde9e4',
        draw(c, W, H, R) {
          lin(c, W, H, ['#fff3ee', '#fde4dd', '#f9d3cc']);
          for (let k = 0; k < 34; k++) heart(c, R() * W, R() * H, 0.4 + R() * 0.6, `rgba(179,54,79,${(0.06 + R() * 0.1).toFixed(2)})`);
          c.fillStyle = 'rgba(255,255,255,.7)'; rr(c, 40, 40, 440, H - 80, 200); c.fill();
          mug(c, 170, 400, 1.5, '#b3364f'); mug(c, 330, 430, 1.25, '#214D3B');
          heart(c, 250, 200, 2.2, '#e05570'); heart(c, 205, 170, 1, '#f39aac'); heart(c, 300, 160, 0.8, '#f39aac');
          c.strokeStyle = 'rgba(179,54,79,.35)'; c.lineWidth = 2; c.setLineDash([10, 10]); rr(c, 30, 30, W - 60, H - 60, 30); c.stroke(); c.setLineDash([]);
        } },
      { k: 'memorias', n: 'Memórias da Família', d: 'Polaroides presas no mural de cortiça', ink: '#fff3df', soft: '#efdcc2', acc: '#f0d79f', crestOff: true, layout: 'left', maxW: 600, base: '#3a2416',
        draw(c, W, H, R) {
          lin(c, W, H, ['#4b2f1c', '#5e3b22', '#4a2d1a']); for (let k = 0; k < 900; k++) { c.fillStyle = `rgba(${R() > .5 ? '255,220,170' : '30,15,5'},${(R() * .12).toFixed(2)})`; c.fillRect(R() * W, R() * H, 2, 2); }
          c.strokeStyle = '#2a170c'; c.lineWidth = 18; c.strokeRect(9, 9, W - 18, H - 18);
          const sceneTree = (cc, x, y, w) => { lin(cc, w, w, ['#0e1a2e', '#1d3352']); cc.save(); cc.translate(x, y); cc.fillStyle = '#214D3B'; cc.beginPath(); cc.moveTo(w / 2, w * .18); cc.lineTo(w * .78, w * .82); cc.lineTo(w * .22, w * .82); cc.fill(); star5(cc, w / 2, w * .18, 14, 6, '#DDB66C'); cc.fillStyle = '#fff'; cc.fillRect(0, w * .84, w, w * .16); cc.restore(); };
          const sceneCrest = (cc, x, y, w) => { cc.save(); cc.translate(x, y); lin(cc, w, w, ['#831F35', '#4a0f1e']); if (crest.complete && crest.naturalWidth) cc.drawImage(crest, w * .2, w * .12, w * .6, w * .64); cc.restore(); };
          const sceneSnow = (cc, x, y, w) => { cc.save(); cc.translate(x, y); lin(cc, w, w, ['#8CA8C4', '#dbe7f2']); cc.fillStyle = '#fff'; cc.beginPath(); cc.arc(w / 2, w * .68, w * .2, 0, 6.283); cc.arc(w / 2, w * .4, w * .14, 0, 6.283); cc.fill(); cc.fillStyle = '#831F35'; cc.fillRect(w * .36, w * .5, w * .28, w * .05); cc.fillStyle = '#ff8a3d'; cc.beginPath(); cc.moveTo(w / 2, w * .4); cc.lineTo(w * .62, w * .42); cc.lineTo(w / 2, w * .44); cc.fill(); cc.restore(); };
          polaroid(c, W - 330, 200, 220, -0.08, sceneCrest); polaroid(c, W - 170, 330, 200, 0.1, sceneTree); polaroid(c, W - 360, 470, 180, 0.06, sceneSnow);
        } },
      { k: 'sonhos', n: 'Correio dos Sonhos', d: 'Envelope de correio aéreo com selo Royal', ink: '#1d2740', soft: '#33405e', acc: '#831F35', crestOff: true, layout: 'card', box: [70, 70, 1060, 535], maxW: 720, base: '#fff9ef',
        draw(c, W, H) {
          c.fillStyle = '#fff'; c.fillRect(0, 0, W, H);
          c.save(); c.beginPath(); c.rect(0, 0, W, H); c.rect(34, 34, W - 68, H - 68); c.clip('evenodd');
          for (let x = -H, i = 0; x < W + H; x += 46, i++) { c.fillStyle = i % 2 ? '#831F35' : '#2c4a6e'; c.beginPath(); c.moveTo(x, 0); c.lineTo(x + 30, 0); c.lineTo(x + 30 - H, H); c.lineTo(x - H, H); c.fill(); }
          c.restore();
          c.fillStyle = '#fff9ef'; c.fillRect(34, 34, W - 68, H - 68);
          stamp(c, W - 250, 70, 150, 180, '#214D3B'); postmark(c, W - 330, 200, 58, '#2c4a6e');
          c.strokeStyle = 'rgba(44,74,110,.25)'; c.lineWidth = 1.5; for (let y = 400; y < H - 90; y += 46) { c.beginPath(); c.moveTo(W - 360, y); c.lineTo(W - 90, y); c.stroke(); }
          c.font = '600 18px "Royal Label", Georgia, serif'; c.fillStyle = '#2c4a6e'; c.fillText('PAR AVION · CORREIO ROYAL', W - 360, H - 100);
        } },
      { k: 'lareira' },
      { k: 'borboletas', n: 'Natal das Borboletas', d: 'Borboletas e luzinhas num céu lilás', ink: '#fff6ff', soft: '#eadcf5', acc: '#f0d79f', crestOff: true, layout: 'center', maxW: 820, base: '#2a1840',
        draw(c, W, H, R) {
          lin(c, W, H, ['#1d1033', '#3a2257', '#5b3a73'], 0, H); dots(c, R, W, H, 120, 'rgba(255,240,255,.6)', 1.8);
          for (let k = 0; k < 26; k++) { const x = R() * W, y = R() * 120 + 20; glow(c, x, y, 26, 'rgba(255,214,120,.35)'); c.fillStyle = '#ffd88a'; c.beginPath(); c.arc(x, y, 3, 0, 6.283); c.fill(); }
          butterfly(c, 140, 160, 1.2, '#c9a0ff', '#7a4fd1', -0.3); butterfly(c, W - 150, 140, 1.4, '#ffb3d9', '#c2408a', 0.25);
          butterfly(c, 110, H - 140, 0.9, '#9fe3ff', '#3a8fd1', 0.4); butterfly(c, W - 120, H - 150, 1, '#ffe6a3', '#d19a2c', -0.25);
          butterfly(c, W - 260, H - 70, 0.6, '#c9a0ff', '#7a4fd1', 0.1); butterfly(c, 260, 90, 0.55, '#ffe6a3', '#d19a2c', 0.3);
          frame(c, W, H, '#e8d3ff', 0.55);
        } },
      { k: 'estrela', n: 'Estrela Dourada', d: 'Uma estrela de ouro ilumina a noite', ink: '#fff3df', soft: '#e9dcc4', acc: '#f0d79f', crestOff: true, layout: 'right', maxW: 620, base: '#0b0f1a',
        draw(c, W, H, R) {
          lin(c, W, H, ['#05070d', '#0c111c', '#141c2e']); dots(c, R, W, H, 120, 'rgba(255,243,223,.5)', 1.4);
          glow(c, 270, 330, 420, 'rgba(240,200,110,.35)'); rays(c, 270, 330, 300, 24, 'rgba(240,215,159,.18)'); rays(c, 270, 330, 220, 12, 'rgba(240,215,159,.25)');
          star5(c, 270, 330, 150, 64, '#DDB66C'); star5(c, 262, 318, 120, 50, '#f6e2b4');
          c.strokeStyle = 'rgba(221,182,108,.6)'; c.lineWidth = 1.5; rr(c, 30, 30, W - 60, H - 60, 24); c.stroke();
        } },
      { k: 'presente' },
      { k: 'classico', n: 'Cartão Clássico', d: 'Papel creme, bordas vermelhas e azevinho', ink: '#3a1418', soft: '#5a2a2e', acc: '#831F35', crestOff: true, layout: 'center', maxW: 820, base: '#fbf3e4',
        draw(c, W, H, R) {
          lin(c, W, H, ['#fffaf0', '#fbf1df', '#f6e8cf']); dots(c, R, W, H, 40, 'rgba(131,31,53,.06)', 6);
          c.strokeStyle = '#831F35'; c.lineWidth = 10; rr(c, 30, 30, W - 60, H - 60, 18); c.stroke(); c.lineWidth = 2; rr(c, 52, 52, W - 104, H - 104, 12); c.stroke();
          holly(c, 70, 70, 0.9); holly(c, W - 70, 70, 0.9, true); holly(c, 70, H - 70, 0.9); holly(c, W - 70, H - 70, 0.9, true);
          c.fillStyle = '#DDB66C'; c.fillRect(W / 2 - 60, 96, 120, 2);
        } },
    ];
    const OLD = Object.fromEntries(BASE_TPL.map((t) => [t.k, t]));
    const TPL = [...NOVOS.map((t) => (t.draw ? t : OLD[t.k])), ...BASE_TPL.filter((t) => t.extra)];
    const BY = Object.fromEntries(TPL.map((t) => [t.k, t]));

    function wrap(c, text, x, y, maxW, lh, maxLines) {
      const out = [];
      String(text).split(/\n/).forEach((para) => { let line = ''; para.split(/\s+/).forEach((word) => { const test = line ? line + ' ' + word : word; if (c.measureText(test).width > maxW && line) { out.push(line); line = word; } else line = test; }); out.push(line); });
      const lines = out.slice(0, maxLines);
      if (out.length > maxLines) lines[maxLines - 1] = lines[maxLines - 1].replace(/\s*\S*$/, '') + '…';
      lines.forEach((l, i) => c.fillText(l, x, y + i * lh));
      return lines.length;
    }
    // Ajusta o tamanho da mensagem até caber na área: corta só se nem 19 px couber.
    function fitText(c, text, maxW, maxH, family, from = 30, to = 19) {
      for (let size = from; size >= to; size -= 1) {
        c.font = `400 ${size}px ${family}`; const lh = Math.round(size * 1.42);
        const lines = measureLines(c, text, maxW);
        if (lines.length * lh <= maxH) return { size, lh, lines };
      }
      c.font = `400 ${to}px ${family}`; const lh = Math.round(to * 1.42); const max = Math.max(1, Math.floor(maxH / lh));
      const lines = measureLines(c, text, maxW); const out = lines.slice(0, max);
      if (lines.length > max) out[max - 1] = out[max - 1].replace(/\s*\S*$/, '') + '…';
      return { size: to, lh, lines: out };
    }
    function measureLines(c, text, maxW) {
      const out = [];
      String(text).split(/\n/).forEach((para) => { let line = ''; para.split(/\s+/).forEach((word) => {
        let w = word; while (c.measureText(w).width > maxW && w.length > 1) { let k = w.length - 1; while (k > 1 && c.measureText(w.slice(0, k)).width > maxW) k--; if (line) { out.push(line); line = ''; } out.push(w.slice(0, k)); w = w.slice(k); }
        const test = line ? line + ' ' + w : w; if (c.measureText(test).width > maxW && line) { out.push(line); line = w; } else line = test; }); out.push(line); });
      return out;
    }
    const DISPLAY = '"Royal Display", Georgia, serif';
    function compose(c, t, data, box) {
      // box: { x, w, top, bottom, align }
      const { x, w, top, bottom, align } = box; const tx = align === 'center' ? x + w / 2 : x;
      c.textBaseline = 'alphabetic'; c.textAlign = align === 'center' ? 'center' : 'left';
      c.fillStyle = t.acc; c.font = '600 22px "Royal Label", Georgia, serif'; c.fillText('FAMÍLIA ROYAL  ·  CORREIO NATALINO', tx, top);
      c.fillStyle = t.ink; c.font = '400 100px "Royal Script", cursive'; c.fillText('Feliz Natal', tx - (align === 'center' ? 0 : 6), top + 100);
      c.fillStyle = t.acc; c.font = `600 30px ${DISPLAY}`;
      const para = `Para ${data.to || 'toda a Família Royal'}`; const pl = measureLines(c, para, w);
      c.fillText(pl[0] + (pl.length > 1 ? '…' : ''), tx, top + 168);
      const msgTop = top + 222; const sigH = 74;
      c.fillStyle = t.soft;
      const fit = fitText(c, data.msg || 'Escreva sua mensagem…', w, bottom - msgTop - sigH, DISPLAY);
      fit.lines.forEach((l, i) => c.fillText(l, tx, msgTop + i * fit.lh));
      c.fillStyle = t.acc; c.font = '400 52px "Royal Script", cursive';
      const sig = `Com carinho, ${data.sig}`; const sl = measureLines(c, sig, w);
      c.fillText(sl[0], tx, Math.min(msgTop + fit.lines.length * fit.lh + 50, bottom));
    }
    function layoutBox(t, W, H) {
      const L = t.layout || 'left';
      if (L === 'center') { const w = Math.min(t.maxW || 860, W - 200); return { x: (W - w) / 2, w, top: 140, bottom: H - 70, align: 'center' }; }
      if (L === 'right') { const w = t.maxW || 600; return { x: W - 90 - w, w, top: 128, bottom: H - 70, align: 'left' }; }
      if (L === 'card') { const [bx, by, bw, bh] = t.box; return { x: bx + 40, w: t.maxW || bw - 80, top: by + 58, bottom: by + bh - 20, align: 'left' }; }
      if (L === 'tag') return { x: 120, w: t.maxW || 700, top: 128, bottom: H - 84, align: 'left' };
      return { x: 100, w: t.maxW || 880, top: 128, bottom: H - 70, align: 'left' };
    }
    // formato: 'paisagem' 1200×675 (padrão) ou 'retrato' 1080×1350 (arte no topo, carta embaixo)
    function draw(c, key, data, formato = 'paisagem') {
      const t = BY[key] || TPL[0]; const R = rng(7);
      if (formato === 'retrato') {
        const W = 1080, H = 1350, s = W / 1200, artH = Math.round(675 * s);
        c.save(); c.clearRect(0, 0, W, H); c.fillStyle = t.base || '#0c111c'; c.fillRect(0, 0, W, H);
        c.save(); c.scale(s, s); t.draw(c, 1200, 675, R); c.restore();
        if (!t.crestOff && crest.complete && crest.naturalWidth) { c.save(); c.scale(s, s); c.shadowColor = 'rgba(0,0,0,.35)'; c.shadowBlur = 24; c.drawImage(crest, 1200 - 250, 70, 170, 182); c.restore(); }
        const base = t.base || '#0c111c'; const n = parseInt(base.slice(1), 16); const g = c.createLinearGradient(0, artH - 120, 0, artH + 10); g.addColorStop(0, `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},0)`); g.addColorStop(1, base); c.fillStyle = g; c.fillRect(0, artH - 120, W, 130);
        c.strokeStyle = t.acc; c.globalAlpha = .55; c.lineWidth = 2; c.beginPath(); c.roundRect ? c.roundRect(40, artH + 10, W - 80, H - artH - 50, 24) : c.rect(40, artH + 10, W - 80, H - artH - 50); c.stroke(); c.globalAlpha = 1;
        compose(c, t, data, { x: 100, w: W - 200, top: artH + 80, bottom: H - 80, align: 'center' });
        c.restore(); return;
      }
      const W = 1200, H = 675;
      c.save(); c.clearRect(0, 0, W, H); t.draw(c, W, H, R); c.restore();
      if (!t.crestOff && crest.complete && crest.naturalWidth) { c.save(); c.shadowColor = 'rgba(0,0,0,.35)'; c.shadowBlur = 24; c.drawImage(crest, W - 250, 70, 170, 182); c.restore(); }
      c.save(); compose(c, t, data, layoutBox(t, W, H)); c.restore();
    }
    const SIZES = { paisagem: [1200, 675], retrato: [1080, 1350] };
        return { TPL, draw, crest, bruna, SIZES };
  })();

  const card = (() => {
    const canvas = $('#card-canvas'); const ctx = canvas?.getContext('2d');
    const form = $('#card-form'); const desk = $('#desk'); const letter = $('#letter');
    const f = {
      search: $('#member-search'), results: $('#search-results'), clear: $('#to-clear'), picker: $('.picker'),
      sig: $('#card-signature'), msg: $('#card-message'), anon: $('#card-anonymous'), status: $('#card-status'),
      count: $('#msg-count'), toLabel: $('#to-label'), send: $('#send-card'),
    };
    const newKey = () => (crypto.randomUUID ? crypto.randomUUID().replace(/-/g, '') : Array.from(crypto.getRandomValues(new Uint8Array(16)), (b) => b.toString(16).padStart(2, '0')).join(''));
    const s = { template: store.get('tpl', 'bruna'), formato: store.get('formato', 'paisagem'), mode: 'canal', toId: '', toName: '', cfg: null, chave: newKey(), draftId: null, pending: null };
    if (!CardArt.TPL.some((t) => t.k === s.template)) s.template = 'bruna';
    if (!CardArt.SIZES[s.formato]) s.formato = 'paisagem';
    // Cada conteúdo novo ganha uma chave nova; um reenvio do mesmo conteúdo usa a mesma chave
    // e o servidor nunca repete um destino que já foi entregue.
    const touch = () => { s.chave = newKey(); s.pending = null; };
    const IDEAS = [
      ['Carinhosa', 'Obrigado por fazer parte da minha história na Royal. Que seu Natal seja tão bonito quanto a pessoa que você é. Conta comigo sempre!'],
      ['Engraçada', 'Papai Noel conferiu a lista duas vezes e confirmou: você foi mais ou menos bonzinho este ano. Feliz Natal mesmo assim!'],
      ['Para a casa', 'A Royal é a família que a gente escolheu. Feliz Natal a cada um que deixa esse servidor mais quente que uma lareira.'],
      ['Ano Novo', 'Que 2027 venha com mais calls até de madrugada, mais risadas e muita sorte nas Lucky Blocks. Feliz Natal!'],
      ['Gratidão', 'Obrigado pela paciência, pelas risadas e por todas as noites de call. Você deixou meu ano mais leve. Feliz Natal!'],
      ['Para a equipe', 'Obrigado a toda a equipe por cuidar da nossa casa o ano inteiro. Sem vocês a Royal não seria a mesma. Feliz Natal!'],
    ];
    $('#card-ideas').innerHTML = IDEAS.map(([l], i) => `<button type="button" data-idea="${i}">${esc(l)}</button>`).join('');
    $('#card-ideas').addEventListener('click', (e) => { const b = e.target.closest('[data-idea]'); if (!b) return; f.msg.value = IDEAS[+b.dataset.idea][1]; update(); });
    const OFFICIAL = CardArt.TPL.filter((t) => !t.extra).length;

    // miniaturas: os 12 modelos oficiais primeiro, depois os clássicos da casa
    const strip = $('#card-templates');
    strip.innerHTML = CardArt.TPL.map((t, i) => `${i === OFFICIAL ? '<span class="rw-strip-sep" aria-hidden="true">Mais modelos</span>' : ''}<button type="button" class="thumb" role="radio" aria-checked="false" aria-label="${esc(t.n)}: ${esc(t.d)}" data-k="${t.k}"><canvas width="320" height="180" aria-hidden="true"></canvas><span><i>${String(i + 1).padStart(2, '0')}</i>${esc(t.n)}</span></button>`).join('');
    const off = document.createElement('canvas'); off.width = 1200; off.height = 675; const octx = off.getContext('2d');
    function drawThumbs() {
      $$('.thumb', strip).forEach((b) => { CardArt.draw(octx, b.dataset.k, { to: 'Família Royal', msg: 'Que o seu Natal seja leve, bonito e cheio de momentos especiais.', sig: 'Família Royal' }); b.querySelector('canvas').getContext('2d').drawImage(off, 0, 0, 320, 180); });
    }
    strip.addEventListener('click', (e) => { const b = e.target.closest('.thumb'); if (b) pick(b.dataset.k, true); });
    strip.addEventListener('keydown', (e) => { if (!['ArrowRight', 'ArrowLeft'].includes(e.key)) return; e.preventDefault(); step(e.key === 'ArrowRight' ? 1 : -1); $('.thumb[aria-checked=true]', strip)?.focus(); });
    function step(d) { const i = CardArt.TPL.findIndex((t) => t.k === s.template); pick(CardArt.TPL[(i + d + CardArt.TPL.length) % CardArt.TPL.length].k, true); }
    $('#tpl-prev').addEventListener('click', () => step(-1)); $('#tpl-next').addEventListener('click', () => step(1));
    function pick(k, anim) {
      if (s.template !== k) touch(); s.template = k; store.set('tpl', k);
      const i = CardArt.TPL.findIndex((t) => t.k === k); const t = CardArt.TPL[i];
      $$('.thumb', strip).forEach((b) => { const on = b.dataset.k === k; b.setAttribute('aria-checked', String(on)); b.tabIndex = on ? 0 : -1; if (on && anim) b.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: reduced ? 'auto' : 'smooth' }); });
      $('#tpl-index').textContent = `${String(i + 1).padStart(2, '0')} / ${CardArt.TPL.length}`; $('#tpl-name').textContent = t.n; $('#tpl-desc').textContent = t.d;
      if (anim && !reduced) { letter.classList.remove('flip'); void letter.offsetWidth; letter.classList.add('flip'); }
      render();
    }

    function data() { return { to: s.toName, msg: f.msg.value.trim(), sig: f.anon.checked ? 'alguém especial' : (f.sig.value.trim() || 'Família Royal') }; }
    // Fase F: o Correio só desenha as cartinhas quando a área é aberta (antes custava ~2 s de CPU no celular ao abrir o site)
    let pronto = false;
    function acordar() { if (pronto) return; pronto = true; render(); drawThumbs(); }
    function render() {
      if (!pronto) return;
      if (!ctx) return;
      const [w, h] = CardArt.SIZES[s.formato];
      if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; letter.classList.toggle('is-portrait', s.formato === 'retrato'); }
      CardArt.draw(ctx, s.template, data(), s.formato);
    }
    $$('input[name="formato"]', form).forEach((r) => { r.checked = r.value === s.formato; });
    // os botões de formato ficam fora do <form> (associados por form=), então ouvem direto
    $$('input[name="formato"]').forEach((r) => r.addEventListener('change', update));
    function update() {
      touch();
      s.mode = form.mode.value;
      if (form.formato && form.formato.value !== s.formato) { s.formato = form.formato.value; store.set('formato', s.formato); }
      const n = f.msg.value.length; f.count.textContent = `${n}/600`; f.count.classList.toggle('warn', n > 540);
      f.toLabel.innerHTML = s.mode !== 'canal' ? 'Para quem é <small>obrigatório na DM</small>' : 'Para quem é <small>o nome aparece na carta</small>';
      render();
    }
    form.addEventListener('input', (e) => { if (e.target !== f.search) update(); });
    form.addEventListener('change', update);

    // leve inclinação 3D da carta seguindo o mouse
    if (finePointer && !reduced) {
      desk.addEventListener('pointermove', (e) => { if (desk.classList.contains('sending')) return; const r = desk.getBoundingClientRect(); const x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5; desk.classList.add('is-tilt'); letter.style.transform = `rotateX(${-y * 7}deg) rotateY(${x * 9}deg)`; });
      desk.addEventListener('pointerleave', () => { desk.classList.remove('is-tilt'); letter.style.transform = ''; });
    }

    function setTarget(id, name) {
      touch(); s.toId = id || ''; s.toName = name || '';
      f.search.value = name || ''; f.results.innerHTML = ''; f.search.setAttribute('aria-expanded', 'false');
      f.clear.hidden = !(id || name); f.picker.classList.toggle('has-target', !!id); render();
    }
    f.clear.addEventListener('click', () => { setTarget('', ''); f.search.focus(); });
    let tmr = 0, seq = 0;
    f.search.addEventListener('input', () => {
      s.toId = ''; f.picker.classList.remove('has-target');
      s.toName = f.search.value.trim(); f.clear.hidden = !s.toName; render();
      clearTimeout(tmr);
      const q = f.search.value.trim();
      if (q.length < 2) { f.results.innerHTML = ''; return; }
      tmr = setTimeout(async () => {
        const my = ++seq;
        try {
          if (!state.viewer) throw Object.assign(new Error('Entre com o Discord para escolher quem recebe. O nome já aparece na prévia.'), { status: 401 });
          const d = await api('/api/cartinhas/membros?q=' + encodeURIComponent(q));
          if (my !== seq) return;
          const list = d.membros || [];
          f.results.innerHTML = list.length ? list.map((m) => `<button type="button" class="result" role="option" data-id="${esc(m.id)}" data-name="${esc(m.nome)}"><img src="${esc(m.avatar)}" alt="" referrerpolicy="no-referrer"/><div><b>${esc(m.nome)}</b><span>@${esc(m.usuario)}</span></div><small>${m.dm ? 'aceita DM' : 'só no canal'}</small></button>`).join('') : '<div class="result"><div><b>Ninguém encontrado</b><span>Tente outro nome.</span></div></div>';
          f.search.setAttribute('aria-expanded', String(!!list.length));
        } catch (err) {
          const pool = [...state.staffFlat, ...state.members, ...state.contribs].filter((m, i, a) => m.id && a.findIndex((x) => x.id === m.id) === i);
          const local = pool.filter((m) => (m.nome + ' ' + (m.usuario || '')).toLowerCase().includes(q.toLowerCase())).slice(0, 5);
          f.results.innerHTML = `<div class="result"><div><b>${err.status === 401 || err.status === 403 ? 'Entre para enviar' : 'Aviso'}</b><span>${esc(err.message)}</span></div></div>` + local.map((m) => `<button type="button" class="result" data-id="${esc(m.id)}" data-name="${esc(m.nome)}">${m.avatar ? `<img src="${esc(m.avatar)}" alt="" referrerpolicy="no-referrer"/>` : ''}<div><b>${esc(m.nome)}</b><span>@${esc(m.usuario || '')}</span></div></button>`).join('');
        }
      }, 280);
    });
    f.results.addEventListener('click', (e) => { const b = e.target.closest('[data-id]'); if (b) setTarget(b.dataset.id, b.dataset.name); });
    f.search.addEventListener('keydown', (e) => {
      const opts = $$('[data-id]', f.results); if (!opts.length) return;
      const i = opts.findIndex((o) => o.getAttribute('aria-selected') === 'true');
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); const n = (i + (e.key === 'ArrowDown' ? 1 : -1) + opts.length) % opts.length; opts.forEach((o, k) => o.setAttribute('aria-selected', String(k === n))); }
      if (e.key === 'Enter' && i >= 0) { e.preventDefault(); opts[i].click(); }
    });

    function status(text, cls = '') { f.status.className = 'status ' + cls; f.status.innerHTML = text; }
    $('#download-card').addEventListener('click', () => {
      render();
      canvas.toBlob((b) => { const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = `cartinha-royal-${s.template}.png`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); }, 'image/png');
      sparkle($('#download-card'));
    });
    function playSend() {
      if (reduced) return;
      desk.classList.add('sending');
      setTimeout(() => desk.classList.add('sealed'), 650);
      setTimeout(() => desk.classList.add('flying'), 1250);
      setTimeout(() => { desk.classList.remove('sending', 'sealed', 'flying'); letter.classList.remove('flip'); void letter.offsetWidth; letter.classList.add('flip'); }, 2500);
    }
    const review = $('#card-review');
    const MODE_TXT = { canal: 'Canal de cartinhas', dm: 'Mensagem direta', ambos: 'Canal de cartinhas e mensagem direta' };
    const DEST_TXT = { canal: 'Canal', dm: 'DM' };
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      if (!state.viewer) { status('Entre com o Discord para enviar. <a href="/auth/discord" style="color:var(--gold-2);text-decoration:underline">Entrar agora</a>', 'err'); return; }
      if (s.mode !== 'canal' && !s.toId) { status('Escolha na lista quem vai receber a cartinha na DM.', 'err'); f.search.focus(); return; }
      if (f.msg.value.trim().length < 2) { status('Escreva a mensagem da cartinha.', 'err'); f.msg.focus(); return; }
      render();
      const t = CardArt.TPL.find((x) => x.k === s.template); const bsel = $('#card-banner');
      $('#rv-img').src = canvas.toDataURL('image/png');
      $('#rv-list').innerHTML = [
        ['Modelo', `${t.n} · ${s.formato === 'retrato' ? 'retrato' : 'paisagem'}`],
        ['Para', s.toName || 'Toda a Família ROYAL'],
        ['Remetente', f.anon.checked ? 'Alguém especial (anônima)' : (state.viewer?.nome || 'Você')],
        ['Entrega', MODE_TXT[s.mode]],
        ['Banner', bsel && bsel.value ? bsel.selectedOptions[0].textContent : 'Sem banner'],
      ].map(([k, v]) => `<div><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join('');
      $('#rv-note').textContent = s.mode === 'dm' ? 'Se a DM da pessoa estiver fechada, a cartinha não é publicada no canal.' : (s.mode === 'ambos' ? 'Cada destino é entregue separadamente; se um falhar, o outro continua valendo.' : '');
      review.showModal(); $('#rv-confirm').focus();
    });
    review?.addEventListener('click', (e) => { if (e.target === review || e.target.closest('[data-rv-close]')) review.close(); });
    $('#rv-confirm')?.addEventListener('click', async () => { review.close(); await send(); });

    async function send() {
      f.send.disabled = true; status('Lacrando o envelope…');
      const bsel = $('#card-banner');
      const payload = { modo: s.mode, chave: s.chave, modelo: s.template, imagem: canvas.toDataURL('image/png'), mensagem: f.msg.value.trim(), assinatura: f.sig.value.trim(), anonima: f.anon.checked };
      if (s.toId) payload.para = s.toId;
      if (bsel && bsel.value) payload.banner = bsel.value;
      try {
        const d = await api('/api/cartinhas/enviar', { method: 'POST', body: payload, timeout: 45000 });
        const res = d.destinos || {};
        const lines = Object.entries(res).map(([k, r]) => r.status === 'ok'
          ? `✅ ${DEST_TXT[k]}: ${r.ja_entregue ? 'já tinha sido entregue' : 'entregue'}${r.link ? ` · <a href="${esc(r.link)}" target="_blank" rel="noopener" style="color:var(--gold-2);text-decoration:underline">ver no Discord</a>` : ''}`
          : `⚠️ ${DEST_TXT[k]}: ${esc(r.erro || 'não entregue')}`);
        if (d.ok) {
          playSend(); sparkle(f.send, 22); bell();
          status(lines.join('<br>') + '<br>Cartinha enviada! 🎄', 'ok'); s.chave = newKey(); s.pending = null;
          if (s.draftId) { api(`/api/cartinhas/rascunhos/${s.draftId}`, { method: 'DELETE' }).catch(() => {}); s.draftId = null; loadDrafts(); }
        } else {
          s.pending = true; // mesma chave: reenviar só tenta o que falhou
          status(lines.join('<br>') + '<br><button type="button" class="btn btn--ghost btn--sm" id="card-retry">Tentar de novo o que falhou</button>', 'err');
        }
        loadMyCards();
      } catch (err) { status(esc(err.message) + (err.status === 0 ? '<br><button type="button" class="btn btn--ghost btn--sm" id="card-retry">Tentar de novo</button>' : ''), 'err'); }
      finally { f.send.disabled = false; }
    }
    f.status.addEventListener('click', (e) => { if (e.target.closest('#card-retry')) send(); });

    /* rascunhos (no servidor, até 5) */
    function draftPayload() { return { modelo: s.template, formato: s.formato, mensagem: f.msg.value, assinatura: f.sig.value, anonima: f.anon.checked, para_id: s.toId, para_nome: s.toName, ...(s.draftId ? { id: s.draftId } : {}) }; }
    $('#card-draft')?.addEventListener('click', async () => {
      if (!state.viewer) { status('Entre com o Discord para guardar rascunhos.', 'err'); return; }
      try { const d = await api('/api/cartinhas/rascunhos', { method: 'POST', body: draftPayload() }); s.draftId = d.id; toast('Rascunho guardado.'); loadDrafts(); }
      catch (err) { toast(err.message, 'err'); }
    });
    async function loadDrafts() {
      const ul = $('#my-drafts'); if (!ul || !state.viewer) return;
      try {
        const d = await api('/api/cartinhas/rascunhos'); const list = d.rascunhos || [];
        ul.innerHTML = list.length ? list.map((r) => `<li class="mail"><span class="mail__stamp"><i>📝</i></span><b>${esc(r.para_nome || 'Toda a Família')}</b><span>${esc((r.mensagem || '').slice(0, 60))}${(r.mensagem || '').length > 60 ? '…' : ''} · ${ago(r.quando)}</span><span class="rw-mail-actions"><button type="button" class="btn btn--ghost btn--sm" data-draft-open="${r.id}">Abrir</button><button type="button" class="icon-btn" data-draft-del="${r.id}" aria-label="Apagar rascunho"><svg><use href="#i-close"/></svg></button></span></li>`).join('') : '<li class="muted">Nenhum rascunho guardado.</li>';
        ul._data = list;
      } catch { ul.innerHTML = '<li class="muted">Rascunhos indisponíveis agora.</li>'; }
    }
    $('#my-drafts')?.addEventListener('click', async (e) => {
      const ul = $('#my-drafts'); const open = e.target.closest('[data-draft-open]'); const del = e.target.closest('[data-draft-del]');
      if (open) {
        const r = (ul._data || []).find((x) => String(x.id) === open.dataset.draftOpen); if (!r) return;
        f.msg.value = r.mensagem || ''; f.sig.value = r.assinatura || ''; f.anon.checked = !!r.anonima;
        s.formato = r.formato === 'retrato' ? 'retrato' : 'paisagem'; $$('input[name="formato"]', form).forEach((x) => { x.checked = x.value === s.formato; });
        setTarget(r.para_id || '', r.para_nome || ''); pick(r.modelo || s.template, true); s.draftId = r.id; update();
        toast('Rascunho aberto no estúdio.'); form.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'start' });
      }
      if (del) { try { await api(`/api/cartinhas/rascunhos/${del.dataset.draftDel}`, { method: 'DELETE' }); if (String(s.draftId) === del.dataset.draftDel) s.draftId = null; loadDrafts(); } catch (err) { toast(err.message, 'err'); } }
    });
    async function loadInbox() {
      const ul = $('#my-inbox'); if (!ul || !state.viewer) return;
      try {
        const d = await api('/api/cartinhas/recebidas'); const list = d.cartinhas || [];
        ul.innerHTML = list.length ? list.map((c) => `<li class="mail"><span class="mail__stamp"><i>${c.modo === 'dm' ? '✉️' : '📮'}</i></span><b>${esc(c.de)}</b><span>${c.modo === 'dm' ? 'Chegou na sua DM' : 'No canal de cartinhas'} · ${ago(c.quando)}${c.link ? ` · <a href="${esc(c.link)}" target="_blank" rel="noopener">abrir</a>` : ''}</span>${c.anonima ? '<em class="tag">anônima</em>' : ''}</li>`).join('') : '<li class="muted">Sua caixa postal ainda está vazia.</li>';
      } catch { ul.innerHTML = '<li class="muted">Caixa postal indisponível agora.</li>'; }
    }
    $$('[data-mailbox]').forEach((tab) => tab.addEventListener('click', () => {
      $$('[data-mailbox]').forEach((t) => { const on = t === tab; t.setAttribute('aria-selected', String(on)); t.tabIndex = on ? 0 : -1; });
      $$('[data-mailbox-panel]').forEach((pn) => { pn.hidden = pn.dataset.mailboxPanel !== tab.dataset.mailbox; });
    }));
    // “Retribuir carinho” do Discord chega como /?para=<id>#cartoes
    async function retribuir() {
      const u = new URL(location.href); const id = u.searchParams.get('para');
      if (!id) return; u.searchParams.delete('para'); history.replaceState(history.state, '', u.pathname + u.search + u.hash);
      if (!/^\d{15,22}$/.test(id)) return;
      let nome = state.byId.get(id)?.nome;
      if (!nome) { try { nome = (await api('/api/royal/membro/' + id)).nome; } catch { return; } }
      setTarget(id, nome); toast(`Retribuindo o carinho para ${nome} 💝`);
    }

    async function loadCardConfig() {
      try {
        const c = await api('/api/cartinhas/config'); s.cfg = c;
        if (c.bloqueado) { status('Seu envio de cartinhas está pausado pela equipe.', 'err'); f.send.disabled = true; return; }
        status(c.canal ? `Canal <b>#${esc(c.canal_nome)}</b> · você ainda pode enviar <b>${c.restantes_hora}</b> nesta hora.` : 'O canal de cartinhas ainda não foi configurado. A DM continua disponível.');
        const bsel = $('#card-banner');
        if (bsel) { bsel.innerHTML = '<option value="">Sem banner</option>' + (c.banners || []).map((b) => `<option value="${esc(b.id)}">${esc(b.nome)}</option>`).join(''); bsel.disabled = !(c.banners || []).length; }
      } catch (err) { if (state.viewer) status(esc(err.message), 'err'); }
    }
    async function loadMyCards() {
      try {
        const d = await api('/api/cartinhas/minhas'); const list = d.cartinhas || [];
        $('#my-cards').hidden = false;
        $('#my-cards-list').innerHTML = list.length ? list.map((c) => `<li class="mail${c.status === 'ok' ? '' : ' fail'}"><span class="mail__stamp"><i>${c.modo === 'dm' ? '✉️' : '📮'}</i></span><b>${c.para ? esc(c.para) : 'Toda a Família'}</b><span>${c.modo === 'dm' ? 'Direto na DM' : 'Canal de cartinhas'} · ${c.status === 'ok' ? ago(c.quando) : (c.status === 'enviando' ? 'enviando' : 'não entregue')}${c.link ? ` · <a href="${esc(c.link)}" target="_blank" rel="noopener">abrir</a>` : ''}</span>${c.anonima ? '<em class="tag">anônima</em>' : ''}</li>`).join('') : '<li class="muted">Você ainda não enviou cartinhas.</li>';
      } catch { /* sem login */ }
    }
    const redraw = () => { if (pronto) { render(); drawThumbs(); } };
    CardArt.crest.addEventListener('load', redraw);
    document.fonts?.ready.then(() => Promise.all(['104px "Royal Script"', '30px "Royal Display"', '22px "Royal Label"'].map((x) => document.fonts.load(x))).then(redraw));
    pick(s.template, false); update();
    if (window.RoyalWorld?.current?.() === 'cartoes') acordar();
    addEventListener('rw:area', (e) => { if (e.detail.area === 'cartoes') acordar(); });
    return { setTarget, loadCardConfig, loadMyCards, loadDrafts, loadInbox, retribuir, setSignature: (v) => { if (!f.sig.value) { f.sig.value = v; render(); } } };
  })();

  /* ------------------------------------------------------------ agenda */
  // Fase G: eventos editoriais — em andamento, próximos e encerrados, com banner,
  // requisitos e premiação autorizada (tudo vindo da equipe; nada inventado).
  let evFiltro = 'todos'; let evCache = null;
  const evStatus = (ev, now) => {
    const ini = new Date(ev.starts_at).getTime(); const fim = ev.ends_at ? new Date(ev.ends_at).getTime() : ini + 3 * 3600e3;
    return now < ini ? 'proximos' : now <= fim ? 'agora' : 'encerrados';
  };
  function renderEvents() {
    const box = $('#events-list'); const d = evCache; if (!box || !d) return;
    const joined = new Set(d.joined || []); const now = d.agora ? new Date(d.agora).getTime() : Date.now();
    const ordem = { agora: 0, proximos: 1, encerrados: 2 };
    const evs = (d.events || []).map((ev) => ({ ...ev, st: evStatus(ev, now) }))
      .filter((ev) => evFiltro === 'todos' || ev.st === evFiltro)
      .sort((a, b) => ordem[a.st] - ordem[b.st] || (a.st === 'encerrados' ? new Date(b.starts_at) - new Date(a.starts_at) : new Date(a.starts_at) - new Date(b.starts_at)))
      .slice(0, evFiltro === 'todos' ? 8 : 20);
    if (!evs.length) {
      const msg = { todos: ['Nenhum evento publicado', 'Quando a equipe publicar um evento, ele aparece aqui com data, horário e confirmação de presença.'],
        agora: ['Nada acontecendo agora', 'Nenhum evento em andamento neste momento.'], proximos: ['Sem eventos marcados', 'A equipe ainda não publicou o próximo evento.'],
        encerrados: ['Nenhum evento encerrado', 'Os eventos que já aconteceram aparecem aqui.'] }[evFiltro];
      box.innerHTML = `<article class="event event--empty" data-reveal><div><h3>${msg[0]}</h3><p>${msg[1]}</p><div class="event__foot"><a class="btn btn--ghost btn--sm" href="${INVITE}" target="_blank" rel="noopener"><svg><use href="#i-discord"/></svg><span>Avisos no Discord</span></a></div></div></article>`;
      reveal(box); return;
    }
    const chip = { agora: '<span class="chip chip--live">Em andamento</span>', proximos: '<span class="chip">Próximo</span>', encerrados: '<span class="chip">Encerrado</span>' };
    box.innerHTML = evs.map((ev) => {
      const dt = new Date(ev.starts_at); const past = ev.st === 'encerrados';
      const day = dt.toLocaleDateString('pt-BR', { ...tz, day: '2-digit' }); const mon = MONTHS[Number(dt.toLocaleDateString('en', { ...tz, month: 'numeric' })) - 1];
      const hour = dt.toLocaleTimeString('pt-BR', { ...tz, hour: '2-digit', minute: '2-digit' });
      const fim = ev.ends_at ? new Date(ev.ends_at).toLocaleString('pt-BR', { ...tz, day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' }) : '';
      const faces = (ev.attendee_list || []).slice(0, 6).map((p) => `<img src="${esc(p.avatar)}" alt="${esc(p.nome)}" title="${esc(p.nome)}" loading="lazy" referrerpolicy="no-referrer"/>`).join('');
      const on = joined.has(ev.id);
      const banner = ev.image_id ? `<img class="event__banner" src="/api/kingdom/media/${encodeURIComponent(ev.image_id)}" alt="" loading="lazy" decoding="async"/>` : '';
      const extras = [ev.requisitos ? `<li><b>Requisitos:</b> ${esc(ev.requisitos)}</li>` : '', ev.premiacao ? `<li><b>Premiação:</b> ${esc(ev.premiacao)}</li>` : '', fim ? `<li><b>Até:</b> ${esc(fim)}</li>` : ''].join('');
      return `<article class="event event--${ev.st}${past ? ' is-past' : ''}${banner ? ' has-banner' : ''}" data-reveal>
        ${banner}
        <div class="event__date"><b>${day}</b><span>${mon}</span><small>${hour}</small></div>
        <div><div class="event__top">${chip[ev.st]}</div><h3>${esc(ev.title)}</h3><p>${esc(ev.description || '')}</p>
          ${extras ? `<ul class="event__info">${extras}</ul>` : ''}
          <div class="event__foot"><div class="faces">${faces}<span>${ev.attendees || 0} ${ev.attendees === 1 ? 'confirmado' : 'confirmados'}</span></div>
          ${past ? '' : `<button class="btn ${on ? 'btn--ghost' : 'btn--gold'} btn--sm" data-rsvp="${ev.id}" data-on="${on ? 1 : 0}"><svg><use href="#i-${on ? 'check' : 'calendar'}"/></svg><span>${on ? 'Presença confirmada' : 'Vou participar'}</span></button>`}</div>
        </div></article>`;
    }).join('');
    // banner que não carrega some, em vez de deixar um quadro vazio
    $$('.event__banner', box).forEach((img) => img.addEventListener('error', () => { img.closest('.event')?.classList.remove('has-banner'); img.remove(); }, { once: true }));
    reveal(box);
  }
  async function loadEvents() {
    const box = $('#events-list');
    try {
      evCache = await api('/api/kingdom/events');
      dispatchEvent(new CustomEvent('rw:data', { detail: { kind: 'events', data: evCache.events || [] } }));
      renderEvents();
    } catch {
      dispatchEvent(new CustomEvent('rw:data', { detail: { kind: 'events', data: false } }));
      box.innerHTML = `<article class="event event--empty" data-reveal><div><h3>Eventos indisponíveis agora</h3><p>Não foi possível consultar os eventos publicados. Tente novamente em instantes ou veja os avisos no Discord.</p><div class="event__foot"><a class="btn btn--ghost btn--sm" href="${INVITE}" target="_blank" rel="noopener"><svg><use href="#i-discord"/></svg><span>Avisos no Discord</span></a></div></div></article>`;
      reveal(box);
    }
  }
  $$('[data-ev-filtro]').forEach((b) => b.addEventListener('click', () => {
    evFiltro = b.dataset.evFiltro; $$('[data-ev-filtro]').forEach((x) => x.setAttribute('aria-selected', String(x === b))); renderEvents();
  }));
  addEventListener('rw:events-refresh', () => loadEvents());
  $('#events-list')?.addEventListener('click', async (e) => {
    const b = e.target.closest('[data-rsvp]'); if (!b) return;
    if (!state.viewer) { toast('Entre com o Discord para confirmar presença.', 'err'); return; }
    b.disabled = true;
    try { await api(`/api/kingdom/events/${b.dataset.rsvp}/rsvp`, { method: 'POST', body: { join: b.dataset.on !== '1' } }); toast(b.dataset.on === '1' ? 'Presença cancelada.' : 'Presença confirmada! Até lá 🎄'); if (b.dataset.on !== '1') sparkle(b); loadEvents(); }
    catch (err) { toast(err.message, 'err'); b.disabled = false; }
  });

  async function loadPosts() {
    const ul = $('#posts-list');
    try {
      const d = await api('/api/kingdom/posts'); const posts = (d.posts || []).slice(0, 5);
      dispatchEvent(new CustomEvent('rw:data', { detail: { kind: 'posts', data: posts } }));
      ul.innerHTML = posts.length ? posts.map((p) => `<li><b>${esc(p.title)}</b><p>${esc(p.body)}</p><time datetime="${esc(p.created_at)}">${ago(p.created_at)}</time></li>`).join('') : '<li class="muted">Nenhum aviso no mural agora.</li>';
    } catch { dispatchEvent(new CustomEvent('rw:data', { detail: { kind: 'posts', data: false } })); ul.innerHTML = '<li class="muted">O mural aparece quando o portal estiver conectado.</li>'; }
  }
  async function loadBirthdays() {
    const ul = $('#bdays-list');
    try {
      const d = await api('/api/kingdom/birthdays'); const list = d.birthdays || [];
      const today = new Date().toLocaleDateString('pt-BR', { ...tz, day: '2-digit' });
      ul.innerHTML = list.length ? list.map((b) => `<li class="${b.day === today ? 'today' : ''}"><b>${esc(b.name || 'Integrante')}${b.day === today ? ' 🎂' : ''}</b><span>${esc(b.day)}/${esc(new Date().toLocaleDateString('pt-BR', { ...tz, month: '2-digit' }))}</span></li>`).join('') : '<li class="muted">Ninguém marcou aniversário neste mês. Coloque o seu no perfil!</li>';
    } catch { ul.innerHTML = '<li class="muted">Adicione seu aniversário em “Meu perfil”.</li>'; }
  }

  /* Royal TV e Museu: assets/royal-world/js/royal-comunidade.js (filtros, busca e conteúdo da equipe). */

  /* ------------------------------------------------------------ equipe */
  const STAFF_FALLBACK = [
    { nome: 'Diretor Geral', descricao: 'Direção e organização geral da Família', pessoas: [] },
    { nome: 'Administrador Geral', descricao: 'Gestão e administração do servidor', pessoas: [] },
    { nome: 'Coordenador Executivo', descricao: 'Coordenação das equipes e projetos', pessoas: [] },
    { nome: 'Supervisor Interno', descricao: 'Acompanhamento interno e operacional', pessoas: [] },
    { nome: 'Moderador', descricao: 'Segurança e convivência', pessoas: [] },
    { nome: 'Auxiliar Administrativo', descricao: 'Apoio às rotinas da equipe', pessoas: [] },
  ];
  function people(list) {
    if (!list || !list.length) return '<span class="person none">Vaga aberta</span>';
    return list.map((p) => `<button type="button" class="person" data-id="${esc(p.id)}">${avatar(p)}${esc(p.nome)}</button>`).join('');
  }
  function renderStaff(staff, apoio) {
    const groups = staff && staff.length ? staff : STAFF_FALLBACK;
    $('#staff-list').innerHTML = groups.map((g) => `<li class="rung" data-reveal><img src="${roleImg(g.nome)}" alt="" loading="lazy" style="border-radius:18px"/><div><h3>${esc(g.nome)}</h3><p>${esc(g.descricao)}</p></div><div class="people">${staff ? people(g.pessoas) : '<span class="person none">Sincronizando…</span>'}</div></li>`).join('');
    $('#support-list').innerHTML = (apoio || []).map((g) => `<div class="card" data-reveal><h3 style="display:flex;align-items:center;gap:.6rem"><img src="${roleImg(g.nome)}" alt="" style="width:34px;height:34px;border-radius:10px"/>${esc(g.nome)}</h3><p>${esc(g.descricao)}</p><div class="people">${people(g.pessoas)}</div></div>`).join('');
    reveal($('#equipe'));
  }
  $('#equipe')?.addEventListener('click', (e) => { const p = e.target.closest('.person[data-id]'); if (p) openProfile(p.dataset.id); });

  /* ------------------------------------------------------ perfil público */
  function pcard(m, { mine = false } = {}) {
    const p = m.perfil || {};
    const accent = ACCENTS[p.color] || ACCENTS.gold;
    const name = p.display_name || m.nome;
    const banner = p.banner_id ? `/api/kingdom/media/${encodeURIComponent(p.banner_id)}` : IMG + 'bruna-banner.webp';
    const lvl = m.level || p.level;
    const tier = lvl ? `<div class="tier"><div class="tier__row"><span>Nível ${esc(lvl.level)} · <b>${esc(lvl.tier)}</b></span><span>${esc(lvl.xp)} XP</span></div><div class="bar"><i style="--w:${clamp(((lvl.xp - lvl.prev_xp) / Math.max(1, lvl.next_xp - lvl.prev_xp)) * 100, 3, 100)}%"></i></div></div>` : '';
    const reacts = p.reactions || {};
    const chips = [m.oficial ? '<span class="chip">👑 Oficial</span>' : '', m.influencer ? '<span class="chip">🎥 Influencer</span>' : '', ...(m.cargos || []).slice(0, 3).map((c) => `<span class="chip">${esc(c)}</span>`)].join('');
    const joined = m.ingresso_servidor || p.joined_at;
    return `<div class="pcard" data-uid="${esc(m.id || '')}" style="--accent:${accent}">
      <div class="pcard__banner"><img src="${esc(banner)}" alt="" onerror="this.src='${IMG}bruna-banner.webp'"/></div>
      <div class="pcard__body">
        <span class="pcard__av" data-frame="${esc(p.frame || 'gold')}" data-fx="${esc(p.fx || 'sparks')}">${avatar(m)}</span>
        <h3 id="${mine ? 'me-name' : 'pm-name'}">${esc(name)}</h3>
        <div class="user">@${esc(m.usuario || '')}</div>
        ${p.title ? `<span class="ttl">${esc(p.title)}</span>` : ''}
        ${p.motto ? `<p class="motto">“${esc(p.motto)}”</p>` : ''}
        ${p.bio ? `<p class="bio">${esc(p.bio)}</p>` : ''}
        ${tier}
        <div class="pstats"><div><b>${esc(p.followers ?? 0)}</b><span>seguidores</span></div><div><b>${esc(p.visits ?? 0)}</b><span>visitas</span></div><div><b>${joined ? new Date(joined).getFullYear() : '—'}</b><span>na casa desde</span></div></div>
        ${chips ? `<div class="pchips">${chips}</div>` : ''}
        ${p.games ? `<p class="bio">🎮 ${esc(p.games)}</p>` : ''}
        ${!mine ? `<div class="reacts">${['👑', '🔥', '⚔️'].map((e) => `<button type="button" data-react="${e}" aria-label="Reagir com ${e}">${e}<span>${esc(reacts[e] || 0)}</span></button>`).join('')}</div>` : ''}
        ${!mine ? `<div class="pacts">
          <button class="btn btn--gold btn--sm" type="button" data-card-to><svg><use href="#i-send"/></svg><span>Mandar cartinha</span></button>
          <button class="btn btn--ghost btn--sm" type="button" data-follow="${m.following ? 1 : 0}"><svg><use href="#i-${m.following ? 'check' : 'heart'}"/></svg><span>${m.following ? 'Seguindo' : 'Seguir'}</span></button>
          ${p.link ? `<a class="btn btn--ghost btn--sm" href="${esc(p.link)}" target="_blank" rel="noopener nofollow"><svg><use href="#i-link"/></svg><span>Link</span></a>` : ''}
        </div>` : ''}
        ${!mine && m.recados ? `<div class="guest"><h4>Recados</h4><ul class="posts">${m.recados.length ? m.recados.slice(0, 5).map((r) => `<li><p>${esc(r.body)}</p><time>${esc(state.byId.get(r.author_id)?.nome || 'Integrante')} · ${ago(r.created_at)}</time></li>`).join('') : '<li class="muted">Nenhum recado ainda. Seja a primeira pessoa!</li>'}</ul>
          <form data-recado><input name="body" maxlength="300" placeholder="Deixe um recado de Natal…" aria-label="Recado" required/><button class="icon-btn" aria-label="Enviar recado"><svg><use href="#i-send"/></svg></button></form></div>` : ''}
      </div></div>`;
  }
  const modal = $('#profile-modal'); const pbody = $('#profile-body');
  let current = null;
  async function openProfile(id) {
    if (!id) return;
    const base = state.byId.get(String(id));
    current = { id: String(id), ...(base || {}), perfil: base?.perfil || {} };
    pbody.innerHTML = pcard(current);
    if (!modal.open) modal.showModal();
    try {
      let d;
      try { d = await api('/api/kingdom/membro/' + encodeURIComponent(id)); } catch (e) { if (e.status === 404 && /^\d+$/.test(id)) throw e; d = await api('/api/royal/membro/' + encodeURIComponent(id)); }
      current = { ...current, ...d, id: d.id || current.id }; pbody.innerHTML = pcard(current);
    } catch (e) {
      if (!base) { pbody.innerHTML = `<div class="pcard"><div class="pcard__body" style="margin-top:0;padding-top:2rem"><h3>Perfil indisponível</h3><p class="bio">${esc(e.message)}</p></div></div>`; }
    }
  }
  modal.addEventListener('click', async (e) => {
    if (e.target === modal || e.target.closest('[data-close]')) { modal.close(); return; }
    if (!current) return;
    if (e.target.closest('[data-card-to]')) { modal.close(); card.setTarget(current.id, current.perfil?.display_name || current.nome); location.hash = '#cartoes'; return; }
    const need = () => { if (!state.viewer) { toast('Entre com o Discord para interagir.', 'err'); return false; } return true; };
    const r = e.target.closest('[data-react]');
    if (r && need()) { try { await api(`/api/kingdom/member/${current.id}/react`, { method: 'POST', body: { emoji: r.dataset.react } }); sparkle(r); openProfile(current.id); } catch (err) { toast(err.message, 'err'); } }
    const fl = e.target.closest('[data-follow]');
    if (fl && need()) { try { await api(`/api/kingdom/member/${current.id}/follow`, { method: 'POST', body: { follow: fl.dataset.follow !== '1' } }); openProfile(current.id); } catch (err) { toast(err.message, 'err'); } }
  });
  modal.addEventListener('submit', async (e) => {
    const form = e.target.closest('[data-recado]'); if (!form) return; e.preventDefault();
    if (!state.viewer) { toast('Entre com o Discord para deixar recados.', 'err'); return; }
    try { const d = await api(`/api/kingdom/member/${current.id}/recado`, { method: 'POST', body: { body: form.body.value.trim() } }); toast(d.message || 'Recado enviado!'); form.reset(); } catch (err) { toast(err.message, 'err'); }
  });
  modal.addEventListener('close', () => { if (/^\/membro\//.test(location.pathname)) history.replaceState(null, '', '/' + location.hash); });

  /* -------------------------------------------------------- meu perfil */
  const COLORS = [['gold', 'Ouro'], ['crimson', 'Carmim'], ['amethyst', 'Ametista'], ['ice', 'Gelo'], ['emerald', 'Esmeralda']];
  $('#f-color').innerHTML = COLORS.map(([v, l]) => `<label title="${l}"><input type="radio" name="color" value="${v}"/><span style="background:${ACCENTS[v]}"></span><b class="sr" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">${l}</b></label>`).join('');
  function renderMe() {
    const me = state.me;
    const acc = $('#account');
    if (!me) {
      $('#me-guest').hidden = false; $('#me-app').hidden = true;
      acc.classList.remove('is-user'); acc.href = '/auth/discord'; acc.setAttribute('aria-label', 'Entrar com o Discord'); acc.innerHTML = '<svg class="account__ic"><use href="#i-discord"/></svg><span class="account__label">Entrar</span>';
      return;
    }
    const p = me.perfil || {};
    const name = p.display_name || me.nome;
    acc.classList.add('is-user'); acc.href = '#meu-perfil'; acc.setAttribute('aria-label', `Meu perfil: ${name}`);
    acc.innerHTML = `${me.avatar ? `<img src="${esc(me.avatar)}" alt="" referrerpolicy="no-referrer"/>` : ''}<span class="account__label">${esc(name.split(' ')[0])}</span>`;
    $('#me-guest').hidden = true; $('#me-app').hidden = false;
    $('#me-card').innerHTML = pcard(me, { mine: true });
    const F = $('#me-form');
    const set = (n, v) => { if (F.elements[n]) F.elements[n].value = v ?? ''; };
    ['display_name', 'title', 'motto', 'bio', 'games', 'birthday', 'signature', 'link'].forEach((k) => set(k, p[k]));
    if (!p.display_name) set('display_name', me.nome);
    set('frame', p.frame || 'gold'); set('fx', p.fx || 'sparks');
    const c = F.querySelector(`input[name=color][value="${p.color in ACCENTS && COLORS.some(([v]) => v === p.color) ? p.color : 'gold'}"]`); if (c) c.checked = true;
    $('#f-public').checked = p.is_public !== false;
    const share = $('#me-share');
    if (p.slug) { share.href = '/membro/' + encodeURIComponent(p.slug); share.hidden = false; } else share.hidden = true;
    const notes = me.notifications || [];
    $('#me-notes').innerHTML = notes.length ? notes.map((n) => `<li style="${n.seen ? '' : 'border-color:var(--line)'}"><p>${esc(n.message)}</p><time>${ago(n.created_at)}</time></li>`).join('') : '<li class="muted">Nada novo por aqui.</li>';
    if (notes.some((n) => !n.seen)) api('/api/kingdom/notifications/read', { method: 'POST', body: {} }).catch(() => {});
    card.setSignature(name);
  }
  async function loadRecados() {
    try {
      const d = await api('/api/kingdom/recados-pendentes'); const list = d.messages || [];
      $('#me-recados').innerHTML = list.length ? list.map((r) => `<li><p>${esc(r.body)}</p><time>${esc(state.byId.get(r.author_id)?.nome || 'Integrante')} · ${ago(r.created_at)}</time><div class="row"><button class="btn btn--gold btn--sm" data-ok="${r.id}"><svg><use href="#i-check"/></svg><span>Aprovar</span></button><button class="btn btn--ghost btn--sm" data-no="${r.id}"><span>Recusar</span></button></div></li>`).join('') : '<li class="muted">Nenhum recado esperando aprovação.</li>';
    } catch { $('#me-recados').innerHTML = '<li class="muted">Recados indisponíveis agora.</li>'; }
  }
  $('#me-recados')?.addEventListener('click', async (e) => {
    const b = e.target.closest('[data-ok],[data-no]'); if (!b) return;
    const id = b.dataset.ok || b.dataset.no;
    try { await api(`/api/kingdom/recados/${id}`, { method: 'POST', body: { approve: !!b.dataset.ok } }); toast(b.dataset.ok ? 'Recado aprovado.' : 'Recado removido.'); loadRecados(); } catch (err) { toast(err.message, 'err'); }
  });
  $('#me-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const F = e.target; const st = $('#me-status'); const p = state.me?.perfil || {};
    const val = (n) => (F.elements[n]?.value || '').trim();
    const payload = {
      display_name: val('display_name'), title: val('title'), motto: val('motto'), bio: val('bio'), games: val('games'),
      birthday: val('birthday'), signature: val('signature'), link: val('link'),
      color: F.querySelector('input[name=color]:checked')?.value || 'gold', frame: val('frame') || 'gold', fx: val('fx') || 'sparks',
      is_public: $('#f-public').checked, socials: p.socials && typeof p.socials === 'object' ? p.socials : {},
      banner_id: Number.isInteger(p.banner_id) ? p.banner_id : null,
    };
    if (payload.link && !/^https:\/\//i.test(payload.link)) { st.className = 'status err'; st.textContent = 'O link precisa começar com https://'; return; }
    st.className = 'status'; st.textContent = 'Salvando…';
    try {
      await api('/api/kingdom/me', { method: 'PUT', body: payload });
      st.className = 'status ok'; st.textContent = 'Perfil salvo! A Família já pode ver as mudanças.';
      sparkle(F.querySelector('[type=submit]'), 18); bell();
      await loadMe(); renderMe();
    } catch (err) { st.className = 'status err'; st.textContent = err.message; }
  });
  // prévia ao vivo das cores/moldura
  $('#me-form')?.addEventListener('input', () => {
    if (!state.me) return; const F = $('#me-form');
    const pv = { ...state.me, perfil: { ...state.me.perfil, display_name: F.elements.display_name.value, title: F.elements.title.value, motto: F.elements.motto.value, bio: F.elements.bio.value, games: F.elements.games.value, color: F.querySelector('input[name=color]:checked')?.value, frame: F.elements.frame.value, fx: F.elements.fx.value } };
    $('#me-card').innerHTML = pcard(pv, { mine: true });
  });
  $('#logout')?.addEventListener('click', async () => {
    try { await fetch('/auth/logout', { method: 'POST', credentials: 'same-origin' }); } catch { /* segue */ }
    location.href = '/';
  });

  async function loadMe() {
    try {
      const k = await api('/api/kingdom/me');
      if (k.authenticated) { state.me = { ...k, nome: k.nome, avatar: k.avatar }; state.viewer = k; return; }
      state.me = null; state.viewer = null;
    } catch {
      try {
        const r = await api('/api/royal/me');
        if (r.authenticated) { state.me = { ...r.member, perfil: r.profile || {} }; state.viewer = state.me; return; }
      } catch { /* sem sessão */ }
      state.me = null; state.viewer = null;
    }
  }

  /* --------------------------------------------------------- carregar */
  async function loadRoyal() {
    try {
      const d = await api('/api/royal', { timeout: 12000 });
      state.royal = d;
      const keyed = (list, tag) => list.map((m) => ({ ...m, key: tag + ':' + m.id }));
      state.members = keyed(d.membros || [], 'o'); state.influencers = d.influencers || []; state.contribs = keyed(d.contribuidores || [], 'c');
      // staff: cada pessoa aparece uma vez, no cargo mais alto
      const seen = new Set(); state.staffFlat = [];
      (d.staff || []).forEach((g) => (g.pessoas || []).forEach((p) => { if (seen.has(p.id)) return; seen.add(p.id); state.staffFlat.push({ ...p, role: g.nome, key: 's:' + p.id }); }));
      [...state.members, ...state.contribs, ...(d.influencers || []), ...(d.staff || []).flatMap((g) => g.pessoas || []), ...(d.apoio || []).flatMap((g) => g.pessoas || [])].forEach((m) => { if (!state.byId.has(m.id)) state.byId.set(m.id, m); else if (m.perfil) state.byId.get(m.id).perfil = m.perfil; });
      countTo($('#stat-members'), state.members.length); countTo($('#stat-staff'), seen.size); if (d.online) countTo($('#stat-contrib'), state.contribs.length);
      $('#n-staff').textContent = seen.size || ''; $('#n-oficiais').textContent = state.members.length || ''; $('#n-contribuidores').textContent = state.contribs.length || '';
      $('#members-note').textContent = d.online ? `Sincronizado com ${d.guild || 'o Discord'}` : (d.error || 'Discord indisponível no momento.');
      renderPerks(d.beneficios); renderStaff(d.online ? d.staff : null, d.apoio);
      if (!d.online) await editorialFallback();
    } catch {
      state.royal = { online: false };
      $('#members-note').textContent = 'Não foi possível falar com o Discord agora. Mostrando a lista editorial.';
      renderPerks(null); renderStaff(null, []);
      await editorialFallback();
    }
    renderMembers();
  }
  let content = null;
  async function loadContent() {
    if (content) return content;
    try { content = await api('/assets/royal-christmas/conteudo.json'); } catch { content = {}; }
    return content;
  }
  async function editorialFallback() {
    const c = await loadContent();
    if (!state.members.length) { state.members = (c.integrantes || []).map((m, i) => ({ nome: m.nome, descricao: m.descricao, key: 'e:' + i })); if (!state.staffFlat.length) { state.tab = 'oficiais'; $$('.cast-tab').forEach((x) => { const on = x.dataset.tab === 'oficiais'; x.classList.toggle('is-active', on); x.setAttribute('aria-selected', String(on)); }); $('#cast-glider').style.transform = 'translateX(100%)'; } }
    $('#stat-members').textContent = state.members.length ? String(state.members.length) : '—';
    $('#stat-staff').textContent = '—'; const sc = $('#stat-contrib'); if (sc) sc.textContent = '—';
  }

  // Endereços antigos e deep links: roteador em royal-world.js.
  (async function boot() {
    api('/api/royal/oauth-status').then((s) => { state.oauthReady = !!s.ready; if (!s.ready) $('#oauth-note').textContent = 'O login pelo Discord está em manutenção. Volte daqui a pouco.'; }).catch(() => {});
    await Promise.allSettled([loadMe().then(renderMe), loadRoyal()]);
    if (state.viewer) { card.loadCardConfig(); card.loadMyCards(); card.loadDrafts(); card.loadInbox(); loadRecados(); }
    card.retribuir();
    dispatchEvent(new CustomEvent('rw:viewer', { detail: { viewer: state.viewer } }));
    loadLucky(); loadEvents(); loadPosts(); loadBirthdays();
    const slug = (location.pathname.match(/^\/membro\/([\w-]{1,64})\/?$/) || [])[1];
    if (slug) openProfile(slug);
  })();

  /* ------------------------------------------------------ micro-efeitos */
  function bindTilt(scope = document) {
    if (!finePointer || reduced) return;
    $$('.tilt', scope).forEach((el) => {
      if (el.dataset.tilt) return; el.dataset.tilt = '1';
      const base = getComputedStyle(el).transform === 'none' ? '' : getComputedStyle(el).transform;
      el.addEventListener('pointermove', (e) => {
        const r = el.getBoundingClientRect(); const x = (e.clientX - r.left) / r.width - 0.5; const y = (e.clientY - r.top) / r.height - 0.5;
        el.style.transform = `${base} perspective(900px) rotateX(${-y * 8}deg) rotateY(${x * 10}deg) translateY(-4px)`;
      });
      el.addEventListener('pointerleave', () => { el.style.transform = ''; });
    });
  }
  bindTilt();
  if (finePointer && !reduced) {
    $$('.magnetic').forEach((b) => {
      b.addEventListener('pointermove', (e) => { const r = b.getBoundingClientRect(); b.style.transform = `translate(${(e.clientX - r.left - r.width / 2) * 0.18}px,${(e.clientY - r.top - r.height / 2) * 0.28}px)`; });
      b.addEventListener('pointerleave', () => { b.style.transform = ''; });
    });
    const glow = $('#cursor-glow'); let gx = 0, gy = 0, tx = 0, ty = 0, on = false;
    addEventListener('pointermove', (e) => { tx = e.clientX; ty = e.clientY; if (!on) { on = true; requestAnimationFrame(loop); } }, { passive: true });
    function loop() { gx += (tx - gx) * 0.12; gy += (ty - gy) * 0.12; glow.style.transform = `translate3d(${gx}px,${gy}px,0)`; if (Math.abs(tx - gx) + Math.abs(ty - gy) > 0.5) requestAnimationFrame(loop); else on = false; }
  }
  if (!reduced) {
    const px = $$('.parallax');
    const onPx = () => px.forEach((el) => { const r = el.parentElement.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight) return; const p = (r.top + r.height / 2 - innerHeight / 2) / innerHeight; el.style.transform = `translate3d(0,${p * -60}px,0)`; });
    addEventListener('scroll', onPx, { passive: true }); onPx();
  }
  function sparkle(el, n = 12) {
    if (reduced || !el) return;
    const r = el.getBoundingClientRect(); const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    for (let i = 0; i < n; i++) {
      const s = document.createElement('span'); s.className = 'sparkle';
      const a = Math.random() * Math.PI * 2, d = 40 + Math.random() * 70;
      s.style.left = cx + 'px'; s.style.top = cy + 'px'; s.style.setProperty('--dx', Math.cos(a) * d + 'px'); s.style.setProperty('--dy', Math.sin(a) * d + 'px');
      if (i % 3 === 0) s.style.background = '#ff8fa3'; if (i % 4 === 0) s.style.background = '#7cf2cf';
      document.body.append(s); setTimeout(() => s.remove(), 950);
    }
  }
  document.addEventListener('click', (e) => { const b = e.target.closest('.btn--gold'); if (b && !b.closest('#card-form') && !b.closest('#me-form')) { sparkle(b); bell(); } });

  /* ------------------------------------------- Royal Radio (playlist) */
  let audio = null; let soundOn = false;
  const bgm = $('#bgm'); const radio = $('#radio'); const vol = $('#radio-vol');
  let wantMusic = store.get('music', false);
  let volume = clamp(Number(store.get('volume', 35)) || 35, 0, 100); vol.value = String(volume);
  function fadeTo(target, ms = 900) {
    const from = bgm.volume; const t0 = performance.now();
    return new Promise((res) => { const stepV = (t) => { const p = Math.min(1, (t - t0) / ms); bgm.volume = clamp(from + (target - from) * p, 0, 1); if (p < 1) requestAnimationFrame(stepV); else res(); }; requestAnimationFrame(stepV); });
  }
  function syncRadio() {
    const playing = !bgm.paused;
    soundOn = playing;
    radio.classList.toggle('is-playing', playing);
    if (playing) radio.classList.add('was-played');
    const b = $('#radio-toggle'); b.setAttribute('aria-pressed', String(playing)); b.setAttribute('aria-label', playing ? 'Pausar o Royal Radio' : 'Tocar o Royal Radio');
    $('.radio__icon', radio).innerHTML = `<svg><use href="#i-${playing ? 'mute' : 'play'}"/></svg>`;
    const t = $('#sound-toggle'); t.classList.toggle('is-on', playing); t.setAttribute('aria-pressed', String(playing)); t.setAttribute('aria-label', playing ? 'Pausar a música' : 'Tocar a música de fundo'); t.title = playing ? 'Pausar a música' : 'Royal Radio';
    t.innerHTML = `<svg><use href="#i-${playing ? 'sound' : 'mute'}"/></svg>`;
  }
  async function play(user) {
    try {
      if (bgm.preload !== 'auto') { bgm.preload = 'auto'; }
      bgm.volume = 0; await bgm.play();
      fadeTo(volume / 100, 1400);
      if (user) { wantMusic = true; store.set('music', true); }
    } catch { /* o navegador pede um toque antes de tocar som */ }
    syncRadio();
  }
  async function pause(user) {
    await fadeTo(0, 500); bgm.pause();
    if (user) { wantMusic = false; store.set('music', false); }
    syncRadio();
  }
  const toggle = () => (bgm.paused ? play(true) : pause(true));
  $('#radio-toggle').addEventListener('click', toggle);
  $('#sound-toggle').addEventListener('click', toggle);
  vol.addEventListener('input', () => { volume = Number(vol.value); store.set('volume', volume); if (!bgm.paused) bgm.volume = volume / 100; });
  // volume mudado na área Configurações
  addEventListener('rw:volume', (e) => { volume = clamp(Number(e.detail?.volume) || 0, 0, 100); vol.value = String(volume); if (!bgm.paused) bgm.volume = volume / 100; });
  bgm.addEventListener('play', syncRadio); bgm.addEventListener('pause', syncRadio);
  // quem já deixou a música ligada ouve de novo no primeiro toque na página
  if (wantMusic) {
    const resume = () => { if (bgm.paused && wantMusic) play(false); };
    ['pointerdown', 'keydown'].forEach((ev) => addEventListener(ev, resume, { once: true, capture: true }));
  }
  if (matchMedia('(hover: none)').matches) radio.addEventListener('click', (e) => { if (!e.target.closest('#radio-toggle, .radio__ctrl')) radio.classList.toggle('is-open'); });

  // Fase H: 9 faixas originais (assets/royal26/audio/radio/faixas.json), anterior/próxima,
  // aleatório, repetir (todas/uma/não), lista e capa. O áudio só carrega quando alguém dá play.
  const RADIO = '/assets/royal26/audio/radio/';
  const R = { faixas: [], i: Number(store.get('radio:faixa', 0)) || 0, aleatorio: !!store.get('radio:aleatorio', false), repetir: store.get('radio:repetir', 'todas'), lista: null };
  const capaEl = $('#radio-capa'); const tituloEl = $('#radio-titulo'); const posEl = $('#radio-pos');
  const painel = $('#radio-faixas'); const ol = $('#radio-ol'); const btnLista = $('#radio-lista');
  const btnRep = $('#radio-repeat'); const btnAle = $('#radio-shuffle');
  const REP = { todas: 'Repetir: todas as faixas', uma: 'Repetir: esta faixa', nao: 'Repetir: desligado' };
  function carregarLista() {
    R.lista ??= fetch(RADIO + 'faixas.json', { credentials: 'same-origin' }).then((r) => r.json()).then((d) => d.faixas || [])
      .catch(() => [{ id: 'lofi-natal', titulo: 'Lofi de Natal', arquivo: '../lofi-natal.mp3', capa: 'lofi-natal.webp' }])
      .then((f) => { R.faixas = f; if (R.i >= f.length) R.i = 0; mostrar(); return f; });
    return R.lista;
  }
  const srcDe = (f) => new URL(RADIO + f.arquivo, location.href).pathname;
  const mmss = (s) => `${Math.floor(s / 60)}:${String(Math.round(s % 60)).padStart(2, '0')}`;
  function mostrar() {
    const f = R.faixas[R.i]; if (!f) return;
    capaEl.src = RADIO + f.capa; tituloEl.textContent = f.titulo; posEl.textContent = `Royal Radio · ${R.i + 1}/${R.faixas.length}`;
    btnAle.setAttribute('aria-pressed', String(R.aleatorio));
    btnRep.dataset.modo = R.repetir; btnRep.setAttribute('aria-label', REP[R.repetir] || REP.todas); bgm.loop = R.repetir === 'uma';
    ol.innerHTML = R.faixas.map((x, i) => `<li><button type="button" data-faixa="${i}" aria-current="${i === R.i}"><img src="${RADIO + esc(x.capa)}" alt="" width="44" height="44" loading="lazy"/><span><b>${esc(x.titulo)}</b><small>${x.duracao ? mmss(x.duracao) : ''}</small></span>${i === R.i && !bgm.paused ? '<i class="eq" aria-hidden="true"><i></i><i></i><i></i><i></i></i>' : ''}</button></li>`).join('');
  }
  async function irPara(i, tocar) {
    await carregarLista(); if (!R.faixas.length) return;
    R.i = (i + R.faixas.length) % R.faixas.length; store.set('radio:faixa', R.i);
    const src = srcDe(R.faixas[R.i]);
    if (new URL(bgm.currentSrc || bgm.src, location.href).pathname !== src) { bgm.src = src; }
    mostrar();
    if (tocar) play(true);
  }
  function proxima(automatica) {
    if (R.aleatorio && R.faixas.length > 1) { let j = R.i; while (j === R.i) j = Math.floor(Math.random() * R.faixas.length); return irPara(j, true); }
    if (automatica && R.repetir === 'nao' && R.i === R.faixas.length - 1) { syncRadio(); return; }
    return irPara(R.i + 1, automatica || !bgm.paused);
  }
  bgm.addEventListener('ended', () => { if (!bgm.loop) proxima(true); });
  bgm.addEventListener('play', mostrar);
  $('#radio-next').addEventListener('click', () => proxima(false));
  $('#radio-prev').addEventListener('click', () => { if (bgm.currentTime > 3) { bgm.currentTime = 0; return; } carregarLista().then(() => irPara(R.i - 1, !bgm.paused)); });
  btnAle.addEventListener('click', () => { R.aleatorio = !R.aleatorio; store.set('radio:aleatorio', R.aleatorio); carregarLista().then(mostrar); });
  btnRep.addEventListener('click', () => { R.repetir = { todas: 'uma', uma: 'nao', nao: 'todas' }[R.repetir] || 'todas'; store.set('radio:repetir', R.repetir); carregarLista().then(mostrar); });
  function abrirLista(on) {
    painel.hidden = !on; btnLista.setAttribute('aria-expanded', String(on));
    if (on) { carregarLista().then(() => $('[aria-current="true"]', ol)?.focus()); }
  }
  btnLista.addEventListener('click', () => abrirLista(painel.hidden));
  ol.addEventListener('click', (e) => { const b = e.target.closest('[data-faixa]'); if (b) irPara(Number(b.dataset.faixa), true); });
  painel.addEventListener('keydown', (e) => { if (e.key === 'Escape') { abrirLista(false); btnLista.focus(); } });
  document.addEventListener('click', (e) => { if (!painel.hidden && !e.target.closest('#radio-faixas, #radio-lista')) abrirLista(false); });
  // retoma a faixa escolhida antes (só o título e a capa; nenhum áudio é baixado)
  if (R.i) carregarLista().then(() => irPara(R.i, false));
  else { btnRep.dataset.modo = R.repetir; btnAle.setAttribute('aria-pressed', String(R.aleatorio)); bgm.loop = R.repetir === 'uma'; }
  syncRadio();

  function bell(notes = [1568, 2093]) {
    if (!soundOn) return;
    try {
      audio = audio || new (window.AudioContext || window.webkitAudioContext)();
      const t = audio.currentTime;
      notes.forEach((f, i) => {
        [1, 2.76, 5.4].forEach((h, k) => {
          const o = audio.createOscillator(); const g = audio.createGain();
          o.type = 'sine'; o.frequency.value = f * h;
          g.gain.setValueAtTime(0.0001, t + i * 0.09); g.gain.exponentialRampToValueAtTime(0.04 / (k + 1), t + i * 0.09 + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + i * 0.09 + 1.1 / (k + 1));
          o.connect(g).connect(audio.destination); o.start(t + i * 0.09); o.stop(t + i * 0.09 + 1.2);
        });
      });
    } catch { /* áudio indisponível */ }
  }

  /* --------------------------------------------- trenó cruzando o céu */
  (function sleigh() {
    const el = $('#sleigh'); if (!el || reduced) return;
    const deer = (x) => `<g transform="translate(${x} 0)"><path d="M6 30c4-6 14-8 22-6l6-6c2-2 5-1 5 1l-2 6c2 2 2 5 0 7l-4 2 2 10h-3l-3-8-14 1-4 7H8l2-8c-4-1-5-3-4-6z"/><path d="M34 16l-4-8m4 8 2-9m-2 9 6-6" stroke="#2a1a14" stroke-width="1.6" fill="none"/></g>`;
    el.innerHTML = `<svg viewBox="0 0 240 60" fill="#2a1a14" aria-hidden="true"><path d="M0 34c20-4 40-4 60 0" stroke="#e7bf78" stroke-width="1" fill="none" opacity=".7"/>${deer(122)}${deer(162)}${deer(202)}<path d="M120 33h-40" stroke="#2a1a14" stroke-width="1.2"/><path d="M62 26h38c6 0 8 6 4 12l-6 6H68c-8 0-12-6-10-12z"/><path d="M56 50h52c3 0 3 4 0 4H58" stroke="#2a1a14" stroke-width="2" fill="none"/><circle cx="78" cy="20" r="6"/><path d="M72 22l2-8c4-4 10-2 10 2l-2 6z" fill="#c8324f"/><circle cx="141" cy="22" r="2" fill="#ff4d6d"/></svg>`;
    const fly = () => { if (document.hidden || scrollY > innerHeight * 1.5) return; el.classList.remove('go'); void el.offsetWidth; el.classList.add('go'); };
    setTimeout(fly, 6000); setInterval(fly, 48000);
  })();

  // pequenos detalhes: ano no rodapé sempre correto
  const yr = new Date().getFullYear();
  $('.footer__base span').textContent = `© ${yr} Família ROYAL · Feito com carinho para a comunidade`;
})();
