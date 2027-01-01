/* One printed handout per demonstration route, for the people watching.
   node docs/visual/lab/make_handout.js   ->  docs/visual/lab/show/handout_<route>.pdf
   Reads routes.js, record.js and stills/ (so run build_lab_data.py and shots.js first). */
const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
const here = __dirname, out = path.join(here, 'show'), win = {};
for (const f of ['routes.js', 'record.js']) new Function('window', fs.readFileSync(path.join(here, f), 'utf8'))(win);
const REC = win.LAB_RECORD, esc = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
const md = fs.readFileSync(path.join(here, 'stills', 'STILLS.md'), 'utf8'), EX = {};
for (const m of md.matchAll(/^## ([ER]\d+) (.+)\n\n\*(.+)\*/gm)) EX[m[1].toLowerCase()] = { name: m[2], q: m[3] };
const stills = fs.readdirSync(path.join(here, 'stills')).filter(f => f.endsWith('.png')).sort();
const still = ex => stills.filter(f => f.startsWith(ex + '_')).pop();
const css = `@page{size:A4;margin:14mm 14mm 16mm}*{box-sizing:border-box}
body{font:10pt/1.4 Inter,Helvetica,Arial,sans-serif;color:#0b0b0b;margin:0}
.k{font:700 7.5pt ui-monospace,Menlo,Consolas,monospace;text-transform:uppercase;letter-spacing:.14em;color:#55544f}
h1{font:700 19pt/1.15 ui-monospace,Menlo,Consolas,monospace;margin:2mm 0 3mm}h1 span{background:#0b0b0b;color:#fcfcfb;padding:0 .25em}
.open{font-size:12pt;border-left:3px solid #e23600;padding-left:4mm;margin:0 0 5mm;max-width:150mm}
.stop{break-inside:avoid;border-top:1.2px solid #0b0b0b;padding:3mm 0 4mm;display:grid;grid-template-columns:78mm 1fr;gap:5mm}
.stop img{width:78mm;border:.6px solid #cfcdc6;display:block}
h2{font:700 11.5pt/1.25 ui-monospace,Menlo,Consolas,monospace;margin:.5mm 0 1.5mm}
p{margin:0 0 1.5mm}table{border-collapse:collapse;width:100%;font-size:8.5pt;margin-top:1mm}
td{border-top:.6px solid #cfcdc6;padding:1mm 2mm 1mm 0;vertical-align:top}td.v{font:700 8.5pt ui-monospace,Menlo,Consolas,monospace;white-space:nowrap}td.r{color:#55544f;white-space:nowrap}
.qa{font-size:9pt;color:#333}.kind{color:#e23600}
.close{break-inside:avoid;border-top:1.2px solid #0b0b0b;padding-top:3mm;margin-top:1mm}.close b{font-family:ui-monospace,Menlo,Consolas,monospace}
.fine{font-size:8pt;color:#55544f;margin-top:3mm}`;
function page(r) {
  const stops = r.stops.map((s, i) => {
    const e = EX[s.ex] || { q: '' }, real = s.ex[0] === 'r', img = still(s.ex);
    const rows = s.cite.map(k => `<tr><td class="v">${esc(REC[k].value)}</td><td>${esc(REC[k].claim)}</td><td class="r">${esc(REC[k].row)}</td></tr>`).join('');
    return `<section class="stop"><div>${img ? `<img src="file://${path.join(here, 'stills', img)}">` : ''}</div><div>
<div class="k">${i + 1} · ${s.ex.toUpperCase()} · <span class="${real || s.ex === 'e14' ? 'kind' : ''}">${s.ex === 'e14' ? 'harness trace' : real ? 'one recorded SUMO run' : 'browser re-implementation'}</span></div>
<h2>${esc(e.q)}</h2><p>${esc(s.say)}</p>${rows ? `<div class="k" style="margin-top:2mm">Measured in the thesis</div><table>${rows}</table>` : ''}
<p class="qa" style="margin-top:2mm"><b>${esc(s.ask)}</b> ${esc(s.answer)}</p></div></section>`;
  }).join('');
  return `<!DOCTYPE html><meta charset="utf-8"><style>${css}</style>
<div class="k">CVIN · vehicle identity · demonstration handout</div><h1><span>Lab</span> ${esc(r.name)}</h1>
<p class="open">${esc(r.open)}</p>${stops}
<div class="close"><div class="k">To take away</div><p style="font-size:11pt;margin-top:1mm">${esc(r.close)}</p>
<p class="fine">How to read this sheet. The pictures are stills from the demonstration. Browser exhibits (E) re-implement the verification path with real signatures and simplified credentials; their timings belong to the browser. Recorded runs (R) replay one SUMO run each, with no radio model, and quote no timing. Only the tables headed "Measured in the thesis" are results of record; each row number refers to the thesis test register. Source: docs/visual/lab in the project repository.</p></div>`;
}
(async () => {
  fs.mkdirSync(out, { recursive: true }); const b = await chromium.launch(), p = await b.newPage(); let bad = 0;
  for (const r of win.LAB_ROUTES) {
    const miss = r.stops.filter(s => !still(s.ex) || !EX[s.ex]).map(s => s.ex); bad += miss.length;
    const html = path.join(out, '.handout.html'); fs.writeFileSync(html, page(r));
    await p.goto('file://' + html); const f = path.join(out, `handout_${r.id}.pdf`);
    await p.pdf({ path: f, format: 'A4', printBackground: true }); fs.unlinkSync(html);
    console.log(`handout_${r.id}.pdf`, (fs.statSync(f).size / 1e3).toFixed(0) + ' KB', miss.length ? 'MISSING ' + miss : 'ok');
  }
  await b.close(); process.exit(bad ? 1 : 0);
})();
