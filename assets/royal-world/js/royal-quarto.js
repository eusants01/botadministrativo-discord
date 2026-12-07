/* ==========================================================================
   ROYAL CHRISTMAS WORLD 2026 · Meu quarto Royal
   - Quarto isométrico 6×6 desenhado em SVG; móveis são sprites renderizados
     no Blender (blender/scripts/quarto_itens.py) com a mesma projeção 2:1.
   - Editor com mouse, toque e teclado; o servidor valida tudo de novo.
   - Visitas por ?quarto=<id>#quarto e botão “Visitar quarto” nos perfis.
   ========================================================================== */
(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const svg = $('#rwq-svg');
  if (!svg) return;

  async function api(path, { method = 'GET', body } = {}) {
    const res = await fetch(path, { method, credentials: 'same-origin', headers: body ? { 'Content-Type': 'application/json' } : undefined, body: body ? JSON.stringify(body) : undefined });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) { const e = new Error(typeof data.detail === 'string' ? data.detail : 'Não foi possível concluir agora.'); e.status = res.status; throw e; }
    return data;
  }

  /* --------------------------------------------------------- projeção */
  const DIR = '/assets/royal-world/quarto/';
  const V = '2026.12.20'; // muda quando os sprites do Blender são refeitos (cache imutável)
  const HX = 48, HY = 24, WALL = 150; // meio ladrilho 48×24 px; parede ≈ 2,5 m
  let G = 6;
  const P = (x, y, z = 0) => [(x + y) * HX, (x - y) * HY - z];
  const pts = (...a) => a.map((p) => p.map((n) => Math.round(n * 10) / 10).join(',')).join(' ');

  const PAREDE = { creme: ['#efdfc2', '#dcc7a1', '#b99d73'], vinho: ['#7c2434', '#62192a', '#3e0e19'], pinheiro: ['#2f5e48', '#214837', '#13301f'], noite: ['#2a3562', '#1d2649', '#10162e'] };
  const PISO = {
    madeira: (x, y) => ['#b07841', '#a06a37', '#b88148'][(y * 2 + (x % 3)) % 3],
    xadrez: (x, y) => ((x + y) % 2 ? '#efe3cb' : '#7d2334'),
    neve: (x, y) => ((x + y) % 2 ? '#eef4fa' : '#dde7f1'),
  };
  const CEU = { dia: ['#bfe3ff', '#e9f6ff'], aconchego: ['#3c2b5c', '#a2557a'], noite: ['#070c26', '#1b2a5c'] };
  const DEMO = { parede: 'vinho', piso: 'madeira', luz: 'aconchego', itens: [
    { id: 'tapete', x: 2, y: 2 }, { id: 'lareira', x: 1, y: 5 }, { id: 'cama', x: 0, y: 2 }, { id: 'arvore', x: 4, y: 5 },
    { id: 'poltrona', x: 3, y: 3 }, { id: 'presentes', x: 5, y: 4 }, { id: 'abajur', x: 0, y: 4 }, { id: 'boneco', x: 5, y: 0 }] };

  /* ------------------------------------------------------------ estado */
  const S = {
    mode: 'guest', me: null, uid: null, spr: null, cat: {}, opcoes: null,
    q: structuredClone(DEMO), edit: null, saved: null, pending: null, sel: -1, cursor: { x: 0, y: 0 }, hover: null, max: 20, loadedFor: undefined,
  };
  const el = {
    layout: $('#quarto .rwq__layout'), panel: $('#rwq-panel'), guest: $('#rwq-guest'), owner: $('#rwq-owner'), back: $('#rwq-back'),
    items: $('#rwq-items'), count: $('#rwq-count'), sel: $('#rwq-sel'), selName: $('#rwq-sel-name'), status: $('#rwq-status'), live: $('#rwq-live'),
    parede: $('#rwq-parede'), piso: $('#rwq-piso'), luz: $('#rwq-luz'), vis: $('#rwq-vis'), save: $('#rwq-save'), reset: $('#rwq-reset'), share: $('#rwq-share'),
  };
  const say = (t) => { el.live.textContent = ''; requestAnimationFrame(() => { el.live.textContent = t; }); };
  const status = (t, kind = '') => { el.status.textContent = t; el.status.className = 'status' + (kind ? ' ' + kind : ''); };
  const info = (id) => S.cat[id] || { id, nome: id, w: 1, h: 1, limite: 1, chao: id === 'tapete', disponivel: true };
  const dims = (id) => { const c = S.cat[id]; if (c) return [c.w, c.h]; return ({ cama: [2, 1], sofa: [2, 1], lareira: [2, 1], tapete: [2, 2] })[id] || [1, 1]; };
  const isFloor = (id) => id === 'tapete';
  const dirty = () => S.saved && JSON.stringify(S.q) !== JSON.stringify(S.saved);

  function cells(it) { const [w, h] = dims(it.id); const out = []; for (let i = 0; i < w; i++) for (let j = 0; j < h; j++) out.push(`${it.x + i},${it.y + j}`); return out; }
  function itemAt(x, y) {
    let found = -1;
    S.q.itens.forEach((it, i) => { if (cells(it).includes(`${x},${y}`) && (found < 0 || isFloor(S.q.itens[found].id))) found = i; });
    return found;
  }
  /** Mesmo conjunto de regras do servidor (o servidor valida de novo ao salvar). */
  function check(id, x, y, ignore = -1) {
    const [w, h] = dims(id); const c = info(id);
    if (x < 0 || y < 0 || x + w > G || y + h > G) return 'Fora do quarto.';
    if (!c.disponivel) return `${c.nome} ainda não está liberado.`;
    const others = S.q.itens.filter((_, i) => i !== ignore);
    if (others.filter((o) => o.id === id).length >= c.limite) return `Limite de ${c.nome}: ${c.limite}.`;
    if (others.length >= S.max) return `O quarto comporta no máximo ${S.max} itens.`;
    const mine = new Set(cells({ id, x, y }));
    if (others.some((o) => isFloor(o.id) === isFloor(id) && cells(o).some((k) => mine.has(k)))) return 'Já tem um item aí.';
    return '';
  }

  /* ----------------------------------------------------------- desenho */
  function sprite(it, cls = 'rwq-item', extra = '') {
    const s = S.spr?.[it.id]; if (!s) return '';
    const [w, h] = dims(it.id); const [cx, cy] = P(it.x + w / 2, it.y + h / 2);
    return `<image class="${cls}" ${extra} href="${DIR}${esc(it.id)}.webp?v=${V}" x="${cx - s.ax}" y="${cy - s.ay}" width="${s.w}" height="${s.h}" />`;
  }
  function footprint(id, x, y, ok) {
    const [w, h] = dims(id);
    return `<polygon class="rwq-foot ${ok ? 'ok' : 'bad'}" points="${pts(P(x, y), P(x + w, y), P(x + w, y + h), P(x, y + h))}"/>`;
  }
  function drawRoom() {
    const q = S.q; const [wl, wr, wb] = PAREDE[q.parede] || PAREDE.creme; const piso = PISO[q.piso] || PISO.madeira;
    const sky = CEU[q.luz] || CEU.aconchego;
    const L = (t, z) => P(0, t, z); // ponto na parede esquerda (x = 0)
    const R = (t, z) => P(t, G, z); // ponto na parede direita (y = G)
    let s = `<defs>
      <linearGradient id="rwq-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${sky[0]}"/><stop offset="1" stop-color="${sky[1]}"/></linearGradient>
      <clipPath id="rwq-win"><polygon points="${pts(L(1.7, 118), L(3.6, 118), L(3.6, 46), L(1.7, 46))}"/></clipPath>
      <radialGradient id="rwq-warm" cx="50%" cy="62%" r="60%"><stop offset="0" stop-color="#ffb35c" stop-opacity=".22"/><stop offset="1" stop-color="#ff7a1a" stop-opacity="0"/></radialGradient>
    </defs>`;
    // paredes
    s += `<polygon fill="${wl}" points="${pts(L(0, 0), L(G, 0), L(G, WALL), L(0, WALL))}"/>`;
    s += `<polygon fill="${wr}" points="${pts(R(0, 0), R(G, 0), R(G, WALL), R(0, WALL))}"/>`;
    s += `<polyline fill="none" stroke="${wb}" stroke-width="6" points="${pts(L(0, 3), L(G, 3), R(G, 3))}"/>`;
    s += `<polyline fill="none" stroke="rgba(255,255,255,.18)" stroke-width="2" points="${pts(L(0, WALL), L(G, WALL), R(G, WALL))}"/>`;
    // janela com neve na parede esquerda
    s += `<g aria-hidden="true"><polygon fill="url(#rwq-sky)" points="${pts(L(1.7, 118), L(3.6, 118), L(3.6, 46), L(1.7, 46))}"/>`;
    s += '<g clip-path="url(#rwq-win)" class="rwq-snow">';
    for (let i = 0; i < 14; i++) { const [x, y] = L(1.75 + (i * 0.137) % 1.85, 120 - (i * 23) % 70); s += `<circle cx="${x}" cy="${y}" r="${1 + (i % 3) * 0.6}" style="animation-duration:${4 + (i % 5)}s;animation-delay:-${i * 0.7}s"/>`; }
    s += `</g><polygon fill="none" stroke="#f4e6c8" stroke-width="5" points="${pts(L(1.7, 118), L(3.6, 118), L(3.6, 46), L(1.7, 46))}"/>`;
    s += `<polyline fill="none" stroke="#f4e6c8" stroke-width="3" points="${pts(L(2.65, 118), L(2.65, 46))}"/><polyline fill="none" stroke="#f4e6c8" stroke-width="3" points="${pts(L(1.7, 82), L(3.6, 82))}"/></g>`;
    // guirlanda e varal de luzes na parede direita
    const [gx, gy] = R(3, 96);
    // guirlanda no plano da parede direita: (u, v) → (u, v + u/2)
    s += `<g aria-hidden="true"><g transform="translate(${gx} ${gy}) matrix(1 .5 0 1 0 0)"><circle r="21" fill="none" stroke="#2f7a4c" stroke-width="10"/>`;
    s += '<circle r="21" fill="none" stroke="#4f9a63" stroke-width="3" stroke-dasharray="3 7"/><path d="M-9 19 0 13 9 19 0 24z" fill="#c8323c"/>';
    for (let k = 0; k < 6; k++) s += `<circle class="rwq-bulb" cx="${Math.cos(k * 1.05) * 21}" cy="${Math.sin(k * 1.05) * 21}" r="2.6" fill="#ffd76a"/>`;
    s += '</g>';
    for (let i = 0; i <= 12; i++) { const t = i / 2; const [bx, by] = R(t, 134 - Math.sin(i * Math.PI / 2) * 6); s += `<circle class="rwq-bulb" cx="${bx}" cy="${by}" r="3.4" fill="${['#ffd76a', '#ff6b6b', '#8ee3a8', '#9cc8ff'][i % 4]}"/>`; }
    s += '</g>';
    // chão
    s += '<g class="rwq-floor">';
    for (let x = 0; x < G; x++) for (let y = 0; y < G; y++) {
      s += `<polygon class="rwq-tile" data-x="${x}" data-y="${y}" fill="${piso(x, y)}" points="${pts(P(x, y), P(x + 1, y), P(x + 1, y + 1), P(x, y + 1))}"/>`;
    }
    s += '</g><g id="rwq-items"></g><g id="rwq-fx"></g>';
    // luz ambiente
    if (q.luz === 'noite') s += `<polygon pointer-events="none" fill="#0a1238" opacity=".26" points="${pts(L(0, 0), L(0, WALL), L(G, WALL), R(G, WALL), R(G, 0), P(G, 0))}"/>`;
    if (q.luz === 'aconchego') s += `<polygon class="rwq-glow" pointer-events="none" fill="url(#rwq-warm)" points="${pts(L(0, 0), L(0, WALL), L(G, WALL), R(G, WALL), R(G, 0), P(G, 0))}"/>`;
    svg.innerHTML = s;
    drawItems();
  }
  function drawItems() {
    const g = $('#rwq-items', svg); if (!g) return;
    const order = S.q.itens.map((it, i) => ({ it, i })).sort((a, b) => {
      const fa = isFloor(a.it.id), fb = isFloor(b.it.id); if (fa !== fb) return fa ? -1 : 1;
      const [aw, ah] = dims(a.it.id), [bw, bh] = dims(b.it.id);
      return (a.it.x + aw / 2 - a.it.y - ah / 2) - (b.it.x + bw / 2 - b.it.y - bh / 2) || a.i - b.i;
    });
    g.innerHTML = order.map(({ it, i }) => sprite(it, 'rwq-item' + (i === S.sel ? ' is-sel' : ''), `data-i="${i}"`).replace('/>', `><title>${esc(info(it.id).nome)}</title></image>`)).join('');
    drawFx();
    paintPanel();
  }
  function drawFx() {
    const g = $('#rwq-fx', svg); if (!g) return;
    if (S.mode !== 'edit') { g.innerHTML = ''; return; }
    const at = S.hover || S.cursor; let s = '';
    svg.classList.toggle('is-placing', !!S.pending);
    if (S.pending) {
      const ok = !check(S.pending.id, at.x, at.y, -1);
      s += footprint(S.pending.id, at.x, at.y, ok) + sprite({ id: S.pending.id, x: at.x, y: at.y }, 'rwq-ghost');
    }
    if (document.activeElement === svg || !S.hover) {
      const { x, y } = S.cursor;
      s += `<polygon class="rwq-cursor" points="${pts(P(x, y), P(x + 1, y), P(x + 1, y + 1), P(x, y + 1))}"/>`;
    }
    g.innerHTML = s;
  }

  /* ------------------------------------------------------------ painel */
  function paintPanel() {
    if (S.mode !== 'edit') return;
    const n = S.q.itens.length;
    el.count.textContent = `(${n}/${S.max})`;
    el.items.innerHTML = Object.values(S.cat).map((c) => {
      const usados = S.q.itens.filter((o) => o.id === c.id).length;
      const cheio = usados >= c.limite || n >= S.max;
      const locked = !c.disponivel;
      const hint = locked ? (c.como || 'Ainda não liberado.') : cheio ? `Limite: ${c.limite}` : `${usados}/${c.limite}`;
      return `<li><button type="button" class="rwq__pick" data-pick="${esc(c.id)}" aria-pressed="${S.pending?.id === c.id}" ${locked || cheio ? 'aria-disabled="true"' : ''} title="${esc(locked ? c.como || '' : c.nome)}">
        <img src="${DIR}${esc(c.id)}.webp?v=${V}" alt="" loading="lazy"/><span>${esc(c.nome)}</span><small>${esc(hint)}</small></button></li>`;
    }).join('');
    const sel = S.q.itens[S.sel];
    el.sel.hidden = !sel; if (sel) el.selName.textContent = info(sel.id).nome;
    el.reset.disabled = !dirty();
  }
  function fillSelect(node, opts, val) { node.innerHTML = Object.entries(opts).map(([k, v]) => `<option value="${esc(k)}" ${k === val ? 'selected' : ''}>${esc(v)}</option>`).join(''); }

  /* ------------------------------------------------------------- ações */
  function pick(id) {
    const c = info(id);
    if (!c.disponivel) { status(c.como || 'Esse item ainda não está liberado.', 'err'); return; }
    if (S.pending?.id === id && !S.pending.from) { cancel(); return; }
    cancel(true);
    S.pending = { id }; S.sel = -1;
    say(`${c.nome} escolhido. Escolha um lugar no chão.`);
    drawItems();
  }
  function place(x, y) {
    if (!S.pending) return;
    const err = check(S.pending.id, x, y);
    if (err) { status(err, 'err'); say(err); return; }
    S.q.itens.push({ id: S.pending.id, x, y });
    S.sel = S.q.itens.length - 1;
    say(`${info(S.pending.id).nome} colocado.`); status('');
    S.pending = null; drawItems();
  }
  function lift(i) {
    const it = S.q.itens[i]; if (!it) return;
    S.q.itens.splice(i, 1); S.pending = { id: it.id, from: it }; S.sel = -1;
    S.cursor = { x: it.x, y: it.y };
    say(`Movendo ${info(it.id).nome}. Escolha o novo lugar.`); drawItems();
  }
  function remove(i) {
    const it = S.q.itens[i]; if (!it) return;
    S.q.itens.splice(i, 1); S.sel = -1; say(`${info(it.id).nome} removido.`); drawItems();
  }
  function cancel(silent) {
    if (S.pending?.from) S.q.itens.push(S.pending.from);
    const had = !!S.pending; S.pending = null;
    if (had && !silent) say('Cancelado.');
    drawItems();
  }

  svg.addEventListener('pointermove', (e) => {
    if (S.mode !== 'edit') return;
    const t = e.target.closest('.rwq-tile');
    const h = t ? { x: +t.dataset.x, y: +t.dataset.y } : null;
    if (JSON.stringify(h) !== JSON.stringify(S.hover)) { S.hover = h; drawFx(); }
  });
  svg.addEventListener('pointerleave', () => { S.hover = null; drawFx(); });
  svg.addEventListener('click', (e) => {
    if (S.mode !== 'edit') return;
    const t = e.target.closest('.rwq-tile'); const im = e.target.closest('.rwq-item');
    if (S.pending) {
      const at = t ? { x: +t.dataset.x, y: +t.dataset.y } : S.hover; if (at) { S.cursor = at; place(at.x, at.y); }
      return;
    }
    if (im) { const i = +im.dataset.i; if (i === S.sel) lift(i); else { S.sel = i; say(`${info(S.q.itens[i].id).nome} selecionado. Clique de novo para mover.`); drawItems(); } return; }
    if (t) { S.cursor = { x: +t.dataset.x, y: +t.dataset.y }; S.sel = -1; drawItems(); }
  });
  svg.addEventListener('focus', drawFx);
  svg.addEventListener('blur', drawFx);
  svg.addEventListener('keydown', (e) => {
    if (S.mode !== 'edit') return;
    const mv = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[e.key];
    if (mv) {
      e.preventDefault(); S.hover = null;
      S.cursor = { x: Math.max(0, Math.min(G - 1, S.cursor.x + mv[0])), y: Math.max(0, Math.min(G - 1, S.cursor.y + mv[1])) };
      const i = itemAt(S.cursor.x, S.cursor.y);
      say(`Linha ${S.cursor.x + 1}, coluna ${S.cursor.y + 1}${i >= 0 && !S.pending ? ': ' + info(S.q.itens[i].id).nome : ''}`);
      drawFx(); return;
    }
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      if (S.pending) { place(S.cursor.x, S.cursor.y); return; }
      const i = itemAt(S.cursor.x, S.cursor.y);
      if (i >= 0) { if (i === S.sel) lift(i); else { S.sel = i; say(`${info(S.q.itens[i].id).nome} selecionado. Enter de novo para mover, Delete para remover.`); drawItems(); } }
      return;
    }
    if (e.key === 'Delete' || e.key === 'Backspace') { e.preventDefault(); const i = S.sel >= 0 ? S.sel : itemAt(S.cursor.x, S.cursor.y); if (i >= 0) remove(i); return; }
    if (e.key === 'Escape') { if (S.pending) cancel(); else { S.sel = -1; drawItems(); } }
  });
  el.items.addEventListener('click', (e) => {
    const b = e.target.closest('[data-pick]'); if (!b) return;
    if (b.getAttribute('aria-disabled') === 'true') { const c = info(b.dataset.pick); status(!c.disponivel ? (c.como || 'Ainda não liberado.') : `Limite de ${c.nome} atingido.`, 'err'); return; }
    pick(b.dataset.pick); svg.focus({ preventScroll: true });
  });
  $('#rwq-move').addEventListener('click', () => { lift(S.sel); svg.focus({ preventScroll: true }); });
  $('#rwq-remove').addEventListener('click', () => remove(S.sel));
  for (const [k, node] of [['parede', el.parede], ['piso', el.piso], ['luz', el.luz], ['visibilidade', el.vis]]) {
    node.addEventListener('change', () => { S.q[k] = node.value; if (k !== 'visibilidade') drawRoom(); else paintPanel(); });
  }
  el.reset.addEventListener('click', () => { if (!S.saved) return; S.pending = null; S.sel = -1; S.q = S.edit = structuredClone(S.saved); syncSelects(); drawRoom(); status('Mudanças desfeitas.'); });
  el.save.addEventListener('click', async () => {
    if (S.pending) cancel(true);
    el.save.disabled = true; status('Salvando…');
    try {
      const body = { parede: S.q.parede, piso: S.q.piso, luz: S.q.luz, visibilidade: S.q.visibilidade, itens: S.q.itens.map(({ id, x, y }) => ({ id, x, y })) };
      await api('/api/quarto', { method: 'PUT', body });
      S.saved = structuredClone(S.q); S.me.quarto = structuredClone(S.q); S.me.salvo = true;
      status('Quarto salvo! ✨', 'ok'); paintPanel(); visitCache = null;
    } catch (err) { status(err.message, 'err'); } finally { el.save.disabled = false; }
  });
  el.share.addEventListener('click', async () => {
    if (!S.uid) return;
    const link = `${location.origin}/?quarto=${S.uid}#quarto`;
    const vis = S.saved?.visibilidade;
    try { await navigator.clipboard.writeText(link); status(vis === 'eu' ? 'Link copiado, mas só você pode ver: mude “Quem pode visitar”.' : 'Link de visita copiado.', vis === 'eu' ? 'err' : 'ok'); }
    catch { status(link); }
  });
  function syncSelects() {
    if (!S.opcoes) return;
    fillSelect(el.parede, S.opcoes.parede, S.q.parede); fillSelect(el.piso, S.opcoes.piso, S.q.piso);
    fillSelect(el.luz, S.opcoes.luz, S.q.luz); fillSelect(el.vis, S.opcoes.visibilidade, S.q.visibilidade);
  }

  /* --------------------------------------------------------- carregar */
  const target = () => new URLSearchParams(location.search).get('quarto');
  async function sprites() {
    if (!S.spr) S.spr = await fetch(DIR + 'sprites.json?v=' + V).then((r) => r.json()).catch(() => ({}));
  }
  function setMode(mode) {
    S.mode = mode;
    el.panel.hidden = mode !== 'edit';
    el.layout.classList.toggle('is-visit', mode !== 'edit');
    svg.classList.toggle('rwq-visit', mode !== 'edit');
    svg.setAttribute('role', mode === 'edit' ? 'application' : 'img');
    svg.tabIndex = mode === 'edit' ? 0 : -1;
  }
  async function load() {
    const want = target() || '';
    if (S.loadedFor === want && S.mode !== 'guest') return;
    S.loadedFor = want; S.pending = null; S.sel = -1; status('');
    await sprites();
    if (!S.me) { try { S.me = await api('/api/quarto'); } catch { S.me = null; } }
    if (S.me) { S.uid = S.me.uid; S.max = S.me.max; G = S.me.grade || 6; S.cat = Object.fromEntries(S.me.catalogo.map((c) => [c.id, c])); S.opcoes = S.me.opcoes; }
    el.guest.hidden = !!S.me || !!want;
    el.back.hidden = !(want && want !== S.uid && S.me);
    if (want && want !== S.uid) {
      setMode('visit');
      el.owner.textContent = 'Abrindo o quarto…';
      try {
        const v = await api('/api/quarto/' + encodeURIComponent(want));
        S.q = v.quarto; el.owner.innerHTML = `Quarto de ${esc(v.nome)} <small>Visita · só para olhar</small>`;
        svg.setAttribute('aria-label', `Quarto de ${v.nome}: ${S.q.itens.map((i) => info(i.id).nome).join(', ') || 'vazio'}`);
      } catch (e) {
        S.q = { parede: 'creme', piso: 'madeira', luz: 'dia', itens: [] };
        el.owner.innerHTML = `${esc(e.message)} <small>Quem é dono do quarto escolhe quem pode visitar.</small>`;
      }
      drawRoom(); return;
    }
    if (!S.me) {
      setMode('guest'); S.q = structuredClone(DEMO);
      el.owner.innerHTML = 'Quarto de exemplo <small>Entre com o Discord para montar o seu.</small>';
      svg.setAttribute('aria-label', 'Quarto de exemplo com lareira, cama, árvore de Natal e presentes');
      drawRoom(); return;
    }
    setMode('edit');
    if (!S.edit) {
      S.edit = structuredClone(S.me.quarto); S.saved = structuredClone(S.me.quarto);
      if (!S.me.salvo) S.saved = { ...S.saved, itens: [] }; // sugestão inicial conta como mudança a salvar
    }
    S.q = S.edit;
    el.owner.innerHTML = `Quarto de ${esc(S.me.nome)} <small>${S.me.salvo ? 'Arraste a criatividade: tudo salvo fica no seu perfil.' : 'Sugestão inicial: ajuste e salve.'}</small>`;
    svg.setAttribute('aria-label', 'Seu quarto. Use as setas para mover o cursor.');
    syncSelects(); drawRoom();
  }
  el.back.addEventListener('click', (e) => { e.preventDefault(); history.replaceState(history.state, '', location.pathname + '#quarto'); load(); });
  addEventListener('rw:area', (e) => { if (e.detail.area === 'quarto') load(); });
  addEventListener('rw:viewer', () => { S.me = null; S.edit = null; S.loadedFor = undefined; if (window.RoyalWorld?.current?.() === 'quarto') load(); });
  addEventListener('popstate', () => { if (window.RoyalWorld?.current?.() === 'quarto') load(); });
  addEventListener('beforeunload', (e) => { if (S.mode === 'edit' && dirty()) { e.preventDefault(); e.returnValue = ''; } });
  if (window.RoyalWorld?.current?.() === 'quarto') load();

  /* ----------------------------------- “Visitar quarto” nos perfis */
  let visitCache = null;
  function abertos() {
    if (!visitCache || Date.now() - visitCache.t > 60000) visitCache = { t: Date.now(), p: api('/api/quarto/abertos').then((d) => new Set(d.ids)).catch(() => new Set()) };
    return visitCache.p;
  }
  async function decorate(card) {
    const uid = card.dataset.uid; if (!uid || card.querySelector('.rwq-visit-btn')) return;
    const ids = await abertos();
    if (!ids.has(uid) || !card.isConnected || card.querySelector('.rwq-visit-btn')) return;
    const mine = uid === S.uid;
    const a = document.createElement('a');
    a.className = 'rwq-visit-btn'; a.href = `/?quarto=${encodeURIComponent(uid)}#quarto`; a.dataset.quarto = uid;
    a.innerHTML = `<svg aria-hidden="true"><use href="#rw-quarto"/></svg><span>${mine ? 'Ver meu quarto' : 'Visitar quarto'}</span>`;
    (card.querySelector('.pcard__body .user') || card.querySelector('.pcard__body') || card).insertAdjacentElement('afterend', a);
  }
  document.addEventListener('click', (e) => {
    const a = e.target.closest('[data-quarto]'); if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return;
    e.preventDefault();
    a.closest('dialog')?.close();
    history.pushState(history.state, '', a.dataset.quarto === S.uid ? '/#quarto' : `/?quarto=${encodeURIComponent(a.dataset.quarto)}#quarto`);
    if (window.RoyalWorld?.current?.() === 'quarto') load(); else dispatchEvent(new HashChangeEvent('hashchange'));
  });
  new MutationObserver((muts) => {
    for (const m of muts) for (const n of m.addedNodes) {
      if (n.nodeType !== 1) continue;
      if (n.matches?.('.pcard[data-uid]')) decorate(n);
      n.querySelectorAll?.('.pcard[data-uid]').forEach(decorate);
    }
  }).observe(document.body, { childList: true, subtree: true });
  document.querySelectorAll('.pcard[data-uid]').forEach(decorate);

  window.RoyalQuarto = { load, state: S, check };
})();
