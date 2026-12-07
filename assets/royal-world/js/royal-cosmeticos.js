/* ==========================================================================
   ROYAL CHRISTMAS WORLD 2026 · Cosméticos do perfil
   - Editor “Seu visual” no Meu perfil (títulos, molduras, banners)
   - Decora qualquer cartão de perfil (.pcard[data-uid]) com o que a pessoa
     equipou, sempre validado no servidor (cargo atual + privacidade).
   ========================================================================== */
(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const ICON_DIR = '/assets/royal-world/cosmeticos/';
  const EXCL = { cgex: 'Corregedoria Geral do Exército', afex: 'Afiliados do Exército Brasileiro', judiciario: 'Poder Judiciário', influenciador: 'Influenciador', booster: 'Booster' };
  // títulos de temporada usam ícones do próprio sprite
  const SEASON_ICON = { 'estrela-inverno': 'i-snow', 'coracao-royal': 'i-heart', 'guardiao-luzes': 'i-star', 'mensageiro-natal': 'rw-correio', 'lenda-neve': 'i-snow', 'encanto-imperial': 'i-crown', 'aurora-dourada': 'i-star', 'eterno-royal': 'i-crown' };
  const local = { get(k) { try { return localStorage.getItem(k); } catch { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch { /* */ } } };
  if (local.get('rwc:animar') === 'nao') document.documentElement.classList.add('rwc-static');

  async function api(path, { method = 'GET', body } = {}) {
    const res = await fetch(path, { method, credentials: 'same-origin', headers: body ? { 'Content-Type': 'application/json' } : undefined, body: body ? JSON.stringify(body) : undefined });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) { const e = new Error(typeof data.detail === 'string' ? data.detail : 'Não foi possível concluir agora.'); e.status = res.status; throw e; }
    return data;
  }

  /* ---------------------------------------------------- peças visuais */
  // Arte oficial animada (ferramentas/animar_cosmeticos.py). Afiliados usa o emblema e o banner em CSS.
  const ARTE = new Set(['cgex', 'judiciario', 'influenciador', 'booster']);
  const reduz = matchMedia('(prefers-reduced-motion: reduce)');
  const semAnim = () => document.documentElement.classList.contains('rwc-static') || reduz.matches;
  const iconSrc = (id) => (ARTE.has(id) ? `${ICON_DIR}icones/${id}${semAnim() ? '-estatico' : ''}.webp` : `${ICON_DIR}${id}.png`);
  const titleIcon = (id) => (EXCL[id] ? `<img class="rwc-title__ic" data-rwc-ic="${esc(id)}" src="${iconSrc(id)}" alt="" />`
    : `<svg class="rwc-title__ic" aria-hidden="true"><use href="#${SEASON_ICON[id] || 'i-star'}"/></svg>`);
  const titleHTML = (id, nome) => `<span class="rwc-title rwc-title--${esc(id)}" role="note" aria-label="Título: ${esc(nome)}">${titleIcon(id)}<span class="rwc-title__txt">${esc(nome)}</span></span>`;
  function bannerHTML(id, { mini = false } = {}) {
    if (!ARTE.has(id)) return `<div class="rwc-banner rwc-banner--${esc(id)}" aria-hidden="true"><span class="rwc-banner__txt">${esc(EXCL[id] || '')}</span><img class="rwc-banner__ic" src="${ICON_DIR}${esc(id)}.png" alt="" /></div>`;
    const b = `${ICON_DIR}banners/${id}`;
    const vid = mini ? '' : `<video class="rwc-banner__art" data-rwc-vid muted loop playsinline preload="none" poster="${b}.webp" ${semAnim() ? 'hidden' : ''}><source src="${b}.webm" type="video/webm"/><source src="${b}.mp4" type="video/mp4"/></video>`;
    return `<div class="rwc-banner rwc-banner--arte rwc-banner--${esc(id)}" aria-hidden="true"><img class="rwc-banner__art" src="${b}.webp" alt="" />${vid}</div>`;
  }
  const badgeHTML = (id) => `<span class="rwc-badge" aria-hidden="true"><img data-rwc-ic="${esc(id)}" src="${iconSrc(id)}" alt="" /></span>`;
  // O vídeo do banner só carrega e toca enquanto aparece na tela.
  const io = 'IntersectionObserver' in window ? new IntersectionObserver((ents) => {
    for (const e of ents) { const v = e.target; if (e.isIntersecting && !semAnim()) v.play().catch(() => {}); else v.pause(); }
  }, { rootMargin: '80px' }) : null;
  const watch = (root) => root.querySelectorAll('video[data-rwc-vid]').forEach((v) => io?.observe(v));
  function refreshMotion() {
    const off = semAnim();
    document.querySelectorAll('img[data-rwc-ic]').forEach((im) => { im.src = iconSrc(im.dataset.rwcIc); });
    document.querySelectorAll('video[data-rwc-vid]').forEach((v) => { v.hidden = off; if (off) v.pause(); else { io?.unobserve(v); io?.observe(v); } });
  }
  reduz.addEventListener?.('change', refreshMotion);
  addEventListener('rw:prefs', refreshMotion); // Configurações → Animações do portal
  let NOMES = {}; // id → nome do título (preenchido pelo catálogo; tem padrão abaixo)
  const PADRAO = { cgex: 'Sentinela da Corregedoria', afex: 'Aliado de Honra', judiciario: 'Guardião da Justiça', influenciador: 'Estrela em Ascensão', booster: 'Impulso Royal',
    'estrela-inverno': 'Estrela de Inverno', 'coracao-royal': 'Coração da Royal', 'guardiao-luzes': 'Guardião das Luzes', 'mensageiro-natal': 'Mensageiro do Natal',
    'lenda-neve': 'Lenda da Neve', 'encanto-imperial': 'Encanto Imperial', 'aurora-dourada': 'Aurora Dourada', 'eterno-royal': 'Eterno Royal' };
  const nomeTitulo = (id) => NOMES[id] || PADRAO[id] || id;

  /* -------------------------------------------- decorar cartões de perfil */
  const cache = new Map(); // uid → {t, data}
  async function cosmeticsOf(uid) {
    const c = cache.get(uid); if (c && Date.now() - c.t < 60000) return c.data;
    const p = api('/api/cosmeticos/de/' + encodeURIComponent(uid)).catch(() => ({}));
    cache.set(uid, { t: Date.now(), data: p });
    return p;
  }
  function apply(card, eq) {
    if (!eq) return;
    card.querySelector('.rwc-title')?.remove();
    const av = card.querySelector('.pcard__av');
    if (av) { av.querySelector('.rwc-badge')?.remove(); delete av.dataset.rwframe; }
    if (eq.moldura && av) { av.dataset.rwframe = eq.moldura; av.dataset.fx = 'none'; av.insertAdjacentHTML('beforeend', badgeHTML(eq.moldura)); }
    const bn = card.querySelector('.pcard__banner');
    if (bn) { bn.querySelector('.rwc-banner')?.remove(); const img = bn.querySelector('img'); if (img) img.hidden = !!eq.banner; if (eq.banner) { bn.insertAdjacentHTML('afterbegin', bannerHTML(eq.banner)); watch(bn); } }
    if (eq.titulo) {
      const anchor = card.querySelector('.user');
      anchor?.insertAdjacentHTML('afterend', `<div>${titleHTML(eq.titulo, nomeTitulo(eq.titulo))}</div>`);
    }
  }
  let preview = null; // pré-visualização do editor (antes de salvar)
  async function decorate(card) {
    const uid = card.dataset.uid; if (!uid) return;
    const mine = card.closest('#me-card');
    const eq = mine && preview ? preview : await cosmeticsOf(uid);
    if (card.isConnected) apply(card, eq);
  }
  new MutationObserver((muts) => {
    for (const m of muts) for (const n of m.addedNodes) {
      if (n.nodeType !== 1) continue;
      if (n.matches?.('.pcard[data-uid]')) decorate(n);
      n.querySelectorAll?.('.pcard[data-uid]').forEach(decorate);
    }
  }).observe(document.body, { childList: true, subtree: true });
  $$('.pcard[data-uid]').forEach(decorate);

  /* ------------------------------------------------------- editor */
  const box = $('#rwc-editor');
  let cat = null, eq = null, uid = null;
  function opt(tipo, it) {
    const locked = !it.disponivel;
    const checked = (eq[tipo] || '') === (it.id || '');
    let vis = '';
    if (tipo === 'titulo') vis = it.id ? titleHTML(it.id, it.nome) : '<span class="rwc-lock">Sem título especial</span>';
    if (tipo === 'moldura') vis = it.id ? `<span class="pcard__av rwc-mini-av" data-rwframe="${esc(it.id)}"><span class="initials">Eu</span>${badgeHTML(it.id)}</span>` : '<span class="pcard__av rwc-mini-av"><span class="initials">Eu</span></span>';
    if (tipo === 'banner') vis = it.id ? `<div class="rwc-mini-banner">${bannerHTML(it.id, { mini: true })}</div>` : '<div class="rwc-mini-banner" style="background:#151b2a"></div>';
    return `<label class="rwc-opt${locked ? ' is-locked' : ''}"><input type="radio" name="rwc-${tipo}" value="${esc(it.id || '')}" ${checked ? 'checked' : ''} ${locked ? 'disabled' : ''} />
      ${vis}<span><b>${esc(it.id ? it.nome : 'Nenhum')}</b><br><small>${locked ? `🔒 Exclusivo de quem tem o cargo ${esc(it.cargo)}` : (it.cargo ? `Exclusivo · ${esc(it.cargo)}` : (it.id ? 'Título de temporada' : 'Usa o visual padrão do perfil'))}</small></span></label>`;
  }
  function render() {
    const grupo = (tipo, titulo) => `<fieldset class="rwc-group"><legend>${titulo}</legend><div class="rwc-opts">${[{ id: '', nome: 'Nenhum', disponivel: true }, ...cat[tipo]].map((it) => opt(tipo, it)).join('')}</div></fieldset>`;
    box.innerHTML = `<h3>Seu visual</h3><p>Títulos, molduras e banners animados. Os conjuntos exclusivos aparecem para quem tem o cargo no Discord e saem do perfil sozinhos se o cargo sair. São só aparência: não dão cargo nem permissão.</p>
      ${grupo('titulo', 'Título animado')}${grupo('moldura', 'Moldura animada')}${grupo('banner', 'Banner animado')}
      <div class="rwc-actions"><button type="button" class="btn btn--gold" id="rwc-save"><svg><use href="#i-check"/></svg><span>Salvar visual</span></button>
      <label class="toggle"><input type="checkbox" id="rwc-anim" ${document.documentElement.classList.contains('rwc-static') ? '' : 'checked'} /><span class="toggle__ui" aria-hidden="true"></span><span>Animar títulos e molduras neste aparelho</span></label>
      <p class="status" id="rwc-status" role="status"></p></div>`;
  }
  function current() { const v = (t) => (box.querySelector(`input[name="rwc-${t}"]:checked`)?.value || null); return { titulo: v('titulo'), moldura: v('moldura'), banner: v('banner') }; }
  function previewMine() { preview = current(); const card = $('#me-card .pcard'); if (card) apply(card, preview); }
  async function loadEditor() {
    if (!box) return;
    try {
      const d = await api('/api/cosmeticos'); cat = d.catalogo; eq = { titulo: d.equipado.titulo || '', moldura: d.equipado.moldura || '', banner: d.equipado.banner || '' };
      cat.titulo.forEach((t) => { NOMES[t.id] = t.nome; });
      box.hidden = false; render();
    } catch { box.hidden = true; }
  }
  box?.addEventListener('change', (e) => {
    if (e.target.id === 'rwc-anim') { const on = e.target.checked; document.documentElement.classList.toggle('rwc-static', !on); local.set('rwc:animar', on ? 'sim' : 'nao'); refreshMotion(); return; }
    if (e.target.name?.startsWith('rwc-')) previewMine();
  });
  box?.addEventListener('click', async (e) => {
    if (!e.target.closest('#rwc-save')) return;
    const b = $('#rwc-save'); const st = $('#rwc-status'); b.disabled = true; st.className = 'status'; st.textContent = 'Salvando…';
    try {
      const r = await api('/api/cosmeticos', { method: 'PUT', body: current() });
      eq = { titulo: r.equipado.titulo || '', moldura: r.equipado.moldura || '', banner: r.equipado.banner || '' };
      cache.delete(uid); preview = null; st.className = 'status ok'; st.textContent = 'Visual salvo! Já aparece no seu perfil público.';
      const card = $('#me-card .pcard'); if (card) decorate(card);
    } catch (err) { st.className = 'status err'; st.textContent = err.message; }
    finally { b.disabled = false; }
  });
  addEventListener('rw:viewer', (e) => { uid = e.detail.viewer?.id || null; if (uid) loadEditor(); else if (box) box.hidden = true; });
  window.RoyalCosmeticos = { titleHTML, bannerHTML, badgeHTML };
})();
