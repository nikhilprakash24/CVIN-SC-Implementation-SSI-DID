/* Real runs: six CAV scenarios played back from traces written by the Python
   suite on SUMO (cv2x-testbed/cav/traces). Nothing here is computed in the
   browser: positions, signal states, messages, refusals and counts are read
   from the trace, cut down by build_lab_data.py. One run each. */
(() => {
  const EX = window.EXHIBITS, CAV = () => window.LAB_CAV || {};
  const need = keys => Promise.all(keys.filter(k => !CAV()[k]).map(k => new Promise((ok, no) => {
    const s = document.createElement('script'); s.src = 'cav_' + k + '.js'; s.onload = ok; s.onerror = () => no(new Error('could not load cav_' + k + '.js')); document.head.append(s);
  })));
  const words = s => String(s).replace(/_/g, ' ');
  const SIGCOL = (ch, C) => ch === 'G' || ch === 'g' ? C.ok : ch === 'y' || ch === 'Y' ? C.pki : C.spray;
  // SUMO lists a junction's movements clockwise from the north approach
  const groups = s => { const n = s.length, a = Math.floor(n / 4), b = Math.ceil(n / 4); return n % 4 ? [s[0], s[a], s[a + b], s[2 * a + b]] : [s[0], s[n / 4], s[n / 2], s[3 * n / 4]]; };

  function make(cfg) {
    return {
      id: cfg.id, name: cfg.name, kind: 'real run', q: cfg.q, sentence: cfg.sentence, cast: cfg.cast,
      limit: 'One traced run on a shared host, so no timing is quoted from it. ' + (cfg.limit || '') + ' Links are a sample of each half second: every refused delivery and every role message, and up to thirty routine ones.',
      panels: { seq: 0, log: 0, lat: 0, mat: 0 }, bounds: cfg.view.slice(), stretch: !!cfg.stretch, h: cfg.h, knobs: [],
      legend: [['--ssi', 'vehicle, station or accepted message (thick: first contact or role message)'], ['--spray', 'refused, revoked or forged']],
      record: cfg.record, recordNote: 'The picture is one run. These rows are the measured results of the full suite for the same scenario.',
      drawBg(g, P, sc, W, C) {
        const D = W && W.D; if (!D) return;
        const sy = Math.abs(P([0, 1])[1] - P([0, 0])[1]); g.strokeStyle = C.line; g.lineCap = 'butt';
        for (const l of D.lanes) { g.lineWidth = Math.max(3, l[0] * sy); g.beginPath(); l[1].forEach((p, i) => { const q = P(p); i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]); }); g.stroke(); }
        const S = W.flags.sig || {};
        for (const j in D.sigPos) if (S[j]) {
          const c = P(D.sigPos[j]), gr = groups(S[j]), off = [[0, -13], [13, 0], [0, 13], [-13, 0]];
          gr.forEach((ch, i) => { g.fillStyle = SIGCOL(ch, C); g.strokeStyle = C.ink; g.lineWidth = 1; g.beginPath(); g.arc(c[0] + off[i][0], c[1] + off[i][1], 4.5, 0, 7); g.fill(); g.stroke(); });
        }
      },
      async setup(W) {
        await need(cfg.data); const D = W.D = CAV()[cfg.data[0]]; W.D2 = cfg.data[1] ? CAV()[cfg.data[1]] : null;
        const st = new Map(D.stations.map(s => [s[0], s]));
        D.ids.forEach((name, i) => {
          const role = D.role[i], fixed = st.get(i), plain = /\.\d+$/.test(name) && !(cfg.show && cfg.show.test(name));
          W.actors.push({ i, name: plain ? '' : name, small: plain, stack: 'ssi', ids: {}, hidden: !fixed, fixed: !!fixed,
            kind: fixed ? 'rsu' : role === 'platoon' ? 'truck' : role === 'emergency' && !D.rogue.includes(i) ? 'ev' : 'car',
            color: D.rogue.includes(i) ? 'spray' : undefined, x: fixed ? fixed[1] : 0, y: fixed ? fixed[2] : 0 });
        });
        Object.assign(W.flags, { si: 0, wi: 0, gi: 0, ei: 0, ri: 0, tx: 0, rx: 0, ok: 0, cold: 0, rej: 0, why: {}, kinds: {}, atk: {}, atkN: 0, atkRej: 0, rv: [0, 0], rvSeries: [], grants: 0, last: null, sig: null, note: '' });
      },
      async step(W) {
        const D = W.D, F = W.flags, t = W.t + 1e-6, id = n => W.actors[D.ids.indexOf(n)];
        while (F.si < D.steps.length - 1 && D.steps[F.si + 1][0] <= t) F.si++;
        const A = D.steps[F.si], B = D.steps[Math.min(F.si + 1, D.steps.length - 1)], al = B[0] > A[0] ? Math.max(0, Math.min(1, (W.t - A[0]) / (B[0] - A[0]))) : 0;
        const nb = new Map(B[1].map(q => [q[0], q]));
        for (const a of W.actors) if (!a.fixed) a.hidden = true;
        for (const q of A[1]) { const a = W.actors[q[0]], b = nb.get(q[0]) || q; a.hidden = false; a.x = q[1] + (b[1] - q[1]) * al; a.y = q[2] + (b[2] - q[2]) * al; a.h = (q[3] - 90) * Math.PI / 180; }
        while (F.gi < D.sig.length && D.sig[F.gi][0] <= t) F.sig = D.sig[F.gi++][1];
        while (F.ei < D.events.length && D.events[F.ei][0] <= t) {
          const e = D.events[F.ei++], a = id(e[2]);
          if (e[1] === 'joined' && a) a.tagText = 'joined';
          if (e[1] === 'ghost_chosen' && a) { a.name = e[2]; a.small = false; a.tagText = 'ghost'; a.tagBad = true; a.color = 'spray'; }
          if (e[1] === 'hard_braking' && a) a.tagText = 'braking';
          if (e[1] === 'preemption_granted') { F.grants++; const c = id('ctl_' + e[3]); if (c) c.tagText = 'granted'; }
          F.note = 't = ' + e[0] + ' s: ' + words(e[1]) + (e[3] ? ' at ' + e[3] : '') + (e[2] ? ' (' + e[2] + ')' : '');
        }
        while (F.ri < D.revoke.length && D.revoke[F.ri][0] <= t) { const r = D.revoke[F.ri++], a = W.actors[r[1]]; a.tagText = 'revoked'; a.tagBad = true; a.color = 'spray'; F.note = 't = ' + r[0] + ' s: credential of ' + D.ids[r[1]] + ' revoked'; }
        while (F.wi < D.wins.length && D.wins[F.wi][0] <= t) {
          const w = F.last = D.wins[F.wi++];
          for (const k in w[1]) { const c = w[1][k], s = F.kinds[k] || (F.kinds[k] = [0, 0, 0]); s[0] += c[0]; s[1] += c[1]; s[2] += c[3]; F.tx += c[0]; F.ok += c[1]; F.cold += c[2]; F.rej += c[3]; F.rx += c[1] + c[3]; }
          for (const y in w[2]) F.why[y] = (F.why[y] || 0) + w[2][y];
          for (const a of w[4]) { const s = F.atk[a[0]] || (F.atk[a[0]] = [0, 0]); s[0] += a[2]; s[1] += a[3]; F.atkN += a[2]; F.atkRej += a[3]; }
          F.rv[0] += w[5][0]; F.rv[1] += w[5][1]; if (D.revoke.length && w[0] > D.revoke[0][0]) F.rvSeries.push([w[0], F.rv[0]]);
        }
        W.links = []; W.flashes = [];
        const w = F.last; if (!w || W.t - w[0] >= D.win) return;
        for (const l of w[3].slice().sort((p, q) => (p[2] === 3) - (q[2] === 3))) { const a = W.actors[l[0]], b = W.actors[l[1]]; if (a.hidden || b.hidden) continue; W.links.push({ a: [a.x, a.y], b: [b.x, b.y], ok: l[2] !== 3, first: l[2] === 1, bold: l[2] === 2, stack: 'ssi' }); }
        const hit = new Set(); for (const a of w[4]) for (const to of a[4]) hit.add(to);
        [...hit].forEach((to, n) => { const r = W.actors[to]; if (!r.hidden) W.flashes.push({ xy: [r.x, r.y], until: W.tick + 2, label: W.flashes.length ? '' : 'forged, refused' }); });
        if (cfg.follow) { const f = id(cfg.follow); if (f && !f.hidden) { W.ex.bounds[0] = f.x - cfg.half; W.ex.bounds[2] = f.x + cfg.half; } }
      },
      hero(W) { const D = W.D, h = cfg.hero(W.flags, D); return [h[0], 'ONE TRACED RUN on SUMO, not a result of record. ' + h[1] + ' Trace ' + D.file.split('/').pop() + ', seed ' + D.seed + ', code ' + D.commit + ', t = ' + Math.min(W.t, D.duration).toFixed(1) + ' of ' + D.duration + ' s.', h[2]]; },
      tiles(W) { const F = W.flags, T = W.D.totals, n = Object.values(T.atk).reduce((s, a) => s + a[0], 0); return [['sent', F.tx + ' / ' + T.tx], ['deliveries', F.rx + ' / ' + T.rx], ['first contacts', F.cold + ' / ' + T.cold], ['refused deliveries', F.rej + ' / ' + T.rej, F.rej > 0], ['forged, refused', F.atkRej + ' / ' + n, F.atkN > 0], ['last event', F.note || 'none yet']]; },
      extraTitle: cfg.chart ? 'Deliveries from the revoked truck accepted after its revocation, two runs of the same seed' : 'Counted from the trace so far',
      extra(W, s) {
        const D = W.D, F = W.flags, C = s.C;
        if (cfg.chart && W.D2) {
          const [g, w, h] = s.fit(170), t0 = D.revoke[0][0], t1 = D.duration + D.win, other = []; let acc = 0;
          for (const q of W.D2.wins) { acc += q[5][0]; if (q[0] > t0 && q[0] <= W.t + 1e-6) other.push([q[0], acc]); }
          const top = Math.max(10, W.D2.totals.rv[0]), X = t => 46 + (t - t0) / (t1 - t0) * (w - 190), Y = v => h - 24 - v / top * (h - 44);
          g.strokeStyle = C.line; g.lineWidth = 1; g.beginPath(); g.moveTo(46, 12); g.lineTo(46, h - 24); g.lineTo(w - 144, h - 24); g.stroke();
          g.font = '10px ' + C.mono; g.fillStyle = C.muted; g.textAlign = 'right'; g.fillText(top, 42, 18); g.fillText('0', 42, h - 22); g.textAlign = 'center'; g.fillText('revoked at ' + t0 + ' s', 46, h - 8); g.fillText(D.duration + ' s', w - 144, h - 8);
          const line = (pts, col, lab) => { if (!pts.length) return; g.strokeStyle = col; g.lineWidth = 2.5; g.beginPath(); g.moveTo(X(t0), Y(0)); pts.forEach(p => g.lineTo(X(p[0]), Y(p[1]))); g.stroke(); const e = pts[pts.length - 1]; g.fillStyle = col; g.textAlign = 'left'; g.font = '700 11px ' + C.mono; g.fillText(lab + ': ' + e[1], X(e[0]) + 6, Y(e[1]) + 4); };
          line(other, C.spray, 'no re-check'); line(F.rvSeries, C.ssi, 'every 10');
        } else s.fit(2);
        const d = s.dom; d.textContent = ''; const tb = s.el('table'), row = (cells, tag) => { const tr = s.el('tr'); cells.forEach((c, i) => { const td = s.el(tag || 'td', i ? 'num' : null, c); tr.append(td); }); tb.append(tr); };
        row(['Message', 'Sent', 'Accepted', 'Refused'], 'th');
        for (const k in D.totals.kinds) { const c = F.kinds[k] || [0, 0, 0]; row([k, c[0], c[1], c[2]]); }
        for (const a in D.totals.atk) { const c = F.atk[a] || [0, 0], T = D.totals.atk[a]; row(['forged: ' + words(a) + ' (' + T[3] + ' layer, ' + words(T[2]) + ')', c[0], c[0] - c[1], c[1]]); }
        d.append(tb);
      },
      script: cfg.script,
    };
  }

  EX.push(make({ id: 'r1', name: 'Real run: platoon', data: ['c1_k10', 'c1_main'], chart: true, view: [0, -14, 520, 24], stretch: true, h: 170, follow: 'p3', half: 230,
    q: 'On real SUMO, what happens to a revoked platoon member?', sentence: 'A traced run of the platoon scenario with a status re-check every ten messages, beside the same seed with no re-check.',
    cast: 'Six trucks in a platoon, a seventh that joins at 29 s, a car that forges platoon messages from 30 s, and truck p3, revoked at 45 s.', limit: 'The road is stretched vertically: three lanes are 10 m across.',
    record: ['h6', 'k10', 'h5_refresh_k30', 'h4_C1', 'h1_C1_PCM_SSI'],
    hero: (F, D) => [F.ri ? F.rv[0] + ' accepted · ' + F.rv[1] + ' refused' : 'no revocation yet', 'Deliveries of p3\'s messages, over every receiver, since its revocation at 45 s, with a re-check every 10 messages.', F.rv[1] > 0],
    script: [
      { cap: 'A real SUMO run. Six trucks hold a platoon and exchange control messages thirty times a second.', run: 10, shot: 'platoon' },
      { cap: 'At 29 s the seventh truck joins. Its request carried a platoon-role credential and the leader verified it.', run: 19.6, shot: 'joined' },
      { cap: 'From 30 s a car forges join requests and control messages. Every one is refused: its credential does not hold.', run: 3, shot: 'ghost' },
      { cap: 'At 45 s the credential of p3 is revoked. Receivers reach their next status check within ten messages and refuse it.', run: 14, shot: 'revoked' },
      { cap: 'End of the run. Without a re-check the same truck was accepted every time, to the end.', run: 14.2, shot: 'totals' },
    ] }));
  EX.push(make({ id: 'r2', name: 'Real run: hard brake', data: ['c2'], view: [0, -14, 640, 24], stretch: true, h: 170, follow: 'lead', half: 300,
    q: 'On real SUMO, does only the genuine brake warning get through?', sentence: 'A traced run of the hard-braking scenario on a highway.',
    cast: 'Twenty-one vehicles. The lead brakes hard at 30 s. Copies of its warning are replayed and altered.', limit: 'The road is stretched vertically.',
    record: ['h1_C2_BSM_SSI', 'h2_C2_SSI', 'h4_C2'],
    hero: (F, D) => ['warnings accepted: ' + ((F.kinds.EEBL || [0, 0])[1]) + ' · false copies refused: ' + F.atkRej + ' of ' + F.atkN, 'Brake warnings (EEBL) delivered and verified, and injected copies.', false],
    script: [
      { cap: 'A real SUMO run. Traffic cruises and exchanges routine safety messages.', run: 20, shot: 'cruise' },
      { cap: 'At 30 s the lead vehicle brakes hard and warns. Thick links are the warning reaching vehicles in range.', run: 10.6, shot: 'braking' },
      { cap: 'A second later the warning is replayed and an altered copy is sent. Each is refused.', run: 1, shot: 'refused' },
      { cap: 'End of the run.', run: 14.1, shot: 'totals' },
    ] }));
  EX.push(make({ id: 'r3', name: 'Real run: intersection', data: ['c3'], view: [-230, -230, 230, 230], h: 440,
    q: 'On real SUMO, which signal messages do vehicles refuse, and why?', sentence: 'A traced run of the signalised intersection. The roadside unit broadcasts phase and map messages.',
    cast: 'Forty-four vehicles, one roadside unit at the junction, and four kinds of forged signal message from 20 s.', limit: 'Signal heads are drawn as one dot per approach, taken from the first movement of each.',
    record: ['h1_C3_SPAT_SSI', 'h1_C3_SPAT_PKI', 'h4_C3', 'i1', 'i5'],
    hero: (F, D) => [F.atkRej + ' of ' + F.atkN + ' forged signal messages refused', 'Four kinds: a unit with a credential from an untrusted issuer, an altered phase message, a real unit from another junction, and a unit permitted to send maps only.', false],
    script: [
      { cap: 'A real SUMO run. The roadside unit at the centre sends signal phase messages to every vehicle in range.', run: 10, shot: 'signals' },
      { cap: 'From 20 s forged signal messages reach the vehicles. Each cross marks a receiver refusing one.', run: 10.7, shot: 'forged' },
      { cap: 'The phase changes at 45 s. Vehicles follow the genuine messages only.', run: 25.6, shot: 'phase_change' },
      { cap: 'End of the run. The table gives each forgery and the reason it was refused.', run: 14.4, shot: 'totals' },
    ] }));
  EX.push(make({ id: 'r4', name: 'Real run: green corridor', data: ['c4'], view: [0, -310, 1600, 310], h: 420,
    q: 'On real SUMO, who gets signal priority?', sentence: 'A traced run of the three-signal corridor. An emergency vehicle requests priority and an intruder tries the same.',
    cast: 'One hundred and twenty-six vehicles, three signal controllers, the emergency vehicle "ev" and the "intruder".', limit: 'Signal heads are drawn as one dot per approach. Positions are drawn from every fifth step and interpolated.',
    record: ['h7_main', 'h7_none', 'h7_save', 'h8a', 'h8c', 'h4_C4'],
    hero: (F, D) => ['granted to ev: ' + F.grants + ' of 3 signals · intruder refused: ' + F.atkRej + ' of ' + F.atkN, 'Priority requests (SRM) and the controllers\' answers.', false],
    script: [
      { cap: 'A real SUMO run. From 16 s the intruder asks the first controller for priority. Refused: its emergency credential comes from an untrusted issuer.', run: 16.6, shot: 'intruder' },
      { cap: 'At 29 s the first controller grants priority to the real emergency vehicle.', run: 13, shot: 'grant_j1' },
      { cap: 'At 45 s the second controller grants.', run: 16, shot: 'grant_j2' },
      { cap: 'At 61 s the third controller grants.', run: 16, shot: 'grant_j3' },
      { cap: 'End of the run. No request from the intruder was granted.', run: 59.1, shot: 'totals' },
    ] }));
  EX.push(make({ id: 'r5', name: 'Real run: ramp merge', data: ['c5'], view: [440, -6, 1260, 82], stretch: true, h: 250, show: /^ramp\./,
    q: 'On real SUMO, which merge answers does the ramp vehicle refuse?', sentence: 'A traced run of the cooperative on-ramp merge.',
    cast: 'Eighty-three vehicles. Ramp vehicles ask for a gap and mainline vehicles answer. One answer is altered and four are replayed.', limit: 'The view is the merge area only and is stretched vertically.',
    record: ['h1_C5_BSM_SSI', 'h2_C5_SSI', 'h4_C5'],
    hero: (F, D) => ['answers accepted: ' + ((F.kinds.MCM_ACK || [0, 0])[1]) + ' · false answers refused: ' + F.atkRej + ' of ' + F.atkN, 'Merge requests (MCM_REQ) and answers (MCM_ACK).', false],
    script: [
      { cap: 'A real SUMO run. Ramp vehicles approach the highway from the lower left.', run: 15, shot: 'merge_zone' },
      { cap: 'At 22 s an altered answer reaches a ramp vehicle. Refused.', run: 7.7, shot: 'tampered' },
      { cap: 'At 24 s old answers are replayed to four ramp vehicles. Refused.', run: 2, shot: 'replayed' },
      { cap: 'End of the run.', run: 66, shot: 'totals' },
    ] }));
  EX.push(make({ id: 'r6', name: 'Real run: urban grid', data: ['c6'], view: [-170, -770, 770, 170], h: 520,
    q: 'On real SUMO, what does identity load look like on a full grid?', sentence: 'A traced run of the congested grid, the load case.',
    cast: 'One hundred and sixty vehicles on a five by five grid. The grid fills for thirty seconds before messaging starts. No attack in this arm.', limit: 'Positions are drawn from every fifth step and interpolated.',
    record: ['h2_C6_SSI', 'h2_C6_PKI', 'h1_C6_BSM_SSI', 'h9', 'h10', 'h4_C6'],
    hero: (F, D) => [F.cold + ' first contacts · ' + (F.ok - F.cold) + ' cached checks', 'Every delivery in this run was verified. First contacts keep arriving as vehicles meet at corners.', false],
    script: [
      { cap: 'A real SUMO run. The grid fills with traffic for thirty seconds before any message is sent.', run: 29.4 },
      { cap: 'Messaging starts at 30 s. Every vehicle in range is a stranger: thick links are first contacts.', run: 1.2, shot: 'first_contacts' },
      { cap: 'Fifteen seconds later almost every check is a cached one. New first contacts appear as vehicles meet.', run: 15, shot: 'dense' },
      { cap: 'End of the run.', run: 15.1, shot: 'totals' },
    ] }));
})();
