/* Demonstration routes: a presenter's strip above the stage. A route is an
   ordered list of exhibits with a line to say, the record rows to cite, and
   the question to expect. Data: routes.js, generated from routes.json. */
(() => {
  const R = window.LAB_ROUTES || [], REC = window.LAB_RECORD || {}, $ = id => document.getElementById(id);
  const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; };
  const H0 = location.hash; // read before the stage rewrites it
  let route = null, at = 0;
  function show() {
    const box = $('routeBody'); box.textContent = '';
    document.body.dataset.route = route ? '1' : '0';
    if (!route) return;
    const end = at >= route.stops.length, st = route.stops[at];
    $('rPos').textContent = end ? 'closing' : at < 0 ? 'opening' : 'stop ' + (at + 1) + ' of ' + route.stops.length + ' · ' + st.ex.toUpperCase();
    $('rPrev').disabled = at < 0; $('rNext').disabled = end; $('rNext').textContent = at < 0 ? 'Start' : at === route.stops.length - 1 ? 'Finish' : 'Next stop';
    if (at < 0 || end) { box.append(el('p', 'rsay', at < 0 ? route.open : route.close), el('p', 'muted', at < 0 ? 'For: ' + route.who + ' About ' + route.minutes + ' minutes.' : 'End of the route.')); return; }
    box.append(el('p', 'rsay', st.say));
    if (st.cite.length) { const ul = el('ul', 'rcite'); st.cite.forEach(k => { const r = REC[k]; if (!r) return; const li = el('li'); li.append(el('b', null, r.value), ' ' + r.claim + ' ', el('span', 'muted', '(' + r.row + ')')); ul.append(li); }); box.append(ul); }
    const d = el('details'); d.append(el('summary', null, 'Expect: ' + st.ask), el('p', null, st.answer)); box.append(d);
  }
  async function go(i) {
    at = Math.max(-1, Math.min(route.stops.length, i));
    const st = route.stops[at]; if (st) { window.Stage.setDepth(st.depth); await window.Stage.load(st.ex, false); }
    history.replaceState(null, '', '#route-' + route.id + (at >= 0 ? '-' + (at + 1) : '')); show();
    if (st) $('route').scrollIntoView({ block: 'start' });
  }
  async function pick(id, i) { route = R.find(r => r.id === id) || null; $('rPick').value = route ? route.id : ''; if (route) await go(i == null ? -1 : i); else { history.replaceState(null, '', location.pathname + location.search); show(); } }
  window.Demo = {
    async init() {
      const sel = $('rPick'); sel.append(new Option('No route: explore freely', ''));
      R.forEach(r => sel.append(new Option(r.name + ' · ' + r.stops.length + ' stops · ' + r.minutes + ' min', r.id)));
      sel.onchange = () => pick(sel.value); $('rPrev').onclick = () => go(at - 1); $('rNext').onclick = () => go(at + 1);
      addEventListener('keydown', e => { if (!route || /INPUT|SELECT|TEXTAREA/.test(e.target.tagName)) return; if (e.key === ']') go(at + 1); if (e.key === '[') go(at - 1); if (e.key === 'n') window.Stage.tourNext(); });
      const m = /^#route[-=]([a-z]+)(?:[-,](\d+))?/.exec(H0); show();
      if (m) await pick(m[1], m[2] ? +m[2] - 1 : -1);
    },
    get route() { return route; }, get at() { return at; }, go, pick,
  };
})();
