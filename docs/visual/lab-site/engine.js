/* CVIN interaction lab: engine.
   Real signatures (ECDSA P-256 through WebCrypto, secp256k1 with Ethereum
   signed-message hashing), simplified credential formats. A browser
   re-implementation of cv2x-testbed/sumo/sumo_identity_integration.py for
   demonstration. Not a result of record. */
window.Lab = (() => {
  const enc = new TextEncoder();
  const now = () => performance.now();
  const hex = a => Array.from(a, b => b.toString(16).padStart(2, '0')).join('');
  const b64 = buf => btoa(String.fromCharCode(...new Uint8Array(buf)));
  const unb64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
  const DT = 0.1, BSM_EVERY = 5, WINDOW = 1.0;
  const ROLE = { PCM: 'platoon', JOIN: 'platoon', SPAT: 'rsu', SRM: 'emergency' };
  const BUDGET = { BSM: 100, PCM: 10, SPAT: 100, EEBL: 100, SRM: 100, GAP: 100, JOIN: 100, TOLL: 100 };

  /* ---- crypto ---- */
  let EC = null;
  const ready = () => { if (!EC && window.elliptic && window.keccak256 && crypto.subtle) EC = new elliptic.ec('secp256k1'); return !!EC; };
  const ethHash = str => {
    const m = enc.encode(str), p = enc.encode('\x19Ethereum Signed Message:\n' + m.length);
    const all = new Uint8Array(p.length + m.length); all.set(p); all.set(m, p.length);
    return keccak256.array(all);
  };
  const addrOf = pub => '0x' + hex(keccak256.array(pub.slice(1)).slice(-20));
  const ssiKey = () => { const k = EC.genKeyPair(); return { k, addr: addrOf(k.getPublic(false, 'array')) }; };
  const ssiSign = (key, str) => key.k.sign(ethHash(str), { canonical: true });
  const ssiRecover = (str, sig) => {
    try { return addrOf(EC.recoverPubKey(ethHash(str), sig, sig.recoveryParam).encode('array', false)); } catch (e) { return null; }
  };
  const P = { name: 'ECDSA', namedCurve: 'P-256' }, PS = { name: 'ECDSA', hash: 'SHA-256' };
  const pkiKey = () => crypto.subtle.generateKey(P, true, ['sign', 'verify']);
  const pkiSign = (priv, str) => crypto.subtle.sign(PS, priv, enc.encode(str));
  const pkiVerify = (pub, sig, str) => crypto.subtle.verify(PS, pub, sig, enc.encode(str));

  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

  /* ---- world ---- */
  async function makeWorld(ex, opt) {
    const W = { ex, opt, t: 0, tick: 0, actors: [], links: [], flashes: [], queue: [], log: [], status: new Set(), suspended: new Set(),
      stats: { v: 0, c: 0, w: 0, x: 0, atk: 0, atkRej: 0 }, lat: {}, pair: new Map(), revoked: new Map(), expo: new Map(), dedupe: new Set(),
      flags: {}, rnd: rng(opt.seed || 6), last: new Map(), onEvent: null, focus: null };
    W.ca = await pkiKey(); W.issuer = ssiKey(); W.issuerDid = 'did:ethr:' + W.issuer.addr;
    await ex.setup(W);
    return W;
  }
  async function issuePki(W, a, ca) {
    const kp = await pkiKey(), raw = await crypto.subtle.exportKey('raw', kp.publicKey), d = a.ids.pki || (a.ids.pki = { n: 0 });
    d.n++; d.id = 'ps-' + a.name + '-' + d.n; d.priv = kp.privateKey; d.sent = 0; d.seq = d.seq || 0;
    const body = JSON.stringify({ pid: d.id, pub: b64(raw), role: a.role || null });
    d.cred = { id: d.id, body, sig: await pkiSign((ca || W.ca).privateKey, body) };
  }
  function issueSsi(W, a, issuer) {
    const key = ssiKey(), id = 'did:ethr:' + key.addr, iss = issuer || W.issuer;
    const body = JSON.stringify({ id: 'vc-' + a.name, issuer: 'did:ethr:' + iss.addr, subject: id, type: 'VehicleCredential', role: a.role || null });
    a.ids.ssi = { key, id, seq: 0, sent: 0, cred: { id: 'vc-' + a.name, body, sig: ssiSign(iss, body) } };
  }
  /* spec: {name, kind, stack: 'ssi'|'pki'|'dual'|'none', role, x, y, h, rogue} */
  async function addActor(W, spec) {
    const a = Object.assign({ kind: 'car', stack: 'ssi', x: 0, y: 0, h: 0, ids: {}, cache: new Map(), seen: new Map() }, spec, { i: W.actors.length });
    if (a.stack === 'ssi' || a.stack === 'dual') issueSsi(W, a, a.rogue ? ssiKey() : null);
    if (a.stack === 'pki' || a.stack === 'dual') await issuePki(W, a, a.rogue ? await pkiKey() : null);
    if (a.rogue) a.rogueCa = true;
    W.actors.push(a); return a;
  }
  const credIds = a => Object.values(a.ids).map(d => d.cred.id);
  function revoke(W, a) { credIds(a).forEach(id => W.status.add(id)); W.revoked.set(a.i, W.t); W.expo = new Map(); note(W, 'REVOKE: ' + a.name + ' added to the status list', 'rej'); }
  const isRevoked = (W, a) => W.revoked.has(a.i);
  function inRange(W, a, range, max, filter) {
    return W.actors.filter(o => o !== a && o.stack !== 'none' && !o.passive && (!filter || filter(o)))
      .map(o => [Math.hypot(o.x - a.x, o.y - a.y), o]).filter(d => d[0] <= range).sort((p, q) => p[0] - q[0]).slice(0, max || 8).map(d => d[1]);
  }

  async function makePart(W, a, stack, type, data) {
    const d = a.ids[stack];
    if (stack === 'pki' && W.opt.rot && d.sent >= W.opt.rot && !W.status.has(d.cred.id) && !a.rogue) await issuePki(W, a);
    const dd = a.ids[stack]; dd.sent++;
    const payload = JSON.stringify(Object.assign({ from: dd.id, type, seq: ++dd.seq, t: +W.t.toFixed(2), x: +a.x.toFixed(1), y: +a.y.toFixed(1) }, data || {}));
    const sig = stack === 'ssi' ? ssiSign(dd.key, payload) : await pkiSign(dd.priv, payload);
    return { stack, from: dd.id, ai: a.i, type, seq: dd.seq, t: W.t, payload, sig, cred: dd.cred };
  }
  async function makeMsg(W, a, type, data) {
    if (a.stack === 'dual') return { dual: true, ai: a.i, type, t: W.t, parts: [await makePart(W, a, 'ssi', type, data), await makePart(W, a, 'pki', type, data)] };
    return makePart(W, a, a.stack, type, data);
  }

  async function verifyPart(W, rx, m, st) {
    const k = W.opt.k, t0 = now();
    let mode = 'first', why = null, role = null;
    const step = (a, b, label, ms, dash) => st.push({ a, b, label, ms, dash });
    const fail = r => { why = r; st[st.length - 1].fail = true; };
    step('tx', 'rx', m.type + ' + signature + ' + (m.stack === 'ssi' ? 'credential' : 'certificate'));
    const e = rx.cache.get(m.from);
    if (e) {
      mode = 'cached'; role = e.role;
      step('rx', 'cache', 'look up sender: hit', null, true);
      let t = now(), ok;
      if (m.stack === 'ssi') ok = ssiRecover(m.payload, m.sig) === e.addr; else ok = await pkiVerify(e.pub, m.sig, m.payload);
      step('rx', 'rx', m.stack === 'ssi' ? 'recover signer, compare with cached address' : 'verify with cached public key', now() - t);
      if (!ok) fail('signature does not match sender');
      else {
        e.n++;
        if (k && e.n % k === 0) {
          step('rx', 'status', 're-check status list (message ' + e.n + ')', null, true);
          if (W.status.has(e.credId)) { rx.cache.delete(m.from); fail('credential revoked'); }
        }
      }
    } else {
      step('rx', 'cache', 'look up sender: miss', null, true);
      let t = now(), pub = null, addr = null;
      const body = JSON.parse(m.cred.body); role = body.role;
      if (m.stack === 'ssi') {
        const iss = ssiRecover(m.cred.body, m.cred.sig);
        step('rx', 'rx', 'recover issuer from credential signature', now() - t);
        if ('did:ethr:' + iss !== W.issuerDid || body.issuer !== W.issuerDid) fail('issuer is not trusted');
        else if (body.subject !== m.from) fail('credential is for another subject');
      } else {
        const okc = await pkiVerify(W.ca.publicKey, m.cred.sig, m.cred.body);
        step('rx', 'rx', 'verify certificate against authority key', now() - t);
        if (!okc) fail('certificate chain invalid');
      }
      if (!why) {
        step('rx', 'status', 'check status list', null, true);
        if (W.status.has(m.cred.id)) fail('credential revoked');
        else if (W.suspended.has(m.cred.id)) fail('credential suspended');
      }
      if (!why) {
        t = now(); let ok;
        if (m.stack === 'ssi') { addr = ssiRecover(m.payload, m.sig); ok = 'did:ethr:' + addr === m.from; }
        else { pub = await crypto.subtle.importKey('raw', unb64(body.pub), P, false, ['verify']); ok = await pkiVerify(pub, m.sig, m.payload); }
        step('rx', 'rx', m.stack === 'ssi' ? 'recover signer, match credential subject' : 'verify message with certificate key', now() - t);
        if (!ok) fail('signature does not match sender');
      }
      if (!why) { rx.cache.set(m.from, { addr, pub, n: 0, credId: m.cred.id, role }); step('rx', 'cache', 'store sender', null, true); }
    }
    if (!why && ROLE[m.type]) {
      step('rx', 'rx', 'role needed for ' + m.type + ': ' + ROLE[m.type]);
      if (role !== ROLE[m.type]) fail('credential lacks the ' + ROLE[m.type] + ' role');
    }
    if (!why && m.inner) {
      const t = now(), who = ssiRecover(m.inner.payload, m.inner.sig);
      step('rx', 'rx', 'verify controller signature carried inside', now() - t);
      if (who !== W.trustedCtrl) fail('inner statement is not from the controller');
    }
    if (!why) {
      step('rx', 'rx', 'freshness and replay check');
      const key = m.from + ':' + m.seq;
      if (Math.abs(W.t - m.t) > WINDOW) fail('stale: outside the ' + WINDOW + ' s window');
      else if (rx.seen.has(key)) fail('replay: already seen by this receiver');
      else { rx.seen.set(key, W.t); if (rx.seen.size > 4000) rx.seen.clear(); }
    }
    return { ok: !why, why, mode, ms: now() - t0 };
  }
  async function verify(W, rx, m) {
    const st = [];
    if (!m.dual) return Object.assign(await verifyPart(W, rx, m, st), { stages: st, stack: m.stack });
    const a = await verifyPart(W, rx, m.parts[0], st); st.push({ a: 'rx', b: 'rx', label: 'second signature: certificate stack', sep: true });
    const b = await verifyPart(W, rx, m.parts[1], st);
    const r = { ok: a.ok && b.ok, mode: a.mode === 'first' || b.mode === 'first' ? 'first' : 'cached', ms: a.ms + b.ms, ssiMs: a.ms, stages: st, stack: 'dual', why: null };
    if (a.ok !== b.ok) { r.flag = true; r.why = 'stacks disagree: ' + (a.ok ? 'certificate' : 'credential') + ' side failed (' + (a.why || b.why) + ')'; }
    else if (!r.ok) r.why = a.why;
    return r;
  }
  function note(W, text, cls) { const ev = { t: W.t, note: text, cls }; W.log.push(ev); if (W.onEvent) W.onEvent(ev); }
  /* o: {tag: {who, kind}, at: [x,y]} */
  async function deliver(W, m, rx, o) {
    o = o || {};
    const r = await verify(W, rx, m), S = W.stats, tx = m.ai >= 0 ? W.actors[m.ai] : null, tag = o.tag;
    S.v++; if (!r.ok) S.x++; else if (r.mode === 'first') S.c++; else S.w++;
    if (tag) { S.atk++; if (!r.ok) S.atkRej++; }
    if (r.flag) S.flag = (S.flag || 0) + 1;
    if (r.ok && !tag) {
      const key = (m.type === 'BSM' ? '' : m.type + ' ') + r.stack.toUpperCase() + ' ' + r.mode;
      (W.lat[key] = W.lat[key] || []).push(r.ms);
      if (m.dual && r.mode === 'cached') (W.lat['SSI side only'] = W.lat['SSI side only'] || []).push(r.ssiMs);
    }
    if (tx && !tag) { const pk = tx.i + '>' + rx.i, p = W.pair.get(pk) || { n: 0 }; W.pair.set(pk, { ok: r.ok, mode: r.mode, n: p.n + 1, stack: r.stack }); }
    if (r.ok && tx && W.revoked.has(tx.i) && m.t >= W.revoked.get(tx.i)) W.expo.set(rx.i, (W.expo.get(rx.i) || 0) + 1);
    W.links.push({ a: o.at || [tx.x, tx.y], b: [rx.x, rx.y], stack: r.stack, ok: r.ok, first: r.mode === 'first', tag, type: m.type });
    const ev = Object.assign(r, { t: W.t, from: tag ? tag.who : tx.name, to: rx.name, type: m.type, tag, rx, tx });
    const dk = (m.from || m.ai) + '>' + rx.i + r.why + m.type;
    if (tag || (r.mode === 'first' && r.ok) || m.type !== 'BSM' && !W.dedupe.has('ok' + dk) && W.dedupe.add('ok' + dk)) emit(W, ev);
    else if (!r.ok && !W.dedupe.has(dk)) { W.dedupe.add(dk); emit(W, ev); }
    return ev;
  }
  function emit(W, ev) { W.log.push(ev); if (W.log.length > 400) W.log.shift(); if (W.onEvent) W.onEvent(ev); }
  async function send(W, a, type, data, rxs, o) {
    const m = await makeMsg(W, a, type, data);
    if (o && o.inner) (m.parts || [m]).forEach(p => p.inner = o.inner);
    W.last.set(a.i + ':' + type, { m, rx: rxs });
    const evs = []; for (const rx of rxs) evs.push(await deliver(W, m, rx, o));
    return { m, evs };
  }
  async function bsmRound(W, actors, range) {
    const sent = [];
    let slice = now();
    for (const a of actors) {
      const rxs = inRange(W, a, range || W.opt.range, 8);
      if (!rxs.length) continue;
      sent.push([a, (await send(W, a, 'BSM', { v: a.v || 0 }, rxs)).m]);
      if (now() - slice > 14 && W.yield) { await W.yield(); slice = now(); }
    }
    return sent;
  }
  async function tick(W) {
    W.t += DT; W.tick++;
    if (W.ex.move) W.ex.move(W, DT);
    if (W.tick % BSM_EVERY === 0 || W.queue.length) W.links = W.links.filter(l => l.keep && l.keep > W.tick);
    while (W.queue.length) await W.queue.shift()(W);
    if (W.ex.step) await W.ex.step(W);
    W.flashes = W.flashes.filter(f => f.until > W.tick);
  }

  /* ---- attacks shared by exhibits ---- */
  const flash = (W, at, label) => W.flashes.push({ xy: at, until: W.tick + 14, label: label || 'ROGUE' });
  const atk = {
    async uncred(W, victim, type, data, rxs) {
      const at = [victim.x + 14, victim.y - 22]; flash(W, at);
      const g = await addGhost(W, victim.stack === 'dual' ? 'ssi' : victim.stack, at, data && data.role);
      const m = await makeMsg(W, g, type || 'BSM', data);
      const evs = []; for (const rx of rxs) evs.push(await deliver(W, m, rx, { tag: { who: 'ROGUE', kind: 'no credential' }, at })); return evs;
    },
    async tamper(W, victim, cap, rxs, change) {
      const at = [victim.x + 14, victim.y - 22]; flash(W, at);
      const edit = p => { const q = JSON.parse(p.payload); Object.assign(q, change || { v: 0 }); q.seq = p.seq + 1000; return Object.assign({}, p, { payload: JSON.stringify(q), seq: q.seq }); };
      const m = cap.m.parts ? Object.assign({}, cap.m, { parts: cap.m.parts.map(edit) }) : edit(cap.m);
      const evs = []; for (const rx of rxs) evs.push(await deliver(W, m, rx, { tag: { who: 'ROGUE', kind: 'tamper' }, at })); return evs;
    },
    async replay(W, victim, cap, rxs, kind) {
      const at = [victim.x + 14, victim.y - 22]; flash(W, at);
      const evs = []; for (const rx of rxs) evs.push(await deliver(W, cap.m, rx, { tag: { who: 'ROGUE', kind: kind || 'replay' }, at }));
      return evs;
    },
    async halfForge(W, victim, cap, rxs) {
      const at = [victim.x + 14, victim.y - 22]; flash(W, at);
      const bad = Object.assign({}, cap.m.parts[1]), q = JSON.parse(bad.payload); q.v = 0; q.seq = bad.seq + 1000;
      bad.payload = JSON.stringify(q); bad.seq = q.seq;
      const parts = [await makePart(W, victim, 'ssi', cap.m.type, { v: victim.v || 0 }), bad];
      for (const rx of rxs) await deliver(W, Object.assign({}, cap.m, { parts }), rx, { tag: { who: 'FAULT', kind: 'one bad signature' }, at });
    },
  };
  async function addGhost(W, stack, at, role) {
    const g = { name: 'rogue', kind: 'rogue', stack, role: role || null, x: at[0], y: at[1], h: 0, ids: {}, i: -1, rogue: true };
    if (stack === 'ssi') issueSsi(W, g, ssiKey()); else await issuePki(W, g, await pkiKey());
    return Object.assign(g, { ghost: true }), (W.ghost = g), g;
  }

  return { DT, BSM_EVERY, WINDOW, ROLE, BUDGET, ready, rng, makeWorld, addActor, revoke, isRevoked, inRange, send, makeMsg, deliver, bsmRound, tick, note, atk, flash,
    crypto: { ssiKey, ssiSign, ssiRecover, pkiKey, pkiSign, pkiVerify }, credIds };
})();
