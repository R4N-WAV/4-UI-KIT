// Render the reference preset menu for review. Output: reference/preset_menu/out/ref_*.png (not committed).
// Product faces are private captures (review/bar_study/faces_ext); without them a flat plate is used.
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const bar = 'file://' + path.join(__dirname, '..', 'top_bar', 'index.html');
const out = path.join(__dirname, 'out'); fs.mkdirSync(out, { recursive: true });
const FX = '../../review/bar_study/faces_ext/';
const CASES = [
  ['anbu_arrow', 'w=1000&name=ANBU&face=' + FX + 'anbu.png&plateBase=%237a1c1c&preset=Lead%20Vocal%20-%20Upfront', { loaded: 'Lead Vocal - Upfront' }],
  ['anbu_unsaved', 'w=1000&name=ANBU&face=' + FX + 'anbu.png&plateBase=%237a1c1c&preset=Lead%20Vocal%20-%20Gentle', { unsaved: true, loaded: 'Lead Vocal - Gentle', selection: '__unsaved' }],
  ['anbu_search', 'w=1000&name=ANBU&face=' + FX + 'anbu.png&plateBase=%237a1c1c&preset=Lead%20Vocal%20-%20Smooth', { search: 'bus', selection: 'Mix Bus - Warm' }],
  ['cry_small', 'w=580&name=CRY&face=' + FX + 'cry.png&plateBase=%233d55c9&preset=Lead%20Vocal%20-%20Smooth', { edited: true, selection: 'Lead Vocal - Upfront' }],
  ['thudi', 'w=677&name=THUDI&face=' + FX + 'thudi.png&plateBase=%231e1e1e&preset=Kit%20Rhyno', { category: 'Drums', loaded: 'Kick - Punch' }],
  ['light_plugin', 'w=1000&h=600&ink=dark&name=KURAL&plate=%23e8edf1&plateBase=%23e8edf1&preset=Lead%20Vocal%20-%20Silk', { loaded: 'Lead Vocal - Silk', selection: 'Lead Vocal - Upfront' }],
  ['large_1600', 'w=1600&h=1000&name=X&plate=%23202020&plateBase=%23202020&preset=Lead%20Vocal%20-%20Smooth', { edited: true }],
];
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: 2, viewport: { width: 1700, height: 1100 } });
  for (const [name, qs, o] of CASES) {
    await p.goto(`${bar}?${qs}${o.edited ? '&edited=1' : ''}`); await p.waitForSelector('body[data-ready="1"]');
    await p.addScriptTag({ path: path.join(__dirname, '..', '..', 'generated', 'preset_menu_tokens.js') });
    await p.addScriptTag({ path: path.join(__dirname, 'menu.js') });
    await p.evaluate(o => window.drawPresetMenu(o), o); await p.waitForTimeout(80);
    await (await p.$('#wrap')).screenshot({ path: path.join(out, `ref_${name}.png`) });
  }
  await b.close();
})();
