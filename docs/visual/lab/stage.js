/* CVIN interaction lab: stage. Picker, depth switch, tour, views, stills. */
window.Stage = (() => {
  const $ = id => document.getElementById(id);
  const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  const raf = () => new Promise(r => requestAnimationFrame(r));
  const EX = window.EXHIBITS;
  let W = null, ex = null, running = false, gen = 0, selected = null, tourI = -1, chain = Promise.resolve(), depth = 'walk', touring = false;
  const knob = { n: 12, share: 50, range: 160, k: 10, rot: 50, seed: 6 };
  const KNOBS = {
    n: ['Vehicles', 4, 24, 1, v => v], share: ['SSI share', 0, 100, 10, v => v + '%'], range: ['Radio range', 80, 300, 10, v => v + ' m'],
    k: ['Status re-check every', [[1, 'message'], [3, '3 messages'], [10, '10 messages'], [30, '30 messages'], [0, 'never']]],
    rot: ['Certificate rotation', [[20, '20 messages'], [50, '50 messages'], [100, '100 messages']]], seed: ['Seed', 1, 30, 1, v => v],
  };
  const opt = () => Object.assign({}, knob, { share: knob.share / 100 });
  const T = () => (chain = chain.then(() => W && Lab.tick(W)).catch(e => { console.error(e); }));
  const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };

  /* ---------- load an exhibit ---------- */
  async function load(id, keepDepth) {
    const my = ++gen; running = false; touring = false; $('bRun').textContent = 'Run';
    ex = EX.find(e => e.id === id) || EX[0];
    if (!keepDepth) Object.assign(knob, { n: 12, share: 50, range: 160, k: 10, rot: 50, seed: 6 }, ex.defaults || {});
    document.body.dataset.ex = ex.id;
    const pn = Object.assign({ seq: 1, log: 1, lat: 1, mat: 1, road: 1 }, ex.panels || {});
    for (const k in pn) document.body.dataset['p' + k] = pn[k] ? '1' : '0';
    document.body.dataset.pextra = ex.extra ? '1' : '0';
    $('pick').value = ex.id; $('exNo').textContent = ex.id.toUpperCase() + ' · ' + ex.kind;
    $('q').textContent = ex.q; $('cast').textContent = ex.cast; $('limit').textContent = ex.limit;
    $('extraTitle').textContent = ex.extraTitle || ''; $('extraDom').textContent = '';
    $('road').dataset.h = ex.h || 260; $('legend').textContent = '';
    (ex.legend || [['--ssi', 'SSI'], ['--pki', 'PKI'], ['--spray', 'rejected, revoked or attacker']]).forEach(l => { const s = el('span'); const i = el('i', 'sw'); i.style.background = 'var(' + l[0] + ')'; s.append(i, l[1]); $('legend').append(s); });
    buildKnobs(); buildActions(false); buildRecord();
    $('status').textContent = 'Setting up keys and credentials…'; $('log').textContent = ''; selected = null; tourI = -1; setCaption();
    if (!Lab.ready()) { $('status').textContent = 'The cryptography libraries did not load. Check the network and reload.'; return; }
    ex.state = {};
    const w = await Lab.makeWorld(ex, opt());
    if (my !== gen) return;
    W = w; W.onEvent = logEv; W.yield = async () => { render(); await raf(); };
    $('status').textContent = 'Ready. Seed ' + knob.seed + '. Signatures are real, timings are this browser\'s.';
    buildActions(true); drawLane(null); render(); setHash();
  }
  function buildKnobs() {
    const box = $('knobs'); box.textContent = '';
    (ex.knobs || []).forEach(k => {
      const d = KNOBS[k], lab = el('label'); lab.append(d[0] + ' ');
      if (Array.isArray(d[1])) {
        const s = el('select'); d[1].forEach(o => { const op = el('option', null, o[1]); op.value = o[0]; s.append(op); }); s.value = knob[k];
        s.onchange = () => { knob[k] = +s.value; if (W) W.opt.k = knob.k, W.opt.rot = knob.rot; }; lab.append(s);
      } else {
        const out = el('output', null, d[4](knob[k])), r = el('input'); r.type = 'range'; r.min = d[1]; r.max = d[2]; r.step = d[3]; r.value = knob[k];
        r.oninput = () => { knob[k] = +r.value; out.textContent = d[4](r.value); if (k === 'range') { if (W) W.opt.range = knob.range; render(); } };
        r.onchange = () => { if (k !== 'range') load(ex.id, true); };
        lab.append(out, r);
      }
      box.append(lab);
    });
  }
  function buildActions(on) {
    const box = $('actions'); box.textContent = '';
    (ex.actions || []).forEach(a => {
      const b = el('button', a.plain ? '' : 'atk', a.label); b.disabled = !on; b.title = a.help || '';
      b.onclick = () => act(a.id); box.append(b);
    });
    $('actHelp').textContent = (ex.actions || []).map(a => a.label + ': ' + a.help).join(' ');
    ['bRun', 'bStep', 'bReset', 'bNext', 'bTour', 'bStill'].forEach(i => $(i).disabled = !on);
  }
  function buildRecord() {
    const t = $('record'); t.textContent = '';
    const h = el('tr'); ['Row', 'Claim', 'Value', 'Read from'].forEach(x => h.append(el('th', null, x))); t.append(h);
    (ex.record || []).forEach(k => {
      const r = window.LAB_RECORD[k]; if (!r) { console.error('no record key ' + k); return; }
      const tr = el('tr'); tr.append(el('td', 'num', r.row), el('td', null, r.claim), el('td', 'num val', r.value), el('td', 'src', r.src)); t.append(tr);
    });
    $('recordNone').textContent = ex.recordNote || ((ex.record || []).length ? '' : 'This exhibit has no register row. It is an illustration only.');
  }
  async function act(id) {
    const a = ex.actions.find(x => x.id === id); if (!a || !W) return;
    W.queue.push(a.run);
    if (!running) { await T(); render(); }
  }

  /* ---------- run, tour ---------- */
  async function loop() { const my = gen; while (running && my === gen) { await T(); render(); await raf(); } }
  async function advance(sec, until) { const my = gen, end = W.t + sec; while (my === gen && W.t < end - 1e-6 && !(until && until(W))) { await T(); render(); await raf(); } }
  function setCaption() {
    const s = ex && ex.script || [];
    $('tourPos').textContent = s.length ? (tourI < 0 ? 'Tour: ' + s.length + ' steps' : 'Step ' + (tourI + 1) + ' of ' + s.length) : 'No tour';
    $('caption').textContent = tourI < 0 ? (ex ? ex.sentence : '') : s[tourI].cap;
    $('bNext').textContent = tourI < 0 ? 'Start tour' : tourI >= s.length - 1 ? 'Tour done' : 'Next step';
  }
  async function tourNext() {
    const s = ex.script || []; if (tourI >= s.length - 1 || touring) return false;
    touring = true; running = false; $('bRun').textContent = 'Run';
    tourI++; setCaption(); const st = s[tourI];
    if (st.do) W.queue.push(st.do);
    await advance(st.run == null ? 2 : st.run, st.until);
    if (st.after) { W.queue.push(st.after); await T(); }
    render(); touring = false; return true;
  }
  async function playTour(onStep) { while (await tourNext()) { if (onStep) await onStep(tourI, ex.script[tourI]); else await new Promise(r => setTimeout(r, 900)); } }

  /* ---------- log and sequence ---------- */
  function logEv(ev) {
    const d = el('div');
    d.textContent = ev.note ? ev.t.toFixed(1).padStart(6) + 's  ' + ev.note
      : ev.t.toFixed(1).padStart(6) + 's  ' + ev.from + ' > ' + ev.to + '  ' + ev.type + ' ' + ev.stack.toUpperCase() + '  ' +
        (ev.tag ? '[' + ev.tag.kind + '] ' : '') + (ev.ok ? (ev.mode === 'first' ? 'first contact ok' : 'accepted') : 'REJECT ' + ev.why) + '  ' + ev.ms.toFixed(2) + ' ms';
    d._ev = ev;
    if (!ev.note) d.onclick = () => { selected = ev; drawLane(ev); paintLog(); };
    $('log').prepend(d); while ($('log').children.length > 140) $('log').lastChild.remove();
    if (!ev.note && (!selected || ev.tag || !ev.ok || ev.type !== 'BSM')) { selected = ev; drawLane(ev); }
    paintLog();
  }
  function paintLog() {
    for (const d of $('log').children) { const e = d._ev; d.className = (e.cls || '') + (e.note ? '' : (e.tag && e.ok) ? ' find' : !e.ok ? ' rej' : '') + (e === selected ? ' sel' : ''); }
  }
  const NS = 'http://www.w3.org/2000/svg';
  const sv = (tag, at, text) => { const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); if (text != null) e.textContent = text; return e; };
  function drawLane(ev) {
    const svg = $('lane'); svg.textContent = '';
    const lanes = [['tx', 'SENDER'], ['rx', 'RECEIVER'], ['cache', 'RX CACHE'], ['status', 'STATUS LIST'], ['ledger', 'LEDGER']];
    const X = {}; lanes.forEach((l, i) => X[l[0]] = 60 + i * 130);
    const n = ev ? ev.stages.length : 4, H = 78 + n * 34 + 30;
    svg.setAttribute('viewBox', '0 0 640 ' + H);
    const ink = css('--ink'), muted = css('--muted'), spray = css('--spray'), line = css('--line');
    lanes.forEach(l => {
      svg.append(sv('text', { x: X[l[0]], y: 16, 'text-anchor': 'middle', 'font-size': 11, 'font-weight': 700, 'letter-spacing': 1 }, l[1]));
      svg.append(sv('line', { x1: X[l[0]], x2: X[l[0]], y1: 46, y2: H - 26, stroke: l[0] === 'ledger' ? line : muted, 'stroke-width': 1, 'stroke-dasharray': l[0] === 'ledger' ? '2 5' : '' }));
    });
    svg.append(sv('text', { x: 636, y: H - 8, 'text-anchor': 'end', 'font-size': 9.5, style: 'fill:' + muted }, 'ledger: not contacted per message'));
    if (!ev) { svg.append(sv('text', { x: 320, y: 110, 'text-anchor': 'middle', 'font-size': 12, style: 'fill:' + muted }, 'Run the exhibit to see a message here.')); return; }
    svg.append(sv('text', { x: X.tx, y: 32, 'text-anchor': 'middle', 'font-size': 11, style: 'fill:' + (ev.tag ? spray : ink) }, ev.from));
    svg.append(sv('text', { x: X.rx, y: 32, 'text-anchor': 'middle', 'font-size': 11 }, ev.to));
    svg.append(sv('text', { x: X.status, y: 32, 'text-anchor': 'middle', 'font-size': 9.5, style: 'fill:' + muted }, 'local copy'));
    ev.stages.forEach((s, i) => {
      const y = 66 + i * 34, col = s.fail ? spray : s.sep ? muted : ink;
      if (s.sep) { svg.append(sv('line', { x1: 20, x2: 620, y1: y, y2: y, stroke: line })); svg.append(sv('text', { x: 24, y: y - 5, 'font-size': 10, style: 'fill:' + muted }, s.label)); return; }
      if (s.a === s.b) {
        svg.append(sv('rect', { x: X[s.a] - 5, y: y - 9, width: 10, height: 18, fill: col }));
        svg.append(sv('text', { x: X[s.a] + 12, y: y - 1, 'font-size': 10.5, style: 'fill:' + col }, (i + 1) + '  ' + s.label));
        if (s.ms != null) svg.append(sv('text', { x: X[s.a] + 12, y: y + 12, 'font-size': 10, style: 'fill:' + muted }, s.ms.toFixed(2) + ' ms'));
      } else {
        const x1 = X[s.a], x2 = X[s.b], dir = x2 > x1 ? 1 : -1;
        svg.append(sv('line', { x1, x2: x2 - dir * 7, y1: y, y2: y, stroke: col, 'stroke-width': s.dash ? 1.2 : 2, 'stroke-dasharray': s.dash ? '5 4' : '' }));
        svg.append(sv('path', { d: `M${x2} ${y} l${-dir * 8} -4.5 v9 z`, fill: col }));
        svg.append(sv('text', { x: Math.min(x1, x2) + 6, y: y - 6, 'font-size': 10.5, style: 'fill:' + col }, (i + 1) + '  ' + s.label));
      }
      if (s.fail) svg.append(sv('text', { x: 634, y: y + 12, 'text-anchor': 'end', 'font-size': 11, 'font-weight': 700, style: 'fill:' + spray }, 'REJECT: ' + ev.why));
    });
    if (ev.ok) svg.append(sv('text', { x: 634, y: H - 30, 'text-anchor': 'end', 'font-size': 11, 'font-weight': 700, style: 'fill:' + (ev.tag ? spray : css('--ok')) },
      'ACCEPTED' + (ev.tag ? ' (attack passed every check)' : ', ' + (ev.mode === 'first' ? 'first contact' : 'cached')) + '  total ' + ev.ms.toFixed(2) + ' ms'));
  }

  /* ---------- drawing ---------- */
  function fit(cv, hOverride) {
    if (!cv.dataset.h) cv.dataset.h = cv.getAttribute('height');
    const r = devicePixelRatio || 1, w = cv.clientWidth, h = hOverride || +cv.dataset.h;
    if (cv.width !== Math.round(w * r) || cv.height !== Math.round(h * r)) { cv.width = Math.round(w * r); cv.height = Math.round(h * r); cv.style.height = h + 'px'; }
    const g = cv.getContext('2d'); g.setTransform(r, 0, 0, r, 0, 0); g.clearRect(0, 0, w, h); return [g, w, h];
  }
  const colors = () => ({ ink: css('--ink'), muted: css('--muted'), line: css('--line'), paper: css('--paper'), paper2: css('--paper2'), ssi: css('--ssi'), pki: css('--pki'), spray: css('--spray'), ok: css('--ok'), mono: css('--mono') });
  function drawRoad() {
    if (!ex || ex.panels && ex.panels.road === 0) return;
    const [g, w, h] = fit($('road')), C = colors(), b = ex.bounds, pad = 24;
    if (w < 2 * pad + 20) return; // hidden or not laid out yet
    let sx = (w - 2 * pad) / (b[2] - b[0]), sy = (h - 2 * pad) / (b[3] - b[1]);
    if (!ex.stretch) sx = sy = Math.min(sx, sy);
    const ox = (w - sx * (b[2] - b[0])) / 2 - b[0] * sx, oy = (h - sy * (b[3] - b[1])) / 2 - b[1] * sy;
    const P = p => [ox + p[0] * sx, oy + p[1] * sy];
    if (ex.drawBg) ex.drawBg(g, P, sx, W, C, w, h);
    if (!W) return;
    if (ex.ring && W.focus) { const F = P([W.focus.x, W.focus.y]); g.lineWidth = 1; g.setLineDash([4, 4]); g.strokeStyle = C.ink; g.beginPath(); g.arc(F[0], F[1], W.opt.range * sx, 0, 7); g.stroke(); g.setLineDash([]); }
    for (const l of W.links) {
      const a = P(l.a), q = P(l.b), bad = !l.ok || l.tag;
      g.strokeStyle = bad ? C.spray : l.color || (l.stack === 'pki' ? C.pki : l.stack === 'dual' ? C.ink : C.ssi);
      g.lineWidth = l.first || l.tag || l.bold ? 2.6 : .8; g.globalAlpha = l.first || bad || l.bold ? .95 : .4;
      g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(q[0], q[1]); g.stroke();
    }
    g.globalAlpha = 1;
    const labels = [];
    for (const a of W.actors) {
      if (a.hidden) continue;
      const [x, y] = P([a.x, a.y]), col = a.color ? C[a.color] || a.color : Lab.isRevoked(W, a) || a.kind === 'rogue' ? C.spray : a.stack === 'pki' ? C.pki : a.stack === 'none' ? C.muted : C.ssi;
      g.save(); g.translate(x, y); g.fillStyle = col; g.strokeStyle = C.ink;
      if (a.kind === 'signal') { g.fillStyle = a.phase === 'g' ? C.ok : C.spray; g.beginPath(); g.arc(0, 0, 7, 0, 7); g.fill(); g.lineWidth = 1.5; g.stroke(); if (a.preempt) { g.beginPath(); g.arc(0, 0, 11, 0, 7); g.stroke(); } }
      else if (a.kind === 'rsu' || a.kind === 'gantry') { g.fillRect(-6, -6, 12, 12); g.lineWidth = 1.5; g.beginPath(); g.moveTo(0, -6); g.lineTo(0, -16); g.moveTo(-5, -16); g.lineTo(5, -16); g.stroke(); }
      else if (a.kind === 'ctrl') { g.rotate(Math.PI / 4); g.fillRect(-6, -6, 12, 12); }
      else if (a.kind === 'observer') { g.fillStyle = C.ink; g.beginPath(); g.moveTo(0, 8); g.lineTo(-8, -6); g.lineTo(8, -6); g.fill(); }
      else {
        g.rotate(a.h || 0); const L = a.kind === 'truck' ? 26 : a.small ? 9 : 16, Wd = a.kind === 'truck' ? 10 : a.small ? 5 : 9;
        g.fillRect(-L / 2, -Wd / 2, L, Wd);
        if (a.stack === 'dual') { g.fillStyle = C.pki; g.fillRect(-L / 2, 0, L, Wd / 2); }
        if (!a.small) { g.fillStyle = C.paper; g.fillRect(L / 2 - 5, -Wd / 2 + 1.5, 3, Wd - 3); }
        if (a.kind === 'ev') { g.fillStyle = C.paper; g.fillRect(-4, -1, 6, 2); g.fillRect(-2, -3, 2, 6); }
      }
      g.restore();
      if (!a.small) labels.push({ x, y: y - 10 - (a.kind === 'rsu' || a.kind === 'gantry' ? 8 : 0), t: a.name + (a.tagText ? ' ' + a.tagText : ''), bad: a.tagBad });
    }
    // labels: keep inside the frame, and lift one that would sit on another
    g.font = '10px ' + C.mono; g.textAlign = 'center'; const placed = [], cw = g.canvas.clientWidth;
    for (const l of labels.sort((p, q) => p.x - q.x)) {
      const tw = g.measureText(l.t).width / 2 + 3; l.x = Math.max(tw, Math.min(cw - tw, l.x));
      for (let n = 0; n < 5 && placed.some(p => Math.abs(p.x - l.x) < p.tw + tw && Math.abs(p.y - l.y) < 10); n++) l.y -= 11;
      l.tw = tw; placed.push(l); g.fillStyle = l.bad ? C.spray : C.ink; g.fillText(l.t, l.x, l.y);
    }
    for (const fl of W.flashes) {
      const [x, y] = P(fl.xy); g.strokeStyle = C.spray; g.lineWidth = 3;
      g.beginPath(); g.moveTo(x - 7, y - 7); g.lineTo(x + 7, y + 7); g.moveTo(x + 7, y - 7); g.lineTo(x - 7, y + 7); g.stroke();
      g.fillStyle = C.spray; g.font = '700 10px ' + C.mono; g.textAlign = 'center'; g.fillText(fl.label, x, y - 12);
    }
  }
  const med = a => { if (!a || !a.length) return null; const s = [...a].sort((x, y) => x - y); return s[s.length >> 1]; };
  function drawLat() {
    if (!W) return; const keys = Object.keys(W.lat).slice(0, 7), [g, w, h] = fit($('lat'), Math.max(120, 44 + keys.length * 34)), C = colors();
    const x0 = 132, x1 = w - 56, lo = -2, hi = 2.3, X = ms => x0 + (Math.log10(Math.max(ms, .011)) - lo) / (hi - lo) * (x1 - x0);
    g.font = '10px ' + C.mono; g.textAlign = 'center';
    for (let e = -2; e <= 2; e++) { const x = X(10 ** e); g.strokeStyle = C.line; g.lineWidth = 1; g.beginPath(); g.moveTo(x, 8); g.lineTo(x, h - 22); g.stroke(); g.fillStyle = C.muted; g.fillText(10 ** e + ' ms', x, h - 8); }
    const bl = ms => { g.strokeStyle = C.spray; g.lineWidth = 1.5; g.beginPath(); g.moveTo(X(ms), 8); g.lineTo(X(ms), h - 22); g.stroke(); };
    bl(100); if (ex.budget) bl(ex.budget);
    keys.forEach((k, i) => {
      const y = 24 + i * 34, a = W.lat[k], c = /PKI/.test(k) ? C.pki : /DUAL/.test(k) ? C.ink : C.ssi;
      g.textAlign = 'left'; g.fillStyle = C.ink; g.fillText(k, 4, y + 3);
      g.fillStyle = c; g.globalAlpha = .35; a.slice(-250).forEach((ms, j) => g.fillRect(X(ms) - 1.5, y - 7 + (j * 7 % 14), 3, 3));
      g.globalAlpha = 1; const m = med(a);
      if (m != null) { g.fillStyle = C.ink; g.fillRect(X(m) - 1, y - 11, 2.5, 22); g.fillText(m.toFixed(2), x1 + 6, y + 3); }
    });
  }
  function drawMat() {
    if (!W) return; const A = W.actors.filter(a => a.stack !== 'none'), n = A.length; if (!n) return;
    const [g, w, h] = fit($('mat')), C = colors(), pad = 26, cs = Math.max(4, Math.floor(Math.min(w - pad - 4, h - pad - 4) / n));
    g.font = '8.5px ' + C.mono; g.fillStyle = C.ink;
    A.forEach((ai, i) => {
      if (cs >= 9) { g.textAlign = 'right'; g.fillText(i + 1, pad - 4, pad + i * cs + cs / 2 + 3); g.textAlign = 'center'; g.fillText(i + 1, pad + i * cs + cs / 2, pad - 5); }
      A.forEach((aj, j) => {
        const p = W.pair.get(ai.i + '>' + aj.i), x = pad + j * cs, y = pad + i * cs;
        g.globalAlpha = 1; g.strokeStyle = C.line; g.lineWidth = .5; g.strokeRect(x + .5, y + .5, cs - 1, cs - 1);
        if (i === j) { g.fillStyle = C.line; g.fillRect(x + 1, y + 1, cs - 2, cs - 2); g.fillStyle = C.ink; return; }
        if (!p) return;
        g.fillStyle = !p.ok ? C.spray : p.stack === 'pki' ? C.pki : p.stack === 'dual' ? C.ink : C.ssi;
        g.globalAlpha = !p.ok ? 1 : p.mode === 'first' ? .3 : Math.min(1, .55 + p.n / 80);
        g.fillRect(x + 1, y + 1, cs - 2, cs - 2); g.globalAlpha = 1; g.fillStyle = C.ink;
      });
    });
  }
  function render() {
    if (!ex) return; drawRoad(); if (!W) return;
    const S = W.stats, tiles = ex.tiles ? ex.tiles(W) : [['simulated time', W.t.toFixed(1) + ' s'], ['verifications', S.v], ['first contacts', S.c], ['cached checks', S.w], ['rejected', S.x, 1]];
    const box = $('tiles'); box.textContent = '';
    tiles.forEach(t => { const d = el('div', 'tile' + (t[2] ? ' alert' : '')); d.append(el('b', null, t[1]), el('span', null, t[0])); box.append(d); });
    const hero = ex.hero(W); $('hero').textContent = hero[0]; $('heroLabel').textContent = hero[1]; $('hero').className = hero[2] ? 'alert' : '';
    if (ex.extra) ex.extra(W, { fit: h => fit($('extraCv'), h), dom: $('extraDom'), C: colors(), el, med });
    if (document.body.dataset.plat === '1') drawLat();
    if (document.body.dataset.pmat === '1') drawMat();
  }

  /* ---------- still export ---------- */
  function still() {
    const road = $('road'), xc = $('extraCv'), r = devicePixelRatio || 1, C = colors(), wide = road.width || 1000 * r;
    const useX = ex.extra && xc.width && xc.style.display !== 'none', showRoad = !(ex.panels && ex.panels.road === 0);
    const top = 96 * r, hgt = top + (showRoad ? road.height : 0) + (useX ? xc.height * wide / xc.width + 10 * r : 0) + 86 * r;
    const cv = document.createElement('canvas'); cv.width = wide; cv.height = hgt; const g = cv.getContext('2d');
    g.fillStyle = C.paper; g.fillRect(0, 0, wide, hgt); g.fillStyle = C.ink; g.textBaseline = 'top';
    g.font = `700 ${12 * r}px ${C.mono}`; g.fillText('CVIN LAB · ' + ex.id.toUpperCase() + ' · ' + ex.name.toUpperCase(), 14 * r, 14 * r);
    g.font = `700 ${20 * r}px ${C.mono}`; g.fillText(ex.q, 14 * r, 36 * r, wide - 28 * r);
    g.font = `${13 * r}px sans-serif`; g.fillStyle = C.muted; g.fillText($('caption').textContent, 14 * r, 68 * r, wide - 28 * r);
    let y = top; if (showRoad) { g.fillStyle = C.paper2; g.fillRect(0, y, wide, road.height); g.drawImage(road, 0, y); y += road.height; }
    if (useX) { y += 10 * r; g.drawImage(xc, 0, y, wide, xc.height * wide / xc.width); y += xc.height * wide / xc.width; }
    g.fillStyle = C.ink; g.font = `700 ${22 * r}px ${C.mono}`; g.fillText($('hero').textContent, 14 * r, y + 12 * r);
    g.font = `${12 * r}px sans-serif`; g.fillText($('heroLabel').textContent, 14 * r, y + 42 * r);
    g.fillStyle = C.muted; g.font = `${10.5 * r}px ${C.mono}`;
    g.fillText(`browser re-implementation, not a result of record · seed ${knob.seed} · ${tourI < 0 ? 'free run' : 'tour step ' + (tourI + 1)} · t = ${W.t.toFixed(1)} s`, 14 * r, y + 64 * r, wide - 28 * r);
    const a = document.createElement('a'); a.download = `cvin_lab_${ex.id}_${tourI < 0 ? 'free' : 'step' + (tourI + 1)}.png`; a.href = cv.toDataURL('image/png'); a.click();
  }

  /* ---------- wiring ---------- */
  function setDepth(d) { depth = d; document.body.dataset.depth = d; document.querySelectorAll('[data-depth-btn]').forEach(b => b.classList.toggle('on', b.dataset.depthBtn === d)); render(); setHash(); }
  function setHash() { try { history.replaceState(null, '', '#' + (ex ? ex.id : 'e1') + ',' + depth); } catch (e) { /* sandboxed frame */ } }
  function init() {
    const pick = $('pick'); EX.forEach(e => { const o = el('option', null, e.id.toUpperCase() + '  ' + e.name); o.value = e.id; pick.append(o); });
    const nav = $('exNav'); EX.forEach(e => { const b = el('button', 'exb', e.id.toUpperCase()); b.title = e.name + ': ' + e.q; b.onclick = () => load(e.id); nav.append(b); });
    pick.onchange = () => load(pick.value);
    document.querySelectorAll('[data-depth-btn]').forEach(b => b.onclick = () => setDepth(b.dataset.depthBtn));
    $('bRun').onclick = () => { if (touring) return; running = !running; $('bRun').textContent = running ? 'Pause' : 'Run'; if (running) loop(); };
    $('bStep').onclick = async () => { if (running || touring) return; for (let i = 0; i < Lab.BSM_EVERY; i++) await T(); render(); };
    $('bReset').onclick = () => load(ex.id, true);
    $('bNext').onclick = tourNext; $('bTour').onclick = () => playTour(); $('bStill').onclick = still;
    addEventListener('resize', render);
    matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => { render(); drawLane(selected); });
    const h = location.hash.slice(1).split(','); if (['glance', 'walk', 'bench'].includes(h[1])) depth = h[1];
    document.body.dataset.depth = depth; document.querySelectorAll('[data-depth-btn]').forEach(b => b.classList.toggle('on', b.dataset.depthBtn === depth));
    return load(EX.some(e => e.id === h[0]) ? h[0] : 'e1');
  }
  return { init, load, tourNext, playTour, act, advance, setDepth, render, still, get W() { return W; }, get ex() { return ex; }, get tourI() { return tourI; }, knob };
})();
