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
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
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
    members: [], influencers: [], tab: 'oficiais', filter: '',
    byId: new Map(), wins: [], seenWins: new Set(),
  };

  /* -------------------------------------------------------------- loader */
  const loader = (() => {
    const el = $('#loader'); const arc = $('.loader__arc'); const msg = $('#loader-msg');
    const lines = ['Acendendo as luzes da casa…', 'Pendurando as meias na lareira…', 'Embrulhando as Lucky Blocks…', 'Separando as cartinhas…', 'Chamando a Família para a ceia…'];
    let p = 0, i = 0, done = false;
    const total = 578;
    const set = (v) => { p = Math.max(p, v); if (arc) arc.style.strokeDashoffset = String(total - total * p); };
    const rot = setInterval(() => { if (!msg) return; msg.style.opacity = 0; setTimeout(() => { i = (i + 1) % lines.length; msg.textContent = lines[i]; msg.style.opacity = 1; }, 300); }, 1400);
    const creep = setInterval(() => set(Math.min(.9, p + .04)), 160);
    function finish() {
      if (done) return; done = true;
      clearInterval(creep); set(1);
      setTimeout(() => {
        clearInterval(rot);
        el?.classList.add('is-done');
        document.body.classList.remove('is-loading');
        document.body.classList.add('is-ready');
        setTimeout(() => el?.remove(), 1200);
      }, 380);
    }
    return { set, finish };
  })();

  const heroImg = $('.hero__slide img');
  const ready = Promise.all([
    document.fonts?.ready || Promise.resolve(),
    heroImg && !heroImg.complete ? new Promise((r) => { heroImg.addEventListener('load', r, { once: true }); heroImg.addEventListener('error', r, { once: true }); }) : null,
    new Promise((r) => setTimeout(r, reduced ? 0 : 1300)),
  ]);
  Promise.race([ready, new Promise((r) => setTimeout(r, 4500))]).then(loader.finish);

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
    function frame() {
      if (!running) return;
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
  $$('[data-split]').forEach((root) => {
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
    root.setAttribute('aria-label', root.textContent.trim());
    walk(root);
    $$('.ch', root).forEach((c) => c.setAttribute('aria-hidden', 'true'));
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
    const bar = $('#topbar'); const nav = $('#nav'); const pill = $('#nav-pill');
    const links = $$('[data-nav]', nav);
    let lastY = 0;
    const onScroll = () => {
      const y = scrollY;
      bar.classList.toggle('is-scrolled', y > 30);
      bar.classList.toggle('is-hidden', y > 500 && y > lastY + 4 && !document.body.classList.contains('menu-open'));
      if (y < lastY - 4) bar.classList.remove('is-hidden');
      lastY = y;
    };
    addEventListener('scroll', onScroll, { passive: true }); onScroll();

    function movePill(a) {
      if (!a || !pill) { links.forEach((l) => l.classList.remove('is-active')); if (pill) pill.style.opacity = 0; return; }
      links.forEach((l) => l.classList.toggle('is-active', l === a));
      pill.style.opacity = 1; pill.style.width = a.offsetWidth + 'px'; pill.style.transform = `translateX(${a.offsetLeft}px)`;
    }
    const map = new Map(links.map((a) => [a.getAttribute('href').slice(1), a]));
    const owner = { reino: 'inicio', 'royal-tv': 'galeria', 'meu-perfil': null };
    const spy = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (!e.isIntersecting) return;
        const id = e.target.id; const key = id in owner ? owner[id] : id;
        movePill(key ? map.get(key) : null);
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    $$('main > section[id]').forEach((s) => spy.observe(s));
    addEventListener('resize', () => movePill($('.is-active', nav)), { passive: true });

    // menu do celular
    const sheet = $('#mobile-menu'); const burger = $('#nav-burger');
    const open = (v) => { sheet.hidden = !v; burger.setAttribute('aria-expanded', String(v)); document.body.classList.toggle('menu-open', v); if (v) $('a', sheet)?.focus(); };
    burger?.addEventListener('click', () => open(sheet.hidden));
    sheet?.addEventListener('click', (e) => { if (e.target === sheet || e.target.closest('[data-close-sheet]') || e.target.closest('a')) open(false); });
    addEventListener('keydown', (e) => { if (e.key === 'Escape' && !sheet.hidden) open(false); });
  })();

  /* ------------------------------------------------------ hero slides */
  (function hero() {
    const slides = $$('.hero__slide'); const thumbs = $('#hero-thumbs');
    const cap = $('#hero-caption'); const idx = $('#hero-index'); const DUR = 7000;
    $('#hero-total').textContent = String(slides.length).padStart(2, '0');
    thumbs.innerHTML = slides.map((s, i) => `<button type="button" aria-label="Cena ${i + 1}: ${esc(s.dataset.caption)}" style="--dur:${DUR}ms"><img src="${s.querySelector('img').getAttribute('src')}" alt="" loading="lazy"/><i></i></button>`).join('');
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
    function schedule() { clearTimeout(timer); if (!paused && !reduced) timer = setTimeout(() => go(cur + 1), DUR); }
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

  /* -------------------------------------------------- contagem natal */
  (function countdown() {
    const el = { d: $('#cd-d'), h: $('#cd-h'), m: $('#cd-m'), s: $('#cd-s') };
    const title = $('#cd-title'); const foot = $('#cd-foot'); const days = $('#stat-days');
    const brt = (y, mo, d) => new Date(Date.UTC(y, mo - 1, d, 3, 0, 0)); // 00h em Brasília (UTC-3)
    function target(now) {
      const y = Number(new Intl.DateTimeFormat('en', { ...tz, year: 'numeric' }).format(now));
      const xmas = brt(y, 12, 25), xmasEnd = brt(y, 12, 26), ny = brt(y + 1, 1, 1);
      if (now < xmas) return { at: xmas, title: 'Meia-noite de Natal', foot: '25 de dezembro · 00h (Brasília)' };
      if (now < xmasEnd) return { at: null, title: 'Feliz Natal, Família!', foot: 'Hoje é dia de comemorar 🎄' };
      if (now < ny) return { at: ny, title: 'Virada para ' + (y + 1), foot: '1º de janeiro · 00h (Brasília)' };
      return { at: brt(y, 12, 25), title: 'Meia-noite de Natal', foot: '25 de dezembro · 00h (Brasília)' };
    }
    const prev = {};
    function set(k, v) { const t = String(v).padStart(2, '0'); if (prev[k] !== t) { prev[k] = t; el[k].textContent = t; el[k].classList.remove('tick'); void el[k].offsetWidth; el[k].classList.add('tick'); } }
    function tick() {
      const now = new Date(); const t = target(now);
      title.textContent = t.title; foot.textContent = t.foot;
      const ms = t.at ? Math.max(0, t.at - now) : 0;
      const s = Math.floor(ms / 1000);
      set('d', Math.floor(s / 86400)); set('h', Math.floor(s / 3600) % 24); set('m', Math.floor(s / 60) % 60); set('s', s % 60);
      const y = Number(new Intl.DateTimeFormat('en', { ...tz, year: 'numeric' }).format(now));
      let x = brt(y, 12, 25); if (now >= brt(y, 12, 26)) x = brt(y + 1, 12, 25);
      const dleft = now >= x ? 0 : Math.ceil((x - now) / 86400000);
      days.textContent = dleft === 0 ? 'É hoje!' : String(dleft);
    }
    tick(); setInterval(tick, 1000);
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
  function avatar(m, cls = '') {
    return m.avatar ? `<img class="${cls}" src="${esc(m.avatar)}" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer"/>` : `<span class="initials ${cls}">${esc(initials(m.nome))}</span>`;
  }
  function memberCard(m, i) {
    const p = m.perfil || {};
    const name = p.display_name || m.nome;
    const accent = ACCENTS[p.color] || ACCENTS.gold;
    const line = p.motto || p.bio || m.descricao || (m.cargos || []).slice(0, 2).join(' · ') || 'Integrante da Família Royal';
    const hat = i % 3 === 0 ? `<svg class="hat" viewBox="0 0 64 56" aria-hidden="true"><path d="M8 44C14 20 30 6 50 8c-6 8-6 18-2 30z" fill="#c8324f"/><path d="M50 8c4 4 6 10 5 16" stroke="#9b2140" stroke-width="3" fill="none"/><rect x="4" y="40" width="50" height="12" rx="6" fill="#fff5e6"/><circle cx="56" cy="26" r="6" fill="#fff5e6"/></svg>` : '';
    return `<button type="button" class="mcard tilt" style="--i:${i};--accent:${accent}" data-id="${esc(m.id || '')}" data-name="${esc(name)}">
      <span class="mcard__av">${avatar(m)}${hat}</span>
      ${p.title ? `<span class="ttl">${esc(p.title)}</span>` : ''}
      <h3>${esc(name)}</h3>
      ${m.usuario ? `<span class="user">@${esc(m.usuario)}</span>` : '<span class="user">Família Royal</span>'}
      <p>${esc(line)}</p>
      ${m.id ? `<span class="more">Ver perfil <svg><use href="#i-arrow"/></svg></span>` : ''}
    </button>`;
  }
  function renderMembers() {
    const grid = $('#members-grid'); if (!grid) return;
    const list = state.tab === 'influencers' ? state.influencers : state.members;
    const q = state.filter.trim().toLowerCase();
    const shown = q ? list.filter((m) => [m.nome, m.usuario, m.perfil?.display_name, m.perfil?.title].some((v) => String(v || '').toLowerCase().includes(q))) : list;
    if (!list.length && !state.royal) { grid.innerHTML = Array.from({ length: 8 }, () => '<div class="skeleton"></div>').join(''); return; }
    if (!shown.length) {
      grid.innerHTML = `<div class="empty"><img src="${IMG}ic-buscar.webp" alt=""/><b>${q ? 'Ninguém com esse nome' : 'Ninguém por aqui ainda'}</b><span>${q ? 'Tente outro nome ou apelido.' : 'Assim que o Discord sincronizar, a lista aparece.'}</span></div>`;
      return;
    }
    grid.innerHTML = shown.map(memberCard).join('');
    bindTilt(grid);
  }
  $('#members-grid')?.addEventListener('click', (e) => {
    const card = e.target.closest('.mcard'); if (!card) return;
    if (card.dataset.id) openProfile(card.dataset.id); else toast('Os perfis abrem quando o portal estiver conectado ao Discord.');
  });
  $('#member-filter')?.addEventListener('input', (e) => { state.filter = e.target.value; renderMembers(); });
  $$('.tab').forEach((t) => t.addEventListener('click', () => {
    state.tab = t.dataset.tab;
    $$('.tab').forEach((x) => { const on = x === t; x.classList.toggle('is-active', on); x.setAttribute('aria-selected', String(on)); });
    $$('.tabpanel').forEach((p) => { p.hidden = !p.dataset.panel.split(' ').includes(state.tab); });
    if (state.tab !== 'retrato') renderMembers();
  }));
  // zoom do retrato segue o mouse
  const frame = $('.portrait__frame');
  frame?.addEventListener('pointermove', (e) => { const r = frame.getBoundingClientRect(); frame.style.setProperty('--zx', ((e.clientX - r.left) / r.width * 100) + '%'); frame.style.setProperty('--zy', ((e.clientY - r.top) / r.height * 100) + '%'); });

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
      list.innerHTML = `<li><img src="${IMG}ic-lucky.webp" alt="" style="border-radius:10px"/><div class="who"><b>Nenhuma raridade por enquanto</b><span>Quando alguém tirar algo raro no Discord, aparece aqui na hora.</span></div></li>`;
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
  const card = (() => {
    const canvas = $('#card-canvas'); const ctx = canvas?.getContext('2d');
    const form = $('#card-form');
    const f = {
      search: $('#member-search'), results: $('#search-results'), clear: $('#to-clear'), picker: $('.picker'),
      sig: $('#card-signature'), msg: $('#card-message'), anon: $('#card-anonymous'), status: $('#card-status'),
      count: $('#msg-count'), toLabel: $('#to-label'), send: $('#send-card'),
    };
    const s = { template: 'royal', mode: 'canal', toId: '', toName: '', canSend: false, cfg: null };
    const crest = new Image(); crest.src = IMG + 'crest-natal.webp'; crest.onload = () => render();
    const IDEAS = [
      ['Carinhosa', 'Obrigado por fazer parte da minha história na Royal. Que seu Natal seja tão bonito quanto a pessoa que você é. Conta comigo sempre!'],
      ['Engraçada', 'Papai Noel conferiu a lista duas vezes e confirmou: você foi mais ou menos bonzinho este ano. Feliz Natal mesmo assim!'],
      ['Para a casa', 'A Royal é a família que a gente escolheu. Feliz Natal a cada um que deixa esse servidor mais quente que uma lareira.'],
      ['Ano Novo', 'Que 2027 venha com mais calls até de madrugada, mais risadas e muita sorte nas Lucky Blocks. Feliz Natal!'],
    ];
    $('#card-ideas').innerHTML = IDEAS.map(([l], i) => `<button type="button" data-idea="${i}">${esc(l)}</button>`).join('');
    $('#card-ideas').addEventListener('click', (e) => { const b = e.target.closest('[data-idea]'); if (!b) return; f.msg.value = IDEAS[+b.dataset.idea][1]; update(); });

    const T = {
      royal: { bg: ['#2a0716', '#6d1430', '#8f1d3b'], ink: '#fff4e2', soft: '#f3dcc8', accent: '#f2cf88', frame: '#e7bf78', flake: 'rgba(255,240,220,.55)' },
      aurora: { bg: ['#05141c', '#0d3441', '#1b5a63'], ink: '#effcff', soft: '#c9eef0', accent: '#7cf2cf', frame: '#9fe8ff', flake: 'rgba(220,250,255,.6)' },
      carta: { bg: ['#fff6e4', '#f6e6c6', '#ead2a6'], ink: '#3a1a10', soft: '#5a3424', accent: '#8f1d3b', frame: '#b5803d', flake: 'rgba(181,128,61,.25)' },
      vila: { bg: ['#06180f', '#123528', '#1f5641'], ink: '#fff8ea', soft: '#e7efe0', accent: '#f3d48e', frame: '#f3e6c4', flake: 'rgba(255,255,255,.65)' },
    };
    function rng(seed) { return () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }; }
    function rr(x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
    function holly(x, y, sc, flip) {
      ctx.save(); ctx.translate(x, y); ctx.scale(flip ? -sc : sc, sc);
      const leaf = (rot) => { ctx.save(); ctx.rotate(rot); ctx.beginPath(); ctx.moveTo(0, 0); ctx.bezierCurveTo(20, -18, 52, -14, 74, 0); ctx.bezierCurveTo(52, 14, 20, 18, 0, 0); ctx.fillStyle = '#1f6b47'; ctx.fill(); ctx.strokeStyle = '#0f3d27'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(4, 0); ctx.lineTo(68, 0); ctx.stroke(); ctx.restore(); };
      leaf(-0.35); leaf(0.55); leaf(1.4);
      [[10, -6], [24, 8], [6, 16]].forEach(([bx, by]) => { const g = ctx.createRadialGradient(bx - 3, by - 3, 1, bx, by, 11); g.addColorStop(0, '#ff8a9c'); g.addColorStop(1, '#b3142f'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(bx, by, 10, 0, 6.283); ctx.fill(); });
      ctx.restore();
    }
    function wrap(text, x, y, maxW, lh, maxLines) {
      const out = [];
      String(text).split(/\n/).forEach((para) => {
        let line = '';
        para.split(/\s+/).forEach((word) => {
          const test = line ? line + ' ' + word : word;
          if (ctx.measureText(test).width > maxW && line) { out.push(line); line = word; } else line = test;
        });
        out.push(line);
      });
      const lines = out.slice(0, maxLines);
      if (out.length > maxLines) lines[maxLines - 1] = lines[maxLines - 1].replace(/\s*\S*$/, '') + '…';
      lines.forEach((l, i) => ctx.fillText(l, x, y + i * lh));
      return lines.length;
    }
    function render() {
      if (!ctx) return;
      const t = T[s.template] || T.royal; const W = canvas.width, H = canvas.height;
      const g = ctx.createLinearGradient(0, 0, W, H); g.addColorStop(0, t.bg[0]); g.addColorStop(0.55, t.bg[1]); g.addColorStop(1, t.bg[2]);
      ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
      const glow = ctx.createRadialGradient(W * 0.78, H * 0.2, 10, W * 0.78, H * 0.2, W * 0.5); glow.addColorStop(0, s.template === 'carta' ? 'rgba(255,255,255,.6)' : 'rgba(255,220,160,.22)'); glow.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = glow; ctx.fillRect(0, 0, W, H);
      if (s.template === 'aurora') {
        for (let k = 0; k < 3; k++) { const a = ctx.createLinearGradient(0, 80 + k * 50, W, 220 + k * 40); a.addColorStop(0, 'rgba(124,242,207,0)'); a.addColorStop(0.5, `rgba(${k ? '150,120,255' : '124,242,207'},.18)`); a.addColorStop(1, 'rgba(124,242,207,0)'); ctx.fillStyle = a; ctx.beginPath(); ctx.moveTo(0, 160 + k * 40); ctx.bezierCurveTo(W * 0.3, 40 + k * 30, W * 0.6, 260, W, 90 + k * 40); ctx.lineTo(W, 200 + k * 40); ctx.bezierCurveTo(W * 0.6, 340, W * 0.3, 120 + k * 30, 0, 260 + k * 40); ctx.fill(); }
      }
      if (s.template === 'vila') {
        ctx.fillStyle = 'rgba(255,255,255,.08)';
        for (let x = 0; x < W; x += 150) { ctx.beginPath(); ctx.moveTo(x, H); ctx.lineTo(x + 75, H - 170 - (x % 3) * 30); ctx.lineTo(x + 150, H); ctx.fill(); }
        ctx.fillStyle = 'rgba(255,255,255,.9)'; ctx.beginPath(); ctx.moveTo(0, H - 40); ctx.bezierCurveTo(W * 0.3, H - 90, W * 0.6, H - 10, W, H - 60); ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.fill();
      }
      const r = rng(7);
      ctx.fillStyle = t.flake;
      for (let k = 0; k < 70; k++) { const x = r() * W, y = r() * H, rad = 1 + r() * 3.2; ctx.beginPath(); ctx.arc(x, y, rad, 0, 6.283); ctx.fill(); }
      // moldura dupla
      ctx.strokeStyle = t.frame; ctx.globalAlpha = 0.9; ctx.lineWidth = 3; rr(34, 34, W - 68, H - 68, 30); ctx.stroke();
      ctx.globalAlpha = 0.45; ctx.lineWidth = 1.5; rr(48, 48, W - 96, H - 96, 22); ctx.stroke(); ctx.globalAlpha = 1;
      holly(70, 70, 1, false); holly(W - 70, H - 70, 1, true);
      // brasão
      if (crest.complete && crest.naturalWidth) { ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.35)'; ctx.shadowBlur = 24; ctx.drawImage(crest, W - 250, 70, 170, 182); ctx.restore(); }
      const pad = 100;
      ctx.textBaseline = 'alphabetic';
      ctx.fillStyle = t.accent; ctx.font = '600 22px "Royal Label", Georgia, serif';
      ctx.fillText('FAMÍLIA ROYAL  ·  CORREIO NATALINO', pad, 128);
      ctx.fillStyle = t.ink; ctx.font = '400 104px "Royal Script", cursive';
      ctx.fillText('Feliz Natal', pad - 6, 232);
      ctx.fillStyle = t.accent; ctx.font = '600 30px "Royal Display", Georgia, serif';
      ctx.fillText(`Para ${s.toName || 'toda a Família Royal'}`, pad, 306);
      ctx.fillStyle = t.soft; ctx.font = '400 29px "Royal Display", Georgia, serif';
      const used = wrap(f.msg.value.trim() || 'Escreva sua mensagem…', pad, 366, W - pad * 2 - 40, 42, 5);
      const sig = f.anon.checked ? 'alguém especial' : (f.sig.value.trim() || 'Família Royal');
      ctx.fillStyle = t.accent; ctx.font = '400 54px "Royal Script", cursive';
      const sy = Math.max(366 + used * 42 + 46, H - 104);
      ctx.fillText(`Com carinho, ${sig}`, pad, Math.min(sy, H - 84));
    }
    function update() {
      s.template = form.template.value; s.mode = form.mode.value;
      f.count.textContent = `${f.msg.value.length}/600`;
      f.toLabel.innerHTML = s.mode === 'dm' ? 'Quem vai receber <small>(obrigatório na DM)</small>' : 'Marcar alguém <small>(opcional no canal)</small>';
      render();
    }
    form.addEventListener('input', (e) => { if (e.target !== f.search) update(); });
    form.addEventListener('change', update);

    function setTarget(id, name) {
      s.toId = id || ''; s.toName = name || '';
      f.search.value = name || ''; f.results.innerHTML = ''; f.search.setAttribute('aria-expanded', 'false');
      f.clear.hidden = !id; f.picker.classList.toggle('has-target', !!id); render();
    }
    f.clear.addEventListener('click', () => { setTarget('', ''); f.search.focus(); });
    let tmr = 0, seq = 0;
    f.search.addEventListener('input', () => {
      s.toId = ''; f.picker.classList.remove('has-target'); f.clear.hidden = true;
      s.toName = f.search.value.trim(); render();
      clearTimeout(tmr);
      const q = f.search.value.trim();
      if (q.length < 2) { f.results.innerHTML = ''; return; }
      tmr = setTimeout(async () => {
        const my = ++seq;
        try {
          if (!state.viewer) throw Object.assign(new Error('Entre com o Discord para procurar quem vai receber.'), { status: 401 });
          const data = await api('/api/cartinhas/membros?q=' + encodeURIComponent(q));
          if (my !== seq) return;
          const list = data.membros || [];
          f.results.innerHTML = list.length ? list.map((m) => `<button type="button" class="result" role="option" data-id="${esc(m.id)}" data-name="${esc(m.nome)}"><img src="${esc(m.avatar)}" alt="" referrerpolicy="no-referrer"/><div><b>${esc(m.nome)}</b><span>@${esc(m.usuario)}</span></div><small>${m.dm ? 'aceita DM' : 'só no canal'}</small></button>`).join('') : '<div class="result"><div><b>Ninguém encontrado</b><span>Tente outro nome.</span></div></div>';
          f.search.setAttribute('aria-expanded', String(!!list.length));
        } catch (err) {
          // sem login: sugere entre os membros já carregados, apenas para a prévia
          const local = [...state.members, ...state.influencers].filter((m) => (m.nome + ' ' + m.usuario).toLowerCase().includes(q.toLowerCase())).slice(0, 5);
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
      canvas.toBlob((b) => { const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = 'cartinha-royal-natal.png'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); }, 'image/png');
      sparkle($('#download-card'));
    });
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      if (!state.viewer) { status('Entre com o Discord para enviar. <a href="/auth/discord" style="color:var(--gold-2);text-decoration:underline">Entrar agora</a>', 'err'); return; }
      if (s.mode === 'dm' && !s.toId) { status('Escolha na lista quem vai receber a cartinha na DM.', 'err'); f.search.focus(); return; }
      if (f.msg.value.trim().length < 2) { status('Escreva a mensagem da cartinha.', 'err'); f.msg.focus(); return; }
      render(); f.send.disabled = true; status('Lacrando o envelope…');
      try {
        const imagem = canvas.toDataURL('image/png');
        const payload = { modo: s.mode, imagem, mensagem: f.msg.value.trim(), assinatura: f.sig.value.trim(), anonima: f.anon.checked };
        if (s.toId) payload.para = s.toId;
        const data = await api('/api/cartinhas/enviar', { method: 'POST', body: payload, timeout: 30000 });
        const env = $('.envelope'); env.classList.add('is-sending');
        setTimeout(() => env.classList.remove('is-sending'), 1300);
        sparkle(f.send, 22); bell();
        status(`Cartinha enviada${data.para ? ` para <b>${esc(data.para)}</b>` : ''}! 🎄`, 'ok');
        loadMyCards();
      } catch (err) { status(esc(err.message), 'err'); }
      finally { f.send.disabled = false; }
    });

    async function loadCardConfig() {
      try {
        const c = await api('/api/cartinhas/config'); s.cfg = c;
        if (c.bloqueado) { status('Seu envio de cartinhas está pausado pela equipe.', 'err'); f.send.disabled = true; return; }
        status(c.canal ? `Canal: <b>#${esc(c.canal_nome)}</b> · você ainda pode enviar ${c.restantes_hora} nesta hora.` : 'O canal de cartinhas ainda não foi configurado. A DM continua disponível.');
      } catch (err) {
        if (state.viewer) status(esc(err.message), 'err');
      }
    }
    async function loadMyCards() {
      try {
        const d = await api('/api/cartinhas/minhas'); const list = d.cartinhas || [];
        $('#my-cards').hidden = !list.length;
        $('#my-cards-list').innerHTML = list.map((c) => `<li><span>${c.modo === 'dm' ? '✉️ DM' : '📮 Canal'} ${c.para ? `para <b>${esc(c.para)}</b>` : ''}${c.anonima ? ' · anônima' : ''}</span><span>${c.status === 'ok' ? ago(c.quando) : 'falhou'}</span></li>`).join('');
      } catch { /* sem login */ }
    }
    document.fonts?.ready.then(() => Promise.all(['104px "Royal Script"', '30px "Royal Display"', '22px "Royal Label"'].map((x) => document.fonts.load(x))).then(render));
    update();
    return { setTarget, loadCardConfig, loadMyCards, setSignature: (v) => { if (!f.sig.value) { f.sig.value = v; render(); } } };
  })();

  /* ------------------------------------------------------------ agenda */
  async function loadEvents() {
    const box = $('#events-list');
    try {
      const d = await api('/api/kingdom/events');
      const joined = new Set(d.joined || []); const now = Date.now();
      const evs = (d.events || []).slice().sort((a, b) => {
        const pa = new Date(a.starts_at) < now, pb = new Date(b.starts_at) < now;
        return pa !== pb ? (pa ? 1 : -1) : (pa ? new Date(b.starts_at) - new Date(a.starts_at) : new Date(a.starts_at) - new Date(b.starts_at));
      }).slice(0, 6);
      if (!evs.length) throw new Error('vazio');
      box.innerHTML = evs.map((ev) => {
        const dt = new Date(ev.starts_at); const past = dt < now;
        const day = dt.toLocaleDateString('pt-BR', { ...tz, day: '2-digit' }); const mon = MONTHS[Number(dt.toLocaleDateString('en', { ...tz, month: 'numeric' })) - 1];
        const hour = dt.toLocaleTimeString('pt-BR', { ...tz, hour: '2-digit', minute: '2-digit' });
        const faces = (ev.attendee_list || []).slice(0, 6).map((p) => `<img src="${esc(p.avatar)}" alt="${esc(p.nome)}" title="${esc(p.nome)}" loading="lazy" referrerpolicy="no-referrer"/>`).join('');
        const on = joined.has(ev.id);
        return `<article class="event${past ? ' is-past' : ''}" data-reveal>
          <div class="event__date"><b>${day}</b><span>${mon}</span><small>${hour}</small></div>
          <div><h3>${esc(ev.title)}</h3><p>${esc(ev.description || '')}</p>
            <div class="event__foot"><div class="faces">${faces}<span>${ev.attendees || 0} ${ev.attendees === 1 ? 'confirmado' : 'confirmados'}</span></div>
            ${past ? '<span class="chip">Encerrado</span>' : `<button class="btn ${on ? 'btn--ghost' : 'btn--gold'} btn--sm" data-rsvp="${ev.id}" data-on="${on ? 1 : 0}"><svg><use href="#i-${on ? 'check' : 'calendar'}"/></svg><span>${on ? 'Presença confirmada' : 'Vou participar'}</span></button>`}</div>
          </div></article>`;
      }).join('');
    } catch {
      box.innerHTML = `<article class="event" data-reveal><div class="event__date"><b>25</b><span>dez</span><small>00:00</small></div><div><h3>Ceia de Natal da Família</h3><p>A agenda oficial aparece aqui assim que a equipe publicar os próximos eventos. Enquanto isso, fique de olho no Discord.</p><div class="event__foot"><span class="chip">Em breve</span><a class="btn btn--ghost btn--sm" href="${INVITE}" target="_blank" rel="noopener"><svg><use href="#i-discord"/></svg><span>Avisos no Discord</span></a></div></div></article>`;
    }
    reveal(box);
  }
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
      ul.innerHTML = posts.length ? posts.map((p) => `<li><b>${esc(p.title)}</b><p>${esc(p.body)}</p><time datetime="${esc(p.created_at)}">${ago(p.created_at)}</time></li>`).join('') : '<li class="muted">Nenhum aviso no mural agora.</li>';
    } catch { ul.innerHTML = '<li class="muted">O mural aparece quando o portal estiver conectado.</li>'; }
  }
  async function loadBirthdays() {
    const ul = $('#bdays-list');
    try {
      const d = await api('/api/kingdom/birthdays'); const list = d.birthdays || [];
      const today = new Date().toLocaleDateString('pt-BR', { ...tz, day: '2-digit' });
      ul.innerHTML = list.length ? list.map((b) => `<li class="${b.day === today ? 'today' : ''}"><b>${esc(b.name || 'Integrante')}${b.day === today ? ' 🎂' : ''}</b><span>${esc(b.day)}/${esc(new Date().toLocaleDateString('pt-BR', { ...tz, month: '2-digit' }))}</span></li>`).join('') : '<li class="muted">Ninguém marcou aniversário neste mês. Coloque o seu no perfil!</li>';
    } catch { ul.innerHTML = '<li class="muted">Adicione seu aniversário em “Meu perfil”.</li>'; }
  }

  /* --------------------------------------------------------- royal tv */
  function embedUrl(url) {
    try {
      const u = new URL(url); if (u.protocol !== 'https:') return null;
      const host = u.hostname.replace(/^www\.|^m\./, '');
      if (host === 'youtu.be') return `https://www.youtube-nocookie.com/embed/${encodeURIComponent(u.pathname.slice(1))}?autoplay=1&rel=0`;
      if (host === 'youtube.com') {
        const id = u.searchParams.get('v') || (u.pathname.match(/^\/(?:shorts|embed|live)\/([\w-]+)/) || [])[1];
        return id ? `https://www.youtube-nocookie.com/embed/${encodeURIComponent(id)}?autoplay=1&rel=0` : null;
      }
      if (host === 'twitch.tv') {
        const parent = location.hostname;
        const vid = (u.pathname.match(/^\/videos\/(\d+)/) || [])[1];
        if (vid) return `https://player.twitch.tv/?video=${vid}&parent=${parent}`;
        const ch = u.pathname.split('/').filter(Boolean)[0];
        return ch ? `https://player.twitch.tv/?channel=${encodeURIComponent(ch)}&parent=${parent}` : null;
      }
    } catch { /* link inválido */ }
    return null;
  }
  function renderTV(videos) {
    const list = $('#tv-list'); const player = $('#tv-player');
    const vids = (videos || []).filter((v) => v && v.url && embedUrl(v.url));
    if (!vids.length) {
      list.innerHTML = ['Recap: a montagem da árvore', 'Bastidores das gravações', 'Melhores momentos das Lucky'].map((t) => `<li class="soon">🎬 ${esc(t)} <small>· em breve</small></li>`).join('');
      return;
    }
    $('#tv-empty-text').textContent = 'Escolha um vídeo da lista para assistir.';
    list.innerHTML = vids.map((v, i) => `<li><button type="button" data-v="${i}"><b>${esc(v.titulo || 'Vídeo da Família')}</b><svg><use href="#i-play"/></svg></button></li>`).join('');
    list.addEventListener('click', (e) => {
      const b = e.target.closest('[data-v]'); if (!b) return;
      $$('button', list).forEach((x) => x.classList.toggle('is-on', x === b));
      player.querySelector('iframe')?.remove();
      const fr = document.createElement('iframe');
      fr.src = embedUrl(vids[+b.dataset.v].url); fr.title = vids[+b.dataset.v].titulo || 'Royal TV';
      fr.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen'; fr.allowFullscreen = true; fr.referrerPolicy = 'strict-origin-when-cross-origin';
      player.append(fr); $('.tv__empty', player).hidden = true;
    });
  }

  /* ----------------------------------------------------------- galeria */
  const GALLERY = [
    ['retrato-oficial', 'Retrato oficial', 'A Família reunida na lareira'],
    ['banner-2026', 'Família Royal · Natal 2026', 'Banner da temporada'],
    ['lucky-painel', 'Lucky Block', 'Painel de abertura'],
    ['g-meta', 'Meta comunitária', 'Todo mundo junto'],
    ['lucky-premio', 'Recompensa encontrada', 'Lucky Blocks'],
    ['g-convites', 'Convites', 'Honra · União · Lealdade'],
    ['g-avaliacoes', 'Avaliações', 'Sua opinião faz a Família'],
    ['g-atendimento', 'Central de atendimento', 'A equipe está aqui'],
    ['g-protocolos', 'Protocolos', 'As regras da casa'],
    ['g-arvore', 'Árvore de Natal', 'Noite na Família Royal'],
    ['g-membros', 'Membros oficiais', 'Salão principal'],
    ['g-natal', 'Especial de Natal', 'O castelo iluminado'],
    ['g-bastidores', 'Bastidores', 'Preparando a temporada'],
    ['g-notificacoes', 'Notificações', 'Fique por dentro'],
  ];
  (function gallery() {
    const box = $('#gallery'); const lb = $('#lightbox'); const img = $('#lb-img'); const cap = $('#lb-cap');
    box.innerHTML = GALLERY.map(([f, t, s], i) => `<button type="button" class="gitem" data-reveal data-i="${i}"><img src="${IMG + f}.webp" alt="${esc(t)}" loading="lazy" decoding="async"/><figcaption><b>${esc(t)}</b><span>${esc(s)}</span></figcaption></button>`).join('');
    reveal(box);
    let cur = 0;
    const show = (i) => { cur = (i + GALLERY.length) % GALLERY.length; const [f, t, s] = GALLERY[cur]; img.src = IMG + f + '.webp'; img.alt = t; cap.textContent = `${t} · ${s}`; img.style.animation = 'none'; void img.offsetWidth; img.style.animation = ''; };
    box.addEventListener('click', (e) => { const b = e.target.closest('.gitem'); if (!b) return; show(+b.dataset.i); lb.showModal(); });
    lb.addEventListener('click', (e) => { if (e.target === lb || e.target.closest('[data-close]')) lb.close(); const st = e.target.closest('[data-step]'); if (st) show(cur + Number(st.dataset.step)); });
    lb.addEventListener('keydown', (e) => { if (e.key === 'ArrowRight') show(cur + 1); if (e.key === 'ArrowLeft') show(cur - 1); });
    let sx = 0; lb.addEventListener('touchstart', (e) => { sx = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', (e) => { const dx = e.changedTouches[0].clientX - sx; if (Math.abs(dx) > 50) show(cur + (dx < 0 ? 1 : -1)); });
  })();

  /* ------------------------------------------------------------ equipe */
  const STAFF_FALLBACK = [
    { nome: 'Manager', descricao: 'Direção e organização geral', pessoas: [] },
    { nome: 'Administrador', descricao: 'Gestão e administração', pessoas: [] },
    { nome: 'Coordenador', descricao: 'Coordenação das equipes', pessoas: [] },
    { nome: 'Supervisor', descricao: 'Acompanhamento operacional', pessoas: [] },
    { nome: 'Moderador', descricao: 'Segurança e convivência', pessoas: [] },
    { nome: 'Estagiário', descricao: 'Formação e apoio à equipe', pessoas: [] },
  ];
  const ROLE_ICON = { Manager: 'manager', Administrador: 'administrador', Coordenador: 'coordenador', Supervisor: 'supervisor', Moderador: 'moderador', 'Estagiário': 'estagiario' };
  function people(list) {
    if (!list || !list.length) return '<span class="person none">Vaga aberta</span>';
    return list.map((p) => `<button type="button" class="person" data-id="${esc(p.id)}">${avatar(p)}${esc(p.nome)}</button>`).join('');
  }
  function renderStaff(staff, apoio) {
    const groups = staff && staff.length ? staff : STAFF_FALLBACK;
    $('#staff-list').innerHTML = groups.map((g) => `<li class="rung" data-reveal><img src="${IMG}role-${ROLE_ICON[g.nome] || 'manager'}.webp" alt="" loading="lazy"/><div><h3>${esc(g.nome)}</h3><p>${esc(g.descricao)}</p></div><div class="people">${staff ? people(g.pessoas) : '<span class="person none">Sincronizando…</span>'}</div></li>`).join('');
    $('#support-list').innerHTML = (apoio || []).map((g) => `<div class="card" data-reveal><h3>${esc(g.simbolo || '✦')} ${esc(g.nome)}</h3><p>${esc(g.descricao)}</p><div class="people">${people(g.pessoas)}</div></div>`).join('');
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
    return `<div class="pcard" style="--accent:${accent}">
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
      acc.classList.remove('is-user'); acc.href = '/auth/discord'; acc.innerHTML = '<svg class="account__ic"><use href="#i-discord"/></svg><span class="account__label">Entrar</span>';
      return;
    }
    const p = me.perfil || {};
    const name = p.display_name || me.nome;
    acc.classList.add('is-user'); acc.href = '#meu-perfil';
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
      state.members = d.membros || []; state.influencers = d.influencers || [];
      [...state.members, ...state.influencers, ...(d.staff || []).flatMap((g) => g.pessoas || []), ...(d.apoio || []).flatMap((g) => g.pessoas || [])].forEach((m) => { if (!state.byId.has(m.id)) state.byId.set(m.id, m); else if (m.perfil) state.byId.get(m.id).perfil = m.perfil; });
      const staffIds = new Set((d.staff || []).flatMap((g) => (g.pessoas || []).map((p) => p.id)));
      countTo($('#stat-members'), state.members.length); countTo($('#stat-staff'), staffIds.size);
      $('#n-oficiais').textContent = state.members.length || ''; $('#n-influencers').textContent = state.influencers.length || '';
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
    if (!state.members.length) state.members = (c.integrantes || []).map((m) => ({ nome: m.nome, descricao: m.descricao }));
    $('#stat-members').textContent = state.members.length ? String(state.members.length) : '—';
    $('#stat-staff').textContent = '—';
  }

  // permalinks de perfil (/membro/slug) e endereços antigos
  const ALIASES = { personagens: 'membros', talentos: 'membros', 'amigo-secreto': 'cartoes', advento: 'eventos', arvore: 'inicio', jogos: 'inicio', comunidade: 'membros', familia: 'membros', 'vila-de-natal': 'eventos' };
  function handleHash() {
    const h = location.hash.slice(1);
    if (ALIASES[h]) { const t = document.getElementById(ALIASES[h]); if (t) { history.replaceState(null, '', '#' + ALIASES[h]); t.scrollIntoView(); } }
  }
  addEventListener('hashchange', handleHash);

  (async function boot() {
    loadContent().then((c) => renderTV(c.videos));
    api('/api/royal/oauth-status').then((s) => { state.oauthReady = !!s.ready; if (!s.ready) $('#oauth-note').textContent = 'O login pelo Discord está em manutenção. Volte daqui a pouco.'; }).catch(() => {});
    await Promise.allSettled([loadMe().then(renderMe), loadRoyal()]);
    if (state.viewer) { card.loadCardConfig(); card.loadMyCards(); loadRecados(); }
    loadLucky(); loadEvents(); loadPosts(); loadBirthdays();
    const slug = (location.pathname.match(/^\/membro\/([\w-]{1,64})\/?$/) || [])[1];
    if (slug) openProfile(slug);
    handleHash();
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

  /* ------------------------------------------------- sininhos (opcional) */
  let audio = null; let soundOn = store.get('sound', false);
  function bell(notes = [1568, 2093]) {
    if (!soundOn) return;
    try {
      audio = audio || new (window.AudioContext || window.webkitAudioContext)();
      const t = audio.currentTime;
      notes.forEach((f, i) => {
        [1, 2.76, 5.4].forEach((h, k) => {
          const o = audio.createOscillator(); const g = audio.createGain();
          o.type = 'sine'; o.frequency.value = f * h;
          g.gain.setValueAtTime(0.0001, t + i * 0.09); g.gain.exponentialRampToValueAtTime(0.06 / (k + 1), t + i * 0.09 + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + i * 0.09 + 1.1 / (k + 1));
          o.connect(g).connect(audio.destination); o.start(t + i * 0.09); o.stop(t + i * 0.09 + 1.2);
        });
      });
    } catch { /* áudio indisponível */ }
  }
  function syncSound() { const b = $('#sound-toggle'); b.setAttribute('aria-pressed', String(soundOn)); b.setAttribute('aria-label', soundOn ? 'Desligar sininhos' : 'Ligar sininhos de Natal'); b.innerHTML = `<svg><use href="#i-${soundOn ? 'sound' : 'mute'}"/></svg>`; }
  $('#sound-toggle')?.addEventListener('click', () => { soundOn = !soundOn; store.set('sound', soundOn); syncSound(); if (soundOn) bell([1319, 1319, 1319]); });
  syncSound();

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
