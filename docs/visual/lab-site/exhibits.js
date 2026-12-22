/* CVIN interaction lab: the exhibits. Each one answers one question. */
(() => {
  const L = window.Lab, X = window.EXHIBITS = [], REC = () => window.LAB_RECORD;
  const pad = i => String(i + 1).padStart(2, '0');
  const med = a => { if (!a || !a.length) return null; const s = [...a].sort((x, y) => x - y); return s[s.length >> 1]; };
  const ms = v => v == null ? '–' : v.toFixed(2) + ' ms';
  const every = (W, n) => W.tick % n === 0;

  /* ---------- loop road shared by E1 to E5 ---------- */
  const A = 300, R = 110, LOOP = 2 * A + 2 * Math.PI * R, LB = [-R - 22, -R - 22, A + R + 22, R + 22];
  const loopPos = s => {
    s = ((s % LOOP) + LOOP) % LOOP;
    if (s < A) return [s, -R, 0];
    if (s < A + Math.PI * R) { const th = (s - A) / R; return [A + R * Math.sin(th), -R * Math.cos(th), th]; }
    if (s < 2 * A + Math.PI * R) return [A - (s - A - Math.PI * R), R, Math.PI];
    const th = (s - 2 * A - Math.PI * R) / R; return [-R * Math.sin(th), R * Math.cos(th), Math.PI + th];
  };
  function drawLoop(g, P, sc, W, C) {
    g.lineWidth = Math.max(8, 16 * sc); g.strokeStyle = C.line; g.beginPath();
    g.moveTo(...P([0, -R])); g.lineTo(...P([A, -R])); const c1 = P([A, 0]), c0 = P([0, 0]);
    g.arc(c1[0], c1[1], R * sc, -Math.PI / 2, Math.PI / 2); g.lineTo(...P([0, R])); g.arc(c0[0], c0[1], R * sc, Math.PI / 2, -Math.PI / 2); g.stroke();
  }
  const loopMove = (W, dt) => { for (const a of W.actors) if (a.s != null) { a.s += a.sp * dt; const p = loopPos(a.s); a.x = p[0]; a.y = p[1]; a.h = p[2] + (a.sp < 0 ? Math.PI : 0); } };
  async function loopSetup(W, stack) {
    const n = W.opt.n, nSsi = Math.round(n * W.opt.share), kinds = Array.from({ length: n }, (_, i) => i < nSsi ? 'ssi' : 'pki');
    for (let i = n - 1; i > 0; i--) { const j = Math.floor(W.rnd() * (i + 1)); [kinds[i], kinds[j]] = [kinds[j], kinds[i]]; }
    if (nSsi && kinds[0] !== 'ssi') { const j = kinds.indexOf('ssi'); kinds[j] = kinds[0]; kinds[0] = 'ssi'; }
    for (let i = 0; i < n; i++) {
      const sp = (18 + W.rnd() * 14) * (i % 2 ? -1 : 1);
      await L.addActor(W, { name: 'V' + pad(i), stack: stack || kinds[i], s: (i / n) * LOOP + W.rnd() * 20, sp, v: Math.abs(sp) });
    }
    W.focus = W.actors[0]; loopMove(W, 0);
  }
  const loopStep = async W => { if (every(W, L.BSM_EVERY)) W.sent = await L.bsmRound(W, W.actors.filter(a => a.s != null)); };
  const near = W => L.inRange(W, W.focus, W.opt.range, 8);
  const cap = (W, a, type) => W.last.get((a || W.focus).i + ':' + (type || 'BSM'));
  const need = (W, c) => { if (!c) L.note(W, 'Nothing captured yet. Run a few steps first.', 'rej'); return !!c; };
  const loopBase = { bounds: LB, ring: true, drawBg: drawLoop, move: loopMove, step: loopStep, h: 260 };
  const ATK = {
    uncred: { id: 'uncred', label: 'No credential', help: 'An outsider signs with a key nobody issued.', run: async W => { const n = near(W); if (n.length) await L.atk.uncred(W, W.focus, 'BSM', { v: 30 }, n); else L.note(W, 'No vehicle in range of V01 right now.', 'rej'); } },
    tamper: { id: 'tamper', label: 'Tamper', help: 'A real message with one field changed.', run: async W => { const c = cap(W); if (need(W, c)) await L.atk.tamper(W, W.focus, c, near(W)); } },
    replay: { id: 'replay', label: 'Replay', help: 'A real message sent again to the same listeners.', run: async W => { const c = cap(W); if (need(W, c)) await L.atk.replay(W, W.focus, c, c.rx.filter(r => near(W).includes(r))); } },
    relay: { id: 'relay', label: 'Relay out of range', help: 'A fresh real message carried to vehicles that never heard it.', run: async W => {
      const c = cap(W); if (!need(W, c)) return; const tg = W.actors.filter(o => o !== W.focus && o.s != null && !c.rx.includes(o)).slice(0, 4);
      if (!tg.length) return L.note(W, 'Every vehicle heard the original. Lower the radio range.', 'rej');
      const evs = await L.atk.replay(W, W.focus, c, tg, 'relay'); W.flags.relayOk = (W.flags.relayOk || 0) + evs.filter(e => e.ok).length; } },
    revoke: { id: 'revoke', label: 'Revoke V01', help: 'V01 goes on the status list. Listeners that cached it keep accepting until their next re-check.', run: async W => { if (!L.isRevoked(W, W.focus)) L.revoke(W, W.focus); } },
  };
  const worstExpo = W => W.revoked.size ? Math.max(0, ...W.expo.values()) : null;

  X.push(Object.assign({}, loopBase, {
    id: 'e1', name: 'First contact', kind: 'engine', q: 'What does it cost to trust a stranger, and what after?',
    sentence: 'The first message from an unknown vehicle gets the full check. Every later one gets a short check against what was cached.',
    cast: 'Vehicles on a loop. Blue carry a decentralized identifier and a signed credential. Ochre carry a certificate from an authority.',
    limit: 'Not modelled: radio loss, message encoding to the standards, more than eight listeners per message.',
    knobs: ['n', 'share', 'range', 'rot', 'seed'], setup: W => loopSetup(W),
    hero: W => [ms(med(W.lat['SSI first'])) + ' then ' + ms(med(W.lat['SSI cached'])), 'SSI verify time in this browser: first contact, then cached. Thesis values are in the record table.'],
    record: ['ssi_cold', 'ssi_warm', 'pki_cold', 'pki_warm', 'ssi_sign', 'pki_sign'],
    script: [
      { cap: 'Vehicles start as strangers. Each thick line is a first contact: credential, status and signature are all checked.', run: 1.5, shot: 'first_contacts' },
      { cap: 'Seconds later most lines are thin. The receiver kept the sender\'s key and now checks one signature.', run: 6, shot: 'cached' },
      { cap: 'Ochre vehicles change certificate on a schedule, so they become strangers again. Watch thick ochre lines return.', run: 14 },
    ],
  }));

  X.push(Object.assign({}, loopBase, {
    id: 'e2', name: 'Attack bench', kind: 'engine', q: 'What happens to a forged, changed, replayed or relayed message?',
    sentence: 'Three attacks are refused, each for a named reason. One is accepted, and the page says so.',
    cast: 'The same loop, plus an attacker beside V01.',
    limit: 'The relay is accepted here as it is in the thesis traces. No distance check is modelled.',
    knobs: ['n', 'share', 'range', 'seed'], setup: W => loopSetup(W), actions: [ATK.uncred, ATK.tamper, ATK.replay, ATK.relay],
    hero: W => [W.stats.atkRej + ' of ' + W.stats.atk + ' refused' + (W.flags.relayOk ? ', ' + W.flags.relayOk + ' relayed accepted' : ''), 'attack messages in this run', W.flags.relayOk > 0],
    tiles: W => [['simulated time', W.t.toFixed(1) + ' s'], ['verifications', W.stats.v], ['attack messages', W.stats.atk], ['refused', W.stats.atkRej, 1], ['relayed and accepted', W.flags.relayOk || 0, 1]],
    record: ['h4', 'h4_C2', 'h4_C6'],
    script: [
      { cap: 'Normal traffic first, so the attacker has something to capture.', run: 3 },
      { cap: 'An outsider with a self-made credential. Refused: the issuer is not trusted.', do: ATK.uncred.run, run: 1, shot: 'no_credential' },
      { cap: 'A real message with the speed changed. Refused: the signature no longer matches.', do: ATK.tamper.run, run: 1, shot: 'tamper' },
      { cap: 'The same real message again. Refused: each receiver remembers it.', do: ATK.replay.run, run: 1, shot: 'replay' },
      { cap: 'A fresh real message carried to vehicles out of range. Accepted. The message is genuine and in time, so nothing here can refuse it.', do: ATK.relay.run, run: 1, shot: 'relay_finding' },
    ],
  }));

  const KS = [1, 3, 10, 30, 0];
  X.push(Object.assign({}, loopBase, {
    id: 'e3', name: 'Revocation clock', kind: 'engine', q: 'How long does a revoked vehicle stay trusted?',
    sentence: 'A receiver re-checks the status list every k messages. Until then it trusts its cache. So the worst case is k minus one messages.',
    cast: 'Twelve SSI vehicles. V01 gets revoked.',
    limit: 'The status list is a local set, updated instantly. Distribution delay is not modelled.',
    defaults: { n: 12, share: 100, k: 10, range: 220 }, knobs: ['k', 'range', 'seed'], setup: W => loopSetup(W, 'ssi'),
    actions: [ATK.revoke, { id: 'sweep', plain: true, label: 'Sweep all intervals', help: 'Runs a short hidden run per interval and plots the worst receiver.', run: async W => {
      const res = W.ex.state.sweep = {};
      for (const k of KS) {
        const w = await L.makeWorld(W.ex, Object.assign({}, W.opt, { k }));
        for (let i = 0; i < 30; i++) await L.tick(w);
        L.revoke(w, w.focus);
        for (let i = 0; i < 150; i++) { await L.tick(w); if (i % 25 === 0 && W.yield) await W.yield(); }
        res[k] = worstExpo(w); L.note(W, 'sweep: re-check every ' + (k || 'never') + ' gives ' + res[k] + ' accepted by the worst receiver');
      } } }],
    hero: W => { const e = worstExpo(W); return [e == null ? 'not revoked yet' : e + ' accepted after revoke', 'messages from V01 accepted by the worst receiver. Bound: fewer than k = ' + (W.opt.k || 'no bound, never re-checks'), e > 0]; },
    tiles: W => [['simulated time', W.t.toFixed(1) + ' s'], ['re-check every', W.opt.k || 'never'], ['cached checks', W.stats.w], ['rejected', W.stats.x, 1], ['worst receiver', worstExpo(W) == null ? '–' : worstExpo(W), 1]],
    extraTitle: 'Accepted after revoke, by re-check interval (this browser)',
    extra: (W, s) => {
      const [g, w, h] = s.fit(170), C = s.C, res = W.ex.state.sweep || {}, bw = Math.min(110, (w - 80) / KS.length), top = Math.max(30, ...KS.map(k => res[k] || 0), 1);
      g.font = '11px ' + C.mono; g.textAlign = 'center';
      KS.forEach((k, i) => {
        const x = 50 + i * bw, v = res[k], bh = v == null ? 0 : v / top * (h - 60);
        g.fillStyle = C.ssi; g.fillRect(x, h - 30 - bh, bw - 24, bh);
        if (k) { const by = h - 30 - (k - 1) / top * (h - 60); g.strokeStyle = C.spray; g.lineWidth = 2; g.beginPath(); g.moveTo(x - 4, by); g.lineTo(x + bw - 20, by); g.stroke(); }
        g.fillStyle = C.ink; g.fillText(k ? 'k = ' + k : 'never', x + (bw - 24) / 2, h - 12);
        g.fillText(v == null ? '–' : v + (k ? '' : ' and rising'), x + (bw - 24) / 2, h - 36 - bh);
      });
      g.textAlign = 'left'; g.fillStyle = C.muted; g.fillText(Object.keys(res).length ? 'bar: worst receiver · orange line: bound k − 1' : 'Press "Sweep all intervals" to fill this chart.', 50, 14);
    },
    record: ['k1', 'k3', 'k10', 'k30', 'h5_refresh_k30', 'h6', 'kv_K-1', 'kv_K-3', 'i3_k5', 'i3_k25'],
    script: [
      { cap: 'Everyone meets and caches everyone. Re-check is set to every 10 messages.', run: 6 },
      { cap: 'V01 is revoked. It turns orange. Receivers that cached it keep accepting.', do: ATK.revoke.run, run: 1.5, shot: 'still_trusted' },
      { cap: 'Each receiver reaches its tenth message, re-checks, and refuses. No receiver accepted ten.', run: 7, shot: 'refused' },
      { cap: 'The same run for every interval. The bar never reaches the orange bound, and "never" keeps rising.', do: W => W.ex.actions[1].run(W), run: .5, shot: 'sweep' },
    ],
  }));

  X.push(Object.assign({}, loopBase, {
    id: 'e4', name: 'Two signatures', kind: 'engine', q: 'What does carrying both identities cost?',
    sentence: 'During a migration a vehicle can sign each message twice. A receiver that checks both can also notice when the two disagree.',
    cast: 'Eight vehicles, each with a certificate and a credential. Half blue, half ochre on the road.',
    limit: 'Message size is not modelled. In the browser the certificate check runs in native code and the credential check in JavaScript, so the ratio here sits far below the measured one.',
    defaults: { n: 8 }, knobs: ['n', 'range', 'seed'], setup: W => loopSetup(W, 'dual'),
    legend: [['--ink', 'dual-stack link'], ['--spray', 'flagged or rejected']],
    actions: [{ id: 'half', label: 'One bad signature', help: 'A real credential signature beside a broken certificate signature.', run: async W => { const c = cap(W); if (need(W, c)) await L.atk.halfForge(W, W.focus, c, near(W)); } }, ATK.tamper],
    hero: W => { const d = med(W.lat['DUAL cached']), s = med(W.lat['SSI side only']); return [d && s ? (d / s).toFixed(2) + ' ×' : '–', 'dual verify cost against its SSI side alone, cached, this browser. Of record: ' + REC().x4_ratio.value + ', bound 2']; },
    tiles: W => [['simulated time', W.t.toFixed(1) + ' s'], ['dual verifications', W.stats.v], ['stacks disagreed', W.stats.flag || 0, 1], ['rejected', W.stats.x, 1]],
    record: ['x4_ratio', 'x4_detect'],
    script: [
      { cap: 'Every message carries two signatures. Each receiver checks both.', run: 5, shot: 'dual_traffic' },
      { cap: 'One signature is good and the other is broken. A single-stack receiver would accept. This one flags the disagreement.', do: W => W.ex.actions[0].run(W), run: 1, shot: 'disagreement' },
    ],
  }));

  X.push(Object.assign({}, loopBase, {
    id: 'e5', name: 'Who is following me', kind: 'engine', q: 'What can a roadside listener link across time?',
    sentence: 'A certificate vehicle changes its identifier on a schedule. A vehicle with one decentralized identifier does not.',
    cast: 'Eight vehicles and one passive listener (black triangle) that records identifiers and verifies nothing.',
    limit: 'A real listener could also link by position and timing. This shows identifiers only. The rotation here is every 20 messages.',
    defaults: { n: 8, rot: 20 }, knobs: ['n', 'rot', 'seed'], ring: false,
    setup: async W => { await loopSetup(W); W.obs = { name: 'listener', kind: 'observer', stack: 'none', x: A / 2, y: -R + 34, i: W.actors.length, ids: {}, cache: new Map(), seen: new Map() }; W.actors.push(W.obs); W.flags.heard = W.actors.map(() => []); },
    step: async W => { await loopStep(W); if (every(W, L.BSM_EVERY)) for (const [a, m] of W.sent || []) if (Math.hypot(a.x - W.obs.x, a.y - W.obs.y) <= 220) { W.flags.heard[a.i].push([W.t, m.from]); W.links.push({ a: [a.x, a.y], b: [W.obs.x, W.obs.y], ok: true, color: '#888', stack: a.stack }); } },
    hero: W => { const c = st => { const v = W.actors.filter(a => a.stack === st).map(a => new Set(W.flags.heard[a.i].map(h => h[1])).size).filter(n => n); return v.length ? (v.reduce((p, q) => p + q, 0) / v.length).toFixed(1) : '–'; }; return ['PKI ' + c('pki') + ' · SSI ' + c('ssi'), 'identifiers heard per vehicle by the listener so far']; },
    extraTitle: 'What the listener heard: one row per vehicle, a new shade for each new identifier',
    extra: (W, s) => {
      const V = W.actors.filter(a => a.s != null), [g, w, h] = s.fit(24 + V.length * 18), C = s.C, t0 = Math.max(0, W.t - 60), X0 = 46, sx = (w - X0 - 60) / 60;
      g.font = '10px ' + C.mono;
      V.forEach((a, r) => {
        const y = 8 + r * 18, ids = []; g.fillStyle = C.ink; g.textAlign = 'left'; g.fillText(a.name, 4, y + 10);
        for (const [t, id] of W.flags.heard[a.i]) { if (!ids.includes(id)) ids.push(id); if (t < t0) continue; g.fillStyle = a.stack === 'pki' ? C.pki : C.ssi; g.globalAlpha = ids.indexOf(id) % 2 ? .45 : 1; g.fillRect(X0 + (t - t0) * sx, y, Math.max(2, .5 * sx), 12); }
        g.globalAlpha = 1; g.fillStyle = C.ink; g.fillText(ids.length + ' id' + (ids.length === 1 ? '' : 's'), w - 52, y + 10);
      });
    },
    record: ['pseudo'],
    script: [
      { cap: 'The listener hears every vehicle that passes and writes down the identifier.', run: 10 },
      { cap: 'Ochre rows change shade: a new certificate, a new identifier. Blue rows keep one shade, so every pass links to the last.', run: 30, shot: 'linkability' },
    ],
  }));

  /* ---------- straight roads ---------- */
  const lanes = ys => (g, P, sc, W, C, w) => { ys.forEach(y => { const a = P([0, y]); g.fillStyle = C.line; g.fillRect(0, a[1] - 9, w, 18); }); };

  const PL = { slot: 580 };
  X.push({
    id: 'e6', name: 'Platoon join', kind: 'road', q: 'Can a truck join a platoon, and can an outsider?',
    sentence: 'Platoon control messages have a 10 ms budget. Members accept them only from a sender whose credential carries the platoon role.',
    cast: 'Six trucks in a platoon, T7 asking to join, and on request a ghost truck or a revoked member.',
    limit: 'Control messages go out at 5 Hz here and 30 Hz in the thesis. The trucks do not run a real controller.',
    defaults: { k: 10 }, knobs: ['k'], bounds: [0, -34, 900, 46], h: 170, budget: 10, drawBg: lanes([0, 22]),
    setup: async W => {
      for (let i = 0; i < 6; i++) await L.addActor(W, { name: 'T' + (i + 1), kind: 'truck', role: 'platoon', x: 760 - 44 * i, y: 0, base: 760 - 44 * i, member: true });
      W.join = await L.addActor(W, { name: 'T7', kind: 'truck', role: 'platoon', x: 200, y: 22, state: 'approach' }); W.flags.shift = 0;
    },
    move: (W, dt) => {
      const j = W.join, T = W.actors;
      if (j.state === 'approach') { j.x += 30 * dt; if (j.x >= PL.slot) { j.x = PL.slot; j.state = 'asking'; } }
      if (W.flags.grant && W.flags.shift < 44) W.flags.shift = Math.min(44, W.flags.shift + 12 * dt);
      for (let i = 3; i < 6; i++) if (!T[i].out) T[i].x = T[i].base - W.flags.shift;
      if (W.flags.grant && W.flags.shift >= 44 && j.state !== 'in') { j.y = Math.max(0, j.y - 9 * dt); if (j.y === 0) { j.state = 'in'; j.member = true; j.tagText = 'joined'; } }
      for (const a of T) if (a.out) { a.y = Math.min(22, a.y + 9 * dt); if (a.y === 22) a.x -= 14 * dt; }
    },
    step: async W => {
      const M = W.actors.filter(a => a.member && !a.out), j = W.join;
      if (j.state === 'asking' && !W.flags.asked) { W.flags.asked = true; const ev = (await L.send(W, j, 'JOIN', {}, [W.actors[0]])).evs[0]; if (ev.ok) { W.flags.grant = true; L.note(W, 'T1 verified the request and opens a gap behind T3'); } }
      if (every(W, 2)) for (const a of M) { await L.send(W, a, 'PCM', { gap: 44 }, M.filter(o => o !== a)); if (W.yield && a.i % 3 === 2) await W.yield(); }
      for (const a of M) if (L.isRevoked(W, a) && M.every(o => o === a || !o.cache.has(a.ids.ssi.id)) && W.t - W.revoked.get(a.i) > .5) { a.out = true; a.tagText = 'dropped'; a.tagBad = true; L.note(W, a.name + ' is refused by every member and leaves the platoon', 'rej'); }
    },
    actions: [
      { id: 'ghost', label: 'Ghost join request', help: 'A truck with a self-made platoon credential asks to join.', run: W => L.atk.uncred(W, { x: 420, y: 44, stack: 'ssi' }, 'JOIN', { role: 'platoon' }, [W.actors[0]]) },
      { id: 'gpcm', label: 'Ghost control message', help: 'The same outsider sends platoon control messages.', run: W => L.atk.uncred(W, { x: 420, y: 44, stack: 'ssi' }, 'PCM', { role: 'platoon', gap: 5 }, W.actors.filter(a => a.member)) },
      { id: 'rev', label: 'Revoke T5', help: 'A member is revoked. Others refuse it at their next re-check.', run: async W => { if (!L.isRevoked(W, W.actors[4])) L.revoke(W, W.actors[4]); } },
    ],
    hero: W => [ms(med(W.lat['PCM SSI cached'])), 'cached check of one control message in this browser, against a 10 ms budget. Thesis share of that budget is in the record table.'],
    tiles: W => [['simulated time', W.t.toFixed(1) + ' s'], ['control messages checked', W.stats.v], ['join', W.join.state === 'in' ? 'granted' : W.flags.grant ? 'gap opening' : W.join.state], ['ghost messages refused', W.stats.atkRej + ' of ' + W.stats.atk, 1], ['after revoke, worst', worstExpo(W) == null ? '–' : worstExpo(W), 1]],
    record: ['h1_C1_PCM_SSI', 'h1_C1_PCM_PKI', 'h2_C1_SSI', 'h4_C1', 'h5_refresh_k30', 'k10'],
    script: [
      { cap: 'Six trucks exchange control messages. T7 pulls alongside and asks the leader to join.', run: 13.2, shot: 'asking' },
      { cap: 'The leader verified the request and the platoon role in the credential. A gap opens and T7 moves in.', run: 7, shot: 'joined' },
      { cap: 'A ghost truck claims the platoon role with a credential it issued itself. Refused. No gap opens.', do: W => W.ex.actions[0].run(W), run: 1, shot: 'ghost_refused' },
      { cap: 'T5 is revoked. Members refuse it at their next re-check and it drops out.', do: W => W.ex.actions[2].run(W), run: 5, shot: 'revoked_member' },
    ],
  });

  X.push({
    id: 'e7', name: 'Hard brake', kind: 'road', q: 'Does every follower get the warning, and only the real one?',
    sentence: 'The lead vehicle brakes hard and broadcasts a warning. Followers act on it only if it verifies.',
    cast: 'Seven vehicles in one lane, mixed certificate and credential.',
    limit: 'Driver and brake dynamics are a fixed rule. The view moves with the last vehicle.',
    bounds: [0, -30, 900, 30], h: 140, drawBg: lanes([0]),
    setup: async W => { for (let i = 0; i < 7; i++) await L.addActor(W, { name: 'V' + pad(i), stack: i % 2 ? 'pki' : 'ssi', px: 800 - 52 * i, y: 0, v: 26 }); W.flags.cam = 0; W.ex.move(W, 0); },
    move: (W, dt) => {
      const V = W.actors;
      V.forEach((a, i) => {
        const ah = V[i - 1];
        if (ah && !a.braking && ah.px - a.px < 34 && ah.v < a.v - 2) { a.braking = 8; a.tagText = a.tagText || 'late'; a.tagBad = true; }
        if (a.warnT != null && !a.braking && W.t >= a.warnT + .2) a.braking = 6;
        if (a.braking) a.v = Math.max(0, a.v - a.braking * dt);
        a.px += a.v * dt;
        if (ah && ah.px - a.px < 7) { a.px = ah.px - 7; a.v = Math.min(a.v, ah.v); if (!a.hit) { a.hit = true; W.flags.contact = (W.flags.contact || 0) + 1; a.tagText = 'contact'; a.tagBad = true; } }
      });
      W.flags.cam += V[6].v * dt; V.forEach(a => a.x = a.px - W.flags.cam);
    },
    step: async W => {
      const V = W.actors, lead = V[0];
      if (every(W, L.BSM_EVERY)) await L.bsmRound(W, V, 400);
      if (lead.braking && !W.flags.radioOff && W.t - W.flags.brakeT < 3) for (const e of (await L.send(W, lead, 'EEBL', { decel: 7 }, V.slice(1))).evs) if (e.ok && e.rx.warnT == null) { e.rx.warnT = W.t; e.rx.tagText = 'warned'; }
    },
    actions: [
      { id: 'brake', plain: true, label: 'Lead brakes hard', help: 'V01 brakes and broadcasts the warning ten times a second.', run: async W => { W.actors[0].braking = 7; W.flags.brakeT = W.t; W.actors[0].tagText = 'braking'; } },
      { id: 'off', plain: true, label: 'Brake, warnings off', help: 'The same stop with no warning sent, for comparison. Reset first.', run: async W => { W.flags.radioOff = true; W.actors[0].braking = 7; W.flags.brakeT = W.t; W.actors[0].tagText = 'braking'; } },
      { id: 'forged', label: 'Forged warning', help: 'An outsider broadcasts a brake warning with a self-made credential.', run: async W => { const evs = await L.atk.uncred(W, { x: W.actors[2].x, y: -4, stack: 'ssi' }, 'EEBL', { decel: 9 }, W.actors.slice(1)); for (const e of evs) if (e.ok) { e.rx.braking = 6; W.flags.falseStop = (W.flags.falseStop || 0) + 1; } } },
    ],
    hero: W => { const w = W.actors.slice(1).filter(a => a.warnT != null); return [w.length + ' of 6 warned' + (w.length ? ', all within ' + (Math.max(...w.map(a => a.warnT - W.flags.brakeT)) + .1).toFixed(1) + ' s' : ''), 'followers that verified the real warning. False stops on a forged warning: ' + (W.flags.falseStop || 0) + '. Contacts: ' + (W.flags.contact || 0)]; },
    tiles: W => [['simulated time', W.t.toFixed(1) + ' s'], ['verifications', W.stats.v], ['followers warned', W.actors.slice(1).filter(a => a.warnT != null).length], ['forged warnings refused', W.stats.atkRej + ' of ' + W.stats.atk, 1], ['contacts', W.flags.contact || 0, 1]],
    record: ['h1_C2_BSM_SSI', 'h1_C2_BSM_PKI', 'h2_C2_SSI', 'h4_C2'],
    script: [
      { cap: 'Seven vehicles at speed, already known to each other.', run: 3 },
      { cap: 'An outsider broadcasts a brake warning. Refused by all six. Nobody brakes.', do: W => W.ex.actions[2].run(W), run: 1.5, shot: 'forged_warning' },
      { cap: 'The lead brakes hard and warns. Each follower verifies the warning and brakes before it can see the problem.', do: W => W.ex.actions[0].run(W), run: 1.2, shot: 'warned' },
      { cap: 'Everyone stops with space left.', run: 5, shot: 'stopped' },
    ],
  });

  X.push({
    id: 'e8', name: 'Signal you can trust', kind: 'road', q: 'Is the traffic light\'s message really from the light?',
    sentence: 'The roadside unit signs each signal message and carries a statement signed by the signal controller. Vehicles check both.',
    cast: 'A signal controller (diamond), a roadside unit (square with mast), and seven vehicles on two roads.',
    limit: 'Vehicles do not exchange messages with each other here. A vehicle with no verified signal message treats the light as red.',
    bounds: [-260, -130, 260, 130], h: 290,
    drawBg: (g, P, sc, W, C, w, h) => { const c = P([0, 0]); g.fillStyle = C.line; g.fillRect(0, c[1] - 11, w, 22); g.fillRect(c[0] - 11, 0, 22, h); },
    setup: async W => {
      W.ctrl = await L.addActor(W, { name: 'CTRL', kind: 'ctrl', x: 80, y: -70, passive: true }); W.trustedCtrl = W.ctrl.ids.ssi.key.addr;
      W.rsu = await L.addActor(W, { name: 'RSU', kind: 'rsu', role: 'rsu', x: 30, y: -30, passive: true });
      W.sig = [{ name: '', kind: 'signal', stack: 'none', x: -30, y: -22, ax: 'EW' }, { name: '', kind: 'signal', stack: 'none', x: 22, y: -30, ax: 'NS' }];
      W.sig.forEach(s => { s.i = W.actors.length; s.ids = {}; W.actors.push(s); });
      for (let i = 0; i < 4; i++) await L.addActor(W, { name: 'E' + (i + 1), stack: i % 2 ? 'pki' : 'ssi', ax: 'EW', p: -250 + i * 95 });
      for (let i = 0; i < 3; i++) await L.addActor(W, { name: 'N' + (i + 1), stack: i % 2 ? 'ssi' : 'pki', ax: 'NS', p: -125 + i * 80 });
      W.cars = W.actors.filter(a => a.p != null); W.flags.phase = 'EW'; W.flags.obeyed = 0; W.ex.move(W, 0);
    },
    move: (W, dt) => {
      W.flags.phase = Math.floor(W.t / 8) % 2 ? 'NS' : 'EW'; W.sig.forEach(s => s.phase = s.ax === W.flags.phase ? 'g' : 'r');
      for (const a of W.cars) {
        const lim = a.ax === 'EW' ? 250 : 125, go = a.belief === a.ax && W.t - a.beliefT < 2, same = W.cars.filter(o => o.ax === a.ax && o !== a);
        const blocked = same.some(o => { const d = ((o.p - a.p) + 2 * lim) % (2 * lim); return d > 0 && d < 24; });
        const atLine = a.p > -44 && a.p < -30;
        if (!(atLine && !go) && !blocked) a.p += 14 * dt;
        a.tagText = atLine && !go ? 'waits' : '';
        if (a.p > lim) a.p -= 2 * lim;
        if (a.ax === 'EW') { a.x = a.p; a.y = 6; a.h = 0; } else { a.x = -6; a.y = a.p; a.h = Math.PI / 2; }
      }
    },
    step: async W => {
      if (!every(W, L.BSM_EVERY)) return;
      const payload = JSON.stringify({ phase: W.flags.phase, t: +W.t.toFixed(1) }), inner = { payload, sig: L.crypto.ssiSign(W.ctrl.ids.ssi.key, payload) };
      const rx = W.cars.filter(a => Math.hypot(a.x, a.y) < 230);
      W.links.push({ a: [W.ctrl.x, W.ctrl.y], b: [W.rsu.x, W.rsu.y], ok: true, bold: true, color: '#888' });
      for (const e of (await L.send(W, W.rsu, 'SPAT', { phase: W.flags.phase }, rx, { inner })).evs) if (e.ok) { e.rx.belief = W.flags.phase; e.rx.beliefT = W.t; }
    },
    actions: [
      { id: 'fake', label: 'Fake roadside unit', help: 'An outsider claims the roadside role and says every approach is green.', run: async W => { const evs = await L.atk.uncred(W, { x: -60, y: 60, stack: 'ssi' }, 'SPAT', { role: 'rsu', phase: 'ALL' }, W.cars); W.flags.obeyed += evs.filter(e => e.ok).length; } },
      { id: 'role', label: 'Vehicle pretends', help: 'A real vehicle with a real credential sends a signal message. Its credential has no roadside role.', run: async W => { const c = W.cars[0], r = await L.send(W, c, 'SPAT', { phase: 'ALL' }, W.cars.filter(o => o !== c), { tag: { who: c.name, kind: 'wrong role' } }); W.flags.obeyed += r.evs.filter(e => e.ok).length; } },
      { id: 'tam', label: 'Tampered signal', help: 'A real signal message with the phase changed.', run: async W => { const c = cap(W, W.rsu, 'SPAT'); if (need(W, c)) { const evs = await L.atk.tamper(W, { x: W.rsu.x, y: W.rsu.y + 30, stack: 'ssi' }, c, W.cars, { phase: 'ALL' }); W.flags.obeyed += evs.filter(e => e.ok).length; } } },
    ],
    hero: W => [W.flags.obeyed + ' of ' + W.stats.atk + ' obeyed', 'false signal messages that a vehicle acted on', W.flags.obeyed > 0],
    tiles: W => [['simulated time', W.t.toFixed(1) + ' s'], ['green for', W.flags.phase === 'EW' ? 'east-west' : 'north-south'], ['signal messages verified', W.stats.c + W.stats.w], ['false messages refused', W.stats.atkRej + ' of ' + W.stats.atk, 1]],
    record: ['i1', 'i5', 'i2', 'h1_C3_SPAT_SSI', 'h1_C3_SPAT_PKI', 'h4_C3'],
    script: [
      { cap: 'The controller signs the phase. The roadside unit wraps it in its own signed message. Vehicles check both before they move.', run: 6, shot: 'chain' },
      { cap: 'An outsider says everything is green. Refused: nobody trusted issued its credential. Waiting vehicles stay put.', do: W => W.ex.actions[0].run(W), run: 1, shot: 'fake_rsu' },
      { cap: 'A real vehicle tries the same. Its credential is valid but carries no roadside role. Refused.', do: W => W.ex.actions[1].run(W), run: 1, shot: 'wrong_role' },
      { cap: 'A real signal message with the phase changed. Refused: the signature no longer matches.', do: W => W.ex.actions[2].run(W), run: 1.5 },
    ],
  });

  const GW = { xs: [250, 500, 750], off: [12, 4, 18] };
  X.push({
    id: 'e9', name: 'Green wave', kind: 'road', q: 'Does only a real ambulance get priority?',
    sentence: 'A signal gives priority only to a request that verifies and carries the emergency role. Two identical roads show the difference.',
    cast: 'Top road: an ambulance with an emergency credential, three signals that verify, and an ordinary car. Bottom road: the same ambulance with no priority.',
    limit: 'A short corridor with no cross traffic, so times are far below the thesis values. The cost to cross traffic is in the record table.',
    bounds: [0, -74, 900, 74], h: 230, drawBg: lanes([-38, 38]),
    setup: async W => {
      W.sa = []; W.sb = [];
      for (let i = 0; i < 3; i++) { W.sa.push(await L.addActor(W, { name: 'A' + (i + 1), kind: 'signal', x: GW.xs[i], y: -56, passive: true })); const b = { name: 'B' + (i + 1), kind: 'signal', stack: 'none', x: GW.xs[i], y: 20, i: W.actors.length, ids: {} }; W.actors.push(b); W.sb.push(b); }
      W.eva = await L.addActor(W, { name: 'EV', kind: 'ev', role: 'emergency', x: 10, y: -38 });
      W.evb = { name: 'EV, no priority', kind: 'ev', stack: 'none', color: 'muted', x: 10, y: 38, i: W.actors.length, ids: {} }; W.actors.push(W.evb);
      W.car = await L.addActor(W, { name: 'CAR', x: -60, y: -38 }); W.flags.grants = 0;
    },
    move: (W, dt) => {
      const cyc = i => ((W.t + GW.off[i]) % 24) < 6 ? 'g' : 'r';
      W.sa.forEach((s, i) => { if (W.eva.x > s.x + 12) s.preempt = false; s.phase = s.preempt ? 'g' : cyc(i); }); W.sb.forEach((s, i) => s.phase = cyc(i));
      const go = (v, S, sp) => { const s = S.find(q => q.x - 16 > v.x - 1 && q.x - 16 - v.x < sp * dt + 2); if (!(s && s.phase === 'r')) v.x += sp * dt; v.tagText = s && s.phase === 'r' ? 'waits' : ''; };
      if (W.eva.x < 890) go(W.eva, W.sa, 20); else if (!W.flags.tA) W.flags.tA = W.t;
      if (W.evb.x < 890) go(W.evb, W.sb, 20); else if (!W.flags.tB) W.flags.tB = W.t;
      if (W.car.x < W.eva.x - 70 && W.car.x < 880) go(W.car, W.sa, 20);
    },
    step: async W => {
      if (!every(W, L.BSM_EVERY)) return;
      const ahead = v => W.sa.filter(s => s.x > v.x && s.x - v.x < 230);
      if (W.eva.x < 890) for (const e of (await L.send(W, W.eva, 'SRM', { want: 'green' }, ahead(W.eva))).evs) if (e.ok) e.rx.preempt = true;
      if (W.flags.intr > W.t) for (const e of (await L.send(W, W.car, 'SRM', { want: 'green' }, ahead(W.car), { tag: { who: 'CAR', kind: 'no emergency role' } })).evs) if (e.ok) { e.rx.preempt = true; W.flags.grants++; }
    },
    actions: [
      { id: 'intr', label: 'Car asks for priority', help: 'An ordinary car with a valid credential asks the signals for green.', run: async W => { W.flags.intr = W.t + 3; } },
      { id: 'forge', label: 'Forged ambulance', help: 'An outsider claims the emergency role with a self-made credential.', run: async W => { const evs = await L.atk.uncred(W, { x: W.car.x, y: -44, stack: 'ssi' }, 'SRM', { role: 'emergency', want: 'green' }, W.sa); W.flags.grants += evs.filter(e => e.ok).length; } },
    ],
    hero: W => [(W.flags.tA ? W.flags.tA.toFixed(1) : W.t.toFixed(1) + '…') + ' s with · ' + (W.flags.tB ? W.flags.tB.toFixed(1) : W.t.toFixed(1) + '…') + ' s without', 'ambulance crossing time on this short corridor, verified priority against none. Priority given to anyone else: ' + W.flags.grants],
    tiles: W => [['simulated time', W.t.toFixed(1) + ' s'], ['requests verified', W.stats.c + W.stats.w], ['with priority', W.flags.tA ? W.flags.tA.toFixed(1) + ' s' : 'driving'], ['without', W.flags.tB ? W.flags.tB.toFixed(1) + ' s' : 'driving'], ['requests refused', W.stats.atkRej + ' of ' + W.stats.atk, 1], ['grants to others', W.flags.grants, 1]],
    record: ['h7_main', 'h7_none', 'h7_save', 'h8a', 'h8c', 'h4_C4'],
    script: [
      { cap: 'Two identical roads. On top, the ambulance asks each signal for green and the signal verifies the emergency role.', run: 6, shot: 'request_granted' },
      { cap: 'The car behind asks too. Its credential is valid but has no emergency role. Refused.', do: W => W.ex.actions[0].run(W), run: 4, shot: 'car_refused' },
      { cap: 'An outsider claims the role with a credential it made itself. Refused.', do: W => W.ex.actions[1].run(W), run: 2 },
      { cap: 'The top ambulance is through while the bottom one still waits at red lights.', run: 33, shot: 'top_through' },
      { cap: 'Both are through. The clock shows what verified priority saved on this corridor.', run: 90, until: W => W.flags.tB > 0, shot: 'both_done' },
    ],
  });

  const RM = { m: [640, 0], r0: [300, 100] };
  X.push({
    id: 'e10', name: 'Ramp merge', kind: 'road', q: 'Does a vehicle merge only on an answer it can trust?',
    sentence: 'The ramp vehicle asks for a gap. A mainline vehicle verifies the request, yields, and answers. The ramp vehicle acts only on a verified answer.',
    cast: 'Seven mainline vehicles, one ramp vehicle R.',
    limit: 'One merge with fixed speeds. Vehicles do not exchange routine messages here.',
    bounds: [0, -26, 900, 112], h: 210,
    drawBg: (g, P, sc, W, C, w) => { const a = P([0, 0]); g.fillStyle = C.line; g.fillRect(0, a[1] - 9, w, 18); g.strokeStyle = C.line; g.lineWidth = 16; g.beginPath(); g.moveTo(...P(RM.r0)); g.lineTo(...P(RM.m)); g.stroke(); },
    setup: async W => {
      for (let i = 0; i < 7; i++) await L.addActor(W, { name: 'M' + (i + 1), stack: i % 2 ? 'pki' : 'ssi', x: 420 - 36 * i, y: 0, v: 20 });
      W.r = await L.addActor(W, { name: 'R', x: RM.r0[0], y: RM.r0[1], u: 0, h: Math.atan2(-100, 340) }); W.flags.believed = 0;
    },
    move: (W, dt) => {
      const M = W.actors.filter(a => a !== W.r && !a.ghost), r = W.r, len = Math.hypot(340, 100);
      M.forEach((a, i) => { if (a.yieldUntil > W.t) a.v = Math.max(13, a.v - 6 * dt); else a.v = Math.min(20, a.v + 3 * dt); if (i && M[i - 1].x - a.x < 26) a.v = Math.min(a.v, M[i - 1].v); a.x += a.v * dt; a.tagText = a.yieldUntil > W.t ? 'yields' : ''; });
      if (r.u < 1) { r.u = Math.min(1, r.u + 20 * dt / len); r.x = RM.r0[0] + 340 * r.u; r.y = RM.r0[1] - 100 * r.u; }
      else if (!r.merged) { const gap = Math.min(...M.map(a => Math.abs(a.x - r.x))); if (gap >= 17) { r.merged = true; r.y = 0; r.h = 0; r.tagText = r.trust ? 'merged on a verified answer' : 'merged after waiting'; W.flags.mergeT = W.t; } else { r.tagText = 'waits'; W.flags.waited = (W.flags.waited || 0) + dt; } }
      else r.x += 20 * dt;
    },
    step: async W => {
      const r = W.r;
      if (r.u > .58 && !W.flags.asked && !W.flags.noAsk) {
        W.flags.asked = true; const eta = (1 - r.u) * Math.hypot(340, 100) / 20, M = W.actors.filter(a => a !== r);
        const tgt = M.filter(a => a.x + 20 * eta <= RM.m[0] + 4).sort((p, q) => q.x - p.x)[0]; if (!tgt) return;
        if ((await L.send(W, r, 'GAP', { ask: 'gap' }, [tgt])).evs[0].ok) { tgt.yieldUntil = W.t + 3.5; const ans = (await L.send(W, tgt, 'GAP', { yield: true }, [r])).evs[0]; if (ans.ok) { r.trust = true; W.flags.tgt = tgt; } }
      }
    },
    actions: [
      { id: 'forge', label: 'Forged answer', help: 'An outsider tells the ramp vehicle that the gap is granted.', run: async W => { const evs = await L.atk.uncred(W, { x: W.r.x + 30, y: W.r.y - 30, stack: 'ssi' }, 'GAP', { yield: true }, [W.r]); W.flags.believed += evs.filter(e => e.ok).length; } },
      { id: 'tam', label: 'Tampered answer', help: 'The real answer with its content changed.', run: async W => { const c = W.flags.tgt && cap(W, W.flags.tgt, 'GAP'); if (need(W, c)) { const evs = await L.atk.tamper(W, { x: W.r.x + 30, y: W.r.y - 30, stack: W.flags.tgt.stack }, c, [W.r], { yield: false }); W.flags.believed += evs.filter(e => e.ok).length; } } },
      { id: 'rep', label: 'Replayed answer', help: 'The real answer sent a second time.', run: async W => { const c = W.flags.tgt && cap(W, W.flags.tgt, 'GAP'); if (need(W, c)) { const evs = await L.atk.replay(W, { x: W.r.x + 30, y: W.r.y - 30 }, c, [W.r]); W.flags.believed += evs.filter(e => e.ok).length; } } },
      { id: 'noask', plain: true, label: 'Merge without asking', help: 'For comparison: no request is sent. Reset first.', run: async W => { W.flags.noAsk = true; } },
    ],
    hero: W => [(W.r.merged ? (W.r.trust ? 'merged on a verified answer' : 'merged after waiting ' + (W.flags.waited || 0).toFixed(1) + ' s') : W.r.trust ? 'gap granted and verified' : 'approaching') + ' · false answers believed: ' + W.flags.believed, 'the ramp vehicle', W.flags.believed > 0],
    tiles: W => [['simulated time', W.t.toFixed(1) + ' s'], ['verifications', W.stats.v], ['waited at ramp end', (W.flags.waited || 0).toFixed(1) + ' s'], ['false answers refused', W.stats.atkRej + ' of ' + W.stats.atk, 1]],
    record: ['h1_C5_BSM_SSI', 'h1_C5_BSM_PKI', 'h2_C5_SSI', 'h4_C5'],
    script: [
      { cap: 'R comes down the ramp. On its current course it meets a mainline vehicle at the merge point.', run: 10.2 },
      { cap: 'An outsider tells R the gap is granted. Refused: R will not rely on it.', do: W => W.ex.actions[0].run(W), run: .4, shot: 'forged_answer' },
      { cap: 'R asks. The mainline vehicle verifies the request, slows, and answers. R verifies the answer.', run: 3, shot: 'yielding' },
      { cap: 'The real answer is replayed. Refused: R has seen it.', do: W => W.ex.actions[2].run(W), run: .6 },
      { cap: 'The gap is there when R arrives. It merges without stopping.', run: 6, shot: 'merged' },
    ],
  });

  X.push({
    id: 'e11', name: 'Rush hour', kind: 'road', q: 'Does it hold on a grid under a replay flood?',
    sentence: 'Many vehicles, many neighbours, and an attacker replaying captured messages as fast as it can.',
    cast: 'Twenty-four vehicles on a five by five grid, half of each kind.',
    limit: 'Twenty-four vehicles, not the thesis load. The flood here is a few hundred messages, not millions.',
    defaults: { n: 24, range: 120 }, knobs: ['n', 'range', 'seed'], bounds: [-16, -16, 416, 416], h: 400,
    drawBg: (g, P, sc, W, C) => { g.strokeStyle = C.line; g.lineWidth = Math.max(6, 10 * sc); for (let i = 0; i < 5; i++) { g.beginPath(); g.moveTo(...P([0, i * 100])); g.lineTo(...P([400, i * 100])); g.moveTo(...P([i * 100, 0])); g.lineTo(...P([i * 100, 400])); g.stroke(); } },
    setup: async W => {
      for (let i = 0; i < W.opt.n; i++) {
        const hz = W.rnd() < .5, line = Math.floor(W.rnd() * 5) * 100, along = W.rnd() * 400, d = W.rnd() < .5 ? 1 : -1;
        await L.addActor(W, { name: String(i + 1), small: true, stack: i % 2 ? 'pki' : 'ssi', x: hz ? along : line, y: hz ? line : along, dx: hz ? d : 0, dy: hz ? 0 : d, v: 11 });
      }
    },
    move: (W, dt) => {
      for (const a of W.actors) {
        if (a.dx == null) continue; let rem = a.v * dt;
        const nxt = (p, d) => d > 0 ? Math.floor(p / 100 + 1e-6) * 100 + 100 : Math.ceil(p / 100 - 1e-6) * 100 - 100;
        const p = a.dx ? a.x : a.y, d = a.dx || a.dy, node = nxt(p, d), dist = Math.abs(node - p);
        if (dist > rem) { if (a.dx) a.x += d * rem; else a.y += d * rem; }
        else {
          if (a.dx) a.x = node; else a.y = node;
          const opts = [[1, 0], [-1, 0], [0, 1], [0, -1]].filter(o => !(o[0] === -a.dx && o[1] === -a.dy) && a.x + o[0] * 100 >= 0 && a.x + o[0] * 100 <= 400 && a.y + o[1] * 100 >= 0 && a.y + o[1] * 100 <= 400);
          const o = opts[Math.floor(W.rnd() * opts.length)]; a.dx = o[0]; a.dy = o[1];
        }
        a.h = Math.atan2(a.dy, a.dx);
      }
    },
    step: async W => { if (every(W, L.BSM_EVERY)) W.sent = await L.bsmRound(W, W.actors); },
    actions: [{ id: 'flood', label: 'Replay flood', help: 'An attacker replays every message of the last round, three times over.', run: async W => {
      if (!W.sent || !W.sent.length) return L.note(W, 'Nothing captured yet. Run a few steps first.', 'rej');
      for (let k = 0; k < 3; k++) for (const [a] of W.sent) { const c = cap(W, a); await L.atk.replay(W, { x: 200, y: 200 }, c, c.rx); if (W.yield && a.i % 6 === 0) await W.yield(); } } }],
    hero: W => [W.stats.atkRej + ' of ' + W.stats.atk + ' refused', 'replayed messages in this run', W.stats.atk > W.stats.atkRej],
    tiles: W => [['simulated time', W.t.toFixed(1) + ' s'], ['verifications', W.stats.v], ['first contacts', W.stats.c], ['flood messages', W.stats.atk], ['refused', W.stats.atkRej, 1]],
    record: ['h10', 'h4_C6', 'h9', 'h2_C6_SSI', 'h2_C6_PKI', 'kv_K-4'],
    script: [
      { cap: 'Vehicles meet at every corner, so first contacts keep coming.', run: 6, shot: 'grid' },
      { cap: 'The attacker replays a whole round of traffic three times. Every copy is refused, and each refusal still costs a check.', do: W => W.ex.actions[0].run(W), run: .5, shot: 'flood' },
      { cap: 'Traffic carries on. The record table shows the thesis result, including the two checks that did not pass.', run: 3 },
    ],
  });

  /* ---------- slow path ---------- */
  const ROLES = ['MANUFACTURER', 'DEALER', 'SERVICE_CENTER', 'INSURANCE_COMPANY', 'GOVERNMENT_DMV', 'POLICE', 'INSPECTION_STATION', 'OWNER'];
  const EVENTS = { REGISTRATION: ['GOVERNMENT_DMV'], INSPECTION: ['INSPECTION_STATION', 'GOVERNMENT_DMV'], MAINTENANCE: ['DEALER', 'SERVICE_CENTER', 'OWNER'], REPAIR: ['DEALER', 'SERVICE_CENTER'],
    MODIFICATION: ['SERVICE_CENTER', 'OWNER'], RECALL: ['MANUFACTURER'], ACCIDENT: ['POLICE', 'INSURANCE_COMPANY', 'OWNER'], INSURANCE_CLAIM: ['INSURANCE_COMPANY', 'OWNER'], THEFT_REPORT: ['POLICE', 'OWNER'], RECOVERY: ['POLICE'], DECOMMISSION: ['MANUFACTURER', 'GOVERNMENT_DMV'] };
  const low = s => s.replace(/_/g, ' ').toLowerCase();
  function attest(W, role, event, impostor) {
    const F = W.flags, payload = JSON.stringify({ vehicle: 'did:ethr:demo-vehicle', event, role, n: F.tries.length + 1 });
    const sig = L.crypto.ssiSign(impostor ? L.crypto.ssiKey() : W.roles[role], payload), who = L.crypto.ssiRecover(payload, sig);
    let why = null;
    if (who !== W.roles[role].addr) why = 'signer is not the registered ' + low(role);
    else if (!EVENTS[event].includes(role)) why = low(role) + ' may not attest ' + low(event);
    F.tries.push({ role, event, why, impostor });
    if (!why) { F.ledger.push({ event, role, addr: who }); F.wallet.push(low(event) + ' attestation, by ' + low(role)); }
    window.Stage && window.Stage.render();
  }
  X.push({
    id: 'e12', name: 'A vehicle\'s life', kind: 'slow path', q: 'Who may write what about a vehicle?',
    sentence: 'The registry accepts a lifecycle event only when the signer is registered for a role and that role is allowed for that event.',
    cast: 'Eight roles, eleven event types, one vehicle. The table of who may attest what is copied from MOBIVIDRegistryV2.sol.',
    limit: 'No ledger runs in the browser. The signature and the role table are checked for real. Gas is shown only in the record table.',
    panels: { road: 0, seq: 0, log: 0, lat: 0, mat: 0 }, bounds: [0, 0, 1, 1],
    setup: async W => { W.roles = {}; ROLES.forEach(r => W.roles[r] = L.crypto.ssiKey()); Object.assign(W.flags, { tries: [], ledger: [], wallet: [] }); },
    hero: W => [W.flags.ledger.length + ' written · ' + W.flags.tries.filter(t => t.why).length + ' refused', 'lifecycle events submitted to the registry', false],
    tiles: W => [['submitted', W.flags.tries.length], ['ledger writes', W.flags.ledger.length], ['wallet entries', W.flags.wallet.length], ['refused', W.flags.tries.filter(t => t.why).length, 1]],
    extraTitle: 'Submit an event',
    extra: (W, s) => {
      s.fit(1); const d = s.dom, F = W.flags;
      if (d._w !== W) {
        d._w = W; d.textContent = '';
        const row = s.el('div', 'btnrow'), sr = s.el('select'), se = s.el('select');
        ROLES.forEach(r => { const o = s.el('option', null, low(r)); o.value = r; sr.append(o); }); Object.keys(EVENTS).forEach(e => { const o = s.el('option', null, low(e)); o.value = e; se.append(o); });
        const b1 = s.el('button', null, 'Sign and submit'), b2 = s.el('button', 'atk', 'Submit as impostor');
        b1.onclick = () => attest(W, sr.value, se.value); b2.onclick = () => attest(W, sr.value, se.value, true);
        row.append(sr, se, b1, b2); const cols = s.el('div', 'cols3'); ['Attempts', 'Ledger', 'Vehicle wallet'].forEach(t => { const c = s.el('div'); c.append(s.el('h3', null, t), s.el('ol')); cols.append(c); });
        d.append(row, cols);
      }
      const [a, l, w] = d.querySelectorAll('ol'); a.textContent = l.textContent = w.textContent = '';
      F.tries.forEach(t => a.append(s.el('li', t.why ? 'rej' : '', low(t.role) + (t.impostor ? ' (impostor)' : '') + ' signs ' + low(t.event) + (t.why ? '. REFUSED: ' + t.why : '. Accepted'))));
      F.ledger.forEach(e => l.append(s.el('li', null, low(e.event) + ' · ' + e.addr.slice(0, 10) + '…')));
      F.wallet.forEach(e => w.append(s.el('li', null, e)));
    },
    record: ['mobi_MOBI-VID-V2', 'mobi_CVIN-Combined', 'mobi_ERC-1056'],
    script: [
      { cap: 'The motor vehicle authority registers the vehicle. Written to the ledger, and the wallet gains an entry.', do: W => attest(W, 'GOVERNMENT_DMV', 'REGISTRATION'), run: .1 },
      { cap: 'A service centre records maintenance, then a repair. Both allowed.', do: W => { attest(W, 'SERVICE_CENTER', 'MAINTENANCE'); attest(W, 'SERVICE_CENTER', 'REPAIR'); }, run: .1 },
      { cap: 'The owner tries to issue a recall. Refused: only the manufacturer may.', do: W => attest(W, 'OWNER', 'RECALL'), run: .1, shot: 'role_refused' },
      { cap: 'Someone signs a theft report as the police with the wrong key. Refused: the signer is not the registered police key.', do: W => attest(W, 'POLICE', 'THEFT_REPORT', true), run: .1 },
      { cap: 'The real police report the theft and later the recovery. The manufacturer issues a recall. The authority decommissions the vehicle.', do: W => { attest(W, 'POLICE', 'THEFT_REPORT'); attest(W, 'POLICE', 'RECOVERY'); attest(W, 'MANUFACTURER', 'RECALL'); attest(W, 'GOVERNMENT_DMV', 'DECOMMISSION'); }, run: .1, shot: 'life' },
    ],
  });

  const TOLL = { ssi: ['ev-1', 'car-2', 'truck-3', 'ambulance-4', 'suspended-5', 'revoked-6'], legacy: ['legacy-7', 'legacy-8'], gx: 430 };
  X.push({
    id: 'e13', name: 'Toll lane', kind: 'slow path', q: 'What changes at a toll gantry when a vehicle carries a credential?',
    sentence: 'The credential lane admits a vehicle on a verified presentation and a status check. The legacy lane reads a plate.',
    cast: 'Six vehicles on the credential lane, two on the legacy lane, one gantry. Names follow the X1 result file.',
    limit: 'No payment and no ledger read happen in the browser. Revenue and read time are in the record table.',
    bounds: [0, -70, 640, 50], h: 200, panels: { mat: 0 },
    drawBg: (g, P, sc, W, C, w) => { [-22, 22].forEach(y => { const a = P([0, y]); g.fillStyle = C.line; g.fillRect(0, a[1] - 9, w, 18); }); const t = P([TOLL.gx, -36]), b = P([TOLL.gx, 36]); g.strokeStyle = C.ink; g.lineWidth = 4; g.beginPath(); g.moveTo(t[0], t[1]); g.lineTo(b[0], b[1]); g.stroke(); g.fillStyle = C.muted; g.font = '10px ' + C.mono; g.textAlign = 'left'; g.fillText('credential lane', 6, P([0, -22])[1] - 13); g.fillText('legacy lane', 6, P([0, 22])[1] - 13); },
    setup: async W => {
      W.gantry = await L.addActor(W, { name: 'GANTRY', kind: 'gantry', x: TOLL.gx, y: -52, passive: true });
      for (let i = 0; i < 6; i++) { const n = TOLL.ssi[i], a = await L.addActor(W, { name: n, kind: /truck/.test(n) ? 'truck' : /amb/.test(n) ? 'ev' : 'car', x: 330 - 74 * i, y: -22, lane: 'ssi' }); if (/susp/.test(n)) W.suspended.add(a.ids.ssi.cred.id); if (/revoked/.test(n)) W.status.add(a.ids.ssi.cred.id); }
      TOLL.legacy.forEach((n, i) => { const a = { name: n, kind: 'car', stack: 'none', x: 200 - 160 * i, y: 22, lane: 'legacy', i: W.actors.length, ids: {} }; W.actors.push(a); });
      Object.assign(W.flags, { ok: 0, no: 0, plate: 0 });
    },
    move: (W, dt) => {
      for (const a of W.actors) {
        if (!a.lane) continue; const ahead = W.actors.filter(o => o.lane === a.lane && o !== a && Math.abs(o.y - a.y) < 6 && o.x > a.x && o.x - a.x < 34).length;
        if (a.lane === 'ssi' && a.dec == null && a.x >= TOLL.gx - 40) { a.asking = true; continue; }
        if (a.dec === false) { a.y = Math.max(-60, a.y - 12 * dt); a.x += 6 * dt; continue; }
        if (!ahead) a.x += 18 * dt;
        if (a.lane === 'legacy' && !a.read && a.x >= TOLL.gx) { a.read = true; a.tagText = 'plate read'; W.flags.plate++; }
      }
    },
    step: async W => {
      const a = W.actors.find(q => q.asking && q.dec == null && !q.busy); if (!a) return; a.busy = true;
      const e = (await L.send(W, a, 'TOLL', { corridor: 'BC-HWY-99-NB' }, [W.gantry])).evs[0]; a.dec = e.ok;
      if (e.ok) { W.flags.ok++; a.tagText = 'admitted'; } else { W.flags.no++; a.tagText = 'denied'; a.tagBad = true; a.color = 'spray'; }
    },
    hero: W => [W.flags.ok + ' of 6 admitted · ' + W.flags.no + ' denied', 'credential lane. Legacy lane plates read: ' + W.flags.plate + '. Of record: ' + REC().x1_ssi.value + ' admitted, denied ' + REC().x1_denied.value],
    tiles: W => [['simulated time', W.t.toFixed(1) + ' s'], ['presentations verified', W.stats.v], ['admitted', W.flags.ok], ['denied', W.flags.no, 1], ['plates read', W.flags.plate]],
    record: ['x1_ssi', 'x1_denied', 'x1_read', 'x1_rev'],
    script: [
      { cap: 'Each vehicle on the top lane presents a credential. The gantry verifies it and checks its status.', run: 9, shot: 'admitting' },
      { cap: 'The fifth is suspended and the sixth is revoked. Both are valid signatures from a real issuer, and both are turned away on status.', run: 16, shot: 'denied' },
      { cap: 'On the bottom lane the gantry reads a plate. It learns the plate and nothing about standing.', run: 3 },
    ],
  });

  /* ---------- play the record ---------- */
  X.push({
    id: 'e14', name: 'Play the record', kind: 'result of record', q: 'What did the real harness actually do?',
    sentence: 'This is not the browser engine. It replays a trace written by the Python harness, and every count on screen is read from that file.',
    cast: 'Fifty vehicles on a five kilometre, three lane road, and one attacker replaying messages. Positions are drawn from every second step.',
    limit: 'The road is squeezed to fit: five kilometres across, three lanes down. Only the links of the current instant are drawn.',
    panels: { seq: 0, log: 0, lat: 0, mat: 0 }, bounds: [0, -12, 5000, 20], stretch: true, h: 190,
    legend: [['--ssi', 'SSI'], ['--pki', 'PKI'], ['--spray', 'attacker, or rejected delivery']],
    drawBg: (g, P, sc, W, C, w) => { [0, 3.5, 7].forEach(y => { const a = P([0, y]); g.fillStyle = C.line; g.fillRect(0, a[1] - 7, w, 14); }); },
    setup: async W => {
      const TR = window.LAB_TRACE; W.TR = TR;
      TR.pops.forEach((p, i) => W.actors.push({ i, name: '', small: true, kind: 'car', stack: 'none', color: p === 'rogue' ? 'spray' : p, x: -99, y: 0, ids: {} }));
      Object.assign(W.flags, { si: 0, ti: 0, tx: 0, rx: 0, cold: 0, warm: 0, rej: 0, why: {} });
    },
    step: async W => {
      const TR = W.TR, F = W.flags; W.links = [];
      while (F.si < TR.steps.length - 1 && TR.steps[F.si + 1][0] <= W.t + 1e-6) F.si++;
      for (const q of TR.steps[F.si][1]) { const a = W.actors[q[0]]; a.x = q[1]; a.y = q[2]; }
      while (F.ti < TR.tx.length && TR.tx[F.ti][0] <= W.t + 1e-6) {
        const m = TR.tx[F.ti++], s = W.actors[m[1]]; F.tx++;
        for (const r of m[3]) { F.rx++; if (!r[2]) { F.rej++; F.why[r[3]] = (F.why[r[3]] || 0) + 1; } else if (r[1]) F.warm++; else F.cold++;
          const d = W.actors[r[0]]; W.links.push({ a: [s.x, s.y], b: [d.x, d.y], ok: !!r[2], first: !r[1], stack: TR.pops[m[1]] }); }
      }
    },
    hero: W => { const F = W.flags, why = Object.entries(F.why).map(e => e[1] + ' ' + e[0]).join(', '); return [F.rej + ' rejected' + (why ? ' (' + why + ')' : ''), 'RESULT OF RECORD. ' + W.TR.file + ', seed ' + W.TR.header.seed + ', commit ' + W.TR.header.commit + ', t = ' + Math.min(W.t, 20).toFixed(1) + ' s', F.rej > 0]; },
    tiles: W => { const F = W.flags, T = W.TR.counts; return [['trace time', Math.min(W.t, 20).toFixed(1) + ' s'], ['sent', F.tx + ' / ' + T.tx], ['deliveries', F.rx + ' / ' + T.rx], ['first contacts', F.cold + ' / ' + T.cold], ['cached', F.warm + ' / ' + T.warm], ['rejected', F.rej + ' / ' + T.rejected, 1]]; },
    extraTitle: 'Every delivery so far, by outcome',
    extra: (W, s) => {
      const [g, w, h] = s.fit(64), C = s.C, F = W.flags, tot = Math.max(1, F.rx); let x = 4;
      [[F.warm, C.ssi, 'cached'], [F.cold, C.ink, 'first contact'], [F.rej, C.spray, 'rejected']].forEach(p => { const bw = Math.max(p[0] ? 3 : 0, p[0] / tot * (w - 8)); g.fillStyle = p[1]; g.fillRect(x, 8, bw, 22); x += bw; });
      g.font = '11px ' + C.mono; g.fillStyle = C.ink; g.textAlign = 'left';
      g.fillText('cached ' + F.warm + '   first contact ' + F.cold + '   rejected ' + F.rej + '   of ' + F.rx + ' deliveries', 4, 50);
    },
    record: [], recordNote: 'The numbers on this exhibit come from the committed trace file itself. It is one run, not a register row.',
    script: [
      { cap: 'Real harness output. Fifty vehicles meet for the first time in the opening instants.', run: 1, shot: 'opening' },
      { cap: 'After that almost every delivery is a cached check.', run: 9 },
      { cap: 'The attacker joins at ten seconds and replays. Orange links are rejected deliveries.', run: 5, shot: 'attacker' },
      { cap: 'The trace ends. The counters equal the totals in the file.', run: 5.2, shot: 'totals' },
    ],
  });
})();
