#!/usr/bin/env node
/* Check the lab site in a headless browser.

     node docs/visual/lab-site/check_site.js [--only looks|exps|views|tours] [--shots DIR]

   1. rec.js agrees with cv2x-testbed/cav/results/verdicts.json
   2. every look keeps text and meaning colours readable (contrast)
   3. every experiment runs and every one of its checks holds
   4. every view opens at 390, 720 and 1200 px with no page error and no sideways scroll
   5. every exhibit loads, and exhibits e1 to e14 play their tours without error
   Parts 3 to 5 run side by side. Needs network for two libraries. */
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), http = require('http');
const HERE = __dirname, ROOT = path.join(HERE, '../../..'), si = process.argv.indexOf('--shots'), SHOTS = si > 0 ? process.argv[si + 1] : null, oi = process.argv.indexOf('--only'), ONLY = oi > 0 ? process.argv[oi + 1] : null;
let bad = 0; const say = (ok, t) => { if (!ok) bad++; console.log((ok ? 'ok    ' : 'FAIL  ') + t); };
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.webp': 'image/webp' };
(async () => {
  global.window = {}; eval(fs.readFileSync(path.join(HERE, 'rec.js'), 'utf8')); const R = window.LAB_REC, V = JSON.parse(fs.readFileSync(path.join(ROOT, 'cv2x-testbed/cav/results/verdicts.json'))).hypotheses;
  say(R.verdicts.every(([h, , v]) => V[h].verdict === v), 'verdicts match the results file');
  say(R.head.length === 12 && R.head.every(([c, s, m]) => V['H-2'].rows.some(r => r.scenario === c && r.stack === s && Math.abs(r.headroom_median - m) < .06)), 'headroom medians match the results file');
  for (const [m, rows] of Object.entries((eval(fs.readFileSync(path.join(HERE, 'work.js'), 'utf8')), window.LAB_WORK.flow))) say(rows.every(r => r[0] === 'attacker' || r[2] === 'accepted'), `trace flow (${m}): no honest message refused`);
  const srv = http.createServer((q, s) => { const f = path.join(HERE, path.normalize(decodeURI(q.url.split('?')[0])).replace(/^\/$/, '/index.html')); fs.readFile(f, (e, b) => { s.writeHead(e ? 404 : 200, { 'content-type': MIME[path.extname(f)] || 'text/plain' }); s.end(b); }); }).listen(0);
  const base = `http://localhost:${srv.address().port}/`, br = await chromium.launch(process.env.HTTPS_PROXY ? { proxy: { server: process.env.HTTPS_PROXY, bypass: 'localhost' } } : {});
  const open = async (hash, width = 1200, opt = {}) => { const cx = await br.newContext({ viewport: { width, height: 900 }, ignoreHTTPSErrors: !!process.env.HTTPS_PROXY, reducedMotion: 'reduce', ...opt }), p = await cx.newPage(); p.errs = []; p.on('pageerror', e => p.errs.push(e.message)); p.on('console', m => m.type() === 'error' && !/fonts\.g/.test(m.text() + m.location().url) && p.errs.push(m.text() + ' ' + m.location().url)); await p.goto(base + '#' + hash); await p.evaluate(() => window.labReady); return p; };
  const shot = async (p, n, full) => SHOTS && p.screenshot({ path: path.join(SHOTS, n + '.png'), fullPage: !!full });
  const looks = async () => {
    const p = await open('road'); const ids = await p.evaluate(() => App.LOOKS.map(l => l[0]));
    for (const id of [...ids, 'dark']) {
      const r = await p.evaluate(id => {
        document.documentElement.dataset.theme = id === 'dark' ? 'dark' : 'light'; App.setLook(id);
        const c = document.createElement('canvas').getContext('2d', { willReadFrequently: true }), s = getComputedStyle(document.documentElement);
        const lum = v => { c.fillStyle = s.getPropertyValue(v).trim(); c.fillRect(0, 0, 1, 1); return [...c.getImageData(0, 0, 1, 1).data].slice(0, 3).map(x => x / 255).map(x => x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4).reduce((a, x, i) => a + x * [.2126, .7152, .0722][i], 0); };
        const cr = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + .05) / (y + .05); }, out = [];
        for (const bg of ['--paper', '--paper2']) for (const [v, min] of [['--ink', 7], ['--muted', 4.5], ['--spray', 4], ['--ok', 4], ['--ssi', 3], ['--pki', 3]]) if (cr(v, bg) < min) out.push(`${v} on ${bg} ${cr(v, bg).toFixed(2)} < ${min}`);
        for (const [v, min] of [['--ink', 4.5], ['--ssi', 2.5], ['--pki', 2.5], ['--spray', 2.5]]) if (cr(v, '--road') < min) out.push(`${v} on road ${cr(v, '--road').toFixed(2)}`);
        return out; }, id);
      say(!r.length, `look ${id}: contrast ${r.join('; ')}`); if (SHOTS) { await p.waitForTimeout(700); await p.click('#bStep'); await p.waitForTimeout(300); await shot(p, 'look_' + id); }
    }
    say(!p.errs.length, 'looks: no errors ' + p.errs.slice(0, 3)); await p.context().close();
  };
  const exps = async ids => { const p = await open('guide'); for (const id of ids) { const r = await p.evaluate(async id => { await App.runExp(id); return App.exp; }, id); for (const [ok, t] of r ? r.res : [[false, 'no result']]) say(ok, `experiment ${id}: ${t}`); if (id === 'latecomer') await shot(p, 'experiment'); } say(!p.errs.length, 'experiments: no errors ' + p.errs.slice(0, 3)); await p.context().close(); };
  const views = async w => { const p = await open('road', w); for (const v of await p.evaluate(() => [...document.querySelectorAll('#nav a')].map(a => a.dataset.v))) {
    await p.evaluate(v => App.go(v), v); await p.waitForFunction(v => !document.getElementById('v-' + v).hidden, v); if (v === 'exhibits') await p.waitForFunction(() => window.Stage && Stage.W); await p.waitForTimeout(300);
    const o = await p.evaluate(() => { const W = document.documentElement.clientWidth; return [document.documentElement.scrollWidth - W, [...document.querySelectorAll('main *')].filter(e => e.getBoundingClientRect().right > W + 1 && !e.closest('.scroll,.tabs,.toc,#log,#x-log,#x-exNav,pre,#reg,.strip')).slice(0, 3).map(e => e.tagName + '#' + e.id + '.' + e.className)]; });
    say(o[0] <= 0 && !o[1].length, `${v} at ${w}px: no sideways scroll ${o[1]}`); await shot(p, `${v}_${w}`, true); }
    say(!p.errs.length, `views at ${w}px: no errors ` + p.errs.slice(0, 3)); await p.context().close(); };
  const tours = async ids => { const p = await open(ids[0]); for (const id of ids) { p.errs.length = 0; await p.evaluate(id => Stage.load(id), id); const n = await p.evaluate(async () => { let n = 0; while (await Stage.tourNext()) n++; return n; }); say(n > 0 && !p.errs.length, `exhibit ${id}: tour of ${n} steps ${p.errs.slice(0, 2)}`); } await p.context().close(); };
  const E = ['stranger', 'forgeries', 'relay', 'latecomer', 'identity-off', 'clock', 'wrong-car', 'flood'];
  const PARTS = { looks: () => [looks()], exps: () => [exps(E.slice(0, 4)), exps(E.slice(4))], views: () => [views(390).then(() => views(1200)), views(720)], tours: () => [tours(['e1', 'e2', 'e3', 'e4', 'e14']), tours(['e5', 'e6', 'e7', 'e8', 'e9']), tours(['e10', 'e11', 'e12', 'e13'])] };
  const jobs = (ONLY ? [ONLY] : Object.keys(PARTS)).flatMap(k => PARTS[k]());
  for (const r of await Promise.allSettled(jobs)) if (r.status === 'rejected') say(false, r.reason.message);
  await br.close(); srv.close(); console.log(bad ? bad + ' failed' : 'all passed'); process.exit(bad ? 1 : 0);
})();
