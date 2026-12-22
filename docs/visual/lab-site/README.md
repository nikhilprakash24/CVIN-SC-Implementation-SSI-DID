# CVIN interaction lab, site source

The public, interactive page of the project. Open `index.html` through any
static server (`python3 -m http.server` in this directory).

| File | Contents |
|---|---|
| `index.html`, `style.css` | markup, guide, and seven looks |
| `app.js` | views, looks, experiments, signature bench, wider results |
| `road.js`, `rec.js` | the six CAV scenarios and their recorded results |
| `engine.js`, `exhibits.js`, `stage.js`, `record.js`, `trace.js` | exhibits E1 to E14, loaded on first visit |
| `work.js`, `img/` | gas, security, parity, register and figures; `work.js` is written by `build_work_data.py` from committed results |
| `hub.js` | not committed: its data comes from a private repository. Without it the page hides the Transactions view |
| `check_site.js` | data, contrast, layout, experiment and exhibit checks |

Browser timings are never results of record. Recorded numbers carry their row in
`docs/MEASUREMENT_CONDITIONS.md`.

```bash
python3 docs/visual/lab-site/build_work_data.py
node docs/visual/lab-site/check_site.js
```
