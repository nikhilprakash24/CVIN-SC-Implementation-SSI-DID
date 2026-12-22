/* CVIN interaction lab: the shell. Views, looks, experiments, signature bench, wider results. */
(() => {
const $ = id => document.getElementById(id), W8 = ms => new Promise(r => setTimeout(r, ms)), raf = () => new Promise(requestAnimationFrame);
const esc = s => String(s).replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';');
const store = { get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const REPO = 'https://github.com/nikhilprakash24/CVIN-SC-Implementation-SSI-DID/blob/9d34e59/';
const src = p => `<a class="mono" href="${REPO + p}">${esc(p.split('/').pop())}</a>`;
const n0 = x => Number(x).toLocaleString('en-US');

/* ---------- looks ---------- */
const LOOKS = [
  ['stencil', 'Stencil', 'The original. Follows light and dark.', '#fcfcfb', '#0b0b0b', ['#2a78d6', '#a8760f', '#d63300'], ''],
  ['sign', 'Highway sign', 'Guide-sign green, reflective white.', '#06573a', '#ffffff', ['#9ad4ff', '#ffd84d', '#ffb39c'], 'Overpass:wght@400;600;800'],
  ['blueprint', 'Blueprint', 'Drafting paper and hand lettering.', '#143d80', '#f4f8ff', ['#8edbff', '#ffd98a', '#ffb09a'], 'Architects+Daughter&family=IBM+Plex+Sans:wght@400;600;700&family=IBM+Plex+Mono:wght@400;700'],
  ['night', 'Night drive', 'Dusk, with headlights on.', '#231238', '#fbf2ff', ['#6fd6ff', '#ffc861', '#ff7f8f'], 'Saira:wght@400;600;700&family=Saira+Condensed:wght@700'],
  ['riso', 'Riso zine', 'Two inks, halftone, loud type.', '#ffe3ea', '#1c2580', ['#0063c7', '#8a4b00', '#c80035'], 'Dela+Gothic+One&family=Karla:wght@400;600;700'],
  ['manual', 'Service manual', 'Glovebox yellow, plain facts.', '#ffd200', '#161616', ['#0b55b5', '#855600', '#c4122d'], 'Archivo:wght@400;600;700&family=Archivo+Black'],
  ['arcade', 'Arcade', 'Scanlines and square cars.', '#04363d', '#eafffb', ['#5ee6ff', '#ffe45c', '#ff94b8'], 'Pixelify+Sans:wght@600&family=Space+Mono:wght@400;700']
];
let look = 'stencil';
const loadedFonts = new Set();
function repaintAll() { window.Road && Road.repaint(); window.Stage && Stage.W && Stage.repaint(); }
function setLook(id) {
  const L = LOOKS.find(l => l[0] === id) || LOOKS[0]; look = L[0];
  if (look === 'stencil') delete document.documentElement.dataset.look; else document.documentElement.dataset.look = look;
  if (L[6] && !loadedFonts.has(look)) { loadedFonts.add(look); const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = 'https://fonts.googleapis.com/css2?family=' + L[6] + '&display=swap'; l.onload = () => document.fonts.ready.then(repaintAll); document.head.append(l); }
  $('lookBtn').innerHTML = L[5].map(c => `<i style="background:${c}"></i>`).join('') + ' Look: ' + L[1];
  document.querySelectorAll('.look').forEach(b => b.setAttribute('aria-pressed', b.dataset.look === look));
  store.set('cvin-lab-look', look); repaintAll();
}
$('lookGrid').innerHTML = LOOKS.map(l => `<button class="look" data-look="${l[0]}" style="--c0:${l[3]};--c1:${l[4]}"><i>${l[5].map(c => `<u style="background:${c}"></u>`).join('')}</i><b>${l[1]}</b><span>${l[2]}</span></button>`).join('');
$('lookGrid').onclick = e => { const b = e.target.closest('.look'); if (b) setLook(b.dataset.look); };
const toggleLooks = on => { $('looks').hidden = on === undefined ? !$('looks').hidden : !on; $('lookBtn').setAttribute('aria-expanded', !$('looks').hidden); };
$('lookBtn').onclick = () => toggleLooks();
new MutationObserver(repaintAll).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });

/* ---------- views ---------- */
const VIEWS = { road: 'Road', experiments: 'Experiments', exhibits: 'Exhibits', record: 'On the record', transactions: 'Transactions', work: 'Wider work', guide: 'Guide' };
if (!window.LAB_HUB) { delete VIEWS.transactions; document.querySelectorAll('[data-hub]').forEach(e => e.hidden = true); }
$('nav').innerHTML = Object.entries(VIEWS).map(([k, v]) => `<a href="#${k}" data-v="${k}">${v}</a>`).join('');
const TITLE = document.title;
let view = null, stagePromise = null;
function show(v) {
  if (view !== v) {
    if (view === 'road') { stopExp(); Road.setRun(false); }
    if (view === 'exhibits' && window.Stage) Stage.pause();
    view = v; first && setTimeout(() => /^(road)?$/.test(location.hash.slice(1)) && scrollTo(0, 0)); Object.keys(VIEWS).concat('transactions').forEach(k => $('v-' + k).hidden = k !== v);
    document.querySelectorAll('#nav a').forEach(a => a.dataset.v === v ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
    const cur = document.querySelector('#nav [aria-current]'); if (cur) $('nav').scrollLeft = cur.offsetLeft - 60;
    document.title = TITLE; scrollTo(0, 0);
  }
  if (v === 'record') Road.repaint();
}
/* The exhibits carry a 0.8 MB trace, so they load on first visit. */
function exhibits(id) {
  show('exhibits');
  if (stagePromise) return stagePromise.then(() => id && Stage.ex.id !== id ? Stage.load(id) : Stage.repaint());
  const one = f => new Promise((ok, no) => { const s = document.createElement('script'); s.src = f; s.onload = ok; s.onerror = no; document.body.append(s); });
  $('x-status').textContent = 'Loading fourteen exhibits and one recorded trace…';
  return stagePromise = (async () => { for (const f of ['record.js', 'trace.js', 'engine.js', 'exhibits.js', 'stage.js']) await one(f); await Stage.init(id); })()
    .catch(e => { stagePromise = null; $('x-status').textContent = 'The exhibits did not load. Check the network and open this view again.'; console.error(e); });
}
const ANCHOR = { recheck: 'record', verdicts: 'record', outcomes: 'record', headroom: 'record', placement: 'transactions', gas: 'work', security: 'work', journeys: 'work', register: 'work', figures: 'work', budget: 'work', life: 'work', zk: 'work', bench: 'experiments', 'guide-start': 'guide', 'guide-read': 'guide', 'guide-examples': 'guide', 'guide-reasons': 'guide', 'guide-controls': 'guide', 'guide-quote': 'guide', 'guide-paths': 'guide', 'guide-limits': 'guide', 'guide-words': 'guide' };
let first = true;
async function route() {
  let h = location.hash.slice(1);
  if (/^look-/.test(h)) { setLook(h.slice(5)); toggleLooks(true); h = 'road'; }
  const x = EXPS.find(e => 'x-' + e.id === h);
  if (x) return runExp(x);
  if (Road.SC[h]) { show('road'); stopExp(); if (Road.sc !== h) await Road.pick(h); if (!calm) Road.setRun(true); }
  else if (/^e\d+$/.test(h)) await exhibits(h);
  else if (h === 'exhibits') await exhibits();
  else if (ANCHOR[h] && VIEWS[ANCHOR[h]]) { show(ANCHOR[h]); await raf(); $(h).scrollIntoView(); }
  else if (VIEWS[h] && h !== 'road') show(h);
  else { show('road'); scrollTo(0, 0); if (!Road.sc) await Road.pick('c1'); if (first && !calm && Road.ready && view === 'road') Road.setRun(true); }
  first = false;
}
const mark = h => { try { history.replaceState(null, '', '#' + h); } catch (e) {} };
const go = h => { if (location.hash === '#' + h) route(); else location.hash = h; };
window.App = { go, mark, setLook, runExp: id => runExp(EXPS.find(e => e.id === id)), get exp() { return lastResult; }, EXPS: () => EXPS.map(e => e.id), LOOKS };
addEventListener('hashchange', route);
document.addEventListener('click', e => { const a = e.target.closest('a[href^="#"]'); if (a && a.getAttribute('href') === location.hash) { e.preventDefault(); route(); } });
document.addEventListener('keydown', e => {
  if (e.metaKey || e.ctrlKey || e.altKey || e.target.closest('input,textarea,select,dialog')) return;
  const k = e.key.toLowerCase(), pre = view === 'exhibits' ? 'x-' : view === 'road' ? '' : null;
  if (k === 'l') { const i = LOOKS.findIndex(l => l[0] === look); setLook(LOOKS[(i + 1) % LOOKS.length][0]); }
  else if (k === 'g') go('guide');
  else if (pre !== null && { p: 1, s: 1, r: 1 }[k]) $(pre + { p: 'bRun', s: 'bStep', r: 'bReset' }[k]).click();
  else if (view === 'road' && /^[1-7]$/.test(k)) go(Object.keys(Road.SC)[k - 1]);
});

/* ---------- experiments: each one runs, then checks itself ---------- */
const H = f => W => W.hist.filter(f), kind = k => H(h => h.kind === k), med = a => { const s = a.slice().sort((x, y) => x - y); return s.length ? s[s.length >> 1] : null; };
const all = (l, f) => l.length > 0 && l.every(f), names = l => [...new Set(l)].join(', ');
const near = W => W.last && W.vs.some(v => v !== W.vs[0] && Math.hypot(v.x - W.vs[0].x, v.y - W.vs[0].y) < 85);
const EXPS = [
  { id: 'stranger', name: 'Meet a stranger', sc: 'loop', set: {}, q: 'Is the second message cheaper to check than the first?',
    steps: [{ say: 'Twelve vehicles that have never met. Thick lines are first contacts, where the credential, the status list and the signature are all checked.', run: 2 }, { say: 'Now the lines go thin. The receiver kept the sender\'s key, so one signature check is enough.', run: 8 }],
    check: W => { const a = W.lat['SSI first'], b = W.lat['SSI cached'], fa = med(a), fb = med(b); return [[W.stats.c > 0 && W.stats.w > W.stats.c, `Cached checks outnumber first contacts: ${n0(W.stats.w)} against ${n0(W.stats.c)}.`], [fa > fb, `A cached SSI check was cheaper in this browser: ${fb.toFixed(2)} ms against ${fa.toFixed(2)} ms.`]]; },
    why: 'A vehicle hears the same neighbours many times a second. Paying the full price once per neighbour, not once per message, is what makes a decentralized identifier affordable on the road.', next: ['On the record', 'record'] },
  { id: 'forgeries', name: 'Four forged green lights', sc: 'c3', set: {}, q: 'Can four forgeries fail for four different reasons?',
    steps: [{ say: 'The roadside unit signs the signal phase. Cars that hold a verified signal message get a ring.', until: W => W.spat && W.t > 1.5, run: 6 },
      { say: 'A rogue unit announces green in every direction. Nobody trusts whoever issued its credential.', atk: 'rogue', run: 1 }, { say: 'A real signal message with the colours changed. The signature no longer fits.', atk: 'tamper', run: 1 },
      { say: 'A genuine unit from another intersection. Real credential, wrong place.', atk: 'other', run: 1 }, { say: 'A genuine unit that may only send maps. Real credential, wrong permission.', atk: 'map', run: 1 }],
    check: W => { const ks = ['rogue unit', 'tampered signal', 'unit from elsewhere', 'not permitted'], g = ks.map(k => kind(k)(W)); return [[g.every(l => all(l, h => !h.ok)), `All ${g.flat().length} forged messages refused.`], [new Set(g.map(l => l[0] && l[0].why)).size === 4, 'Four different reasons: ' + g.map(l => l[0] && l[0].why).join('; ') + '.']]; },
    why: 'A signature only proves who spoke. The credential also says what the speaker may talk about, and where. The certificate baseline in this lab has no permission model, so this is a result for the self-sovereign role layer only.', next: ['Exhibit 8, a signal you can trust', 'e8'] },
  { id: 'relay', name: 'The attack that works', sc: 'loop', set: { cR: 100 }, q: 'Can an attacker win without forging anything?',
    steps: [{ say: 'Ordinary traffic, short radio range. The attacker is listening.', run: 3 }, { say: 'It replays a message to the same listeners. They remember it and refuse.', when: near, atk: 'replay', run: 1 }, { say: 'It carries a fresh message to vehicles that never heard the original.', when: near, atk: 'relay', run: 1 }],
    check: W => { const r = kind('replay')(W), l = kind('relay')(W); return [[all(r, h => !h.ok), `Replay refused by ${r.length} of ${r.length} listeners.`], [l.some(h => h.ok), `Relay accepted by ${l.filter(h => h.ok).length} of ${l.length} vehicles. This is a limit, not a success.`]]; },
    why: 'The message is genuine, recent and new to the receiver, so identity has nothing to object to. Stopping a relay needs a distance or position check. The recorded runs show the same limit: 17 relays accepted.', next: ['Exhibit 2, the attack bench', 'e2'] },
  { id: 'latecomer', name: 'The hypothesis that failed', sc: 'c1', set: { cK: 0 }, q: 'If nobody re-checks, does everyone keep trusting a revoked truck?',
    steps: [{ say: 'Six trucks in a platoon. Re-checking is off, so whatever a truck learns, it keeps.', run: 1.6 }, { say: 'P3 is revoked. It turns the warning colour. Watch its neighbours carry on accepting it.', atk: 'revoke', run: 2 },
      { say: 'P6 is still catching up. It has never met P3. When it joins, P3 will be a first contact.', until: W => W.hist.some(h => h.from === 'P3' && h.to === 'P6' && !h.ok), run: 45 }],
    check: W => { const y = W.hist.filter(h => h.target && h.ok && /^P/.test(h.to)), r = W.hist.filter(h => h.from === 'P3' && h.to === 'P6'); return [[y.length > 0, `Trucks that already knew P3 kept accepting it: ${names(y.map(h => h.to))}.`], [all(r, h => !h.ok) && /revoked/.test(r[0].why), `P6 refused P3 at first contact: ${r.length ? r[0].why : 'not reached'}.`]]; },
    why: 'The pre-registered hypothesis H-6 said every receiver would still accept the revoked truck. A late joiner breaks that, so H-6 is reported as failed. The narrower H-6b, about receivers that already trusted it, passed.', next: ['All verdicts', 'verdicts'] },
  { id: 'identity-off', name: 'Turn the identity check off', sc: 'c4', set: { cPol: 'on' }, q: 'What does the check change on the road itself?',
    steps: [{ say: 'With the check on. An ambulance and an impostor both ask for green lights.', run: 26, keep: 'on' }, { say: 'Same road, same impostor, check off. The controller now obeys whoever asks.', preset: { cPol: 'all' }, run: 26, keep: 'all' }],
    keep: W => ({ intr: W.grants.intr, ev: W.grants.ev }),
    check: (W, k) => [[k.on.intr === 0 && k.on.ev > 0, `With the check: ${k.on.ev} grants to the ambulance, ${k.on.intr} to the impostor.`], [k.all.intr > 0, `Without it: ${k.all.ev} to the ambulance, ${k.all.intr} to the impostor.`]],
    why: 'This is the scenario where identity moves traffic, not only messages. In the thesis runs the impostor won a median of 55 greens a run without the check, and cross streets waited 1.70 s longer.', next: ['Exhibit 9, green wave', 'e9'] },
  { id: 'clock', name: 'The revocation clock', sc: 'loop', set: { cS: 100, cK: 10 }, q: 'How many messages does a revoked vehicle still get through?',
    steps: [{ say: 'Every vehicle re-checks the status list on each tenth message from a sender.', run: 5 }, { say: 'V01 is revoked. Each receiver keeps trusting it until its own count runs out.', atk: 'revoke', run: 9, keep: 'ten' }, { say: 'Again, re-checking on every message.', preset: { cS: 100, cK: 1 }, run: 5 }, { say: 'V01 is revoked. This time nobody is caught out.', atk: 'revoke', run: 4, keep: 'one' }],
    keep: W => W.exposure, check: (W, k) => [[k.ten > 0 && k.ten < 10, `Every tenth message: the worst receiver accepted ${k.ten}, below the bound of 10.`], [k.one === 0, `Every message: ${k.one} accepted.`]],
    why: 'Re-checking every k messages lets at most k − 1 through. It is a dial between exposure and work. In the recorded sweep, no setting met both targets at once.', next: ['The recorded sweep', 'recheck'] },
  { id: 'wrong-car', name: 'The honest car that should not have answered', sc: 'c5', set: {}, q: 'What can identity not catch?',
    steps: [{ say: 'Cars on the ramp ask a highway car for a gap.', run: 2 }, { say: 'A different car answers. It is honest, credentialed, and was never asked.', atk: 'wrong', run: 1.5 }],
    check: W => { const l = kind('wrong car')(W); return [[l.some(h => h.ok), 'The answer verified: every identity check passed.'], [l.length > 0, 'Nothing in the identity layer noticed that the wrong car replied.']]; },
    why: 'Identity answers "who said this?". It does not answer "is this the one I asked?". Matching replies to requests belongs to the application.', next: ['Exhibit 10, ramp merge', 'e10'] },
  { id: 'flood', name: 'Flood the receiver', sc: 'c6', set: {}, q: 'Is it cheap to say no?',
    steps: [{ say: 'A congested grid. V01 checks every message from every neighbour in range.', run: 2.5 }, { say: 'An attacker re-sends messages V01 has already accepted, over and over.', atk: 'flood', run: 3 }],
    check: W => { const f = kind('replay flood')(W), a = W.hist.filter(h => h.ok), mf = med(f.map(h => h.ms)), ma = med(a.map(h => h.ms)); return [[all(f, h => !h.ok), `${f.length} flood messages, all refused as replays.`], [mf < ma, `Refusing took ${mf < .05 ? 'under 0.05' : mf.toFixed(2)} ms, accepting ${ma.toFixed(2)} ms (medians, this browser).`]]; },
    why: 'The replay check runs before any signature check, so refusing costs almost nothing. In the recorded runs a flood of 300 replays a second left headroom unchanged within the noise.', next: ['Exhibit 11, rush hour', 'e11'] }
];
let expGen = 0, lastResult = null;
function stopExp() { expGen++; $('coach').hidden = true; }
async function runExp(x) {
  show('road'); mark('x-' + x.id); const my = ++expGen, live = () => my === expGen; lastResult = null;
  $('coach').hidden = false; $('coachName').textContent = x.name; $('coachSay').textContent = x.q; $('coachRes').textContent = ''; $('coachEnd').hidden = true; $('coachBar').value = 0; $('coachBar').max = x.steps.length;
  if (!Road.ready) { $('coachSay').textContent = 'The cryptography libraries did not load, so nothing can be signed. Check the network and reload.'; return; }
  Road.setRun(false); Road.preset({ cSp: 6, ...x.set }); await Road.pick(x.sc); if (!live()) return;
  $('coach').scrollIntoView({ block: 'end', behavior: calm ? 'auto' : 'smooth' });
  await W8(x.fast ? 0 : 1200); const kept = {};
  for (const [i, s] of x.steps.entries()) {
    if (!live()) return; $('coachSay').textContent = s.say; const real = performance.now();
    if (s.preset) { Road.setRun(false); Road.preset({ cSp: 6, ...x.set, ...s.preset }); await Road.pick(x.sc); if (!live()) return; }
    if (s.when) { Road.setRun(true); while (live() && !s.when(Road.W)) await raf(); if (!live()) return; }
    if (s.atk) Road.attack(s.atk);
    const end = Road.W.t + s.run; Road.setRun(true);
    while (live() && Road.W.t < end && !(s.until && s.until(Road.W))) { if (!Road.running) $('coachBar').title = 'Paused'; await raf(); }
    if (!live()) return; if (s.keep) kept[s.keep] = x.keep(Road.W);
    $('coachBar').value = i + 1; if (!x.fast) await W8(Math.max(0, 2600 - (performance.now() - real)));
  }
  if (!live()) return; Road.setRun(false);
  const res = x.check(Road.W, kept); lastResult = { id: x.id, res };
  $('coachSay').textContent = x.q; $('coachRes').innerHTML = res.map(([ok, t]) => `<li class="${ok ? '' : 'no'}">${esc(t)}</li>`).join('') + `<p>${esc(x.why)}</p>`;
  $('coachNext').textContent = x.next[0]; $('coachNext').href = '#' + x.next[1]; $('coachEnd').hidden = false;
  $('coachAgain').onclick = () => runExp(x); const nx = EXPS[(EXPS.indexOf(x) + 1) % EXPS.length]; $('coachMore').textContent = 'Next: ' + nx.name; $('coachMore').onclick = () => runExp(nx);
}
$('coachStop').onclick = () => { stopExp(); Road.setRun(false); mark(Road.sc); };
$('expCards').innerHTML = EXPS.map(x => `<article class="card"><h3>${esc(x.name)}</h3><p>${esc(x.q)}</p><p class="muted small">${esc(Road.SC[x.sc].name)}. ${x.steps.length} steps, then the page checks the result.</p><div class="btnrow"><a href="#x-${x.id}"><button class="primary" tabindex="-1">Run it</button></a></div></article>`).join('');

/* ---------- signature bench ---------- */
let sig = null;
async function sign() {
  if (!Road.ready) return; const C = Road.crypto, text = $('msgOut').value, k = C.ssiKey(), p = await C.pkiKey();
  sig = { k, p, ssi: C.ssiSign(k, text), pki: await C.pkiSign(p.privateKey, text) }; $('msgIn').value = text; check();
}
async function check() {
  if (!sig) return; const C = Road.crypto, t = $('msgIn').value, got = C.ssiRecover(t, sig.ssi), ok = await C.pkiVerify(sig.p.publicKey, sig.pki, t), h = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
  const s = got === sig.k.addr, v = (g, a, b) => `<div class="verd ${g ? 'good' : 'bad'}">${g ? a : b}</div>`;
  $('benchOut').innerHTML = `<div class="card">${'<h3>Self-sovereign: who signed this?</h3>' + v(s, 'Same signer', 'A different signer')}<p class="out">Expected ${sig.k.addr}<br>Recovered ${got || 'nothing'}</p><p class="small">The receiver works out an address from the message and signature, then compares. Change one character and the maths points at a stranger.</p></div><div class="card"><h3>Certificate: does this key fit?</h3>${v(ok, 'Signature valid', 'Signature invalid')}<p class="out">P-256 signature ${h(sig.pki).slice(0, 44)}…</p><p class="small">The receiver already holds the public key from the certificate, and asks a yes or no question.</p></div>`;
}
$('bSign').onclick = sign; $('msgIn').oninput = check;
$('bFlip').onclick = () => { const t = $('msgIn').value; $('msgIn').value = /"v":\d/.test(t) ? t.replace(/"v":(\d)/, (_, d) => '"v":' + (+d + 1) % 10) : t + ' '; check(); };
$('bFix').onclick = () => { $('msgIn').value = $('msgOut').value; check(); };

/* ---------- wider results ---------- */
const D = window.LAB_WORK;
const bars = rows => { const mx = Math.max(...rows.map(r => r[1] || 0)); return rows.map(([l, v, t, c]) => `<span>${esc(l)}</span><i><b style="width:${v ? Math.max(.5, v / mx * 100) : 0}%;background:${c || 'var(--muted)'}"></b></i><span>${t}</span>`).join(''); };
const OPS = { createIdentity: 'Create an identity', updateAttribute: 'Update an attribute', addDelegateOrClaim: 'Add a delegate or claim', revoke: 'Revoke', transferOwnership: 'Transfer ownership', deployRegistry: 'Deploy the registry' };
const G = D.gas.table;
$('gasOp').innerHTML = Object.entries(OPS).map(([k, v]) => `<option value="${k}">${v}</option>`).join('') + '<option value="life">Own it for 15 years (model)</option>';
function drawGas() {
  const op = $('gasOp').value; let rows;
  if (op === 'life') { rows = D.life.ranking.map(r => [r.standard, r.total, (r.total / 1e6).toFixed(2) + ' M', 'var(--ssi)']); $('gasSay').innerHTML = `A model over an assumed 15-year profile, for the five standards that carry the whole profile. Halving or raising the yearly events by half moves ERC-1056 between ${(D.life.ranking[0].low / 1e6).toFixed(2)} and ${(D.life.ranking[0].high / 1e6).toFixed(2)} million gas. Register #26, ${src(D.life.src)}.`; }
  else {
    const has = Object.entries(G).filter(([, r]) => r[op] != null).sort((a, b) => a[1][op] - b[1][op]), no = Object.keys(G).filter(k => G[k][op] == null);
    rows = has.map(([k, r], i) => [k, r[op], n0(r[op]), i ? 'var(--muted)' : 'var(--ssi)']);
    const lo = has[0], hi = has[has.length - 1]; $('gasSay').innerHTML = `${lo[0]} is lowest and ${hi[0]} highest, ${(hi[1][op] / lo[1][op]).toFixed(1)} times apart.${no.length ? ' Not applicable on ' + no.join(', ') + '.' : ''} Exact gas on a local Hardhat network. Register #25, ${src(D.gas.src)}.`;
  }
  $('gasRows').innerHTML = bars(rows);
}
$('gasOp').onchange = drawGas; drawGas();

/* sender, check, outcome: drawn from the counts in the committed traces */
const FN = { ssi: 'SSI vehicles', pki: 'PKI vehicles', attacker: 'Attacker', cold: 'First contact', warm: 'Cached check', none: 'Stopped early', accepted: 'Accepted', no_credential: 'No credential', signature: 'Bad signature', binding: 'Wrong key', replay: 'Already seen' };
function drawFlow() {
  const svg = $('flow'), w = svg.clientWidth; if (!w) return;
  const mode = $('flM').value; $('flV').disabled = mode === 'none';
  const only = mode !== 'none' && $('flV').value === 'attacker', rows = D.flow[mode].filter(r => !only || r[0] === 'attacker'), tot = rows.reduce((a, r) => a + r[3], 0);
  const slim = w < 600, h = slim ? 380 : 300, gap = slim ? 44 : 34, top = slim ? 40 : 26, bw = 12, lw = slim ? 0 : 130, X = [0, (w - lw - bw) / 2, w - lw - bw], order = Object.keys(FN);
  const cols = [0, 1, 2].map(c => { const m = {}; rows.forEach(r => m[r[c]] = (m[r[c]] || 0) + r[3]); return order.filter(k => m[k]).map(k => ({ k, n: m[k] })); });
  const most = Math.max(...cols.map(c => c.length)), sc = (h - top - gap * (most - 1) - 6) / tot;
  cols.forEach(c => { let y = top; c.forEach(b => { b.y = y; b.h = Math.max(1.5, b.n * sc); b.o = [y, y]; y += b.h + gap; }); });
  const col = r => r[0] === 'attacker' ? '--spray' : '--' + r[0], find = (c, k) => cols[c].find(b => b.k === k); let s = '';
  const srt = rows.slice().sort((a, b) => order.indexOf(a[0]) - order.indexOf(b[0]) || order.indexOf(a[1]) - order.indexOf(b[1]) || order.indexOf(a[2]) - order.indexOf(b[2]));
  for (const c of [0, 1]) for (const r of srt) {
    const a = find(c, r[c]), b = find(c + 1, r[c + 1]), t = Math.max(1.5, r[3] * sc), y0 = a.o[1], y1 = b.o[0]; a.o[1] += r[3] * sc; b.o[0] += r[3] * sc;
    const x0 = X[c] + bw, x1 = X[c + 1], m = (x0 + x1) / 2;
    s += `<path d="M${x0} ${y0}C${m} ${y0} ${m} ${y1} ${x1} ${y1}V${y1 + t}C${m} ${y1 + t} ${m} ${y0 + t} ${x0} ${y0 + t}Z" fill="var(${col(r)})" fill-opacity=".45"><title>${FN[r[c]]} to ${FN[r[c + 1]]}: ${n0(r[3])}</title></path>`;
  }
  cols.forEach((c, i) => c.forEach(b => { const end = i === 2 && !lw;
    s += `<rect x="${X[i]}" y="${b.y}" width="${bw}" height="${b.h}" fill="var(--ink)"/><text x="${end ? w : X[i]}" y="${b.y - (slim ? 21 : 7)}" font-size="13"${end ? ' text-anchor="end"' : ''}>${esc(FN[b.k])}${slim ? `<tspan x="${end ? w : X[i]}" dy="15">${n0(b.n)}</tspan>` : ' ' + n0(b.n)}</text>`; }));
  svg.setAttribute('viewBox', `0 0 ${w} ${h}`); svg.setAttribute('height', h); svg.innerHTML = s;
  const at = D.flow[mode].filter(r => r[0] === 'attacker'), n = at.reduce((a, r) => a + r[3], 0), ok = at.filter(r => r[2] === 'accepted').reduce((a, r) => a + r[3], 0);
  $('flSay').textContent = !n ? `No attacker: all ${n0(tot)} checks passed.` : `${n0(n - ok)} of ${n0(n)} attacker messages refused.` + (ok ? ` The ${ok} accepted were genuine messages relayed to vehicles that had not heard them. Identity cannot catch that.` : '') + (mode === 'none' ? '' : ' No message from an honest vehicle was refused.');
}
$('flM').onchange = $('flV').onchange = drawFlow; new ResizeObserver(drawFlow).observe($('flow'));

const AT = { unauthorizedIssuance: 'Forged issue', unauthorizedAttributeWrite: 'Forged write', unauthorizedDelegateOrClaim: 'Forged delegate or claim', unauthorizedRevocation: 'Forged revocation', identityHijack: 'Takeover', signatureReplay: 'Signed replay' };
$('sec').innerHTML = '<tr><th>Standard</th>' + Object.values(AT).map(a => `<th>${a}</th>`).join('') + '</tr>' + Object.entries(D.sec.m).map(([s, r]) => `<tr><td>${s}</td>` + Object.keys(AT).map(a => `<td><button data-s="${s}" data-a="${a}" class="${r[a][0] === 'N/A' ? 'na' : ''}">${r[a][0] === 'N/A' ? 'n/a' : 'Refused'}</button></td>`).join('') + '</tr>').join('');
function pickSec(s, a) {
  const [o, th, at, df, rv] = D.sec.m[s][a]; $('sec').querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.s === s && b.dataset.a === a));
  $('secCard').innerHTML = `<h3>${esc(s)}: ${esc(AT[a])}</h3><p class="muted">${esc(th)}</p><p>${esc(at)}</p>` + (df ? `<p><b>What stops it.</b> ${esc(df)}</p>` : '') + (rv ? `<p class="out">${esc(rv)}</p>` : '');
}
$('sec').onclick = e => { const b = e.target.closest('button'); if (b) pickSec(b.dataset.s, b.dataset.a); }; pickSec('ERC-1056', 'identityHijack');

/* one receiver's arithmetic, from register #27 */
const PP = D.v2v.per_population;
function drawBudget() {
  const nb = Math.min(500, Math.max(1, +$('bdN').value || 1)), hz = +$('bdHz').value, slow = Math.min(200, Math.max(1, +$('bdSlow').value || 1)), newc = Math.min(nb * hz, Math.max(0, +$('bdNew').value || 0));
  const rows = [['Self-sovereign', PP.ssi, 'var(--ssi)'], ['Certificate', PP.pki, 'var(--pki)']].map(([l, p, c]) => { const ms = (newc * p.cold.median + (nb * hz - newc) * p.warm.median + hz * p.sign.median) * slow; return [l, ms, ms]; });
  $('bdRows').innerHTML = rows.map(([l, , ms], i) => { const pc = ms / 10; return `<span>${l}</span><i><b style="width:${Math.min(100, pc)}%;background:${pc > 100 ? 'var(--spray)' : i ? 'var(--pki)' : 'var(--ssi)'}"></b></i><span>${pc < 10 ? pc.toFixed(1) : n0(Math.round(pc))} %</span>`; }).join('');
  $('bdSay').textContent = rows.map(([l, , ms]) => `${l}: ${ms < 1000 ? 'fits, ' + (1000 / ms).toFixed(1) + ' times over' : 'does not fit on one core'}`).join('. ') + '.';
}
['bdN', 'bdHz', 'bdSlow', 'bdNew'].forEach(i => $(i).addEventListener('input', drawBudget)); drawBudget();

$('parity').innerHTML = '<tr><th>Operation</th><th>Ledger time over central registry</th><th>Verdict</th></tr>' + D.parity.v.slice(0, 5).map(v => `<tr><td>${esc(v.operation.replace(/_/g, ' '))}</td><td class="num">${v.ratio_median >= 1 ? n0(Math.round(v.ratio_median)) : v.ratio_median} ×</td><td class="${v.verdict === 'FAIL' ? 'bad' : ''}">${v.verdict === 'PASS' || v.verdict === 'FAIL' ? v.verdict : 'reported only'}</td></tr>`).join('');

const JOURNEYS = [
  ['X1', 'Toll corridor', 'A car shows it is endorsed for the lane without showing its plate. The gantry settles a batch of tickets in one write.', 'toll_corridor.py', 'e13'],
  ['X2', 'Rental handoff', 'The car is the verifier. It learns that the renter is old enough and licensed, and nothing else.', 'rental_handoff.py'],
  ['X3', 'Honest used-car sale', 'Three sources of history are compared before money, title and control move together.', 'used_car_sale.py'],
  ['X4', 'Dual-stack intersection', 'During a migration, vehicles sign each message twice and receivers log every disagreement.', '../sumo/dual_stack.py', 'e4'],
  ['X5', 'Ambulance green wave', 'Dispatch lends a short-lived right to ask for green. The vehicle stays pseudonymous unless a committee opens it.', 'ambulance_green_wave.py', 'e9'],
  ['X6', 'Plug and charge', 'Car and charger authenticate each other. Vouchers run off chain and only the last one is redeemed.', 'plug_and_charge.py'],
  ['X7', 'Recall to update', 'A safety recall leads to signed firmware, and the vehicle checks both before installing.', 'recall_ota.py'],
  ['X8', 'Crash black box', 'The owner releases exactly 35 seconds of telemetry to one insurer, with proof it was not edited afterwards.', 'black_box.py'],
  ['X9', 'Border crossing', 'A car imported from British Columbia to Washington keeps its identifier and history. Designed, not built.', null],
  ['X10', 'Robotaxi as an agent', 'A vehicle with its own identity, a certified model hash and a daily spending cap.', 'robotaxi_agent.py'],
  ['X11', 'Parking, inverted', 'The car carries its own evidence of legal parking, so no plate database is needed.', 'parking_inversion.py']
];
$('jour').innerHTML = JOURNEYS.map(([id, n, t, f, ex]) => `<article class="card"><h3>${n}</h3><p>${t}</p><p class="small">${f ? `<a href="${REPO}cv2x-testbed/${f.startsWith('..') ? f.slice(3) : 'scenarios/' + f}">Read the code</a>` : `<a href="${REPO}docs/research-expansion/IDEAS.md">Read the design</a>`}${ex ? ` · <a href="#${ex}">Run the exhibit</a>` : ''}</p></article>`).join('');

const FIGS = [
  ['paths', 'What each stack checks, on first contact and after. Schematic, no data.'], ['rotation', 'A certificate that rotates pays for trust again. An identifier pays once per encounter. Schematic, no data.'],
  ['packet', 'One real signed message of each kind, field by field, as the harness packages it in JSON. Not an over-the-air size.'], ['cold', 'Where first-contact time goes. Proportions only; results of record are in the register.'],
  ['road', 'One 100 ms step of the harness on a mock highway: 51 broadcasts, 255 verifications.'], ['attacks', 'Seven bad messages injected into the harness, seven refused.'],
  ['coldmap', 'Where first contacts happen in a SUMO run. They cluster where vehicles enter.'], ['circuit', 'The ZK-VIN circuit: what is proved, and what stays private.'], ['leak', 'What a questioner learns about a model year under six defences, and what each costs honest users. Simulation.']
];
$('shots').innerHTML = FIGS.map(([f, c]) => `<figure><button data-f="${f}" aria-label="Enlarge figure"><img src="img/${f}.webp" alt="${esc(c)}" loading="lazy"></button><figcaption>${c}</figcaption></figure>`).join('');
$('shots').onclick = e => { const b = e.target.closest('button'); if (!b) return; const f = FIGS.find(x => x[0] === b.dataset.f); $('bigImg').src = `img/${f[0]}.webp`; $('bigImg').alt = f[1]; $('bigCap').textContent = f[1]; $('big').showModal(); };
document.querySelectorAll('dialog').forEach(d => d.addEventListener('click', e => { if (e.target === d || e.target.closest('[data-close]')) d.close(); }));

const ST = { V: 'verified', E: 'estimate', S: 'superseded' };
function drawReg() {
  const q = $('regQ').value.trim().toLowerCase(), s = $('regS').value, rows = D.register.filter(r => (!s || r[1] === s) && (!q || ('#' + r[0] + ' ' + r[2]).toLowerCase().includes(q)));
  $('regN').textContent = `${rows.length} of ${D.register.length} rows`;
  $('regT').innerHTML = '<tr><th>Row</th><th>Status</th><th>Claim</th></tr>' + rows.map(r => `<tr><td class="num">#${r[0]}</td><td class="${r[1] === 'V' ? '' : 'bad'}">${ST[r[1]] || r[1]}</td><td>${esc(r[2].replace(/\*\*|`/g, ''))}</td></tr>`).join('');
}
$('regQ').oninput = $('regS').onchange = drawReg; drawReg();
addEventListener('claude:export', e => e.detail.setRows('#regT', D.register.map(r => ({ Row: '#' + r[0], Status: ST[r[1]] || r[1], Claim: r[2] }))));
document.querySelectorAll('[data-src]').forEach(e => e.innerHTML = src(e.dataset.src));

$('guideEx').innerHTML = EXPS.map(x => `<tr><td><a href="#x-${x.id}">${esc(x.name)}</a></td><td>${esc(x.q)}</td><td>${esc(x.why)}</td></tr>`).join('');

$('bCopy').onclick = async () => { try { await navigator.clipboard.writeText($('cmd').textContent); $('bCopy').textContent = 'Copied'; } catch (e) { $('bCopy').textContent = 'Select the text to copy'; } };

setLook(store.get('cvin-lab-look') || 'stencil');
window.labReady = route().then(sign);
})();
