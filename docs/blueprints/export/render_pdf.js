// Print each blueprint SVG to a single-page vector PDF of exactly its own size.
// Usage: node render_pdf.js jobs.json   (jobs: [{svg, pdf, width, height}], written by make_export.py)
// Playwright is looked up on NODE_PATH; in the cloud container that is /opt/node-tools/node_modules.
const fs = require('fs');
let chromium;
try { ({ chromium } = require('playwright')); } catch (e) { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); }

(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined });
  const page = await browser.newPage();
  for (const j of jobs) {
    const svg = fs.readFileSync(j.svg, 'utf8');
    await page.setContent(`<html><head><style>@page{margin:0}html,body{margin:0;background:#0b2a5b}svg{display:block}</style></head><body>${svg}</body></html>`);
    await page.pdf({ path: j.pdf, width: `${j.width}px`, height: `${j.height}px`, printBackground: true, pageRanges: '1' });
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
