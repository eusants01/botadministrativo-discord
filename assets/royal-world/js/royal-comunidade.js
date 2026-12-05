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

  /* ------------------------------------------------- sessão do visitante */
  addEventListener('rw:viewer', async (e) => {
    me.viewer = e.detail.viewer || null;
    if (me.viewer) { try { me.equipe = !!(await api('/api/portal/eu')).equipe; } catch { me.equipe = false; } }
    $$('[data-staff-form]').forEach((d) => { d.hidden = !me.equipe; });
    tree?.renderSel(); game?.refreshMode(); if (area() === 'colecao') collection?.load();
    if (area() === 'royal-tv') tv?.load(); if (area() === 'galeria') museum?.load(); if (area() === 'arvore') tree?.load();
  });
  // A área aberta no carregamento também recebe seus dados
  (handlers[area()] || []).forEach((fn) => fn());
})();
