/* Record a route in show mode on autoplay, as a backup for a live demonstration.
   node docs/visual/lab/show_record.js [route] [pace]   ->  docs/visual/lab/show/<route>.webm and a poster frame */
const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
(async () => {
  const route = process.argv[2] || 'committee', pace = +(process.argv[3] || 0.8), out = path.join(__dirname, 'show');
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(), size = { width: 1280, height: 720 };
  const ctx = await b.newContext({ viewport: size, recordVideo: { dir: out, size } }), p = await ctx.newPage();
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + path.join(__dirname, 'exhibits.html') + '#route-' + route); await p.evaluate(() => window.labReady);
  await p.evaluate(async v => { Demo.pace = v; await Demo.setShow(true); }, pace);
  await p.waitForTimeout(3500);
  const t = Date.now(); await p.evaluate(() => Demo.autoplay(true));
  const n = await p.evaluate(() => [Demo.at, Demo.route.stops.length]);
  await p.screenshot({ path: path.join(out, route + '_closing.png') });
  await p.waitForTimeout(2500);
  const v = p.video(); await ctx.close(); const f = path.join(out, route + '.webm'); fs.renameSync(await v.path(), f); await b.close();
  console.log(route, 'stops', n[1], 'ended at', n[0], Math.round((Date.now() - t) / 1000) + ' s', (fs.statSync(f).size / 1e6).toFixed(1) + ' MB', errs.length ? errs : 'no errors');
  process.exit(errs.length || n[0] !== n[1] ? 1 : 0);
})();
