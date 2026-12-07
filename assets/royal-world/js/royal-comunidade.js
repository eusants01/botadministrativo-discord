/* ==========================================================================
   ROYAL CHRISTMAS WORLD 2026 · Fase D
   Árvore comunitária, Royal Games (memória), Coleção, Royal TV e Museu Royal.
   Dados reais do servidor (cogs/royal_comunidade.py); nada de placar ou enfeite
   inventado no navegador. Carregado depois de royal26.js.
   ========================================================================== */
(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const ico = (id, cls = 'rw-ic') => `<svg class="${cls}" aria-hidden="true"><use href="#${id}"/></svg>`;
  const tz = { timeZone: 'America/Sao_Paulo' };
  const hora = () => new Date().toLocaleTimeString('pt-BR', { ...tz, hour: '2-digit', minute: '2-digit' });
  async function api(path, { method = 'GET', body } = {}) {
    const res = await fetch(path, { method, credentials: 'same-origin', headers: body ? { 'Content-Type': 'application/json' } : undefined, body: body ? JSON.stringify(body) : undefined });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) { const e = new Error(typeof data.detail === 'string' ? data.detail : 'Não foi possível concluir agora.'); e.status = res.status; throw e; }
    return data;
  }
  const area = () => document.documentElement.dataset.area;
  const me = { viewer: null, equipe: false };
  const handlers = {};
  const onArea = (name, fn) => { (handlers[name] ||= []).push(fn); addEventListener('rw:area', (e) => { if (e.detail.area === name) fn(); }); };

  /* ======================================================= árvore comunitária */
  const tree = (() => {
    const svg = $('#tree-svg'); if (!svg) return null;
    const ROWS = [3, 4, 5, 6, 7, 7, 8, 8];
    const COR = { bola: '#e0475f', laco: '#DDB66C', sino: '#f0d79f', estrela: '#ffd34d', borboleta: '#c9a0ff', presente: '#4dbf86', coroa: '#DDB66C' };
    const SHAPE = {
      bola: (c) => `<circle r="12" fill="${c}"/><circle cx="-4" cy="-4" r="3.5" fill="#fff" opacity=".6"/><rect x="-3" y="-16" width="6" height="5" rx="1" fill="#c9b37a"/>`,
      laco: (c) => `<path d="M0 0 L-14 -9 L-14 9 Z M0 0 L14 -9 L14 9 Z" fill="${c}"/><circle r="4" fill="#831F35"/>`,
      sino: (c) => `<path d="M-11 8 Q-11 -12 0 -13 Q11 -12 11 8 Z" fill="${c}"/><circle cy="10" r="3" fill="#831F35"/>`,
      estrela: (c) => `<path d="m0 -14 4 8.5 9.5 1-7 6.5 2 9.5L0 7l-8.5 4.5 2-9.5-7-6.5 9.5-1z" fill="${c}"/>`,
      borboleta: (c) => `<ellipse cx="-7" cy="-4" rx="7" ry="9" fill="${c}"/><ellipse cx="7" cy="-4" rx="7" ry="9" fill="${c}"/><ellipse cx="-5" cy="8" rx="4" ry="5" fill="${c}"/><ellipse cx="5" cy="8" rx="4" ry="5" fill="${c}"/><rect x="-1.5" y="-10" width="3" height="20" rx="1.5" fill="#2a1830"/>`,
      presente: (c) => `<rect x="-11" y="-9" width="22" height="19" rx="2" fill="${c}"/><rect x="-2" y="-9" width="4" height="19" fill="#DDB66C"/><rect x="-11" y="-2" width="22" height="4" fill="#DDB66C"/>`,
      coroa: (c) => `<path d="M-13 8 L-14 -8 L-6 0 L0 -12 L6 0 L14 -8 L13 8 Z" fill="${c}"/>`,
    };
    // posições dos 48 galhos em fileiras
    const pos = []; ROWS.forEach((n, r) => { const y = 120 + r * 57; const half = 30 + (y - 60) * 0.5; for (let k = 0; k < n; k++) pos.push([300 - half * 0.82 + (half * 1.64) * (n === 1 ? 0.5 : k / (n - 1)), y + ((k % 2) ? 10 : -4)]); });
    const tiers = [[300, 50, 120, 190], [300, 150, 170, 300], [300, 260, 220, 420], [300, 370, 265, 560]];
    let data = null, sel = null, focus = 0;
    const form = $('#tree-form'), detail = $('#tree-detail'), st = $('#tree-status'), guest = $('#tree-guest');
    function draw() {
      const by = new Map((data?.enfeites || []).map((e) => [e.slot, e]));
      svg.innerHTML = `<title id="tree-title">Árvore de Natal da Família com ${pos.length} galhos para enfeites</title>
        <rect x="282" y="560" width="36" height="50" rx="4" fill="#6B4226"/>
        ${tiers.map(([cx, top, w, bot]) => `<path d="M${cx} ${top} L${cx + w} ${bot} L${cx - w} ${bot} Z" fill="#1F7A4A" stroke="#2FA061" stroke-width="3" stroke-linejoin="round"/>`).join('')}
        <path d="m300 22 9 18 20 3-14.5 14 3.5 20L300 68l-18 9 3.5-20L271 43l20-3z" fill="#F2C94C"/>
        ${pos.map(([x, y], i) => { const e = by.get(i); const lab = e ? `Galho ${i + 1}: ${data.tipos[e.tipo] || e.tipo}${e.autor ? ' de ' + e.autor : ''}` : `Galho ${i + 1} livre`;
          return `<g class="rw-slot${e ? ' is-full' : ''}${sel === i ? ' is-sel' : ''}${e?.meu ? ' is-mine' : ''}" role="button" tabindex="${i === focus ? 0 : -1}" data-slot="${i}" aria-label="${esc(lab)}" transform="translate(${x.toFixed(1)} ${y.toFixed(1)})">
            <circle class="rw-slot__hit" r="17"/>${e ? SHAPE[e.tipo]?.(COR[e.tipo]) || '' : '<circle class="rw-slot__free" r="6"/>'}</g>`; }).join('')}`;
      $('#tree-list').innerHTML = (data?.enfeites || []).length ? data.enfeites.map((e) => `<li><b>${esc(data.tipos[e.tipo] || e.tipo)}</b> · galho ${e.slot + 1} · ${e.autor ? esc(e.autor) : 'anônimo'}${e.mensagem ? `<span>“${esc(e.mensagem)}”</span>` : ''}</li>`).join('') : '<li class="muted">A árvore ainda está sem enfeites. Que tal ser a primeira pessoa?</li>';
      $('#tree-stats').textContent = data ? `${data.enfeites.length} de ${data.slots} galhos enfeitados${data.arvore_discord ? ` · ${data.arvore_discord} enfeites na árvore do Discord` : ''} · atualizado às ${hora()}` : '';
    }
    async function load() {
      try { data = await api('/api/arvore'); draw(); renderSel(); }
      catch (e) { $('#tree-stats').textContent = e.status === 503 ? 'A árvore aparece quando o portal estiver conectado ao Discord.' : e.message; }
    }
    function renderSel() {
      if (sel == null || !data) { form.hidden = true; detail.innerHTML = ''; guest.hidden = !!me.viewer; return; }
      const e = data.enfeites.find((x) => x.slot === sel);
      if (e) {
        form.hidden = true; guest.hidden = true;
        detail.innerHTML = `<h3>${esc(data.tipos[e.tipo] || e.tipo)} · galho ${sel + 1}</h3><p>${e.mensagem ? `“${esc(e.mensagem)}”` : 'Sem mensagem.'}</p><p class="fine">${e.autor ? 'Pendurado por ' + esc(e.autor) : 'Autor anônimo'}</p>${(e.meu || data.moderador) ? `<button type="button" class="btn btn--ghost btn--sm" data-remove="${e.id}">${e.meu ? 'Retirar meu enfeite' : 'Retirar (moderação)'}</button>` : ''}`;
      } else if (me.viewer) {
        detail.innerHTML = ''; guest.hidden = true; form.hidden = false; $('#tree-slot').textContent = sel + 1;
        if (data.meus >= data.limite) { form.hidden = true; detail.innerHTML = `<p>Você já tem ${data.limite} enfeites na árvore. Retire um para pendurar outro.</p>`; }
      } else { form.hidden = true; detail.innerHTML = ''; guest.hidden = false; }
    }
    $('#tree-tipos').insertAdjacentHTML('beforeend', ['bola', 'laco', 'sino', 'estrela', 'borboleta', 'presente', 'coroa'].map((k, i) => `<label class="rw-tipo"><input type="radio" name="tipo" value="${k}" ${i ? '' : 'checked'} /><svg viewBox="-16 -16 32 32" aria-hidden="true">${SHAPE[k](COR[k])}</svg><span>${{ bola: 'Bola', laco: 'Laço', sino: 'Sino', estrela: 'Estrela', borboleta: 'Borboleta', presente: 'Presente', coroa: 'Coroa' }[k]}</span></label>`).join(''));
    function choose(i) { sel = i; focus = i; draw(); renderSel(); }
    svg.addEventListener('click', (e) => { const g = e.target.closest('[data-slot]'); if (g) choose(+g.dataset.slot); });
    svg.addEventListener('keydown', (e) => {
      const g = e.target.closest('[data-slot]'); if (!g) return; const i = +g.dataset.slot; let n = null;
      if (e.key === 'ArrowRight') n = Math.min(pos.length - 1, i + 1); else if (e.key === 'ArrowLeft') n = Math.max(0, i - 1);
      else if (e.key === 'ArrowDown') n = Math.min(pos.length - 1, i + 6); else if (e.key === 'ArrowUp') n = Math.max(0, i - 6);
      else if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); choose(i); $('[data-slot="' + i + '"]', svg)?.focus(); return; }
      if (n != null) { e.preventDefault(); focus = n; draw(); $('[data-slot="' + n + '"]', svg).focus(); }
    });
    form.addEventListener('submit', async (e) => {
      e.preventDefault(); const b = $('button[type=submit]', form); b.disabled = true; st.className = 'status'; st.textContent = 'Pendurando…';
      try {
        await api('/api/arvore', { method: 'POST', body: { slot: sel, tipo: form.tipo.value, mensagem: form.mensagem.value.trim(), mostrar_autor: form.mostrar_autor.checked } });
        st.className = 'status ok'; st.textContent = 'Enfeite pendurado! 🎄'; form.reset(); await load(); collection?.load();
      } catch (err) { st.className = 'status err'; st.textContent = err.message; if (err.status === 409) load(); }
      finally { b.disabled = false; }
    });
    detail.addEventListener('click', async (e) => {
      const b = e.target.closest('[data-remove]'); if (!b) return; b.disabled = true;
      try { await api('/api/arvore/' + b.dataset.remove, { method: 'DELETE' }); st.className = 'status ok'; st.textContent = 'Enfeite retirado.'; sel = null; await load(); }
      catch (err) { st.className = 'status err'; st.textContent = err.message; b.disabled = false; }
    });
    let poll = 0;
    onArea('arvore', () => { load(); clearInterval(poll); poll = setInterval(() => { if (!document.hidden && area() === 'arvore') load(); }, 45000); });
    addEventListener('rw:area', (e) => { if (e.detail.area !== 'arvore') clearInterval(poll); });
    draw();
    return { load, renderSel };
  })();

  /* ============================================================ Royal Games */
  const game = (() => {
    const board = $('#game-board'); if (!board) return null;
    const ICON = { estrela: 'i-star', sino: 'rw-notificacoes', presente: 'i-gift', arvore: 'rw-arvore', coroa: 'i-crown', coracao: 'i-heart', floco: 'i-snow', enfeite: 'rw-colecao' };
    const NOME = { estrela: 'estrela', sino: 'sino', presente: 'presente', arvore: 'árvore', coroa: 'coroa', coracao: 'coração', floco: 'floco de neve', enfeite: 'enfeite' };
    const st = $('#game-status'), movesEl = $('#game-moves'), timeEl = $('#game-time'), pauseB = $('#game-pause');
    let g = null, tick = 0;
    function fmt(s) { return `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`; }
    function render() {
      board.innerHTML = Array.from({ length: 16 }, (_, i) => {
        const face = g?.face[i]; const done = g?.found.has(i);
        return `<button type="button" class="rw-card${face ? ' is-up' : ''}${done ? ' is-done' : ''}" data-i="${i}" tabindex="${i === (g?.focus || 0) ? 0 : -1}" aria-label="Carta ${i + 1}${face ? ': ' + NOME[face] : ', virada para baixo'}" ${!g || done || g.paused ? 'disabled' : ''}>${face ? ico(ICON[face], 'rw-card__ic') : '<span class="rw-card__back" aria-hidden="true"></span>'}</button>`;
      }).join('');
    }
    function clock() { clearInterval(tick); tick = setInterval(() => { if (g && g.started && !g.paused && !g.done) { g.elapsed += 1; timeEl.textContent = fmt(g.elapsed); } }, 1000); }
    async function start() {
      clearInterval(tick); pauseB.disabled = false; pauseB.textContent = 'Pausar';
      g = { id: null, face: {}, found: new Set(), open: null, moves: 0, elapsed: 0, started: false, paused: false, done: false, lock: false, focus: 0, local: !me.viewer };
      $('#game-mode').textContent = g.local ? 'Modo treino (sem registro)' : 'Partida registrada';
      if (g.local) { const deck = ['estrela', 'sino', 'presente', 'arvore', 'coroa', 'coracao', 'floco', 'enfeite'].flatMap((x) => [x, x]); for (let k = deck.length - 1; k > 0; k--) { const r = crypto.getRandomValues(new Uint32Array(1))[0] % (k + 1); [deck[k], deck[r]] = [deck[r], deck[k]]; } g.deck = deck; }
      else { try { g.id = (await api('/api/jogos/memoria', { method: 'POST', body: {} })).id; } catch (e) { st.textContent = e.message; g = null; render(); return; } }
      movesEl.textContent = '0'; timeEl.textContent = '0:00'; st.textContent = 'Vire a primeira carta.'; render(); clock(); $('.rw-card', board)?.focus();
    }
    async function flip(i) {
      if (!g || g.lock || g.paused || g.done || g.found.has(i) || g.face[i]) return;
      if (!g.started) g.started = true;
      g.lock = true; g.focus = i;
      try {
        let r;
        if (g.local) {
          const sym = g.deck[i];
          if (g.open == null) r = { simbolo: sym, par: null, movimentos: g.moves };
          else { const a = g.open; const par = g.deck[a] === sym; if (par) g.found.add(a).add(i); r = { simbolo: sym, outra: a, simbolo_outra: g.deck[a], par, movimentos: g.moves + 1, concluido: g.found.size === 16, tempo: g.elapsed }; }
        } else r = await api(`/api/jogos/memoria/${g.id}/virar`, { method: 'POST', body: { carta: i } });
        g.face[i] = r.simbolo;
        if (r.par === null) { g.open = i; render(); g.lock = false; $(`[data-i="${i}"]`, board)?.focus(); return; }
        g.moves = r.movimentos; movesEl.textContent = String(g.moves); g.face[r.outra] = r.simbolo_outra;
        if (r.par) { g.found.add(r.outra).add(i); st.textContent = `Par de ${NOME[r.simbolo]}!`; }
        else st.textContent = 'Não formou par. Tente lembrar onde estão!';
        render(); $(`[data-i="${i}"]`, board)?.focus();
        const other = r.outra; g.open = null;
        if (!r.par) {
          await new Promise((ok) => setTimeout(ok, reduced ? 500 : 900));
          delete g.face[i]; delete g.face[other]; render(); $(`[data-i="${i}"]`, board)?.focus();
        }
        if (r.concluido) {
          g.done = true; pauseB.disabled = true; clearInterval(tick);
          st.textContent = `Você encontrou todos os pares em ${g.moves} jogadas e ${fmt(r.tempo ?? g.elapsed)}!${g.local ? ' Entre com o Discord para a partida contar no placar.' : ' 🦆 Patinho Natalino liberado na sua coleção.'}`;
          if (!g.local) { rank(); collection?.load(); }
        }
      } catch (e) { st.textContent = e.message; if (e.status === 410 || e.status === 409) g.done = true; }
      finally { if (g) g.lock = false; }
    }
    board.addEventListener('click', (e) => { const b = e.target.closest('[data-i]'); if (b) flip(+b.dataset.i); });
    board.addEventListener('keydown', (e) => {
      const b = e.target.closest('[data-i]'); if (!b) return; const i = +b.dataset.i; let n = null;
      if (e.key === 'ArrowRight') n = (i + 1) % 16; else if (e.key === 'ArrowLeft') n = (i + 15) % 16; else if (e.key === 'ArrowDown') n = (i + 4) % 16; else if (e.key === 'ArrowUp') n = (i + 12) % 16;
      if (n != null) { e.preventDefault(); if (g) g.focus = n; $$('[data-i]', board).forEach((x) => { x.tabIndex = +x.dataset.i === n ? 0 : -1; }); $(`[data-i="${n}"]`, board).focus(); }
    });
    $('#game-new').addEventListener('click', start);
    pauseB.addEventListener('click', () => { if (!g || g.done) return; g.paused = !g.paused; pauseB.textContent = g.paused ? 'Continuar' : 'Pausar'; st.textContent = g.paused ? 'Jogo pausado.' : 'Jogo retomado.'; render(); });
    addEventListener('rw:area', (e) => { if (e.detail.area !== 'jogos' && g && !g.done && g.started) { g.paused = true; pauseB.textContent = 'Continuar'; render(); } });
    async function rank() {
      const ol = $('#game-rank');
      try { const d = await api('/api/jogos/memoria/ranking'); ol.innerHTML = d.ranking.length ? d.ranking.map((r) => `<li><b>${esc(r.nome)}</b><span>${r.movimentos} jogadas · ${fmt(r.segundos)}</span></li>`).join('') : '<li class="muted">Ninguém concluiu ainda. Seja a primeira pessoa!</li>'; }
      catch { ol.innerHTML = '<li class="muted">Placar indisponível agora.</li>'; }
    }
    onArea('jogos', () => { rank(); if (!g) { $('#game-mode').textContent = me.viewer ? 'Partida registrada' : 'Modo treino (sem registro)'; render(); } });
    render();
    const refreshMode = () => { if (!g || (!g.started && !g.done)) $('#game-mode').textContent = me.viewer ? 'Partida registrada' : 'Modo treino (sem registro)'; };
    return { rank, refreshMode };
  })();

  /* ================================================================ Coleção */
  const collection = (() => {
    const ul = $('#col-list'); if (!ul) return null;
    const ICON = { coroa: 'i-crown', borboleta: 'rw-colecao', melodia: 'rw-radio', bruna: 'rw-correio', patinho: 'rw-jogos', golgos: 'rw-royal-tv' };
    async function load() {
      if (!me.viewer) { $('#col-guest').hidden = false; ul.innerHTML = ''; return; }
      $('#col-guest').hidden = true;
      try {
        const d = await api('/api/colecao/me');
        ul.innerHTML = d.lembrancas.map((l) => `<li class="rw-col__item${l.obtida ? ' is-on' : ''}"><span class="rw-col__ic">${ico(ICON[l.id] || 'rw-colecao')}</span><b>${esc(l.nome)}</b><small>${l.obtida ? 'Lembrança conquistada' : esc(l.como)}</small></li>`).join('');
        const dl = d.discord || [];
        $('#col-discord').hidden = !dl.length;
        $('#col-discord-list').innerHTML = dl.map((x) => `<li class="rw-col__item${x.obtida ? ' is-on' : ''}"><b>${esc(x.nome)}</b><small>${esc(x.raridade)} · ${x.obtida ? (x.na_arvore ? 'na árvore do Discord' : 'na sua coleção') : 'ainda não obtido'}</small></li>`).join('');
      } catch (e) { ul.innerHTML = `<li class="muted">${esc(e.message)}</li>`; }
    }
    onArea('colecao', load);
    return { load };
  })();

  /* ===================================================== Royal TV e Museu */
  function embedUrl(url) {
    try {
      const u = new URL(url); if (u.protocol !== 'https:') return null;
      const host = u.hostname.replace(/^www\.|^m\./, '');
      // autoplay só depois do clique da própria pessoa em “assistir”
      if (host === 'youtu.be') return `https://www.youtube-nocookie.com/embed/${encodeURIComponent(u.pathname.slice(1))}?autoplay=1&rel=0`;
      if (host === 'youtube.com') { const id = u.searchParams.get('v') || (u.pathname.match(/^\/(?:shorts|embed|live)\/([\w-]+)/) || [])[1]; return id ? `https://www.youtube-nocookie.com/embed/${encodeURIComponent(id)}?autoplay=1&rel=0` : null; }
      if (host === 'twitch.tv') { const parent = location.hostname; const vid = (u.pathname.match(/^\/videos\/(\d+)/) || [])[1]; if (vid) return `https://player.twitch.tv/?video=${vid}&parent=${parent}&autoplay=true`; const ch = u.pathname.split('/').filter(Boolean)[0]; return ch ? `https://player.twitch.tv/?channel=${encodeURIComponent(ch)}&parent=${parent}` : null; }
    } catch { /* link inválido */ }
    return null;
  }
  function filters(box, cats, onChange) {
    let cur = 'Todos';
    box.innerHTML = ['Todos', ...cats].map((c) => `<button type="button" aria-pressed="${c === cur}" data-cat="${esc(c)}">${esc(c)}</button>`).join('');
    box.onclick = (e) => { const b = e.target.closest('[data-cat]'); if (!b) return; cur = b.dataset.cat; $$('[data-cat]', box).forEach((x) => x.setAttribute('aria-pressed', String(x === b))); onChange(cur); };
    return () => cur;
  }
  const tv = (() => {
    const list = $('#tv-list'), player = $('#tv-player'); if (!list) return null;
    let items = [], cat = () => 'Todos';
    function draw() {
      const q = ($('#tv-search').value || '').toLowerCase().trim();
      const vis = items.filter((v) => (cat() === 'Todos' || v.categoria === cat()) && (!q || (v.titulo + ' ' + (v.descricao || '')).toLowerCase().includes(q)));
      list.innerHTML = vis.length ? vis.map((v) => `<li><button type="button" data-v="${items.indexOf(v)}"><b>${esc(v.titulo)}</b><small>${esc(v.categoria || 'Vídeo')}${v.descricao ? ' · ' + esc(v.descricao) : ''}</small><svg><use href="#i-play"/></svg></button>${me.equipe && v.id ? `<button type="button" class="rw-del" data-del-video="${v.id}" aria-label="Remover ${esc(v.titulo)}">×</button>` : ''}</li>`).join('')
        : `<li class="muted">${items.length ? 'Nenhum vídeo com esse filtro.' : 'Nenhum vídeo publicado ainda.'}</li>`;
    }
    async function load() {
      const [db, legacy] = await Promise.all([api('/api/conteudo?tipo=video').catch(() => ({ itens: [], categorias: ['Recaps', 'Bastidores', 'Eventos', 'Clipes'] })), api('/assets/royal-christmas/conteudo.json').catch(() => ({}))]);
      items = [...db.itens, ...((legacy.videos || []).map((v) => ({ titulo: v.titulo || 'Vídeo da Família', url: v.url, categoria: v.categoria || 'Recaps' })))].filter((v) => embedUrl(v.url));
      cat = filters($('#tv-filters'), db.categorias, draw); draw();
      $('#tv-empty-text').textContent = items.length ? 'Escolha um vídeo da lista para assistir.' : 'Nenhum vídeo publicado ainda.';
    }
    list.addEventListener('click', async (e) => {
      const del = e.target.closest('[data-del-video]');
      if (del) { try { await api('/api/conteudo/' + del.dataset.delVideo, { method: 'DELETE' }); load(); } catch (err) { alertStatus($('[data-staff-form="video"] .status'), err.message); } return; }
      const b = e.target.closest('[data-v]'); if (!b) return; const v = items[+b.dataset.v];
      $$('[data-v]', list).forEach((x) => x.classList.toggle('is-on', x === b));
      player.querySelector('iframe')?.remove();
      const fr = document.createElement('iframe'); fr.src = embedUrl(v.url); fr.title = v.titulo;
      fr.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen'; fr.allowFullscreen = true; fr.referrerPolicy = 'strict-origin-when-cross-origin';
      player.append(fr); $('.tv__empty', player).hidden = true;
    });
    $('#tv-search').addEventListener('input', draw);
    onArea('royal-tv', load);
    return { load };
  })();

  const museum = (() => {
    const box = $('#gallery'); if (!box) return null;
    const IMG = '/assets/royal26/img/';
    const STATIC = [
      ['retrato-oficial', 'Retrato oficial', 'A Família reunida na lareira', 'Ilustrações'], ['banner-2026', 'Família Royal · Natal 2026', 'Banner da temporada', 'Banners'],
      ['lucky-painel', 'Lucky Block', 'Painel de abertura', 'Eventos'], ['g-meta', 'Meta comunitária', 'Todo mundo junto', 'Banners'],
      ['lucky-premio', 'Recompensa encontrada', 'Lucky Blocks', 'Eventos'], ['g-convites', 'Convites', 'Honra · União · Lealdade', 'Banners'],
      ['g-avaliacoes', 'Avaliações', 'Sua opinião faz a Família', 'Banners'], ['g-atendimento', 'Central de atendimento', 'A equipe está aqui', 'Banners'],
      ['g-protocolos', 'Protocolos', 'As regras da casa', 'Banners'], ['g-arvore', 'Árvore de Natal', 'Noite na Família Royal', 'Ilustrações'],
      ['g-membros', 'Membros oficiais', 'Salão principal', 'Banners'], ['g-natal', 'Especial de Natal', 'O castelo iluminado', 'Ilustrações'],
      ['g-bastidores', 'Bastidores', 'Preparando a temporada', 'Ilustrações'], ['g-notificacoes', 'Notificações', 'Fique por dentro', 'Banners'],
    ].map(([f, t, s, c]) => ({ src: IMG + f + '.webp', titulo: t, descricao: s, categoria: c }));
    let items = STATIC, vis = STATIC, cur = 0, cat = () => 'Todos';
    const lb = $('#lightbox'), img = $('#lb-img'), cap = $('#lb-cap');
    function draw() {
      const q = ($('#gallery-search').value || '').toLowerCase().trim();
      vis = items.filter((a) => (cat() === 'Todos' || a.categoria === cat()) && (!q || (a.titulo + ' ' + a.descricao).toLowerCase().includes(q)));
      box.innerHTML = vis.map((a, i) => `<button type="button" class="gitem is-in" data-i="${i}"><img src="${esc(a.src)}" alt="${esc(a.titulo)}" loading="lazy" decoding="async"/><figcaption><b>${esc(a.titulo)}</b><span>${esc(a.descricao)}</span></figcaption></button>`).join('');
      $('#gallery-empty').hidden = vis.length > 0;
    }
    async function load() {
      const d = await api('/api/conteudo?tipo=arte').catch(() => ({ itens: [], categorias: ['Banners', 'Ilustrações', 'Eventos', 'Identidade'] }));
      items = [...d.itens.map((x) => ({ src: x.url, titulo: x.titulo, descricao: x.descricao || x.categoria, categoria: x.categoria, id: x.id })), ...STATIC];
      cat = filters($('#gallery-filters'), d.categorias, draw); draw();
    }
    function show(i) {
      cur = (i + vis.length) % vis.length; const a = vis[cur];
      img.classList.remove('is-zoom'); img.src = a.src; img.alt = a.titulo;
      cap.innerHTML = `<b>${esc(a.titulo)}</b> · ${esc(a.descricao)}${me.equipe && a.id ? ` <button type="button" class="btn btn--ghost btn--sm" data-del-arte="${a.id}">Remover do museu</button>` : ''}`;
    }
    box.addEventListener('click', (e) => { const b = e.target.closest('.gitem'); if (!b) return; show(+b.dataset.i); lb.showModal(); });
    lb.addEventListener('click', async (e) => {
      if (e.target === lb || e.target.closest('[data-close]')) { lb.close(); return; }
      const st = e.target.closest('[data-step]'); if (st) { show(cur + Number(st.dataset.step)); return; }
      const del = e.target.closest('[data-del-arte]');
      if (del) { try { await api('/api/conteudo/' + del.dataset.delArte, { method: 'DELETE' }); lb.close(); load(); } catch (err) { cap.append(' · ' + err.message); } return; }
      if (e.target === img) { // zoom no ponto tocado
        const r = img.getBoundingClientRect(); img.style.transformOrigin = `${((e.clientX - r.left) / r.width) * 100}% ${((e.clientY - r.top) / r.height) * 100}%`;
        img.classList.toggle('is-zoom');
      }
    });
    lb.addEventListener('keydown', (e) => { if (e.key === 'ArrowRight') show(cur + 1); if (e.key === 'ArrowLeft') show(cur - 1); if (e.key === 'z') img.classList.toggle('is-zoom'); });
    let sx = 0; lb.addEventListener('touchstart', (e) => { sx = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', (e) => { const dx = e.changedTouches[0].clientX - sx; if (Math.abs(dx) > 50 && !img.classList.contains('is-zoom')) show(cur + (dx < 0 ? 1 : -1)); });
    $('#gallery-search').addEventListener('input', draw);
    draw(); onArea('galeria', load);
    return { load };
  })();

  /* ------------------------------------------- publicação pela equipe */
  function alertStatus(el, msg, ok) { if (el) { el.className = 'status ' + (ok ? 'ok' : 'err'); el.textContent = msg; } }
  $$('[data-conteudo]').forEach((f) => f.addEventListener('submit', async (e) => {
    e.preventDefault(); const tipo = f.dataset.conteudo; const b = $('button', f); b.disabled = true;
    try {
      await api('/api/conteudo', { method: 'POST', body: { tipo, titulo: f.titulo.value.trim(), url: f.url.value.trim(), categoria: f.categoria.value, descricao: f.descricao.value.trim() } });
      alertStatus($('.status', f), 'Publicado!', true); f.reset(); (tipo === 'video' ? tv : museum)?.load();
    } catch (err) { alertStatus($('.status', f), err.message); }
    finally { b.disabled = false; }
  }));

  /* ------------------------------------------------ abas dos jogos */
  $$('[data-jogo]').forEach((b) => b.addEventListener('click', () => {
    $$('[data-jogo]').forEach((x) => { const on = x === b; x.setAttribute('aria-selected', String(on)); $('#jogo-' + x.dataset.jogo).hidden = !on; });
    if (b.dataset.jogo !== 'treno') treno?.pausar(); if (b.dataset.jogo !== 'enfeites') enfeites?.pausar(); // trocar de aba pausa o jogo que estava correndo
    JOGOS[b.dataset.jogo]?.()?.rank();
  }));
  const tempoFmt = (s) => `${Math.floor(s / 60)}:${String(Math.round(s % 60)).padStart(2, '0')}`;
  function rankHTML(lista, fmt) {
    return lista.length ? lista.map((r) => `<li><b>${esc(r.nome)}</b><span>${fmt(r)}</span></li>`).join('') : '<li class="muted">Ninguém terminou ainda. Seja a primeira pessoa!</li>';
  }

  /* --------------------------------------------------- quiz natalino */
  const quiz = (() => {
    const ops = $('#quiz-ops'); const q = $('#quiz-q'); const st = $('#quiz-status'); const novo = $('#quiz-novo');
    let jogo = null;
    async function rank() {
      try { const d = await api('/api/jogos/quiz/ranking'); $('#quiz-rank').innerHTML = rankHTML(d.ranking || [], (r) => `${r.acertos}/${d.total} · ${tempoFmt(r.segundos)}`); }
      catch { $('#quiz-rank').innerHTML = '<li class="muted">Placar indisponível agora.</li>'; }
    }
    function mostrar(p) {
      jogo.atual = p.indice; $('#quiz-n').textContent = String(p.indice + 1); q.textContent = p.texto;
      ops.innerHTML = p.opcoes.map((o, i) => `<button type="button" class="rw-quiz__op" data-op="${i}">${esc(o)}</button>`).join('');
      ops.querySelector('button')?.focus({ preventScroll: true });
    }
    novo.addEventListener('click', async () => {
      if (!me.viewer) { st.className = 'status err'; st.textContent = 'Entre com o Discord para jogar o quiz (as respostas ficam no servidor).'; return; }
      novo.disabled = true; st.className = 'status'; st.textContent = '';
      try {
        const d = await api('/api/jogos/quiz', { method: 'POST', body: {} });
        jogo = { id: d.id, total: d.total, acertos: 0 }; $('#quiz-total').textContent = String(d.total); $('#quiz-acertos').textContent = '0'; mostrar(d.pergunta);
        novo.textContent = 'Recomeçar';
      } catch (err) { st.className = 'status err'; st.textContent = err.message; }
      finally { novo.disabled = false; }
    });
    ops.addEventListener('click', async (e) => {
      const b = e.target.closest('[data-op]'); if (!b || !jogo || b.disabled) return;
      $$('.rw-quiz__op', ops).forEach((x) => { x.disabled = true; });
      try {
        const r = await api(`/api/jogos/quiz/${jogo.id}/responder`, { method: 'POST', body: { indice: jogo.atual, opcao: Number(b.dataset.op) } });
        ops.querySelector(`[data-op="${r.correta}"]`)?.classList.add('is-certa'); if (!r.certo) b.classList.add('is-errada');
        $('#quiz-acertos').textContent = String(r.acertos);
        st.className = 'status ' + (r.certo ? 'ok' : 'err'); st.textContent = r.certo ? 'Acertou! 🎄' : 'Não foi dessa vez.';
        if (r.concluido) { st.className = 'status ok'; st.textContent = `Fim! ${r.acertos} de ${jogo.total} acertos em ${tempoFmt(r.tempo)}.`; jogo = null; rank(); }
        else setTimeout(() => { if (jogo) mostrar(r.proxima); st.textContent = ''; }, 1100);
      } catch (err) { st.className = 'status err'; st.textContent = err.message; $$('.rw-quiz__op', ops).forEach((x) => { x.disabled = false; }); }
    });
    return { rank };
  })();

  /* ------------------------------------------ quebra-cabeça do brasão */
  const puzzle = (() => {
    const board = $('#puzzle-board'); const st = $('#puzzle-status'); const novo = $('#puzzle-novo');
    const VIZ = (i) => [i - 3, i + 3, i % 3 ? i - 1 : -1, i % 3 < 2 ? i + 1 : -1].filter((j) => j >= 0 && j < 9);
    let jogo = null; // {id|null (treino), pecas, mov}
    async function rank() {
      try { const d = await api('/api/jogos/brasao/ranking'); $('#puzzle-rank').innerHTML = rankHTML(d.ranking || [], (r) => `${r.movimentos} jogadas · ${tempoFmt(r.segundos)}`); }
      catch { $('#puzzle-rank').innerHTML = '<li class="muted">Placar indisponível agora.</li>'; }
    }
    function draw(feito) {
      const vazio = jogo.pecas.indexOf(8); const pode = new Set(VIZ(vazio));
      board.classList.toggle('is-feito', !!feito);
      board.innerHTML = jogo.pecas.map((p, i) => p === 8
        ? '<button type="button" class="rw-puzzle__p is-vazio" disabled aria-label="Espaço vazio"></button>'
        : `<button type="button" class="rw-puzzle__p" data-pos="${i}" style="background-position:${(p % 3) * 50}% ${Math.floor(p / 3) * 50}%" aria-label="Peça ${p + 1}${pode.has(i) ? ', pode mover' : ''}" ${feito || !pode.has(i) ? 'disabled' : ''}></button>`).join('');
      $('#puzzle-moves').textContent = String(jogo.mov);
    }
    function embaralharLocal() {
      const e = [0, 1, 2, 3, 4, 5, 6, 7, 8]; let v = 8, ant = -1;
      for (let k = 0; k < 80; k++) { const o = VIZ(v).filter((j) => j !== ant); const n = o[Math.floor(Math.random() * o.length)]; [e[v], e[n]] = [e[n], e[v]]; ant = v; v = n; }
      return e;
    }
    novo.addEventListener('click', async () => {
      novo.disabled = true; st.className = 'status'; st.textContent = '';
      try {
        if (me.viewer) { const d = await api('/api/jogos/brasao', { method: 'POST', body: {} }); jogo = { id: d.id, pecas: d.pecas, mov: 0 }; $('#puzzle-mode').textContent = 'Partida registrada'; }
        else { jogo = { id: null, pecas: embaralharLocal(), mov: 0 }; $('#puzzle-mode').textContent = 'Modo treino (sem placar)'; }
        draw(false); board.querySelector('button:not(:disabled)')?.focus({ preventScroll: true });
      } catch (err) { st.className = 'status err'; st.textContent = err.message; }
      finally { novo.disabled = false; }
    });
    board.addEventListener('click', async (e) => {
      const b = e.target.closest('[data-pos]'); if (!b || !jogo || b.disabled) return;
      const pos = Number(b.dataset.pos);
      try {
        let done = false, tempo = null;
        if (jogo.id) {
          $$('button', board).forEach((x) => { x.disabled = true; });
          const r = await api(`/api/jogos/brasao/${jogo.id}/mover`, { method: 'POST', body: { posicao: pos } });
          jogo.pecas = r.pecas; jogo.mov = r.movimentos; done = r.concluido; tempo = r.tempo;
        } else {
          const v = jogo.pecas.indexOf(8); if (!VIZ(v).includes(pos)) return;
          [jogo.pecas[v], jogo.pecas[pos]] = [jogo.pecas[pos], jogo.pecas[v]]; jogo.mov += 1; done = jogo.pecas.every((p, i) => p === i);
        }
        draw(done);
        if (done) { st.className = 'status ok'; st.textContent = `Brasão montado em ${jogo.mov} ${jogo.mov === 1 ? 'jogada' : 'jogadas'}${tempo ? ' e ' + tempoFmt(tempo) : ''}! ✨`; if (jogo.id) rank(); jogo = { ...jogo, id: null }; }
        const prox = board.querySelector('button:not(:disabled)'); if (!done && document.activeElement === document.body) prox?.focus({ preventScroll: true });
      } catch (err) { st.className = 'status err'; st.textContent = err.message; draw(false); }
    });
    $('#puzzle-mode').textContent = '—';
    return { rank };
  })();
  /* ------------------------------------------ caça aos enfeites (Fase I) */
  const IC3D = '/assets/royal-world/icones3d/';
  const ENF_IC = { colecao: 'colecao', estrela: 'estrela', sino: 'notificacoes', presente: 'temporada', boneco: 'boneco', bengala: 'bengala', meia: 'meia' };
  const ENF_NOME = { colecao: 'bola de Natal', estrela: 'estrela', sino: 'sino', presente: 'presente', boneco: 'boneco de neve', bengala: 'bengala doce', meia: 'meia de Natal' };
  const enfeites = (() => {
    const board = $('#enf-board'); if (!board) return null;
    const st = $('#enf-status'); const novo = $('#enf-novo'); const pausa = $('#enf-pausa'); const tempoEl = $('#enf-tempo');
    let jogo = null, foco = 0, relogio = 0;
    async function rank() {
      try { const d = await api('/api/jogos/enfeites/ranking'); $('#enf-rank').innerHTML = rankHTML(d.ranking || [], (r) => `${r.cavadas} cavadas · ${tempoFmt(r.segundos)}`); }
      catch { $('#enf-rank').innerHTML = '<li class="muted">Placar indisponível agora.</li>'; }
    }
    const tick = () => { if (jogo && !jogo.pausado && !jogo.fim) { jogo.seg += 1; tempoEl.textContent = tempoFmt(jogo.seg); } };
    function desenhar() {
      const { linhas, colunas, casas } = jogo;
      board.style.setProperty('--cols', colunas);
      board.innerHTML = Array.from({ length: linhas }, (_, l) => `<div role="row">${Array.from({ length: colunas }, (_, c) => {
        const i = l * colunas + c; const k = casas[i];
        const rot = k ? (k.tipo ? `${ENF_NOME[k.tipo]} encontrado` : `vazia, enfeite a ${k.d} ${k.d === 1 ? 'passo' : 'passos'}`) : 'neve, ainda não cavada';
        const dentro = k ? (k.tipo ? `<img src="${IC3D}${ENF_IC[k.tipo]}.webp" alt="" width="64" height="64"/>` : `<b data-d="${Math.min(k.d, 4)}">${k.d}</b>`) : '';
        return `<button type="button" role="gridcell" class="rw-enf__c${k ? (k.tipo ? ' is-achado' : ' is-vazio') : ''}" data-c="${i}" tabindex="${i === foco ? 0 : -1}" aria-label="Linha ${l + 1}, coluna ${c + 1}: ${rot}" ${k || jogo.fim || jogo.pausado ? 'aria-disabled="true"' : ''}>${dentro}</button>`;
      }).join('')}</div>`).join('');
      $('#enf-achados').textContent = String(jogo.achados); $('#enf-cavadas').textContent = String(jogo.cavadas);
    }
    novo.addEventListener('click', async () => {
      if (!me.viewer) { st.className = 'status err'; st.textContent = 'Entre com o Discord para caçar (os enfeites ficam escondidos no servidor).'; return; }
      novo.disabled = true; st.className = 'status'; st.textContent = 'Espalhando neve…';
      try {
        const d = await api('/api/jogos/enfeites', { method: 'POST', body: {} });
        jogo = { id: d.id, linhas: d.linhas, colunas: d.colunas, casas: {}, achados: 0, cavadas: 0, seg: 0, pausado: false, fim: false };
        foco = Math.floor(d.linhas / 2) * d.colunas + Math.floor(d.colunas / 2);
        tempoEl.textContent = '0:00'; clearInterval(relogio); relogio = setInterval(tick, 1000);
        pausa.disabled = false; pausa.textContent = 'Pausar';
        desenhar(); st.textContent = 'Cave onde achar que tem um enfeite. Os números dizem a distância até o mais perto.';
        $(`[data-c="${foco}"]`, board)?.focus();
      } catch (err) { st.className = 'status err'; st.textContent = err.message; }
      finally { novo.disabled = false; }
    });
    pausa.addEventListener('click', () => {
      if (!jogo || jogo.fim) return; jogo.pausado = !jogo.pausado;
      pausa.textContent = jogo.pausado ? 'Continuar' : 'Pausar'; board.classList.toggle('is-pausado', jogo.pausado);
      st.className = 'status'; st.textContent = jogo.pausado ? 'Pausado. O relógio do placar conta do começo ao fim da caça.' : 'De volta à caça!';
      desenhar();
    });
    board.addEventListener('click', async (e) => {
      const b = e.target.closest('[data-c]'); if (!b || !jogo || jogo.fim || jogo.pausado || b.getAttribute('aria-disabled') === 'true') return;
      const c = Number(b.dataset.c); foco = c; b.classList.add('is-cavando');
      try {
        const r = await api(`/api/jogos/enfeites/${jogo.id}/cavar`, { method: 'POST', body: { celula: c } });
        jogo.casas[c] = r.achou ? { tipo: r.tipo } : { d: r.distancia }; jogo.achados = r.achados; jogo.cavadas = r.cavadas;
        st.className = 'status' + (r.achou ? ' ok' : '');
        st.textContent = r.achou ? `Achou: ${ENF_NOME[r.tipo]}! (${r.achados} de 6)` : r.distancia <= 1 ? 'Quente! Tem um enfeite colado aqui.' : r.distancia <= 2 ? 'Morno… está perto.' : 'Frio. Tente mais longe.';
        if (r.concluido) { jogo.fim = true; clearInterval(relogio); pausa.disabled = true; st.className = 'status ok'; st.textContent = `Todos os enfeites achados em ${r.cavadas} cavadas e ${tempoFmt(r.tempo)}! ✨`; rank(); }
        desenhar(); $(`[data-c="${foco}"]`, board)?.focus();
      } catch (err) { st.className = 'status err'; st.textContent = err.message; b.classList.remove('is-cavando'); }
    });
    board.addEventListener('keydown', (e) => {
      if (!jogo) return; const { colunas, linhas } = jogo; let n = foco;
      if (e.key === 'ArrowRight') n = Math.min(foco + 1, linhas * colunas - 1); else if (e.key === 'ArrowLeft') n = Math.max(foco - 1, 0);
      else if (e.key === 'ArrowDown') n = Math.min(foco + colunas, linhas * colunas - 1); else if (e.key === 'ArrowUp') n = Math.max(foco - colunas, 0); else return;
      e.preventDefault(); foco = n; $$('[data-c]', board).forEach((x) => { x.tabIndex = Number(x.dataset.c) === n ? 0 : -1; }); $(`[data-c="${n}"]`, board)?.focus();
    });
    return { rank, pausar() { if (jogo && !jogo.pausado && !jogo.fim) pausa.click(); } };
  })();

  /* ------------------------------------------------- trenó Royal (Fase I) */
  // Mesmo gerador e mesmas regras do servidor (cogs/royal_jogos.py): a corrida é refeita lá.
  function mulberry32(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function trenoObjetos(semente, T, CH) {
    const r = mulberry32(semente); const out = [];
    for (let t = 0; t < T - CH; t++) { const x = r(); if (x < 0.16) out.push({ chega: t + CH, faixa: Math.floor(r() * 3), tipo: 'p' }); else if (x < 0.27) out.push({ chega: t + CH, faixa: Math.floor(r() * 3), tipo: 'c' }); }
    return out;
  }
  const treno = (() => {
    const cv = $('#treno-canvas'); if (!cv) return null;
    const ctx = cv.getContext('2d'); const st = $('#treno-status'); const novo = $('#treno-novo'); const pausa = $('#treno-pausa');
    const IMG = {}; ['treno', 'temporada', 'chamine'].forEach((k) => { const im = new Image(); im.src = `${IC3D}${k}.webp`; IMG[k] = im; });
    let jogo = null, raf = 0;
    async function rank() {
      try { const d = await api('/api/jogos/treno/ranking'); $('#treno-rank').innerHTML = rankHTML(d.ranking || [], (r) => `${r.pontos} presentes`); }
      catch { $('#treno-rank').innerHTML = '<li class="muted">Placar indisponível agora.</li>'; }
    }
    function pista(tickF) {
      const W = cv.width, H = cv.height; ctx.clearRect(0, 0, W, H);
      const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#0B1C38'); g.addColorStop(1, '#16305A'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
      const fw = W / 3; const off = reduced ? 0 : (tickF * 9) % 60;
      for (let f = 0; f < 3; f++) { // telhados: uma faixa por coluna, com telhas passando
        ctx.fillStyle = f % 2 ? '#1D3C6B' : '#1A355F'; ctx.fillRect(f * fw + 6, 0, fw - 12, H);
        ctx.fillStyle = 'rgba(255,255,255,.07)'; for (let y = -60 + off; y < H; y += 60) ctx.fillRect(f * fw + 10, y, fw - 20, 4);
      }
      if (!jogo) return;
      const yDe = (chega) => H - 70 - (chega - tickF) * ((H - 70) / jogo.CH);
      for (const o of jogo.objetos) {
        if (o.pego || o.chega < tickF - 1 || o.chega > tickF + jogo.CH) continue;
        const y = yDe(o.chega); const im = IMG[o.tipo === 'p' ? 'temporada' : 'chamine']; const s = 62;
        if (im.complete) ctx.drawImage(im, o.faixa * fw + fw / 2 - s / 2, y - s / 2, s, s);
      }
      const s = 96; const x = jogo.xVis * fw + fw / 2 - s / 2;
      if (IMG.treno.complete) ctx.drawImage(IMG.treno, x, H - 70 - s / 2, s, s);
      if (jogo.flash > 0) { ctx.fillStyle = `rgba(226,86,108,${jogo.flash / 10})`; ctx.fillRect(0, 0, W, H); jogo.flash -= 1; }
      if (jogo.pausado) { ctx.fillStyle = 'rgba(4,10,22,.6)'; ctx.fillRect(0, 0, W, H); ctx.fillStyle = '#fff'; ctx.font = '600 28px system-ui'; ctx.textAlign = 'center'; ctx.fillText('Pausado', W / 2, H / 2); }
    }
    function mover(d) {
      if (!jogo || jogo.fim || jogo.pausado) return;
      const f = Math.max(0, Math.min(2, jogo.faixa + d)); if (f === jogo.faixa) return;
      jogo.faixa = f; const tk = Math.max(jogo.tick, (jogo.movs.at(-1)?.[0] ?? -1) + 1);
      if (tk < jogo.T) jogo.movs.push([tk, f]);
    }
    function loop(ts) {
      if (!jogo) return;
      if (!jogo.pausado && !jogo.fim) {
        jogo.acc += Math.min(250, ts - (jogo.ultimo || ts)); jogo.ultimo = ts;
        while (jogo.acc >= 1000 / jogo.TPS && !jogo.fim) {
          jogo.acc -= 1000 / jogo.TPS;
          for (const o of jogo.objetos) { // colisões no tick de chegada (igual ao servidor)
            if (o.chega !== jogo.tick || o.faixa !== jogo.faixa) continue;
            if (o.tipo === 'p') { jogo.pontos += 1; o.pego = true; } else { jogo.vidas -= 1; o.pego = true; jogo.flash = 8; if (jogo.vidas === 0) jogo.fim = true; }
          }
          jogo.tick += 1; if (jogo.tick >= jogo.T) jogo.fim = true;
          $('#treno-pontos').textContent = String(jogo.pontos); $('#treno-vidas').textContent = String(jogo.vidas);
          $('#treno-tempo').textContent = tempoFmt(Math.max(0, (jogo.T - jogo.tick) / jogo.TPS));
        }
        jogo.xVis += (jogo.faixa - jogo.xVis) * (reduced ? 1 : 0.35);
      } else jogo.ultimo = ts;
      pista(jogo.tick + (jogo.pausado || jogo.fim ? 0 : jogo.acc / (1000 / jogo.TPS)));
      if (jogo.fim) return terminar();
      raf = requestAnimationFrame(loop);
    }
    async function terminar() {
      cancelAnimationFrame(raf); pausa.disabled = true; const j = jogo;
      if (!j.id) { st.className = 'status ok'; st.textContent = `Treino: ${j.pontos} presentes. Entre com o Discord para valer no placar.`; return; }
      st.className = 'status'; st.textContent = 'Conferindo a corrida no servidor…';
      try {
        const r = await api(`/api/jogos/treno/${j.id}/fim`, { method: 'POST', body: { movimentos: j.movs } });
        st.className = 'status ok'; st.textContent = `Corrida conferida: ${r.pontos} ${r.pontos === 1 ? 'presente' : 'presentes'}${r.vidas === 0 ? ' antes de o trenó cair' : ''}! 🛷`; rank();
      } catch (err) { st.className = 'status err'; st.textContent = err.message; }
    }
    novo.addEventListener('click', async () => {
      cancelAnimationFrame(raf); novo.disabled = true; st.className = 'status';
      try {
        let d;
        if (me.viewer) { d = await api('/api/jogos/treno', { method: 'POST', body: {} }); $('#treno-modo').textContent = 'Corrida registrada'; }
        else { d = { id: null, semente: (Math.random() * 2 ** 31) | 0, ticks: 450, chegada: 24, vidas: 3, tps: 10 }; $('#treno-modo').textContent = 'Modo treino (sem placar)'; }
        jogo = { id: d.id, T: d.ticks, CH: d.chegada, TPS: d.tps, objetos: trenoObjetos(d.semente, d.ticks, d.chegada), tick: 0, acc: 0, ultimo: 0, faixa: 1, xVis: 1, movs: [], pontos: 0, vidas: d.vidas, flash: 0, pausado: false, fim: false };
        $('#treno-pontos').textContent = '0'; $('#treno-vidas').textContent = String(d.vidas);
        pausa.disabled = false; pausa.textContent = 'Pausar'; st.textContent = 'Valendo! ← → trocam de faixa.';
        cv.focus({ preventScroll: true }); raf = requestAnimationFrame(loop);
      } catch (err) { st.className = 'status err'; st.textContent = err.message; }
      finally { novo.disabled = false; }
    });
    function alternarPausa() {
      if (!jogo || jogo.fim) return; jogo.pausado = !jogo.pausado; pausa.textContent = jogo.pausado ? 'Continuar' : 'Pausar';
      st.className = 'status'; st.textContent = jogo.pausado ? 'Pausado.' : 'Valendo!';
    }
    pausa.addEventListener('click', alternarPausa);
    cv.tabIndex = 0;
    addEventListener('keydown', (e) => {
      if (area() !== 'jogos' || $('#jogo-treno').hidden || !jogo || e.target.closest('input,textarea,select')) return;
      if (['ArrowLeft', 'a', 'A'].includes(e.key)) { e.preventDefault(); mover(-1); }
      else if (['ArrowRight', 'd', 'D'].includes(e.key)) { e.preventDefault(); mover(1); }
      else if ((e.key === ' ' || e.key === 'p' || e.key === 'P') && !e.target.closest('button')) { e.preventDefault(); alternarPausa(); }
    });
    $$('[data-treno]').forEach((b) => b.addEventListener('pointerdown', (e) => { e.preventDefault(); mover(Number(b.dataset.treno)); }));
    document.addEventListener('visibilitychange', () => { if (document.hidden && jogo && !jogo.pausado && !jogo.fim) alternarPausa(); });
    pista(0);
    window.RoyalTreno = { estado: () => (jogo ? { tick: jogo.tick, faixa: jogo.faixa, pontos: jogo.pontos, vidas: jogo.vidas, fim: jogo.fim, movs: jogo.movs.length, objetos: jogo.objetos } : null), mover };
    return { rank, pausar() { if (jogo && !jogo.pausado && !jogo.fim) alternarPausa(); } };
  })();

  /* ------------------------------------------ montagem de presentes (Fase I) */
  const PRES_COR = { azul: '#2F6FB3', vermelha: '#C8324A', verde: '#1F6B55', dourada: '#D9A94E', prateada: '#C9D3DE' };
  const PRES_ENF = { estrela: 'estrela', sino: 'notificacoes', floco: 'mais', bengala: 'bengala' };
  const oficina = (() => {
    const form = $('#pres-form'); if (!form) return null;
    const st = $('#pres-status'); const novo = $('#pres-novo'); const pedidoEl = $('#pres-pedido'); const prev = $('#pres-preview'); const btn = $('#pres-embrulhar');
    let jogo = null, ocultar = 0, relogio = 0;
    const escolha = {};
    async function rank() {
      try { const d = await api('/api/jogos/presentes/ranking'); $('#pres-rank').innerHTML = rankHTML(d.ranking || [], (r) => `${r.acertos}/${d.total} · ${tempoFmt(r.segundos)}`); }
      catch { $('#pres-rank').innerHTML = '<li class="muted">Placar indisponível agora.</li>'; }
    }
    const nomeEnf = { estrela: 'estrela', sino: 'sino', floco: 'floco de neve', bengala: 'bengala doce' };
    function bilhete(p) { return `<p class="rw-pres__bilhete"><b>Pedido ${jogo.indice + 1}:</b> caixa <em>${p.caixa}</em>, fita <em>${p.fita}</em> e enfeite <em>${nomeEnf[p.enfeite]}</em>.</p>`; }
    function mostrarPedido(p) {
      clearTimeout(ocultar); pedidoEl.innerHTML = bilhete(p); pedidoEl.classList.remove('is-oculto');
      const ms = document.documentElement.classList.contains('rw-reduce') ? 5000 : 3000;
      ocultar = setTimeout(() => { pedidoEl.classList.add('is-oculto'); pedidoEl.innerHTML = '<p>Bilhete guardado. Agora é com a sua memória!</p>'; }, ms);
      Object.keys(escolha).forEach((k) => delete escolha[k]); $$('input', form).forEach((i) => { i.checked = false; i.closest('label').classList.remove('is-on'); }); atualizar();
    }
    function atualizar() {
      prev.querySelector('.rw-gift__box').style.background = escolha.caixa ? PRES_COR[escolha.caixa] : '';
      prev.querySelector('.rw-gift__fita').style.background = escolha.fita ? PRES_COR[escolha.fita] : '';
      const im = prev.querySelector('.rw-gift__enf'); im.hidden = !escolha.enfeite; if (escolha.enfeite) im.src = `${IC3D}${PRES_ENF[escolha.enfeite]}.webp`;
      prev.classList.toggle('is-vazio', !escolha.caixa);
      btn.disabled = !(jogo && !jogo.fim && escolha.caixa && escolha.fita && escolha.enfeite);
    }
    function opcoes(op) {
      for (const [grupo, lista] of Object.entries(op)) {
        $(`[data-grupo="${grupo}"]`, form).innerHTML = lista.map((v) => `<label class="rw-pres__op"><input type="radio" name="${grupo}" value="${v}"/>${grupo === 'enfeite' ? `<img src="${IC3D}${PRES_ENF[v]}.webp" alt="" width="40" height="40" loading="lazy"/>` : `<i style="background:${PRES_COR[v]}"></i>`}<span>${grupo === 'enfeite' ? nomeEnf[v] : v}</span></label>`).join('');
      }
    }
    form.addEventListener('change', (e) => { if (e.target.name) { escolha[e.target.name] = e.target.value; $$(`input[name="${e.target.name}"]`, form).forEach((i) => i.closest('label').classList.toggle('is-on', i.checked)); atualizar(); } });
    novo.addEventListener('click', async () => {
      if (!me.viewer) { st.className = 'status err'; st.textContent = 'Entre com o Discord para abrir a oficina (os pedidos vêm do servidor).'; return; }
      novo.disabled = true;
      try {
        const d = await api('/api/jogos/presentes', { method: 'POST', body: {} });
        jogo = { id: d.id, indice: d.indice, acertos: 0, seg: 0, fim: false }; opcoes(d.opcoes);
        $('#pres-n').textContent = '1'; $('#pres-acertos').textContent = '0'; $('#pres-tempo').textContent = '0:00';
        clearInterval(relogio); relogio = setInterval(() => { if (jogo && !jogo.fim) { jogo.seg += 1; $('#pres-tempo').textContent = tempoFmt(jogo.seg); } }, 1000);
        st.className = 'status'; st.textContent = ''; mostrarPedido(d.pedido); novo.textContent = 'Recomeçar';
      } catch (err) { st.className = 'status err'; st.textContent = err.message; }
      finally { novo.disabled = false; }
    });
    form.addEventListener('submit', async () => {
      if (btn.disabled || !jogo) return; btn.disabled = true;
      try {
        const r = await api(`/api/jogos/presentes/${jogo.id}/montar`, { method: 'POST', body: { indice: jogo.indice, ...escolha } });
        jogo.acertos = r.acertos; $('#pres-acertos').textContent = String(r.acertos);
        prev.classList.remove('is-certo', 'is-errado'); void prev.offsetWidth; prev.classList.add(r.certo ? 'is-certo' : 'is-errado');
        st.className = 'status' + (r.certo ? ' ok' : ' err');
        st.textContent = r.certo ? 'Embrulho perfeito! 🎁' : `Quase: era caixa ${r.correto.caixa}, fita ${r.correto.fita} e ${nomeEnf[r.correto.enfeite]}.`;
        if (r.concluido) { jogo.fim = true; clearInterval(relogio); pedidoEl.innerHTML = `<p><b>Oficina fechada!</b> ${r.acertos} de 6 presentes certos em ${tempoFmt(r.tempo)}.</p>`; pedidoEl.classList.remove('is-oculto'); rank(); atualizar(); return; }
        jogo.indice = r.indice; $('#pres-n').textContent = String(r.indice + 1); mostrarPedido(r.pedido);
      } catch (err) { st.className = 'status err'; st.textContent = err.message; atualizar(); }
    });
    return { rank };
  })();

  const JOGOS = { quiz: () => quiz, brasao: () => puzzle, enfeites: () => enfeites, treno: () => treno, presentes: () => oficina };
  onArea('jogos', () => { const ab = $('[data-jogo][aria-selected="true"]')?.dataset.jogo; JOGOS[ab]?.()?.rank(); });
  addEventListener('rw:area', (e) => { if (e.detail.area !== 'jogos') { enfeites?.pausar(); treno?.pausar(); } }); // sair da área pausa

  /* --------------------------------------- publicar evento (equipe) */
  $('#ev-form')?.addEventListener('submit', async (e) => {
    e.preventDefault(); const f = e.currentTarget; const b = $('button', f); const st = $('.status', f); b.disabled = true;
    const br = (v) => (v ? `${v}:00-03:00` : null); // horário de Brasília (sem horário de verão desde 2019)
    try {
      let image_id;
      const file = f.banner.files?.[0];
      if (file) {
        if (file.size > 4_000_000) throw new Error('Imagem muito grande (máximo 4 MB).');
        alertStatus(st, 'Enviando o banner…', true);
        const res = await fetch('/api/kingdom/media?kind=event', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': file.type }, body: file });
        const d = await res.json().catch(() => ({})); if (!res.ok) throw new Error(d.detail || 'Não foi possível enviar o banner.');
        image_id = d.id;
      }
      await api('/api/kingdom/admin/event', { method: 'POST', body: { title: f.title.value.trim(), description: f.description.value.trim(), starts_at: br(f.starts_at.value),
        ends_at: br(f.ends_at.value), requisitos: f.requisitos.value.trim(), premiacao: f.premiacao.value.trim(), ...(image_id ? { image_id } : {}) } });
      alertStatus(st, 'Evento publicado!', true); f.reset(); dispatchEvent(new CustomEvent('rw:events-refresh'));
    } catch (err) { alertStatus(st, err.message); }
    finally { b.disabled = false; }
  });

  /* ------------------------------------- Câmara dos Tesouros 3D (Lucky) */
  (() => {
    const host = $('#lucky3d-host'); const on = $('#lucky3d-on'); const ab = $('#lucky3d-abrir'); const rs = $('#lucky3d-reset'); const st = $('#lucky3d-status');
    if (!host || !on) return;
    let view = null, loading = false;
    const gl = (() => { try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch { return false; } })();
    if (!gl) { on.disabled = true; st.textContent = 'Seu navegador não ativou 3D; a imagem mostra a câmara.'; return; }
    const off = () => { view?.dispose(); view = null; ab.disabled = true; rs.hidden = true; on.hidden = false; };
    on.addEventListener('click', async () => {
      if (view || loading) return; loading = true; on.disabled = true; st.className = 'status'; st.textContent = 'Carregando a câmara…';
      try {
        const mod = await import('/assets/royal-world/js/lucky3d.js?v=2026.12.20');
        view = await mod.mountLucky(host, {
          quality: window.RoyalPrefs?.qualidade3d?.() || 'auto',
          onError: () => { off(); st.className = 'status err'; st.textContent = 'O 3D foi interrompido pelo navegador. A imagem continua aqui.'; },
          onOpenEnd: () => { ab.disabled = false; st.textContent = 'Fim da demonstração.'; },
        });
        on.hidden = true; ab.disabled = false; rs.hidden = false; st.textContent = '';
      } catch { st.className = 'status err'; st.textContent = 'Não foi possível carregar o 3D agora. A imagem continua aqui.'; }
      finally { loading = false; on.disabled = false; }
    });
    ab.addEventListener('click', () => { if (view?.abrir()) { ab.disabled = true; st.className = 'status'; st.textContent = 'Demonstração da abertura (ilustrativa).'; } });
    rs.addEventListener('click', () => view?.reset());
    addEventListener('rw:area', (e) => { if (e.detail.area !== 'lucky' && view) off(); }); // sair da área libera a GPU
    window.RoyalLucky3D = { info: () => view?.info() || null };
  })();

  /* ------------------------------------------ Minha sorte (presentes) */
  const presentes = (() => {
    const app = $('#lp-app'); if (!app) return null;
    let filtro = 'pendentes', pagina = 0, carregando = false;
    const lista = $('#lp-list'); const mais = $('#lp-mais'); const st = $('#lp-status');
    const norm = (r) => String(r || '').toLowerCase();
    const quando = (iso) => { try { return new Date(iso).toLocaleDateString('pt-BR', { timeZone: 'America/Sao_Paulo', day: '2-digit', month: 'short', year: 'numeric' }); } catch { return ''; } };
    const item = (p) => `<li class="rw-presente">
        <span class="rw-presente__rar" data-r="${esc(norm(p.rarity))}">${esc(p.rarity === 'unknown' ? 'Prêmio' : p.rarity)}</span>
        <div><b>${esc(p.reward)}</b><small>${esc(p.protocol)} · ${esc(quando(p.created_at))} · ${esc(p.status)}</small></div>
        <div class="rw-presente__acoes">
          ${p.claimable && !p.ticket_url ? `<button type="button" class="btn btn--gold btn--sm" data-lp-pedir="${esc(p.id)}">Pedir entrega</button>` : ''}
          ${p.ticket_url ? `<a class="btn btn--ghost btn--sm" href="${esc(p.ticket_url)}" target="_blank" rel="noopener"><svg><use href="#i-discord"/></svg><span>Abrir ticket</span></a>` : ''}
        </div></li>`;
    async function load(reset = true) {
      if (carregando) return; carregando = true;
      if (reset) { pagina = 0; lista.innerHTML = '<li class="muted">Carregando…</li>'; }
      try {
        const d = await api(`/api/royal/lucky/me?filtro=${encodeURIComponent(filtro)}&pagina=${pagina}`);
        const html = (d.items || []).map(item).join('');
        if (reset) lista.innerHTML = html || '<li class="muted">Nada por aqui neste filtro.</li>'; else lista.insertAdjacentHTML('beforeend', html);
        mais.hidden = !d.has_more; st.textContent = '';
      } catch (err) {
        if (reset) lista.innerHTML = ''; st.className = 'status err';
        st.textContent = err.status === 401 ? 'Entre com o Discord para ver seus presentes.' : err.message;
      } finally { carregando = false; }
    }
    $$('[data-lp-filtro]').forEach((b) => b.addEventListener('click', () => { filtro = b.dataset.lpFiltro; $$('[data-lp-filtro]').forEach((x) => x.setAttribute('aria-selected', String(x === b))); load(); }));
    mais.addEventListener('click', () => { pagina += 1; load(false); });
    lista.addEventListener('click', async (e) => {
      const b = e.target.closest('[data-lp-pedir]'); if (!b) return;
      b.disabled = true; st.className = 'status'; st.textContent = 'Pedindo a entrega…';
      try {
        const r = await api(`/api/royal/lucky/claim/${encodeURIComponent(b.dataset.lpPedir)}`, { method: 'POST', body: {} });
        await load(); // recarrega a lista antes da mensagem, para ela não ser apagada
        st.className = 'status ' + (r.ok ? 'ok' : ''); st.textContent = r.message || (r.ok ? 'Pedido enviado.' : 'Pedido registrado.');
        if (r.ticket_url) st.insertAdjacentHTML('beforeend', ` <a href="${esc(r.ticket_url)}" target="_blank" rel="noopener">Abrir o ticket</a>`);
      } catch (err) { st.className = 'status err'; st.textContent = err.message; b.disabled = false; }
    });
    return { load, show(on) { app.hidden = !on; $('#lp-guest').hidden = on; if (on && area() === 'lucky') load(); } };
  })();
  onArea('lucky', () => { if (me.viewer) presentes?.load(); });

  /* ------------------------------------------------- sessão do visitante */
  addEventListener('rw:viewer', async (e) => {
    me.viewer = e.detail.viewer || null;
    if (me.viewer) { try { me.equipe = !!(await api('/api/portal/eu')).equipe; } catch { me.equipe = false; } }
    $$('[data-staff-form]').forEach((d) => { d.hidden = !me.equipe; });
    tree?.renderSel(); game?.refreshMode(); if (area() === 'colecao') collection?.load();
    presentes?.show(!!me.viewer);
    if (area() === 'royal-tv') tv?.load(); if (area() === 'galeria') museum?.load(); if (area() === 'arvore') tree?.load();
  });
  // A área aberta no carregamento também recebe seus dados
  (handlers[area()] || []).forEach((fn) => fn());
})();
