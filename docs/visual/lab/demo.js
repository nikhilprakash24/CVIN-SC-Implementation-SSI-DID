/* Demonstration routes: a presenter's strip above the stage. A route is an
   ordered list of exhibits with a line to say, the record rows to cite, and
   the question to expect. Data: routes.js, generated from routes.json. */
(() => {
  const R = window.LAB_ROUTES || [], REC = window.LAB_RECORD || {}, $ = id => document.getElementById(id);
  const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; };
  const H0 = location.hash; // read before the stage rewrites it
  const EXQ = id => { const e = (window.EXHIBITS || []).find(x => x.id === id); return e ? e.q : ''; }, sleep = ms => new Promise(r => setTimeout(r, ms));
  let route = null, at = 0, showOn = false, auto = false, busy = false, t0 = 0, pace = 1;
  function show() {
    const box = $('routeBody'); box.textContent = '';
    document.body.dataset.route = route ? '1' : '0';
    document.body.dataset.card = route && (at < 0 || at >= route.stops.length) ? '1' : '0';
    if (!route) return;
    const end = at >= route.stops.length, st = route.stops[at];
    $('rPos').textContent = end ? 'closing' : at < 0 ? 'opening' : 'stop ' + (at + 1) + ' of ' + route.stops.length + ' · ' + st.ex.toUpperCase();
    $('rPrev').disabled = at < 0; $('rNext').disabled = end; $('rNext').textContent = at < 0 ? 'Start' : at === route.stops.length - 1 ? 'Finish' : 'Next stop';
    if (at < 0 || end) { box.append(el('p', 'rtitle', at < 0 ? route.name : 'To take away'), el('p', 'rsay card', at < 0 ? route.open : route.close));
      if (at < 0) { const ol = el('ol', 'rstops'); route.stops.forEach(x => { const li = el('li'); li.append(el('b', null, x.ex.toUpperCase()), ' ' + EXQ(x.ex)); ol.append(li); }); box.append(ol); }
      box.append(el('p', 'muted rfor', at < 0 ? 'For: ' + route.who + ' About ' + route.minutes + ' minutes.' : 'End of the route.')); return; }
    box.append(el('p', 'rsay', st.say));
    if (st.cite.length) { const ul = el('ul', 'rcite'); st.cite.forEach(k => { const r = REC[k]; if (!r) return; const li = el('li'); li.append(el('b', null, r.value), ' ' + r.claim + ' ', el('span', 'muted', '(' + r.row + ')')); ul.append(li); }); box.append(ul); }
    const d = el('details'); d.append(el('summary', null, 'Expect: ' + st.ask), el('p', null, st.answer)); box.append(d);
  }
  async function go(i) {
    at = Math.max(-1, Math.min(route.stops.length, i));
    document.body.dataset.card = at < 0 || at >= route.stops.length ? '1' : '0'; // the stage must be laid out before it loads
    const st = route.stops[at]; if (st) { window.Stage.setDepth(showOn ? 'walk' : st.depth); await window.Stage.load(st.ex, false); sizeRoad(); }
    history.replaceState(null, '', '#route-' + route.id + (at >= 0 ? '-' + (at + 1) : '')); show();
    if (st) $('route').scrollIntoView({ block: 'start' });
  }
  /* ---------- show mode: one screen for the room, one key to advance ---------- */
  /* in show mode the road takes whatever height keeps the headline number on screen */
  function sizeRoad() {
    const ex = window.Stage.ex, cv = $('road'); if (!ex) return; const base = ex.h || 260; let h = base;
    if (showOn && cv.clientWidth) { const rest = $('heroBox').getBoundingClientRect().bottom + scrollY - cv.clientHeight; h = Math.round(Math.max(base * 1.15, Math.min(base * 1.8, innerHeight - rest - 14))); }
    cv.dataset.h = h; window.Stage.render();
  }
  function clock() {
    const s = showOn && t0 ? Math.floor((Date.now() - t0) / 1000) : 0, c = $('rClock');
    c.textContent = showOn && route ? Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0') + ' of ' + route.minutes + ':00' : '';
    c.classList.toggle('over', !!route && s > route.minutes * 60);
  }
  async function setShow(on) {
    showOn = on; document.body.dataset.show = on ? '1' : '0'; $('rShow').textContent = on ? 'Leave show' : 'Show mode';
    if (!on) { auto = false; document.body.dataset.auto = '0'; }
    if (on && !route) await pick(R[0].id); else if (route && at >= 0 && at < route.stops.length) await go(at);
    if (on) { t0 = Date.now(); scrollTo(0, 0); }
    sizeRoad(); clock();
  }
  /* one press: the next tour step, or the next stop when the tour is done */
  async function advance() {
    if (busy || !route) return false; busy = true;
    try { if (at >= route.stops.length) return false; if (at < 0 || !(await window.Stage.tourNext())) await go(at + 1); return true; } finally { busy = false; }
  }
  async function autoplay(on) {
    auto = on == null ? !auto : on; document.body.dataset.auto = auto ? '1' : '0';
    while (auto && route && at < route.stops.length) {
      await advance();
      const card = at < 0 || at >= route.stops.length, cap = $('caption').textContent.length;
      await sleep(pace * (card ? 4000 : Math.min(7000, 1500 + 45 * cap)));
    }
    auto = false; document.body.dataset.auto = '0';
  }
  function notes() { document.body.dataset.notes = document.body.dataset.notes === '1' ? '0' : '1'; }
  function full() { try { const p = document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen(); if (p && p.catch) p.catch(() => {}); } catch (e) { /* refused by the frame */ } }
  async function pick(id, i) { route = R.find(r => r.id === id) || null; $('rPick').value = route ? route.id : ''; if (route) await go(i == null ? -1 : i); else { history.replaceState(null, '', location.pathname + location.search); show(); } }
  window.Demo = {
    async init() {
      const sel = $('rPick'); sel.append(new Option('No route: explore freely', ''));
      R.forEach(r => sel.append(new Option(r.name + ' · ' + r.stops.length + ' stops · ' + r.minutes + ' min', r.id)));
      sel.onchange = () => pick(sel.value); $('rPrev').onclick = () => go(at - 1); $('rNext').onclick = () => go(at + 1);
      $('rShow').onclick = () => setShow(!showOn); $('rAuto').onclick = () => autoplay(); $('rNotes').onclick = notes; $('rFull').onclick = full; setInterval(clock, 1000); addEventListener('resize', () => showOn && sizeRoad());
      addEventListener('keydown', e => {
        if (/INPUT|SELECT|TEXTAREA/.test(e.target.tagName) || e.ctrlKey || e.metaKey || e.altKey) return;
        if (e.key === 's') return setShow(!showOn);
        if (showOn) {
          if (['ArrowRight', 'PageDown', ' '].includes(e.key)) { e.preventDefault(); return advance(); }
          if (['ArrowLeft', 'PageUp'].includes(e.key)) { e.preventDefault(); return go(at - 1); }
          if (e.key === 'p') return notes(); if (e.key === 'a') return autoplay(); if (e.key === 'f') return full(); if (e.key === 'Escape') return setShow(false);
        }
        if (!route) return; if (e.key === ']') go(at + 1); if (e.key === '[') go(at - 1); if (e.key === 'n') window.Stage.tourNext(); });
      const m = /^#route[-=]([a-z]+)(?:[-,](\d+))?/.exec(H0); show();
      if (m) await pick(m[1], m[2] ? +m[2] - 1 : -1);
    },
    get route() { return route; }, get at() { return at; }, get showOn() { return showOn; }, get auto() { return auto; }, set pace(v) { pace = v; }, go, pick, setShow, advance, autoplay,
  };
})();
