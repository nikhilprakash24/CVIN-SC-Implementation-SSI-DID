/* CVIN interaction lab: the road. Every message is signed and verified with real ECDSA. */
(() => {
const REC = window.LAB_REC;
const $ = id => document.getElementById(id);
const cssMemo = {};
const css = n => cssMemo[n] ??= getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const enc = new TextEncoder();
const now = () => performance.now();
const hex = a => Array.from(a, b => b.toString(16).padStart(2, '0')).join('');
const b64 = buf => btoa(String.fromCharCode(...new Uint8Array(buf)));
const unb64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const nm = i => 'V' + String(i + 1).padStart(2, '0');

/* ---------- crypto ---------- */
let EC;
const ethHash = str => {
  const m = enc.encode(str), p = enc.encode('\x19Ethereum Signed Message:\n' + m.length);
  const all = new Uint8Array(p.length + m.length); all.set(p); all.set(m, p.length);
  return keccak256.array(all);
};
const addrOf = pubArr => '0x' + hex(keccak256.array(pubArr.slice(1)).slice(-20));
const ssiKey = () => { const k = EC.genKeyPair(); return { k, addr: addrOf(k.getPublic(false, 'array')) }; };
const ssiSign = (key, str) => key.k.sign(ethHash(str), { canonical: true });
const ssiRecover = (str, sig) => {
  try { return addrOf(EC.recoverPubKey(ethHash(str), sig, sig.recoveryParam).encode('array', false)); }
  catch (e) { return null; }
};
const P = { name: 'ECDSA', namedCurve: 'P-256' }, PS = { name: 'ECDSA', hash: 'SHA-256' };
const pkiKey = () => crypto.subtle.generateKey(P, true, ['sign', 'verify']);
const pkiSign = (priv, str) => crypto.subtle.sign(PS, priv, enc.encode(str));
const pkiVerify = (pub, sig, str) => crypto.subtle.verify(PS, pub, sig, enc.encode(str));

/* ---------- world ---------- */
const A = 300, R = 110, L = 2 * A + 2 * Math.PI * R, WINDOW = 1.0, DT = 0.1, BSM_EVERY = 5;
const pos = s => {
  s = ((s % L) + L) % L;
  if (s < A) return [s, -R, 0];
  if (s < A + Math.PI * R) { const th = (s - A) / R; return [A + R * Math.sin(th), -R * Math.cos(th), th]; }
  if (s < 2 * A + Math.PI * R) return [A - (s - A - Math.PI * R), R, Math.PI];
  const th = (s - 2 * A - Math.PI * R) / R; return [-R * Math.sin(th), R * Math.cos(th), Math.PI + th];
};
/* ---------- scenarios ----------
   Each scenario moves toy traffic and decides who sends what. Every message still goes through verify().
   Geometry and message rates are cut so a phone keeps up; the thesis runs used SUMO. */
const RANGE = 300;
const idm = (v, gap, dv, v0, T = 1.2, s0 = 4) => {
  const s = s0 + Math.max(0, v.sp * T + v.sp * dv / 4.9);
  return Math.max(-8, 2 * (1 - (v.sp / v0) ** 4 - (s / Math.max(gap, .5)) ** 2));
};
const drive = (v, acc, dt) => { v.sp = Math.max(0, v.sp + acc * dt); };
const hdg = v => v.a || 0;
const V = (name, o) => Object.assign({ name, x: 0, y: 0, a: 0, sp: 0, len: 5, kind: 'car' }, o);
const near = (x, y, n = 3, skip) => W.vs.filter(o => o.kind !== 'rsu' && o !== skip).map(o => [Math.hypot(o.x - x, o.y - y), o]).sort((p, q) => p[0] - q[0]).slice(0, n).map(d => d[1]);
const by = name => W.vs.find(v => v.name === name);
const every = s => W.tick % Math.round(s / DT) === 0;
function mkRole(id, permits, bind, rogue) {
  const key = ssiKey(), iss = rogue ? ssiKey() : W.issuer, did = 'did:ethr:' + key.addr;
  const body = JSON.stringify({ id: 'role-' + id, issuer: 'did:ethr:' + iss.addr, subject: did, type: 'RoleCredential', permits, bind: bind || null });
  return { key, did, seq: 0, cred: { id: 'role-' + id, body, sig: ssiSign(iss, body) } };
}
function roleMsg(v, role, type, extra) {
  const payload = JSON.stringify(Object.assign({ type, from: role.did, seq: ++role.seq, t: +W.t.toFixed(2) }, extra));
  return { stack: 'ssi', role: true, type, from: role.did, vi: v ? v.i : -1, seq: role.seq, t: W.t, payload, sig: ssiSign(role.key, payload), cred: role.cred };
}
const forge = (m, change) => { const p = Object.assign(JSON.parse(m.payload), change); return Object.assign({}, m, { payload: JSON.stringify(p), seq: p.seq }); };
const lineRoad = (g, T, y0, y1, w) => { const a = T([0, y0]), b = T([0, y1]); g.fillStyle = css('--road'); g.fillRect(0, a[1], w, b[1] - a[1]); g.strokeStyle = css('--lane'); g.lineWidth = 1.5; g.setLineDash([14, 12]); g.beginPath(); const m = (a[1] + b[1]) / 2; g.moveTo(0, m); g.lineTo(w, m); g.stroke(); g.setLineDash([]); };
const signal = (g, p, go, vert) => { g.fillStyle = go ? css('--ok') : css('--ink'); vert ? g.fillRect(p[0] - 2, p[1] - 9, 4, 18) : g.fillRect(p[0] - 9, p[1] - 2, 18, 4); };

const SC = {
/* the original loop */
loop: {
  tab: 'Loop', name: 'Mixed traffic on a loop', h: 260, uniform: true, focus: 0,
  text: 'Half the vehicles carry certificates and half carry decentralized identifiers. This is the baseline: no application, only safety messages.',
  atks: [['uncred', 'No credential'], ['tamper', 'Tamper'], ['replay', 'Replay'], ['relay', 'Relay out of range'], ['revoke', 'Revoke V01']],
  help: 'No credential: an outsider signs with a key nobody issued. Tamper: a real message with one field changed. Replay: a real message sent again to the same listeners. Relay: a fresh real message carried to vehicles that never heard it. Revoke: V01 is put on the status list, and listeners that cached it keep accepting until their next re-check.',
  cars(n) { return Array.from({ length: n }, (_, i) => V(nm(i), { s: (i / n) * L + (i % 3) * 9, sp: (20 + ((i * 7) % 5) * 3.2) * (i % 2 ? -1 : 1) })); },
  box: () => [-R - 20, -R - 14, A + R + 20, R + 14],
  move(dt) { for (const v of W.vs) { v.s += v.sp * dt; const p = pos(v.s); v.x = p[0]; v.y = p[1]; v.a = p[2] + (v.sp < 0 ? Math.PI : 0); } },
  base(g, T, sc) {
    g.lineWidth = 16 * Math.max(sc, .5); g.strokeStyle = css('--road'); g.beginPath();
    g.moveTo(...T([0, -R])); g.lineTo(...T([A, -R])); const c = T([A, 0]), d = T([0, 0]);
    g.arc(c[0], c[1], R * sc, -Math.PI / 2, Math.PI / 2); g.lineTo(...T([0, R])); g.arc(d[0], d[1], R * sc, Math.PI / 2, -Math.PI / 2); g.stroke();
  },
  live: () => 'Focus vehicle V01. The ring is its radio range.'
},
/* C1 */
c1: {
  tab: 'C1 Platoon', name: 'Truck platoon with a join', h: 190, revoke: 'P3',
  text: 'Six trucks hold a short gap by listening to each other. A seventh asks to join. The leader answers only a request that verifies and is permitted, and the joining truck closes up only on a verified answer.',
  atks: [['pcm', 'Ghost member'], ['join', 'Ghost join request'], ['revoke', 'Revoke P3']],
  help: 'The ghost is a real car with a platoon credential from an issuer nobody trusts. Try this: set the re-check to never, revoke P3 before the seventh truck joins, and watch. The trucks that already know P3 keep accepting it. The late truck refuses it at first contact. That is why hypothesis H-6 failed as it was worded.',
  cars() {
    const t = Array.from({ length: 6 }, (_, i) => V('P' + i, { x: -i * 29, sp: 25, len: 12, plat: ['PCM', 'PJOIN', 'PJOIN_ACK'] }));
    return [...t, V('P6', { x: -265, sp: 29, len: 12, plat: ['PCM', 'PJOIN', 'PJOIN_ACK'], late: true }), V('GHOST', { x: -60, y: 8, sp: 25, ghost: true }), V('V09', { x: -160, y: 8, sp: 26 })];
  },
  init() { W.members = W.vs.filter(v => v.plat && !v.late); for (const v of W.vs) if (v.plat) v.role = mkRole(v.name, v.plat); by('GHOST').role = mkRole('GHOST', ['PCM', 'PJOIN'], null, true); W.join = null; },
  box: () => { const x = by('P0').x; return [x - 300, -7, x + 24, 14]; },
  move(dt) {
    const order = [...W.members, ...(W.members.includes(by('P6')) ? [] : [by('P6')])];
    order.forEach((v, i) => {
      if (!i) { v.sp = 25; } else { const l = order[i - 1], inP = W.members.includes(v); drive(v, idm(v, l.x - v.x - 12, v.sp - l.sp, inP ? 40 : 36, inP ? .6 : 1.6, inP ? 1 : 6), dt); }
      v.x += v.sp * dt;
    });
    const lead = by('P0').x; for (const n of ['GHOST', 'V09']) { const v = by(n); v.x += v.sp * dt; if (v.x > lead + 40) v.x -= 340; }
  },
  async act() {
    if (every(.5)) for (const v of W.members) {
      const m = roleMsg(v, v.role, 'PCM', { index: W.members.indexOf(v), v: +v.sp.toFixed(1) }); W.lastPcm = m;
      for (const rx of W.members) if (rx !== v) await deliver(m, rx);
    }
    const j = by('P6'), tail = by('P5');
    if (!W.members.includes(j) && every(2) && tail.x - j.x < 92) {
      const ev = await deliver(roleMsg(j, j.role, 'PJOIN', { behind: 'P5' }), by('P0'));
      if (ev.ok) { const a = await deliver(roleMsg(by('P0'), by('P0').role, 'PJOIN_ACK', { to: 'P6' }), j); if (a.ok) { W.members.push(j); W.join = W.t; } }
    }
  },
  async attack(k) {
    const g = by('GHOST'), tag = kind => ({ who: 'GHOST', kind });
    if (k === 'pcm') { const m = roleMsg(null, g.role, 'PCM', { index: 2, v: 5 }); for (const rx of W.members.slice(0, 3)) await deliver(m, rx, tag('ghost member'), [g.x, g.y]); }
    if (k === 'join') await deliver(roleMsg(null, g.role, 'PJOIN', { behind: 'P5' }), by('P0'), tag('ghost join'), [g.x, g.y]);
  },
  base(g, T, sc, w) { lineRoad(g, T, -4, 12, w); },
  live: () => (W.join === null ? 'P6 is catching up and will ask to join.' : 'P6 joined at ' + W.join.toFixed(1) + ' s on a verified answer.') + ' Members: ' + W.members.length + '.'
},
/* C2 */
c2: {
  tab: 'C2 Hard braking', name: 'Hard-braking warning on a highway', h: 190,
  text: 'The lead car brakes at about 8 m/s² and repeats a warning. A ring marks each car that holds a verified warning. The cars brake by their own car-following rule either way, so this scenario shows where the warning lands, not a crash prevented.',
  acts: [['brake', 'Brake hard']],
  atks: [['tamper', 'Tampered warning'], ['now', 'Replay at once'], ['late', 'Replay after 2 s']],
  help: 'Replay at once is refused because that receiver has already seen the message. Replay after 2 s is refused because it is older than the one-second window, even for a car that never heard the original.',
  cars() { return [V('LEAD', { x: 0, sp: 33 }), ...[48, 100, 150, 205].map((d, i) => V('V0' + (i + 2), { x: -d, sp: 33 })), ...[30, -70, -170, -255].map((d, i) => V('V0' + (i + 6), { x: d, y: 4, sp: 32 + i % 2 }))]; },
  init() { W.brake = null; W.ev = null; W.later = []; },
  box: () => { const x = by('LEAD').x; return [x - 290, -4, x + 60, 8]; },
  move(dt) {
    const l = by('LEAD'), lane = W.vs.filter(v => v.y === 0);
    if (W.brake === null && W.t >= 4 && !W.braked) W.brake = W.t;
    if (W.brake !== null && W.t - W.brake > 11) { W.brake = null; W.braked = true; for (const v of W.vs) v.warn = null; }
    lane.forEach((v, i) => { if (!i) drive(v, W.brake !== null ? -8 : idm(v, 1e4, 0, 33), dt); else { const p = lane[i - 1]; drive(v, idm(v, p.x - v.x - 5, v.sp - p.sp, 34), dt); } v.x += v.sp * dt; });
    for (const v of W.vs) if (v.y) { v.x += v.sp * dt; if (v.x > l.x + 80) v.x -= 370; }
  },
  async act() {
    const l = by('LEAD');
    if (W.brake !== null) W.braked = true;
    if (W.brake !== null && W.t - W.brake < 6 && every(.4)) {
      const m = await makeMsg(l, { type: 'EEBL', event: 'hard_braking' }); W.ev = { m, rx: [] };
      for (const rx of W.vs) if (rx !== l && Math.abs(rx.x - l.x) < RANGE) { const e = await deliver(m, rx); if (e.ok) { W.ev.rx.push(rx); if (!rx.warn) { const d = l.x - rx.x; rx.warn = { d, ok: d - (rx.sp + rx.sp ** 2 / 9) }; } } }
    }
    for (const p of W.later.filter(p => p.t <= W.t)) for (const rx of near(l.x, l.y, 4, l)) await deliver(p.m, rx, { who: 'REPLAY', kind: 'replay after 2 s' }, [l.x + 20, -3]);
    W.later = W.later.filter(p => p.t > W.t);
  },
  async attack(k) {
    const l = by('LEAD'), at = [l.x + 20, -3];
    if (k === 'brake') { if (W.brake === null) { W.brake = W.t; for (const v of W.vs) v.warn = null; } return; }
    if (!W.ev) return note('No warning captured yet. Press Brake hard first.');
    if (k === 'late') { W.later.push({ t: W.ev.m.t + 2, m: W.ev.m }); return note('Captured a warning. It will be re-sent once it is 2 s old.'); }
    const m = k === 'tamper' ? forge(W.ev.m, { event: 'road_clear', seq: W.ev.m.seq + 1e4 }) : W.ev.m;
    if (k === 'now' && W.t - m.t > WINDOW) return note('The last warning is already older than the one-second window. Press Brake hard and try again.');
    for (const rx of (k === 'now' ? W.ev.rx.slice(0, 5) : near(l.x, l.y, 5, l))) await deliver(m, rx, { who: 'ROGUE', kind: k === 'now' ? 'replay in window' : 'tampered warning' }, at);
  },
  base(g, T, sc, w) { lineRoad(g, T, -2, 6, w); },
  live() { const b = W.vs.filter(v => v.warn && v.warn.d > 0); return b.length ? b.length + ' cars behind the braking car hold a verified warning. ' + b.filter(v => v.warn.ok > 0).length + ' of them can still stop in time at a 1.0 s reaction and 4.5 m/s².' : 'Cruising. The lead car brakes at 4 s, or when you press the button.'; }
},
/* C3 */
c3: {
  tab: 'C3 Intersection', name: 'Signalised intersection', h: 320, uniform: true,
  text: 'A roadside unit in the middle signs the signal phase. Its credential names the intersection it may speak for and the message types it may sign. A ring marks a car that holds a verified signal message.',
  atks: [['rogue', 'Rogue roadside unit'], ['tamper', 'Tampered signal'], ['other', 'Unit from elsewhere'], ['map', 'Not permitted']],
  help: 'Four forgeries, four different reasons to refuse. The issuer is not trusted. The signature does not match. The credential is for another intersection. The credential permits the map message but not the signal message. The certificate baseline has no permission model, so this is a result for the self-sovereign role layer.',
  cars() { return [V('RSU', { kind: 'rsu' }), ...Array.from({ length: 9 }, (_, i) => V(nm(i), { ap: i % 4, d: -150 + Math.floor(i / 4) * 45 + i * 3, sp: 11 }))]; },
  init() {
    by('RSU').role = mkRole('RSU-J', ['SPAT', 'MAP'], 'J');
    W.fake = { rogue: mkRole('RSU-rogue', ['SPAT', 'MAP'], 'J', true), other: mkRole('RSU-K', ['SPAT', 'MAP'], 'K'), map: mkRole('RSU-maponly', ['MAP'], 'J') };
  },
  box: () => [-150, -112, 150, 112],
  go(ap) { const p = W.t % 30; return ap % 2 ? p >= 15 && p < 27 : p < 12; },
  place(v) { const [dx, dy] = [[1, 0], [0, 1], [-1, 0], [0, -1]][v.ap]; v.x = dx * v.d - dy * 4; v.y = dy * v.d + dx * 4; v.a = Math.atan2(dy, dx); },
  move(dt) {
    for (const v of W.vs) if (v.kind !== 'rsu') {
      const ahead = W.vs.filter(o => o.ap === v.ap && o !== v && o.d > v.d).sort((p, q) => p.d - q.d)[0];
      let a = ahead ? idm(v, ahead.d - v.d - 5, v.sp - ahead.sp, 13) : idm(v, 1e4, 0, 13);
      if (!this.go(v.ap) && v.d < -11 && v.sp ** 2 / 9 < -11 - v.d + 1) a = Math.min(a, idm(v, -12 - v.d, v.sp, 13, 1, 1));
      drive(v, a, dt); v.d += v.sp * dt;
      if (v.d > 155) { v.d = Math.min(-155, ...W.vs.filter(o => o.ap === v.ap && o !== v).map(o => o.d - 16)); W.fresh.push(v); v.spat = false; }
      this.place(v);
    }
  },
  async act() {
    if (!every(.5)) return;
    const r = by('RSU'), m = roleMsg(r, r.role, 'SPAT', { intersection: 'J', ew: this.go(0) ? 'G' : 'r', ns: this.go(1) ? 'G' : 'r' }); W.spat = m;
    for (const rx of near(0, 0, 6)) { const e = await deliver(m, rx); if (e.ok) rx.spat = true; }
  },
  async attack(k) {
    const names = { rogue: 'rogue unit', tamper: 'tampered signal', other: 'unit from elsewhere', map: 'not permitted' };
    if (k === 'tamper' && !W.spat) return note('No signal message captured yet. Run a few steps first.');
    const m = k === 'tamper' ? forge(W.spat, { t: +W.t.toFixed(2), ew: 'G', ns: 'G', seq: W.spat.seq + 1e4 }) : roleMsg(null, W.fake[k], 'SPAT', { intersection: 'J', ew: 'G', ns: 'G' });
    if (k === 'tamper') m.t = W.t;
    for (const rx of near(0, 0, 3)) await deliver(m, rx, { who: 'ROGUE', kind: names[k] }, [34, -34]);
  },
  base(g, T, sc, w, h) { const c = T([0, 0]), r = 10 * sc; g.fillStyle = css('--road'); g.fillRect(0, c[1] - r, w, 2 * r); g.fillRect(c[0] - r, 0, 2 * r, h); const e = this.go(0), n = this.go(1);
    signal(g, T([-13, 5]), e, true); signal(g, T([13, -5]), e, true); signal(g, T([-5, -13]), n); signal(g, T([5, 13]), n); },
  live() { return W.vs.filter(v => v.spat).length + ' of ' + (W.vs.length - 1) + ' cars hold a verified signal message. In the thesis runs the first one arrived 289 m before the stop line.'; }
},
/* C4 */
c4: {
  tab: 'C4 Emergency', name: 'Emergency vehicle at three signals', h: 230, revoke: 'EV',
  text: 'An emergency vehicle asks each signal for green. A car with a forged emergency credential asks too. Change the policy and run it again: this is the scenario where the identity check changes what happens on the road.',
  policy: true,
  atks: [['tamper', 'Tampered request'], ['revoke', 'Revoke EV']],
  help: 'The intruder sends its requests in every policy. With no identity check the controller obeys it. Compare the grants to the intruder and the waiting time on the cross streets.',
  J: [400, 800, 1200],
  cars() {
    return [V('EV', { x: 0, y: 6, sp: 25, len: 8 }), V('INTR', { x: -20, y: -6, sp: 14, ghost: true }), ...[250, 620, 1000].map((x, i) => V('V0' + (i + 1), { x, y: -6, sp: 13 })),
      ...this.J.flatMap((x, i) => [V('X' + (2 * i + 1), { x, cr: x, y: -70, sp: 10 }), V('X' + (2 * i + 2), { x, cr: x, y: -110, sp: 10 })]),
      ...this.J.map((x, i) => V('S' + (i + 1), { kind: 'rsu', x, y: 24, j: i }))];
  },
  init() {
    W.hold = [0, 0, 0]; W.grants = { ev: 0, intr: 0 }; W.evEnd = null; W.wait = 0;
    by('EV').role = mkRole('EV', ['SRM']); by('INTR').role = mkRole('INTR', ['SRM'], null, true);
    for (const v of W.vs) if (v.kind === 'rsu') v.role = mkRole(v.name, ['SSM'], v.name);
  },
  box: () => [-10, -84, 1510, 40],
  art(i) { return W.t < W.hold[i] || (W.t + [10, 2, 30][i]) % 40 < 20; },
  move(dt) {
    for (const v of W.vs) {
      if (v.kind === 'rsu') continue;
      if (v.cr !== undefined) {
        const i = this.J.indexOf(v.cr), o = W.vs.find(q => q.cr === v.cr && q !== v && q.y > v.y); let a = o ? idm(v, o.y - v.y - 14, v.sp - o.sp, 12) : idm(v, 1e4, 0, 12);
        if (this.art(i) && v.y < -15) a = Math.min(a, idm(v, -17 - v.y, v.sp, 12, 1, 1));
        drive(v, a, dt); v.y += v.sp * dt; v.x = v.cr; v.a = Math.PI / 2; if (v.sp < 1 && W.evEnd === null) W.wait += dt;
        if (v.y > 60) v.y = Math.min(-110, ...W.vs.filter(q => q.cr === v.cr && q !== v).map(q => q.y - 25));
        continue;
      }
      if (v.name === 'EV' && W.evEnd !== null) { v.x = 1500; v.sp = 0; continue; }
      const v0 = v.name === 'EV' ? 25.5 : 14, i = this.J.findIndex(x => x - 11 > v.x), ah = W.vs.filter(o => o.cr === undefined && o.kind !== 'rsu' && o.y === v.y && o.x > v.x).sort((p, q) => p.x - q.x)[0];
      let a = ah ? idm(v, ah.x - v.x - 6, v.sp - ah.sp, v0) : idm(v, 1e4, 0, v0);
      if (i >= 0 && !this.art(i) && v.sp ** 2 / 12 < this.J[i] - 11 - v.x + 1) a = Math.min(a, idm(v, this.J[i] - 12 - v.x, v.sp, v0, 1, 2));
      drive(v, a, dt); v.x += v.sp * dt;
      if (v.name === 'EV') { if (v.x >= 1500) W.evEnd = W.t; } else if (v.x > 1505) v.x = -10;
    }
  },
  async act() {
    if (!every(1)) return;
    const pol = $('cPol').value;
    for (const [who, on] of [['EV', pol !== 'off' && W.evEnd === null], ['INTR', true]]) {
      const v = by(who), i = this.J.findIndex(x => x > v.x); if (!on || i < 0 || this.J[i] - v.x > 300) continue;
      const m = roleMsg(who === 'EV' ? v : null, v.role, 'SRM', { signal: 'S' + (i + 1), eta: +((this.J[i] - v.x) / Math.max(v.sp, 1)).toFixed(1) }), c = by('S' + (i + 1));
      if (who === 'EV') W.srm = { m, c };
      const e = await deliver(m, c, who === 'INTR' ? { who: 'INTR', kind: 'forged request', auto: true } : null, [v.x, v.y]);
      if (e.ok || pol === 'all') {
        if (!this.art(i) || W.hold[i] < W.t + 5) W.hold[i] = W.t + 6;
        W.grants[who === 'EV' ? 'ev' : 'intr']++;
        if (who === 'EV') await deliver(roleMsg(c, c.role, 'SSM', { granted: true, signal: c.name }), v);
      }
    }
  },
  async attack(k) {
    if (k === 'tamper') { if (!W.srm) return note('No request captured yet. The emergency vehicle asks once it is within 300 m of a signal.'); const m = forge(W.srm.m, { t: +W.t.toFixed(2), eta: 0, seq: W.srm.m.seq + 1e4 }); m.t = W.t; await deliver(m, W.srm.c, { who: 'ROGUE', kind: 'tampered request' }, [W.srm.c.x - 60, 20]); }
  },
  base(g, T, sc, w, h) { lineRoad(g, T, -11, 11, w); g.fillStyle = css('--road'); this.J.forEach((x, i) => { const p = T([x, 0]); g.fillRect(p[0] - 6, 0, 12, h); signal(g, [p[0] - 10, p[1]], this.art(i), true); g.fillStyle = css('--road'); }); },
  live() {
    const n = W.vs.filter(v => v.cr !== undefined).length;
    return 'Emergency vehicle: ' + (W.evEnd === null ? 'on the way, ' + W.t.toFixed(0) + ' s so far' : 'crossed in ' + W.evEnd.toFixed(1) + ' s') + '. Greens granted to it: ' + W.grants.ev + '. Greens granted to the intruder: ' + W.grants.intr + '. Cross-street waiting: ' + (W.wait / n).toFixed(1) + ' s a car. These are this page\'s toy traffic, not the SUMO result below.';
  }
},
/* C5 */
c5: {
  tab: 'C5 Merge', name: 'Cooperative on-ramp merge', h: 210,
  text: 'A car on the ramp asks the highway car that will arrive just behind it to open a gap. That car eases off only for a request that verifies, and signs an answer.',
  atks: [['tamper', 'Tampered answer'], ['replay', 'Replayed answer'], ['wrong', 'Wrong car answers']],
  help: 'The third button shows a limit. A genuine, credentialed car answers a request that was not addressed to it. Every identity check passes. Matching the answer to the car that was asked is the application\'s job, not the identity layer\'s.',
  cars() { return [...Array.from({ length: 6 }, (_, i) => V(nm(i), { x: 20 + i * 118, y: 0, sp: 26, v0: 26 })), V('V07', { x: 120, y: -4, sp: 30, v0: 30 }), V('V08', { x: 480, y: -4, sp: 30, v0: 30 }), V('R1', { x: 60, y: 14, sp: 22, v0: 24, ramp: true }), V('R2', { x: -190, y: 14, sp: 22, v0: 24, ramp: true })]; },
  init() { W.ans = null; W.agreed = 0; W.asked = 0; },
  box: () => [0, -7, 700, 17],
  move(dt) {
    for (const v of W.vs) {
      const y = v.ramp ? 0 : v.y, ah = W.vs.filter(o => o !== v && !(v.ramp && !o.ramp && v.x < 330) && (v.ramp ? (o.ramp || o.y === 0) : (o.y === v.y && !o.ramp)) && o.x > v.x).sort((p, q) => p.x - q.x)[0];
      const v0 = v.ease > W.t ? Math.max(8, v.v0 - 5) : v.v0; let a = ah ? idm(v, ah.x - v.x - 5, v.sp - ah.sp, v0, .9, 3) : idm(v, 1e4, 0, v0); if (v.ease > W.t) a = Math.min(a, -1.3);
      drive(v, a, dt); v.x += v.sp * dt;
      if (v.ramp) { v.y = v.x < 160 ? 14 : Math.max(0, 14 * (400 - v.x) / 240); v.a = v.x > 160 && v.x < 400 ? -.12 : 0; if (v.x >= 400) { v.ramp = false; v.y = 0; v.a = 0; v.was = true; } }
      if (v.x > 710) { if (v.was) { Object.assign(v, { ramp: true, was: false, x: Math.min(-60, ...W.vs.filter(o => o.ramp && o !== v).map(o => o.x - 230)), y: 14, sp: 22, req: null }); W.fresh.push(v); } else v.x -= 725; }
    }
  },
  async act() {
    for (const v of W.vs) if (v.ramp && v.x >= 280 && !v.req) {
      const t = W.vs.filter(o => !o.ramp && o.y === 0 && v.x - o.x > -5 && v.x - o.x < 80).sort((p, q) => q.x - p.x)[0]; v.req = { t, ok: false };
      if (!t) continue; W.asked++;
      const e = await deliver(await makeMsg(v, { type: 'MCM_REQ', to: t.name }), t); if (!e.ok) continue;
      t.ease = W.t + 3; const m = await makeMsg(t, { type: 'MCM_ACK', to: v.name }); W.ans = { m, v, t };
      if ((await deliver(m, v)).ok) { v.req.ok = true; W.agreed++; }
    }
  },
  async attack(k) {
    const r = W.vs.filter(v => v.kind === 'car' && (v.ramp || v.was))[0], at = [r.x + 30, 16];
    if (k === 'wrong') { const o = by('V08'); const e = await deliver(await makeMsg(o, { type: 'MCM_ACK', to: r.name }), r, { who: o.name, kind: 'wrong car' }, [o.x, o.y]); if (e.ok) { e.finding = true; e.why2 = 'Verifies. Checking who was asked is left to the application.'; refreshLogClasses(); if (selected === e) drawLane(e); } return; }
    if (!W.ans) return note('No answer captured yet. Wait for a car on the ramp to ask.');
    const m = k === 'tamper' ? Object.assign(forge(W.ans.m, { to: 'someone_else', t: +W.t.toFixed(2), seq: W.ans.m.seq + 1e4 }), { t: W.t }) : W.ans.m;
    await deliver(m, k === 'tamper' ? W.ans.v : r, { who: 'ROGUE', kind: k === 'tamper' ? 'tampered answer' : 'replayed answer' }, at);
  },
  base(g, T, sc, w) { lineRoad(g, T, -6, 2, w); g.strokeStyle = css('--road'); g.lineWidth = 14; g.beginPath(); g.moveTo(...T([-10, 14])); g.lineTo(...T([160, 14])); g.lineTo(...T([400, 0])); g.stroke(); },
  live: () => W.asked + ' requests, ' + W.agreed + ' agreed on a verified answer. In the thesis runs cooperation changed nothing measurable in the merge itself: 5.90 s with it and 5.90 s without.'
},
/* C6 */
c6: {
  tab: 'C6 Grid', name: 'Congested urban grid', h: 340, uniform: true,
  text: 'The load case. V01 hears every car within 300 m and checks every message. In the thesis runs a car had a median of 40 neighbours in range, and this is the one scenario where the self-sovereign stack fell below the pre-registered headroom of ten.',
  atks: [['flood', 'Start or stop a replay flood'], ['revoke', 'Revoke V02']], revoke: 'V02',
  help: 'The flood re-sends messages V01 has already accepted. Each is refused by the replay check, which runs before any signature check, so a flood is cheap to refuse.',
  cars() { return Array.from({ length: 34 }, (_, i) => V(nm(i), { dir: i % 4, nx: i ? (i * 7) % 5 : 2, ny: i ? Math.floor(i * 3 / 5) % 5 : 2, d: 20 + (i * 37) % 120, sp: 8 })); },
  init() { W.flood = false; W.held = []; W.nb = 0; },
  box: () => [-90, -90, 690, 690],
  move(dt) {
    const D = [[1, 0], [0, 1], [-1, 0], [0, -1]];
    for (const v of W.vs) {
      const go = ((W.t + v.nx * 3) % 24 < 12) === (v.dir % 2 === 0);
      const ah = W.vs.filter(o => o !== v && o.dir === v.dir && o.nx === v.nx && o.ny === v.ny && o.d < v.d).sort((p, q) => q.d - p.d)[0];
      let a = ah ? idm(v, v.d - ah.d - 6, v.sp - ah.sp, 13) : idm(v, 1e4, 0, 13);
      if (!go && v.d > 5) a = Math.min(a, idm(v, v.d - 6, v.sp, 13, 1, 1));
      drive(v, a, dt); v.d -= v.sp * dt;
      if (v.d <= 0) { const opt = [0, 1, 3].map(k => (v.dir + k) % 4).filter(k => { const x = v.nx + D[k][0], y = v.ny + D[k][1]; return x >= 0 && x < 5 && y >= 0 && y < 5; }); v.dir = opt[(W.tick + v.i) % opt.length]; v.nx += D[v.dir][0]; v.ny += D[v.dir][1]; v.d += 150; }
      const [dx, dy] = D[v.dir]; v.x = v.nx * 150 - dx * v.d - dy * 5; v.y = v.ny * 150 - dy * v.d + dx * 5; v.a = Math.atan2(dy, dx);
    }
  },
  async act() {
    if (!W.flood || !every(.5)) return; const f = W.vs[0], ms = W.held.filter(m => W.t - m.t < .9).slice(-24);
    for (const m of ms) await deliver(m, f, { who: 'FLOOD', kind: 'replay flood', auto: true }, [f.x + 60, f.y - 60]);
  },
  hear(v) { const f = W.vs[0]; if (v === f) { W.nb = W.vs.filter(o => o !== f && Math.hypot(o.x - f.x, o.y - f.y) < RANGE).length; return []; } return Math.hypot(v.x - f.x, v.y - f.y) < RANGE ? [f] : []; },
  async attack(k) { if (k === 'flood') { W.flood = !W.flood; note(W.flood ? 'Replay flood started against V01' : 'Replay flood stopped'); } },
  base(g, T, sc, w, h) { g.fillStyle = css('--road'); const r = Math.max(5, 11 * sc); for (let i = 0; i < 5; i++) { const p = T([i * 150, i * 150]); g.fillRect(p[0] - r, T([0, -80])[1], 2 * r, 760 * sc); g.fillRect(T([-80, 0])[0], p[1] - r, 760 * sc, 2 * r); } },
  live: () => 'V01 hears ' + W.nb + ' neighbours now.' + (W.flood ? ' The flood is on.' : '')
}
};

let W = null, running = false, busy = false, gen = 0, selected = null;
let sc = null;
const cfg = () => ({ n: +$('cN').value, share: +$('cS').value / 100, range: sc === SC.loop ? +$('cR').value : RANGE, k: +$('cK').value, rot: +$('cRot').value });

async function issuePki(v) {
  const kp = await pkiKey();
  const raw = await crypto.subtle.exportKey('raw', kp.publicKey);
  v.pseudo = (v.pseudo || 0) + 1;
  const body = JSON.stringify({ pid: 'ps-' + nm(v.i) + '-' + v.pseudo, pub: b64(raw) });
  v.priv = kp.privateKey;
  v.cred = { id: JSON.parse(body).pid, body, sig: await pkiSign(W.ca.privateKey, body) };
  v.id = v.cred.id; v.sent = 0;
}
async function identify(v) {
  v.cache.clear(); v.seen.clear();
  if (v.stack === 'ssi') {
    v.key = ssiKey(); v.id = 'did:ethr:' + v.key.addr;
    const body = JSON.stringify({ id: 'vc-' + v.name + '-' + (v.gen = (v.gen || 0) + 1), issuer: W.issuerDid, subject: v.id, type: 'VehicleCredential' });
    v.cred = { id: JSON.parse(body).id, body, sig: ssiSign(W.issuer, body) };
  } else await issuePki(v);
}
async function build() {
  const c = cfg(), my = ++gen;
  running = false; $('bRun').textContent = 'Run';
  $('status').textContent = 'Generating keys and credentials…';
  const w = { hist: [], t: 0, tick: 0, vs: [], links: [], flashes: [], status: new Set(), stats: { v: 0, c: 0, w: 0, x: 0 },
    lat: { 'SSI first': [], 'SSI cached': [], 'PKI first': [], 'PKI cached': [] }, pair: [], revokedAt: null, dedupe: new Set(), exposure: 0, last: null, attacks: [], fresh: [], expo: new Map() };
  w.ca = await pkiKey();
  if (my !== gen) return;
  w.issuer = ssiKey(); w.issuerDid = 'did:ethr:' + w.issuer.addr;
  W = w;
  const list = sc.cars(c.n), cars = list.filter(v => v.kind !== 'rsu').length, nSsi = Math.round(cars * c.share);
  let k = 0;
  for (let i = 0; i < list.length; i++) {
    const v = Object.assign(list[i], { i, stack: 'ssi', cache: new Map(), seen: new Map(), seq: 0, sent: 0 });
    // the loop keeps SSI first, as before; scenarios interleave the two stacks
    if (v.kind !== 'rsu') { v.stack = (sc === SC.loop ? k < nSsi : Math.floor((k + 1) * c.share) > Math.floor(k * c.share)) ? 'ssi' : 'pki'; k++; }
    await identify(v);
    w.vs.push(v);
  }
  if (my !== gen) return;
  if (sc.init) sc.init();
  sc.move(0);
  w.pair = w.vs.map(() => w.vs.map(() => null));
  if (my !== gen) return;
  $('log').textContent = ''; selected = null; drawLane(null);
  document.querySelectorAll('button[disabled]').forEach(b => b.disabled = false);
  $('status').textContent = 'Ready. ' + nSsi + ' SSI and ' + (cars - nSsi) + ' PKI vehicles. Timer resolution ' + timerRes() + ' ms.';
  render();
}
function timerRes() { let a = now(), b = a, n = 0; while (b === a && n++ < 1e6) b = now(); return (b - a).toFixed(3); }

/* ---------- send and verify ---------- */
async function makeMsg(v, extra) {
  const { x, y } = v;
  const payload = JSON.stringify({ from: v.id, seq: ++v.seq, t: +W.t.toFixed(2), x: +x.toFixed(1), y: +y.toFixed(1), v: +Math.abs(v.sp).toFixed(1), ...extra });
  const sig = v.stack === 'ssi' ? ssiSign(v.key, payload) : await pkiSign(v.priv, payload);
  return { stack: v.stack, type: (extra || {}).type || 'BSM', from: v.id, vi: v.i, seq: v.seq, t: W.t, payload, sig, cred: v.cred };
}
async function verify(rx, m) {
  const st = [], k = cfg().k, t0 = now();
  let mode = 'first', why = null;
  const step = (a, b, label, ms, dash) => st.push({ a, b, label, ms, dash });
  const fail = r => { why = r; st[st.length - 1].fail = true; };
  step('tx', 'rx', (m.stack === 'ssi' ? 'message + signature + credential' : 'message + signature + certificate'));
  step('rx', 'rx', 'freshness and replay check');
  if (Math.abs(W.t - m.t) > WINDOW) fail('stale: outside the ' + WINDOW + ' s window');
  else if (rx.seen.has(m.payload)) fail('replay: already seen by this receiver');
  const e = rx.cache.get(m.from);
  const allowed = (permits, bind) => {
    if (!m.role) return;
    const p = JSON.parse(m.payload); step('rx', 'rx', 'permission and binding of ' + m.type);
    if (!permits.includes(m.type)) fail('credential does not permit ' + m.type);
    else if (bind && p.intersection && p.intersection !== bind) fail('credential is bound to another place');
  };
  if (why) mode = e ? 'cached' : 'first';
  else if (e) {
    mode = 'cached';
    step('rx', 'cache', 'look up sender: hit', null, true);
    let t = now(), ok;
    if (m.stack === 'ssi') ok = ssiRecover(m.payload, m.sig) === e.addr;
    else ok = await pkiVerify(e.pub, m.sig, m.payload);
    step('rx', 'rx', m.stack === 'ssi' ? 'recover signer, compare with cached address' : 'verify with cached public key', now() - t);
    if (!ok) fail('signature does not match sender');
    else allowed(e.permits, e.bind);
    if (!why) {
      e.n++;
      if (k && e.n % k === 0) {
        step('rx', 'status', 're-check status list (message ' + e.n + ')', null, true);
        if (W.status.has(e.credId)) { rx.cache.delete(m.from); fail('credential revoked'); }
      }
    }
  } else {
    step('rx', 'cache', 'look up sender: miss', null, true);
    let t = now(), pub = null, addr = null, role = {};
    if (m.stack === 'ssi') {
      const body = JSON.parse(m.cred.body), iss = ssiRecover(m.cred.body, m.cred.sig);
      step('rx', 'rx', 'recover issuer from credential signature', now() - t);
      if ('did:ethr:' + iss !== W.issuerDid || body.issuer !== W.issuerDid) fail('issuer is not trusted');
      else if (body.subject !== m.from) fail('credential is for another subject');
      role = body;
    } else {
      const okc = await pkiVerify(W.ca.publicKey, m.cred.sig, m.cred.body);
      step('rx', 'rx', 'verify certificate against authority key', now() - t);
      if (!okc) fail('certificate chain invalid');
    }
    if (!why) {
      step('rx', 'status', 'check status list', null, true);
      if (W.status.has(m.cred.id)) fail('credential revoked');
    }
    if (!why) {
      t = now(); let ok;
      if (m.stack === 'ssi') { addr = ssiRecover(m.payload, m.sig); ok = 'did:ethr:' + addr === m.from; }
      else { pub = await crypto.subtle.importKey('raw', unb64(JSON.parse(m.cred.body).pub), P, false, ['verify']); ok = await pkiVerify(pub, m.sig, m.payload); }
      step('rx', 'rx', m.stack === 'ssi' ? 'recover signer, match credential subject' : 'verify message with certificate key', now() - t);
      if (!ok) fail('signature does not match sender'); else allowed(role.permits, role.bind);
    }
    if (!why) { rx.cache.set(m.from, { addr, pub, n: 0, credId: m.cred.id, permits: role.permits, bind: role.bind }); step('rx', 'cache', 'store sender', null, true); }
  }
  if (!why) { rx.seen.set(m.payload, W.t); if (rx.seen.size > 3000) for (const [q, t] of rx.seen) if (W.t - t > 2 * WINDOW) rx.seen.delete(q); }
  return { ok: !why, why, mode, stages: st, ms: now() - t0 };
}
async function deliver(m, rx, tag, fromXY) {
  const r = await verify(rx, m), S = W.stats;
  S.v++; if (!r.ok) S.x++; else if (r.mode === 'first') S.c++; else S.w++;
  if (r.ok && !tag) W.lat[(m.stack === 'ssi' ? 'SSI ' : 'PKI ') + r.mode].push(r.ms);
  if (m.vi >= 0 && !tag) W.pair[m.vi][rx.i] = { ok: r.ok, mode: r.mode, n: ((W.pair[m.vi][rx.i] || {}).n || 0) + 1 };
  if (r.ok && m.vi >= 0 && W.vs[m.vi] === W.target && W.revokedAt !== null && m.t >= W.revokedAt) {
    W.expo.set(rx.i + m.type, (W.expo.get(rx.i + m.type) || 0) + 1); W.exposure = Math.max(...W.expo.values());
  }
  W.links.push({ a: fromXY || W.vs[m.vi], b: rx, stack: m.stack, ok: r.ok, first: r.mode === 'first' || (m.type !== 'BSM' && m.type !== 'PCM' && m.type !== 'SPAT'), tag, until: W.tick + BSM_EVERY });
  const ev = Object.assign(r, { t: W.t, from: tag ? tag.who : W.vs[m.vi].name, to: rx.name, stack: m.stack, type: m.type, tag });
  W.hist.push({ t: W.t, from: ev.from, to: ev.to, ok: r.ok, why: r.why, mode: r.mode, ms: r.ms, type: m.type, kind: tag ? tag.kind : null, target: m.vi >= 0 && W.vs[m.vi] === W.target && W.revokedAt !== null });
  if (W.hist.length > 20000) W.hist.splice(0, 5000);
  const dk = m.from + '>' + rx.i + r.why;
  const rare = !/BSM|PCM|SPAT|EEBL/.test(m.type);
  if (tag && !tag.auto || r.ok && (r.mode === 'first' || rare && !tag)) logEv(ev);
  else if (!r.ok && !W.dedupe.has(dk)) { W.dedupe.add(dk); logEv(ev); }
  return ev;
}
const inRange = (v, range) => {
  return W.vs.filter(o => o !== v && o.kind !== 'rsu').map(o => [Math.hypot(o.x - v.x, o.y - v.y), o])
    .filter(d => d[0] <= range).sort((a, b) => a[0] - b[0]).slice(0, sc === SC.loop ? 8 : 3).map(d => d[1]);
};

const note = (text, cls) => logEv({ t: W.t, note: text, cls });
async function attack(kind) {
  if (kind === 'revoke') {
    const f = W.target = by(sc.revoke || 'V01');
    if (W.revokedAt !== null) return note(f.name + ' is already revoked', 'rej');
    W.status.add(f.cred.id); if (f.role) W.status.add(f.role.cred.id); W.revokedAt = W.t; W.exposure = 0;
    return note('REVOKE: ' + f.name + ' added to the status list', 'rej');
  }
  if (sc !== SC.loop) return sc.attack(kind);
  const f = W.vs[0], c = cfg(), near = inRange(f, c.range), fx = f.x, fy = f.y, at = [fx + 14, fy - 26];
  W.flashes.push({ xy: at, until: W.tick + 12 });
  if (!near.length) return note('No vehicle in range of V01 right now. Try again in a moment.', 'rej');
  if (kind === 'uncred') {
    let m;
    if (f.stack === 'ssi') {
      const key = ssiKey(), rogueIss = ssiKey(), id = 'did:ethr:' + key.addr;
      const body = JSON.stringify({ id: 'vc-rogue', issuer: 'did:ethr:' + rogueIss.addr, subject: id, type: 'VehicleCredential' });
      const payload = JSON.stringify({ from: id, seq: 1, t: +W.t.toFixed(2), x: at[0], y: at[1], v: 30 });
      m = { stack: 'ssi', from: id, vi: -1, seq: 1, t: W.t, payload, sig: ssiSign(key, payload), cred: { id: 'vc-rogue', body, sig: ssiSign(rogueIss, body) } };
    } else {
      const kp = await pkiKey(), ca = await pkiKey(), raw = await crypto.subtle.exportKey('raw', kp.publicKey);
      const body = JSON.stringify({ pid: 'ps-rogue', pub: b64(raw) });
      const payload = JSON.stringify({ from: 'ps-rogue', seq: 1, t: +W.t.toFixed(2), x: at[0], y: at[1], v: 30 });
      m = { stack: 'pki', from: 'ps-rogue', vi: -1, seq: 1, t: W.t, payload, sig: await pkiSign(kp.privateKey, payload), cred: { id: 'ps-rogue', body, sig: await pkiSign(ca.privateKey, body) } };
    }
    for (const rx of near) await deliver(m, rx, { who: 'ROGUE', kind: 'no credential' }, at);
    return;
  }
  const cap = W.last;
  if (!cap) return note('Nothing captured from V01 yet. Run a few steps first.', 'rej');
  if (kind === 'tamper') {
    const p = JSON.parse(cap.m.payload); p.v = 0; p.seq = cap.m.seq + 1000;
    const m = Object.assign({}, cap.m, { payload: JSON.stringify(p), seq: p.seq });
    for (const rx of near) await deliver(m, rx, { who: 'ROGUE', kind: 'tamper' }, at);
  } else if (kind === 'replay') {
    const tg = cap.rx.filter(r => near.includes(r));
    if (!tg.length) return note('The original listeners have moved out of range.', 'rej');
    for (const rx of tg) await deliver(cap.m, rx, { who: 'ROGUE', kind: 'replay' }, at);
  } else if (kind === 'relay') {
    const tg = W.vs.filter(o => o !== f && !cap.rx.includes(o)).slice(0, 4);
    if (!tg.length) return note('Every vehicle heard the original. Lower the radio range and try again.', 'rej');
    for (const rx of tg) {
      const ev = await deliver(cap.m, rx, { who: 'ROGUE', kind: 'relay' }, at);
      if (ev.ok) ev.finding = true;
    }
    refreshLogClasses();
  }
}

async function tick() {
  const c = cfg();
  W.t += DT; W.tick++;
  sc.move(DT);
  while (W.fresh.length) await identify(W.fresh.shift());
  W.links = W.links.filter(l => l.until > W.tick);
  while (W.attacks.length) await attack(W.attacks.shift());
  if (sc.act) await sc.act();
  if (W.tick % BSM_EVERY) return;
  let slice = now();
  for (const v of W.vs) {
    if (v.kind === 'rsu') continue;
    if (v.stack === 'pki' && v.sent >= c.rot && !W.status.has(v.cred.id)) await issuePki(v);
    const rxs = sc.hear ? sc.hear(v) : inRange(v, c.range);
    if (!rxs.length) continue;
    const m = await makeMsg(v); v.sent++;
    if (v.i === 0) W.last = { m, rx: rxs };
    for (const rx of rxs) { const e = await deliver(m, rx); if (e.ok && W.held) { W.held.push(m); if (W.held.length > 200) W.held.shift(); } }
    if (now() - slice > 14) { render(); await new Promise(requestAnimationFrame); slice = now(); }
  }
}
async function loop() {
  const my = gen;
  while (running && my === gen) {
    const t0 = now();
    if (!busy) { busy = true; try { await tick(); } finally { busy = false; } render(); }
    do await new Promise(requestAnimationFrame); while (now() - t0 < DT * 1000 / +$('cSp').value);
  }
}

/* ---------- log and sequence ---------- */
const rows = [];
function logEv(ev) {
  const d = document.createElement('div');
  d.textContent = ev.note ? ev.t.toFixed(1).padStart(6) + 's  ' + ev.note
    : ev.t.toFixed(1).padStart(6) + 's  ' + ev.from + ' > ' + ev.to + '  ' + ev.stack.toUpperCase() + ' ' + ev.type + '  ' +
      (ev.tag ? '[' + ev.tag.kind + '] ' : '') + (ev.ok ? (ev.mode === 'first' ? 'first contact ok' : 'accepted') : 'REJECT ' + ev.why) + '  ' + ev.ms.toFixed(2) + ' ms';
  d._ev = ev;
  if (!ev.note) d.onclick = () => { selected = ev; [...$('log').children].forEach(x => x.classList.toggle('sel', x === d)); drawLane(ev); };
  $('log').prepend(d); rows.push(d);
  while ($('log').children.length > 120) $('log').lastChild.remove();
  refreshLogClasses();
  if (!ev.note && (!selected || ev.tag && !ev.tag.auto)) { selected = ev; drawLane(ev); }
}
function refreshLogClasses() {
  for (const d of $('log').children) {
    const e = d._ev;
    d.className = (e.cls || '') + (e.note ? '' : e.finding || (e.tag && e.ok) ? ' find' : !e.ok ? ' rej' : '') + (e === selected ? ' sel' : '');
  }
}
const NS = 'http://www.w3.org/2000/svg';
function el(tag, attrs, text) { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (text != null) e.textContent = text; return e; }
function drawLane(ev) {
  const svg = $('lane'); svg.textContent = '';
  const lanes = [['tx', 'SENDER'], ['rx', 'RECEIVER'], ['cache', 'RX CACHE'], ['status', 'STATUS LIST'], ['ledger', 'LEDGER']];
  const X = {}; lanes.forEach((l, i) => X[l[0]] = 60 + i * 130);
  const n = ev ? ev.stages.length : 4, H = 78 + n * 34 + 30;
  svg.setAttribute('viewBox', '0 0 640 ' + H);
  const ink = css('--ink'), muted = css('--muted'), spray = css('--spray'), line = css('--line');
  lanes.forEach(l => {
    svg.append(el('text', { x: X[l[0]], y: 16, 'text-anchor': 'middle', 'font-size': 11, 'font-weight': 700, 'letter-spacing': 1 }, l[1]));
    svg.append(el('line', { x1: X[l[0]], x2: X[l[0]], y1: 46, y2: H - 26, stroke: l[0] === 'ledger' ? line : muted, 'stroke-width': 1, 'stroke-dasharray': l[0] === 'ledger' ? '2 5' : '' }));
  });
  svg.append(el('text', { x: 636, y: H - 8, 'text-anchor': 'end', 'font-size': 9.5, style: 'fill:' + muted }, 'not contacted per message'));
  if (!ev) { svg.append(el('text', { x: 320, y: 110, 'text-anchor': 'middle', 'font-size': 12, style: 'fill:' + muted }, 'Run the simulation to see a message here.')); return; }
  svg.append(el('text', { x: X.tx, y: 32, 'text-anchor': 'middle', 'font-size': 11, style: 'fill:' + (ev.tag ? spray : ink) }, ev.from));
  svg.append(el('text', { x: X.rx, y: 32, 'text-anchor': 'middle', 'font-size': 11 }, ev.to));
  svg.append(el('text', { x: X.status, y: 32, 'text-anchor': 'middle', 'font-size': 9.5, style: 'fill:' + muted }, 'local copy'));
  ev.stages.forEach((s, i) => {
    const y = 66 + i * 34, col = s.fail ? spray : ink;
    if (s.a === s.b) {
      svg.append(el('rect', { x: X[s.a] - 5, y: y - 9, width: 10, height: 18, fill: col }));
      svg.append(el('text', { x: X[s.a] + 12, y: y - 1, 'font-size': 10.5, style: 'fill:' + col }, (i + 1) + '  ' + s.label));
      if (s.ms != null) svg.append(el('text', { x: X[s.a] + 12, y: y + 12, 'font-size': 10, style: 'fill:' + muted }, s.ms.toFixed(2) + ' ms'));
    } else {
      const x1 = X[s.a], x2 = X[s.b], dir = x2 > x1 ? 1 : -1;
      svg.append(el('line', { x1, x2: x2 - dir * 7, y1: y, y2: y, stroke: col, 'stroke-width': s.dash ? 1.2 : 2, 'stroke-dasharray': s.dash ? '5 4' : '' }));
      svg.append(el('path', { d: `M${x2} ${y} l${-dir * 8} -4.5 v9 z`, fill: col }));
      svg.append(el('text', { x: Math.min(x1, x2) + 6, y: y - 6, 'font-size': 10.5, style: 'fill:' + col }, (i + 1) + '  ' + s.label));
    }
    if (s.fail) svg.append(el('text', { x: 634, y: y + 12, 'text-anchor': 'end', 'font-size': 11, 'font-weight': 700, style: 'fill:' + spray }, 'REJECT: ' + ev.why));
  });
  const verdict = ev.ok ? (ev.tag ? 'ACCEPTED. ' + (ev.why2 || (ev.tag.kind === 'relay' ? 'A relayed fresh message passes every check.' : '')) : 'ACCEPTED, ' + (ev.mode === 'first' ? 'first contact' : 'cached')) : '';
  if (verdict) svg.append(el('text', { x: 634, y: H - 30, 'text-anchor': 'end', 'font-size': 11, 'font-weight': 700, style: 'fill:' + (ev.tag ? spray : css('--ok')) }, verdict + '  total ' + ev.ms.toFixed(2) + ' ms'));
}

/* ---------- drawing ---------- */
function fit(cv) {
  const r = devicePixelRatio || 1, w = cv.clientWidth, h = +cv.getAttribute('height');
  if (cv.width !== Math.round(w * r)) { cv.width = Math.round(w * r); cv.height = Math.round(h * r); cv.style.height = h + 'px'; }
  const g = cv.getContext('2d'); g.setTransform(r, 0, 0, r, 0, 0); g.clearRect(0, 0, w, h); return [g, w, h];
}
function drawRoad() {
  $('road').setAttribute('height', innerWidth < 600 && !sc.uniform ? Math.round(sc.h * .85) : sc.h); $('road').width = 0;
  const [g, w, h] = fit($('road')); if (!W || !W.vs.length || !W.pair.length) return;
  const [x0, y0, x1, y1] = sc.box(), p = 10; let sx = (w - 2 * p) / (x1 - x0), sy = (h - 2 * p) / (y1 - y0), ox = p, oy = p;
  if (sc.uniform) { sx = sy = Math.min(sx, sy); ox = (w - sx * (x1 - x0)) / 2; oy = (h - sy * (y1 - y0)) / 2; }
  const T = q => [ox + (q[0] - x0) * sx, oy + (q[1] - y0) * sy], S = v => T([v.x, v.y]);
  const ink = css('--ink'), col = { ssi: css('--ssi'), pki: css('--pki') }, spray = css('--spray'), paper = css('--paper');
  sc.base(g, T, sx, w, h);
  if (sc.uniform && sc !== SC.c3) { const F = S(W.vs[0]); g.lineWidth = 1; g.setLineDash([4, 4]); g.strokeStyle = ink; g.beginPath(); g.arc(F[0], F[1], cfg().range * sx, 0, 7); g.stroke(); g.setLineDash([]); }
  for (const l of W.links) {
    const a = Array.isArray(l.a) ? T(l.a) : S(l.a), b = S(l.b), strong = l.first || l.tag && !l.tag.auto;
    g.strokeStyle = !l.ok || l.tag ? spray : col[l.stack]; g.lineWidth = strong ? 2.6 : .8; g.globalAlpha = strong || !l.ok ? .95 : .45;
    g.beginPath(); g.moveTo(a[0], a[1]);
    if (sc.uniform) g.lineTo(b[0], b[1]); else g.quadraticCurveTo((a[0] + b[0]) / 2, Math.min(a[1], b[1]) - Math.min(38, Math.abs(a[0] - b[0]) * .16), b[0], b[1]);
    g.stroke();
  }
  g.globalAlpha = 1; let ends = {};
  for (const v of [...W.vs].sort((p, q) => q.x - p.x)) {
    const [x, y] = S(v); if (x < -20 || x > w + 20 || y < -20 || y > h + 20) continue;
    const small = sc === SC.c6 && v !== W.vs[0] && v !== W.target, L2 = v.kind === 'rsu' ? 6 : small ? 5 : Math.max(8, v.len * sx / 2), bad = v.cred && W.status.has(v.cred.id) || v.ghost;
    g.save(); g.translate(x, y); g.rotate(v.a || 0);
    if (css('--glow') === '1' && !small && v.kind !== 'rsu') { const lg = g.createLinearGradient(L2, 0, L2 + 46, 0); lg.addColorStop(0, 'rgba(255,240,200,.5)'); lg.addColorStop(1, 'rgba(255,240,200,0)'); g.fillStyle = lg; g.beginPath(); g.moveTo(L2, -3); g.lineTo(L2 + 46, -13); g.lineTo(L2 + 46, 13); g.lineTo(L2, 3); g.fill(); }
    g.fillStyle = bad ? spray : v.kind === 'rsu' ? ink : col[v.stack];
    if (v.kind === 'rsu') { g.rotate(Math.PI / 4); g.fillRect(-5, -5, 10, 10); }
    else if (small) g.fillRect(-L2, -3, 2 * L2, 6);
    else {
      const rr = css('--square') === '1' ? 0 : 3; g.beginPath(); g.roundRect(-L2, -5.5, 2 * L2, 11, rr); g.fill(); g.strokeStyle = paper; g.lineWidth = 1; g.stroke();
      g.fillStyle = paper; g.fillRect(L2 - 6, -3.5, 3, 7); if (v.len > 10) { g.fillRect(L2 - 10, -5.5, 1.5, 11); }
    }
    g.restore();
    if (v.warn || v.spat || v.req && v.req.ok) { g.strokeStyle = ink; g.lineWidth = 1.5; g.beginPath(); g.arc(x, y, 11, 0, 7); g.stroke(); }
    if (small || v.cr !== undefined) continue;
    const row = Math.round(y / 14); if (ends[row] !== undefined && ends[row] - x < 26 && !sc.uniform) continue; ends[row] = x;
    g.fillStyle = ink; g.font = '600 11px ' + css('--mono'); g.textAlign = 'center'; g.fillText(v.name, x, v.kind === 'rsu' && !sc.uniform ? y + 16 : y - 9);
  }
  W.flashes = W.flashes.filter(fl => fl.until > W.tick);
  for (const fl of W.flashes) {
    const [x, y] = T(fl.xy); g.strokeStyle = spray; g.lineWidth = 3;
    g.beginPath(); g.moveTo(x - 7, y - 7); g.lineTo(x + 7, y + 7); g.moveTo(x + 7, y - 7); g.lineTo(x - 7, y + 7); g.stroke();
    g.fillStyle = spray; g.font = '700 10px ' + css('--mono'); g.textAlign = 'center'; g.fillText('ROGUE', x, y - 12);
  }
  $('live').textContent = sc.live();
}
const med = a => { if (!a.length) return null; const s = [...a].sort((x, y) => x - y); return s[s.length >> 1]; };
function drawLat() {
  const [g, w, h] = fit($('lat')), keys = ['SSI first', 'SSI cached', 'PKI first', 'PKI cached'];
  const x0 = 92, x1 = w - 62, lo = -2, hi = 2.3, X = ms => x0 + (Math.log10(Math.max(ms, .011)) - lo) / (hi - lo) * (x1 - x0);
  const ink = css('--ink'), muted = css('--muted'), line = css('--line');
  g.font = '10px ' + css('--mono'); g.textAlign = 'center';
  for (let e = -2; e <= 2; e++) { const x = X(10 ** e); g.strokeStyle = line; g.lineWidth = 1; g.beginPath(); g.moveTo(x, 8); g.lineTo(x, h - 22); g.stroke(); g.fillStyle = muted; g.fillText(10 ** e + ' ms', x, h - 8); }
  g.strokeStyle = css('--spray'); g.lineWidth = 1.5; g.beginPath(); g.moveTo(X(100), 8); g.lineTo(X(100), h - 22); g.stroke();
  keys.forEach((k, i) => {
    const y = 26 + i * ((h - 52) / 3.4), a = W ? W.lat[k] : [], c = css(k[0] === 'S' ? '--ssi' : '--pki');
    g.textAlign = 'left'; g.fillStyle = ink; g.fillText(k, 4, y + 3);
    g.fillStyle = c; g.globalAlpha = .35;
    a.slice(-250).forEach((ms, j) => g.fillRect(X(ms) - 1.5, y - 7 + (j * 7 % 14), 3, 3));
    g.globalAlpha = 1; const m = med(a);
    if (m != null) { g.fillStyle = ink; g.fillRect(X(m) - 1, y - 11, 2.5, 22); g.textAlign = 'left'; g.fillText(m.toFixed(2), x1 + 6, y + 3); }
  });
}
function drawMat() {
  const [g, w, h] = fit($('mat')); if (!W || !W.pair.length) return;
  const n = W.vs.length, pad = 26, cs = Math.floor(Math.min(w - pad - 4, h - pad - 4) / n);
  const line = css('--line'), spray = css('--spray'), ink = css('--ink');
  g.font = '8.5px ' + css('--mono'); g.fillStyle = ink;
  for (let i = 0; i < n; i++) {
    g.textAlign = 'right'; g.fillText(i + 1, pad - 4, pad + i * cs + cs / 2 + 3);
    g.textAlign = 'center'; g.fillText(i + 1, pad + i * cs + cs / 2, pad - 5);
    for (let j = 0; j < n; j++) {
      const p = (W.pair[i] || [])[j], x = pad + j * cs, y = pad + i * cs;
      g.globalAlpha = 1; g.strokeStyle = line; g.lineWidth = .5; g.strokeRect(x + .5, y + .5, cs - 1, cs - 1);
      if (i === j) { g.fillStyle = line; g.fillRect(x + 1, y + 1, cs - 2, cs - 2); g.fillStyle = ink; continue; }
      if (!p) continue;
      g.fillStyle = !p.ok ? spray : css(W.vs[i].stack === 'ssi' ? '--ssi' : '--pki');
      g.globalAlpha = !p.ok ? 1 : p.mode === 'first' ? .3 : Math.min(1, .55 + p.n / 80);
      g.fillRect(x + 1, y + 1, cs - 2, cs - 2); g.globalAlpha = 1; g.fillStyle = ink;
    }
  }
}
function render() {
  if (!$('road').clientWidth) return;
  drawRoad(); drawLat(); drawMat(); if (!W) return;
  const S = W.stats; $('tT').textContent = W.t.toFixed(1) + ' s'; $('tV').textContent = S.v; $('tC').textContent = S.c; $('tW').textContent = S.w; $('tX').textContent = S.x;
  $('tE').textContent = W.revokedAt === null ? '–' : W.exposure;
}

/* ---------- lifecycle table ---------- */
const ROLES = ['MANUFACTURER', 'DEALER', 'SERVICE_CENTER', 'INSURANCE_COMPANY', 'GOVERNMENT_DMV', 'POLICE', 'INSPECTION_STATION', 'OWNER'];
const EVENTS = { REGISTRATION: ['GOVERNMENT_DMV'], INSPECTION: ['INSPECTION_STATION', 'GOVERNMENT_DMV'], MAINTENANCE: ['DEALER', 'SERVICE_CENTER', 'OWNER'],
  REPAIR: ['DEALER', 'SERVICE_CENTER'], MODIFICATION: ['SERVICE_CENTER', 'OWNER'], RECALL: ['MANUFACTURER'], ACCIDENT: ['POLICE', 'INSURANCE_COMPANY', 'OWNER'],
  INSURANCE_CLAIM: ['INSURANCE_COMPANY', 'OWNER'], THEFT_REPORT: ['POLICE', 'OWNER'], RECOVERY: ['POLICE'], DECOMMISSION: ['MANUFACTURER', 'GOVERNMENT_DMV'] };
(function life() {
  const t = $('life-t'), cell = (tag, txt, cls) => { const c = document.createElement(tag); if (txt) c.textContent = txt; if (cls) c.className = cls; return c; };
  const hr = document.createElement('tr'); hr.append(cell('th', 'Event'));
  ROLES.forEach(r => hr.append(cell('th', r.replace(/_/g, ' ').toLowerCase(), 'rot'))); t.append(hr);
  for (const e in EVENTS) {
    const tr = document.createElement('tr'); tr.append(cell('td', e.replace(/_/g, ' ').toLowerCase(), 'mono'));
    ROLES.forEach(r => { const td = cell('td'); if (EVENTS[e].includes(r)) { const d = cell('i', null, 'dot'); d.title = r + ' may attest ' + e; td.append(d); } tr.append(td); });
    t.append(tr);
  }
})();

/* ---------- on the record ---------- */
const mk = (tag, txt, cls) => { const e = document.createElement(tag); if (txt != null) e.textContent = txt; if (cls) e.className = cls; return e; };
const row = (cells, tag = 'td', cls) => { const r = mk('tr', null, cls); cells.forEach(c => r.append(c instanceof Node ? c : mk(tag, c, /^[\d.,<≥–-]/.test(c) ? 'num' : ''))); return r; };
const pct = x => (x * 100).toFixed(1) + ' %', n1 = x => x.toFixed(1), num = x => x.toLocaleString('en-CA').replace(/\u00a0/g, ',');
const CLS = { BSM: 'Safety message', PCM: 'Platoon control', SPAT: 'Signal phase' };
const ATK = { ghost_join_request: 'Ghost asks to join', ghost_member_pcm: 'Ghost poses as a member', replay_after_2s: 'Replay after 2 s', replay_in_window: 'Replay at once', tampered_warning: 'Tampered warning', map_only_rsu: 'Unit permitted map only', other_rsu: 'Unit from elsewhere', rogue_rsu: 'Rogue roadside unit', tampered_spat: 'Tampered signal', unauthorised_preemption: 'Forged preemption request', replayed_answer: 'Replayed answer', tampered_answer: 'Tampered answer', replay_flood: 'Replay flood' };
const FIND = {
  c1: ['The trucks held a 0.69 s gap, and the join was granted on a verified request in 29 of 30 runs. No unauthorised join occurred. This class has the tightest budget, 10 ms, and is where identity takes its largest share.', 'docs/cav-scenarios/CAV_SCENARIO_ATLAS.md §2, §4, §8', 'Truck platoon with a join. Each member\'s control message is verified against a role credential; the join is granted only on a verified request.'],
  c2: ['Ten cars held a verified warning per run, six of them behind the braking car, and four of those six could still stop in time (1.0 s reaction, 4.5 m/s²). Checking the warning costs 0.74 ms at the 99th percentile, 2.5 cm of travel at 33 m/s.', 'docs/cav-scenarios/CAV_SCENARIO_ATLAS.md §2, §8', 'Hard-braking warning on a highway. Rings mark receivers that hold a verified warning.'],
  c3: ['A car first held a verified signal message 289 m before the stop line. Four kinds of forged signal message were refused, each for its own pre-registered reason.', 'docs/cav-scenarios/CAV_SCENARIO_ATLAS.md §2, §7, §8', 'Signalised intersection. The roadside unit\'s credential names its intersection and its permitted message types; four forgeries fail for four reasons.'],
  c4: null,
  c5: ['Twelve merges per run were requested and agreed on verified messages. Cooperation made no measurable difference to the merge: 5.90 s with it and 5.90 s without. Report it as a null result.', 'docs/cav-scenarios/CAV_SCENARIO_ATLAS.md §8', 'Cooperative on-ramp merge. The highway vehicle opens a gap only for a request that verifies.'],
  c6: ['A median of 40 neighbours in range, 74 at most. The self-sovereign stack kept a headroom of 8.5, below the ten fixed in advance, so H-2 is reported as a failure. A flood of 300 replays a second per receiver left headroom unchanged within the noise.', 'docs/cav-scenarios/CAV_SCENARIO_ATLAS.md §2, §7; register #67', 'Congested urban grid, the load case. One receiver verifies every message from every neighbour within 300 m.']
};
function copyBtn(text) { const b = mk('button', 'Copy caption'); b.onclick = async () => { try { await navigator.clipboard.writeText(text); b.textContent = 'Copied'; } catch (e) { b.textContent = 'Select the text to copy'; } setTimeout(() => b.textContent = 'Copy caption', 1800); }; return b; }
function bars(host, rows, max) { rows.forEach(([l, v, txt, c]) => { const i = mk('i'), b = mk('b'); b.style.width = Math.max(.4, v / max * 100) + '%'; b.style.background = c; i.append(b); host.append(mk('span', l), i, mk('span', txt)); }); }
function drawScenarioRecord() {
  const id = Object.keys(SC).find(k => SC[k] === sc), C = id.toUpperCase(), host = $('recBody'); host.textContent = '';
  $('recSub').textContent = sc.name + (id === 'loop' ? ': no application, so no budget' : ': 30 SUMO runs an arm');
  if (id === 'loop') { host.append(mk('p', 'The loop is the safety-message baseline. Its result of record is register #27: 0.142 ms to verify a cached self-sovereign message and 0.090 ms for a certificate, over 1,650,318 verifications. Pick C1 to C6 above to see a scenario measured against its own latency budget.')); return; }
  const g = mk('div', null, 'grid2'), L1 = mk('div'), R1 = mk('div'); g.append(L1, R1); host.append(g);
  L1.append(mk('h3', 'Share of the latency budget used by identity')); const m = mk('div', null, 'meter');
  bars(m, REC.share.filter(s => s[0] === C).map(s => [CLS[s[1]] + ', ' + s[2] + ', ' + s[4] + ' ms', s[3], pct(s[3]), s[2] === 'SSI' ? 'var(--ssi)' : 'var(--pki)']), .1); L1.append(m);
  L1.append(mk('p', 'Sign plus verify at the 99th percentile. The full bar is a tenth of the budget, the limit fixed in advance.', 'muted'));
  const hr = s => REC.head.find(h => h[0] === C && h[1] === s), h = mk('p'); h.append('Headroom: ', mk('b', n1(hr('SSI')[2])), ' for SSI and ', mk('b', n1(hr('PKI')[2])), ' for PKI.'); L1.append(h);
  if (id === 'c4') {
    const t = mk('table'); t.append(row(['Signal policy', 'Trip', 'Greens to intruder', 'Cross-street wait'], 'th'), row(['Check identity', '60.1 s', '0', '6.99 s']), row(['No preemption', '≥ 95.0 s', '0', '7.07 s']), row(['No identity check', '60.1 s', '55', '8.74 s']));
    R1.append(mk('h3', 'What the check changes on the road'), t, mk('p', 'Without preemption the vehicle never finished inside the run, so the 34.9 s saved is a lower bound. Without the check, the intruder got a median of 55 greens a run and cross streets waited 1.70 s longer. Register #66.'));
  } else R1.append(mk('h3', 'What was found'), mk('p', FIND[id][0]));
  const at = REC.atk.filter(a => a[0] === C && (a[1] === 'main' || a[1] === 'flood')), t = mk('table');
  t.append(row(['Attack', 'Layer', 'Sent', 'Refused', 'Reason'], 'th')); at.forEach(a => t.append(row([ATK[a[2]], a[3] === 'ROLE' ? 'SSI role' : a[3], num(a[4]), num(a[5]), a[6].join(', ').replace(/_/g, ' ')])));
  const s = mk('div', null, 'scroll'); s.append(t); host.append(mk('h3', 'Attacks injected'), s);
  const f = id === 'c4' ? ['', 'docs/cav-scenarios/CAV_SCENARIO_ATLAS.md §5; register #66', 'Emergency-vehicle preemption at three signals under three policies. The controller grants green only to a request that verifies against an emergency-role credential.'] : FIND[id];
  const cap = 'Figure. ' + f[2] + ' Schematic from the interaction lab (browser re-implementation, not a result). Results: ' + f[1] + ', repository at ' + REC.src.spoke + '.';
  host.append(mk('h3', 'Caption to reuse with a screenshot'), mk('p', cap), copyBtn(cap)); host.children[3].style.marginTop = '18px';
}
function drawHeadroom() {
  if (!$('hr').clientWidth) return;
  const s = $('hr'), w = s.clientWidth || 600, rh = 40, H = 6 * rh + 44; s.textContent = ''; s.setAttribute('height', H); s.setAttribute('viewBox', `0 0 ${w} ${H}`);
  const x0 = w < 500 ? 40 : 190, X = v => x0 + 14 + (Math.log(v) - Math.log(6)) / (Math.log(100) - Math.log(6)) * (w - x0 - 30);
  [10, 20, 50, 100].forEach(v => { s.append(el('line', { x1: X(v), x2: X(v), y1: 6, y2: H - 30, stroke: v === 10 ? css('--spray') : css('--line'), 'stroke-width': v === 10 ? 2 : 1 }), el('text', { x: X(v), y: H - 12, 'text-anchor': v === 100 ? 'end' : 'middle', 'font-size': 12 }, v + '×')); });
  ['C1', 'C2', 'C3', 'C4', 'C5', 'C6'].forEach((c, i) => {
    const y = 26 + i * rh; s.append(el('text', { x: 0, y: y + 4, 'font-size': 13, 'font-weight': 700 }, w < 500 ? c : SC[c.toLowerCase()].tab));
    ['PKI', 'SSI'].forEach((k, j) => { const [, , m, ci] = REC.head.find(h => h[0] === c && h[1] === k), yy = y + (j ? 7 : -7), col = css(k === 'SSI' ? '--ssi' : '--pki');
      s.append(el('line', { x1: X(ci[0]), x2: X(ci[1]), y1: yy, y2: yy, stroke: col, 'stroke-width': 3 }), el('circle', { cx: X(m), cy: yy, r: 5, fill: col }), el('text', { x: X(ci[1]) + 8, y: yy + 4, 'font-size': 12 }, (i ? '' : k + ' ') + n1(m))); });
  });
}
function drawSweep() {
  const T = REC.kraw.table, t = $('ks'), cur = $('cK').value; t.textContent = '';
  t.append(row(['Re-check every', 'Platoon headroom kept', 'Grid headroom kept', 'Exposure, vehicle layer', 'Exposure, role layer'], 'th'));
  const kept = o => { const r = o.SSI.ratio_to_never; return r.median.toFixed(3) + (r.median === 1 ? '' : ' [' + r.ci95.map(x => x.toFixed(3)).join(', ') + ']'); };
  const ex = o => o.accepted_after_revocation.max + ' messages, ' + o.seconds.max.toFixed(2) + ' s';
  REC.kraw.k.forEach(k => { const a = T.c1_platoon[k], b = T.c6_grid[k]; t.append(row([k === 'never' ? 'never' : k === '1' ? 'message' : k + ' messages', kept(a), kept(b), ex(a['SSI-vehicle']), ex(a['SSI-role'])], 'td', (k === 'never' ? '0' : k) === cur ? 'here' : '')); });
}
function drawVerdicts() {
  const t = $('ver'), P = { 'H-1': 'Identity uses at most a tenth of every budget', 'H-2': 'Headroom of at least ten in every scenario', 'H-3': 'SSI costs at most twice what PKI costs', 'H-4': 'Every injected attack is refused', 'H-5': 'Re-checking every k bounds exposure below k', 'H-6': 'With no re-check, every receiver still accepts the revoked member', 'H-7': 'Verified preemption shortens the trip', 'H-8': 'The identity check stops the intruder', 'H-9': 'Re-checking every 10 keeps 80 % of headroom', 'H-10': 'A replay flood keeps 80 % of headroom' };
  const O = { 'H-1': 'Largest share 7.3 %, platoon control', 'H-2': '11 of 12. Grid, SSI: 8.5', 'H-3': '1.55 to 1.84', 'H-4': num(REC.atkTotal[1]) + ' of ' + num(REC.atkTotal[0]), 'H-5': '24 at k = 30, 4 at k = 5, 0 at k = 1', 'H-6': 'Role layer 8 of 30 runs. A late-joining truck refused at first contact', 'H-7': '60.1 s against at least 95.0 s', 'H-8': '0 greens with it, median 55 without', 'H-9': '0.936, not reproduced by K-4', 'H-10': '1.065 SSI, 1.055 PKI' };
  const all = REC.verdicts.map(v => [v[0], P[v[0]], O[v[0]], v[2]]);
  all.push(['H-6b', 'Same, counting only receivers that already trusted it. Fixed after the H-6 data were seen', '157 role and 180 vehicle receivers, 0 refusals', 'PASS'], ['K-1', 'Exposure stays below k at every setting', '0, 1, 8 and 25 messages', 'PASS'], ['K-2', 'Headroom does not fall as k grows', '0.604 to 0.904 in the platoon', 'PASS'], ['K-3', 'One setting keeps 90 % and bounds exposure at 1 s', 'None did', 'FAIL'], ['K-4', 'The grid figure at k = 10 repeats', '0.789, outside [0.885, 0.958]', 'FAIL']);
  t.append(row(['Id', 'Fixed before the runs', 'Observed', 'Verdict'], 'th')); all.forEach(v => { const r = row(v); if (v[3] === 'FAIL') r.lastChild.className = 'bad'; r.firstChild.className = 'num'; t.append(r); });
}
function drawRecord() { if (!sc) return; drawScenarioRecord(); drawHeadroom(); drawSweep(); }

/* ---------- scenario routing ---------- */
Object.entries(SC).forEach(([k, s]) => { const b = mk('button', s.tab); b.dataset.k = k; b.onclick = () => window.App.go(k); $('tabs').append(b); });
function pick(k) {
  sc = SC[k]; [...$('tabs').children].forEach(b => b.setAttribute('aria-pressed', b.dataset.k === k));
  $('scName').textContent = sc.name; $('scText').textContent = sc.text; $('atkHelp').textContent = sc.help; $('lPol').hidden = !sc.policy;
  document.querySelectorAll('.lp').forEach(e => e.hidden = k !== 'loop');
  $('atks').textContent = ''; [...(sc.acts || []).map(a => [...a, 1]), ...sc.atks].forEach(([a, l, plain]) => { const b = mk('button', l, plain ? 'primary' : 'atk'); b.dataset.atk = a; $('atks').append(b); });
  drawRecord(); return build();
}
$('cK').addEventListener('change', drawSweep); $('cPol').addEventListener('change', () => build());
$('fS').textContent = REC.src.spoke;
drawVerdicts();

/* ---------- wiring ---------- */
const bind = (id, out, fmt, rebuild) => $(id).addEventListener('input', () => { $(out).textContent = fmt($(id).value); if (rebuild) build(); });
bind('cN', 'oN', v => v, true); bind('cS', 'oS', v => v + '%', true); bind('cR', 'oR', v => v + ' m', false);
const setRun = on => { if (on === running) return; running = on; $('bRun').textContent = on ? 'Pause' : 'Run'; if (on) loop(); };
$('bRun').onclick = () => setRun(!running);
$('bStep').onclick = async () => { if (running || busy) return; busy = true; try { for (let i = 0; i < BSM_EVERY; i++) await tick(); } finally { busy = false; } render(); };
$('bReset').onclick = build;
$('atks').onclick = async e => {
  const b = e.target.closest('[data-atk]'); if (!W || !b) return; W.attacks.push(b.dataset.atk);
  if (!running && !busy) { busy = true; try { await tick(); } finally { busy = false; } render(); }
};
const repaint = () => { for (const k in cssMemo) delete cssMemo[k]; if (!sc) return; render(); drawLane(selected); drawRecord(); };
addEventListener('resize', repaint);
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', repaint);

/* what the shell and the experiments may touch */
window.Road = { SC, pick, repaint, setRun, attack: k => { W.attacks.push(k); }, note, preset(o) { const d = Object.assign({ cN: 12, cS: 50, cR: 160, cPol: 'on', cK: 10, cRot: 50, cSp: 2 }, o); for (const k in d) $(k).value = d[k]; $('oN').textContent = d.cN; $('oS').textContent = d.cS + '%'; $('oR').textContent = d.cR + ' m'; },
  crypto: { ssiKey, ssiSign, ssiRecover, pkiKey, pkiSign, pkiVerify }, get W() { return W; }, get sc() { return Object.keys(SC).find(k => SC[k] === sc); }, get running() { return running; }, get ready() { return !!EC; } };

if (!window.elliptic || !window.keccak256 || !crypto.subtle) {
  $('status').textContent = 'The cryptography libraries did not load. Check the network and reload.';
  drawLane(null); render();
} else { EC = new elliptic.ec('secp256k1'); drawLane(null); }
})();
