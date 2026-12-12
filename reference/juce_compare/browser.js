// Renders reference/juce_compare/cases.json with the browser reference and records every item's box.
// usage: node reference/juce_compare/browser.js   -> out/<id>_browser.png, out/browser_boxes.json
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const cfg = JSON.parse(fs.readFileSync(path.join(__dirname, 'cases.json')));
const bar = 'file://' + path.join(__dirname, '..', 'top_bar', 'index.html');
const out = path.join(__dirname, 'out'); fs.mkdirSync(out, { recursive: true });
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: cfg.scale, viewport: { width: 1700, height: 1100 } });
  const res = {};
  for (const c of cfg.cases) {
    const q = new URLSearchParams({ w: c.w, name: c.name, preset: c.preset, plateBase: c.plateBase || '#202020' });
    if (c.h) q.set('h', c.h); if (c.ink) q.set('ink', c.ink); if (c.plate) q.set('plate', c.plate); if (c.edited) q.set('edited', '1');
    if (c.on) q.set('on', c.on.join(',')); if (c.disabled) q.set('disabled', c.disabled.join(',') || 'none');
    for (const k of ['hover', 'pressed', 'focus']) if (c[k]) q.set(k, c[k]);
    await p.goto(`${bar}?${q}`); await p.waitForSelector('body[data-ready="1"]');
    const r = await p.evaluate(() => {
      const W = document.getElementById('wrap').getBoundingClientRect();
      const box = (e, o) => { const r = e.getBoundingClientRect(); return [r.left - o.left, r.top - o.top, r.width, r.height]; };
      const items = [...document.querySelectorAll('#bar [data-id]')].map(k => ({ id: k.dataset.id, box: box(k, W) }));
      return { items, fits: document.body.dataset.fits === '1', rows: +document.body.dataset.rows };
    });
    if (c.menu) {
      await p.addScriptTag({ path: path.join(__dirname, '..', '..', 'generated', 'preset_menu_tokens.js') });
      await p.addScriptTag({ path: path.join(__dirname, '..', 'preset_menu', 'menu.js') });
      const m = await p.evaluate(o => {
        const fit = window.drawPresetMenu(o);
        const sheet = document.getElementById('presetSheet'), S = sheet.getBoundingClientRect();
        const box = e => { const r = e.getBoundingClientRect(); return [r.left - S.left, r.top - S.top, r.width, r.height]; };
        const parts = [...sheet.querySelectorAll('[data-kind]')].filter(e => e.dataset.kind !== 'unsaved');
        return { boxes: [{ kind: 'sheet', label: '', box: box(sheet) }, ...parts.map(e => ({ kind: e.dataset.kind, label: e.dataset.label, box: box(e) }))],
                 fit: fit.inside && fit.header && fit.footer && fit.rows, visRows: fit.visRows };
      }, c.menu);
      r.menu = m.boxes; r.menuFit = m.fit; r.visibleRows = m.visRows;
    }
    await (await p.$('#wrap')).screenshot({ path: path.join(out, `${c.id}_browser.png`) });
    res[c.id] = r;
  }
  fs.writeFileSync(path.join(out, 'browser_boxes.json'), JSON.stringify(res));
  console.log('browser: ' + cfg.cases.length + ' cases'); await b.close();
})();
