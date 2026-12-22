#!/usr/bin/env node
/* Play every exhibit's tour in a headless browser, check its outcome, and
   take the stills.

     node docs/visual/lab/shots.js            # all exhibits
     node docs/visual/lab/shots.js e9 e3      # some
     node docs/visual/lab/shots.js --no-shots # checks only

   Writes docs/visual/lab/stills/<exhibit>_<n>_<name>.png (tour steps marked
   as shots, 2x), stills/bench/<exhibit>_bench.png (whole page, bench depth),
   and stills/STILLS.md. Exits 1 if any check fails.
   Needs network once for the two cryptography libraries. */
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const HERE = __dirname, OUT = path.join(HERE, 'stills');
const args = process.argv.slice(2), only = args.filter(a => /^e\d+$/.test(a)), noShots = args.includes('--no-shots');

// What must be true at the end of each tour. Reads the live world.
const CHECKS = {
  e1: W => [['first contacts and cached checks both happen', W.stats.c > 0 && W.stats.w > W.stats.c]],
  e2: W => [['three attacks refused', W.stats.atkRej > 0 && W.stats.atkRej === W.stats.atk - (W.flags.relayOk || 0)], ['relay accepted and shown', W.flags.relayOk > 0]],
  e3: W => { const s = W.ex.state.sweep || {}; return [['some receiver kept trusting, but fewer than k times', Math.max(0, ...W.expo.values()) > 0 && Math.max(0, ...W.expo.values()) < 10], ['sweep below bound for every k', [1, 3, 10, 30].every(k => s[k] < k || (k === 1 && s[k] === 0))], ['never re-checking accepts more than any interval', [1, 3, 10].every(k => s[0] > s[k]) && s[0] >= s[30]]]; },
  e4: W => [['disagreement flagged', W.stats.flag > 0], ['every dual message with one bad signature refused', W.stats.atkRej === W.stats.atk]],
  e5: W => { const n = st => W.actors.filter(a => a.stack === st).map(a => new Set(W.flags.heard[a.i].map(h => h[1])).size); return [['SSI vehicles show one identifier', n('ssi').every(v => v <= 1)], ['some PKI vehicle shows several', Math.max(...n('pki')) > 1]]; },
  e6: W => [['T7 joined', W.join.state === 'in'], ['ghost refused', W.stats.atk > 0 && W.stats.atkRej === W.stats.atk], ['revoked member dropped', W.actors[4].out === true], ['exposure below k', Math.max(0, ...W.expo.values()) < 10]],
  e7: W => [['six followers warned', W.actors.slice(1).every(a => a.warnT != null)], ['no contact', !W.flags.contact], ['no false stop', !W.flags.falseStop], ['forged warning refused', W.stats.atk === 6 && W.stats.atkRej === 6]],
  e8: W => [['no false signal obeyed', W.flags.obeyed === 0], ['false signals were sent and refused', W.stats.atk > 10 && W.stats.atkRej === W.stats.atk]],
  e9: W => [['both ambulances finished', W.flags.tA > 0 && W.flags.tB > 0], ['priority is faster', W.flags.tA < W.flags.tB], ['no grant to anyone else', W.flags.grants === 0], ['other requests refused', W.stats.atk > 0 && W.stats.atkRej === W.stats.atk]],
  e10: W => [['merged on a verified answer', W.r.merged && W.r.trust === true], ['never waited', !W.flags.waited], ['no false answer believed', W.flags.believed === 0 && W.stats.atk >= 2 && W.stats.atkRej === W.stats.atk]],
  e11: W => [['flood sent', W.stats.atk > 50], ['flood fully refused', W.stats.atkRej === W.stats.atk]],
  e12: W => [['seven writes', W.flags.ledger.length === 7], ['two refusals', W.flags.tries.filter(t => t.why).length === 2]],
  e13: W => [['four admitted', W.flags.ok === 4], ['two denied', W.flags.no === 2], ['two plates read', W.flags.plate === 2]],
  e14: W => { const F = W.flags, T = W.TR.counts; return [['sent equals trace', F.tx === T.tx], ['deliveries equal trace', F.rx === T.rx], ['first, cached, rejected equal trace', F.cold === T.cold && F.warm === T.warm && F.rej === T.rejected]]; },
};

(async () => {
  const browser = await chromium.launch();
  const url = 'file://' + path.join(HERE, 'exhibits.html');
  const lines = ['# Stills from the interaction lab', '',
    'Taken by `node docs/visual/lab/shots.js`. E1 to E13 are a browser re-implementation, not results of record.',
    'Layout and outcomes repeat with the seed. Timings on a still are from the machine that took it.', ''];
  let bad = 0;
  const page = await browser.newPage({ viewport: { width: 1100, height: 900 }, deviceScaleFactor: 2, colorScheme: 'light' });
  const errs = []; page.on('pageerror', e => errs.push(e.message)); page.on('console', m => m.type() === 'error' && errs.push(m.text()));
  await page.goto(url + '#e1,walk'); await page.evaluate(() => window.labReady);
  const ids = await page.evaluate(() => window.EXHIBITS.map(e => e.id));
  if (!noShots) { fs.mkdirSync(path.join(OUT, 'bench'), { recursive: true }); }
  for (const id of ids.filter(i => !only.length || only.includes(i))) {
    errs.length = 0;
    await page.evaluate(async i => { Stage.setDepth('walk'); await Stage.load(i); }, id);
    const meta = await page.evaluate(() => ({ name: Stage.ex.name, q: Stage.ex.q, steps: Stage.ex.script.map(s => ({ cap: s.cap, shot: s.shot || null })), rec: (Stage.ex.record || []).length, rows: document.querySelectorAll('#record tr').length - 1 }));
    lines.push(`## ${id.toUpperCase()} ${meta.name}`, '', `*${meta.q}*`, '', '| Still | Tour step | What it shows |', '|---|---|---|');
    for (let i = 0; i < meta.steps.length; i++) {
      await page.evaluate(() => Stage.tourNext());
      const st = meta.steps[i];
      if (st.shot && !noShots) {
        const file = `${id}_${i + 1}_${st.shot}.png`;
        await page.evaluate(([id, i]) => {
          let s = document.getElementById('shotStyle'); if (!s) { s = document.createElement('style'); s.id = 'shotStyle'; document.head.append(s); }
          s.textContent = '#stage .btnrow{display:none}#stage{padding:14px}';
          let f = document.getElementById('shotFoot'); if (!f) { f = document.createElement('p'); f.id = 'shotFoot'; f.style.cssText = 'font:11px ui-monospace,monospace;color:var(--muted);margin:10px 0 0'; document.getElementById('stage').append(f); }
          f.textContent = (id === 'e14' ? 'playback of a committed harness trace' : 'browser re-implementation, not a result of record') + ' · CVIN lab ' + id.toUpperCase() + ' · tour step ' + (i + 1) + ' · seed ' + Stage.knob.seed + ' · t = ' + Stage.W.t.toFixed(1) + ' s';
        }, [id, i]);
        await page.locator('#stage').screenshot({ path: path.join(OUT, file) });
        await page.evaluate(() => { document.getElementById('shotStyle').textContent = ''; document.getElementById('shotFoot').textContent = ''; });
        lines.push(`| \`${file}\` | ${i + 1} of ${meta.steps.length} | ${st.cap} |`);
      }
    }
    const res = await page.evaluate(fn => new Function('W', 'return (' + fn + ')(W)')(Stage.W), CHECKS[id].toString());
    if (id === 'e3') console.log('       sweep ' + JSON.stringify(await page.evaluate(() => Stage.ex.state.sweep)));
    const hero = await page.evaluate(() => document.getElementById('hero').textContent + ' | ' + document.getElementById('heroLabel').textContent);
    res.push(['record table complete', meta.rec === meta.rows], ['no page errors', errs.length === 0]);
    const failed = res.filter(r => !r[1]); bad += failed.length;
    console.log(`${id.padEnd(4)} ${failed.length ? 'FAIL' : 'ok  '} ${res.length - failed.length}/${res.length}  ${hero.slice(0, 110)}`);
    failed.forEach(f => console.log('       FAILED: ' + f[0]));
    errs.forEach(e => console.log('       error: ' + e.slice(0, 200)));
    if (!noShots) {
      await page.evaluate(() => Stage.setDepth('bench')); await page.waitForTimeout(150);
      const hh = await page.evaluate(() => document.documentElement.scrollHeight);
      await page.setViewportSize({ width: 1100, height: Math.min(hh, 6000) }); await page.evaluate(() => Stage.render()); await page.waitForTimeout(100);
      await page.screenshot({ path: path.join(OUT, 'bench', `${id}_bench.png`), scale: 'css' });
      await page.setViewportSize({ width: 1100, height: 900 });
      lines.push(`| \`bench/${id}_bench.png\` | end of tour | Whole page at bench depth: every view and the record table |`);
    }
    lines.push('', 'End of tour: ' + hero.replace(/\|/g, '·'), '', 'Checks: ' + res.map(r => (r[1] ? 'pass' : 'FAIL') + ' ' + r[0]).join('; ') + '.', '');
  }
  if (!noShots && !only.length) fs.writeFileSync(path.join(OUT, 'STILLS.md'), lines.join('\n'));
  if (!noShots) { // flat graphics: a 128-colour palette cuts the files by about four fifths
    const r = require('child_process').spawnSync('python3', ['-c', `
import glob, sys
from PIL import Image
for f in glob.glob(sys.argv[1] + '/**/*.png', recursive=True):
    im = Image.open(f)
    if im.mode != 'P': im.convert('RGB').quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(f, optimize=True)
`, OUT]);
    if (r.status !== 0) console.log('palette step skipped (needs Pillow)');
  }
  await browser.close();
  console.log(bad ? `\n${bad} check(s) failed` : '\nall checks passed');
  process.exit(bad ? 1 : 0);
})();
