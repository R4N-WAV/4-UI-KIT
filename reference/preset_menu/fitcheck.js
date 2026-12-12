// Fit check for the preset menu: the sheet stays inside the window under the (possibly wrapped) bar, header, tabs and
// footer fit, and at least minVisibleRows rows show. Wide windows at fixed sizes; for narrow widths (below 580) it finds
// the smallest window height that works, since the wrapped bar, tabs and actions need height. Both ink modes; in the
// narrow layout both levels (presets, categories). Nothing is ever hidden. Exit 1 on any failure.
const { chromium } = require('playwright'); const path = require('path');
const bar = 'file://' + path.join(__dirname, '..', 'top_bar', 'index.html');
const WIDE = [[1600, 1000], [1000, 736], [939, 520], [800, 300], [760, 340], [677, 911], [580, 400], [580, 290]];
const NARROW = [579, 460, 380, 300, 240, 200, 170, 160, 120];
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1700, height: 1400 } }); let bad = 0;
  const check = async (w, h, ink, level) => {
    await p.goto(`${bar}?w=${w}&h=${h}&ink=${ink}&name=ATELIER&preset=x`);
    await p.waitForSelector('body[data-ready="1"]');
    await p.addScriptTag({ path: path.join(__dirname, '..', '..', 'generated', 'preset_menu_tokens.js') });
    await p.addScriptTag({ path: path.join(__dirname, 'menu.js') });
    const r = await p.evaluate(l => window.drawPresetMenu({ search: '', level: l }), level);
    return { ok: r.inside && r.header && r.footer && r.rows, r };
  };
  for (const [w, h] of WIDE) for (const ink of ['light', 'dark']) {
    const { ok, r } = await check(w, h, ink, 'presets');
    if (!ok) { bad++; console.log('FAIL', w, 'x', h, ink, JSON.stringify(r)); }
  }
  console.log(`wide: ${WIDE.length} windows x 2 inks`);
  for (const w of NARROW) {
    let found = null, info = null;
    for (let h = 160; h <= 1200 && !found; h += 10) {
      let all = true;
      for (const ink of ['light', 'dark']) for (const level of ['presets', 'categories']) {
        const { ok, r } = await check(w, h, ink, level); if (!ok) all = false; if (ink === 'light' && level === 'presets') info = r;
      }
      if (all) found = h;
    }
    if (!found) { bad++; console.log('FAIL', w, 'no height up to 1200 works'); continue; }
    console.log(`${w} wide: needs ${found} px of height${info.scale < 1 ? ` (scaled x${info.scale.toFixed(2)})` : ''}; tabs on ${info.tabRows} row(s), actions on ${info.footRows}`);
  }
  console.log(bad ? `${bad} failure(s)` : 'all fit');
  await b.close(); process.exit(bad ? 1 : 0);
})();
