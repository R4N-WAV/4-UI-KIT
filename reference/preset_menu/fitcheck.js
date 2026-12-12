// Fit check for the preset menu: the sheet stays inside the window, header and footer fit, enough rows show.
// Windows: the smallest supported (580 x 240) up to a large one, both ink modes. Exit 1 on any failure.
const { chromium } = require('playwright'); const path = require('path');
const bar = 'file://' + path.join(__dirname, '..', 'top_bar', 'index.html');
const WINDOWS = [[580, 240], [580, 400], [677, 911], [760, 300], [939, 520], [1000, 736], [1600, 1000]];
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1700, height: 1100 } }); let bad = 0;
  for (const [w, h] of WINDOWS) for (const ink of ['light', 'dark']) {
    await p.goto(`${bar}?w=${w}&h=${h}&ink=${ink}&name=ATELIER&preset=x`);
    await p.waitForSelector('body[data-ready="1"]');
    await p.addScriptTag({ path: path.join(__dirname, '..', '..', 'generated', 'preset_menu_tokens.js') });
    await p.addScriptTag({ path: path.join(__dirname, 'menu.js') });
    const r = await p.evaluate(() => window.drawPresetMenu({ search: '' }));
    const ok = r.inside && r.header && r.footer && r.rows;
    if (!ok) { bad++; console.log('FAIL', w, 'x', h, ink, JSON.stringify(r)); }
  }
  console.log(bad ? `${bad} failure(s)` : `all fit: ${WINDOWS.length} windows x 2 inks`); await b.close(); process.exit(bad ? 1 : 0);
})();
