// Fit check for the preset menu: the sheet stays inside the window under the bar (one or two rows), header and footer
// fit, at least minVisibleRows rows show, and nothing is clipped (fixed labels fit, no partly visible row). Windows from the 460 x 260 minimum (two-row bar) and 842 x 240 (one-row bar)
// up to 1600 x 1000, both ink modes; plus one window below the minimum, where everything is scaled (safety net).
const { chromium } = require('playwright'); const path = require('path');
const bar = 'file://' + path.join(__dirname, '..', 'top_bar', 'index.html');
const WINDOWS = [[1600, 1000], [1000, 736], [939, 520], [842, 240], [841, 260], [760, 300], [677, 911], [580, 260], [500, 300], [460, 260], [400, 240]];
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1700, height: 1100 } }); let bad = 0;
  for (const [w, h] of WINDOWS) for (const ink of ['light', 'dark']) {
    await p.goto(`${bar}?w=${w}&h=${h}&ink=${ink}&name=ATELIER&preset=x`);
    await p.waitForSelector('body[data-ready="1"]');
    await p.addScriptTag({ path: path.join(__dirname, '..', '..', 'generated', 'preset_menu_tokens.js') });
    await p.addScriptTag({ path: path.join(__dirname, 'menu.js') });
    const r = await p.evaluate(() => window.drawPresetMenu({ search: '' }));
    const rows = await p.$eval('body', e => e.dataset.rows);
    const ok = r.inside && r.header && r.footer && r.rows && !r.clipped.length;
    if (!ok) { bad++; console.log('FAIL', w, 'x', h, ink, JSON.stringify(r)); }
    else if (ink === 'light') console.log(`${w} x ${h}: ${rows}-row bar, ${r.visRows} preset rows${r.scale < 1 ? `, scaled x${r.scale.toFixed(2)}` : ''}`);
  }
  console.log(bad ? `${bad} failure(s)` : `all fit: ${WINDOWS.length} windows x 2 inks`); await b.close(); process.exit(bad ? 1 : 0);
})();
