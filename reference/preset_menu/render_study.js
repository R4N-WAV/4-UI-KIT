// Render the preset-menu study over plugin faces. Output: reference/preset_menu/out/ (not committed).
// Faces are private captures (review/bar_study/faces_ext); without them the bar renders on a flat plate.
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const bar = 'file://' + path.join(__dirname, '..', 'top_bar', 'index.html');
const out = path.join(__dirname, 'out'); fs.mkdirSync(out, { recursive: true });
const FX = '../../review/bar_study/faces_ext/';
const cases = [
  ['anbu', 1000, 'ANBU', '#7a1c1c'], ['cry', 580, 'CRY', '#3d55c9']];
const states = [['open', { hoverCat: 'Vocals', hoverRow: 'Lead Vocal - Upfront' }], ['search', { search: 'bus' }], ['detached', { hoverCat: 'Vocals', hoverRow: 'Lead Vocal - Upfront', detached: true }]];
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ deviceScaleFactor: 2, viewport: { width: 1300, height: 1000 } });
  for (const kind of (process.env.KINDS || 'M1,M2,M3').split(',')) for (const [f, w, n, pb] of cases) for (const [s, o] of states) {
    await p.goto(`${bar}?w=${w}&name=${n}&preset=${encodeURIComponent('Lead Vocal - Smooth')}&edited=1&face=${FX}${f}.png&plateBase=${encodeURIComponent(pb)}`);
    await p.waitForSelector('body[data-ready="1"]');
    await p.addScriptTag({ path: path.join(__dirname, 'menu_study.js') });
    await p.evaluate(([k, o]) => window.drawMenu(k, o), [kind, o]);
    await p.waitForTimeout(100);
    // the plugin window edge, so menus that extend beyond it are visible as such
    const win = await p.$eval('#wrap', e => { const r = e.getBoundingClientRect(); return { w: r.width, h: r.height }; });
    await p.evaluate(({ w, h }) => { const d = document.createElement('div'); d.style.cssText = `position:absolute;left:0;top:0;width:${w}px;height:${h}px;outline:2px dashed rgba(255,210,120,.8);pointer-events:none;z-index:20`; document.getElementById('wrap').appendChild(d); document.body.style.paddingRight = '300px'; document.body.style.paddingBottom = '360px'; }, win);
    const full = await p.$eval('body', e => ({ w: e.scrollWidth, h: e.scrollHeight }));
    await p.screenshot({ path: path.join(out, `${kind}_${f}_${s}.png`), clip: { x: 0, y: 0, width: Math.min(full.w, win.w + 300), height: Math.min(full.h, win.h + 360) } });
  }
  await b.close();
})();
