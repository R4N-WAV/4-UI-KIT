// Render the reference bar for review: products, states, scales, widths. Output: reference/top_bar/out/ (not committed).
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const base = 'file://' + path.join(__dirname, 'index.html');
const out = path.join(__dirname, 'out'); fs.mkdirSync(out, { recursive: true });
const FX = '../../review/bar_study/faces_ext/';  // private, owner's captures extended upward (study only)
const products = [
  ['cry', 580, 'CRY', 'Default', '#3d55c9'], ['anbu', 1000, 'ANBU', 'Lead Vocal – Smooth', '#7a1c1c'],
  ['mq5', 1000, 'MQ-5', 'Air Lift', '#151515'], ['thudi', 677, 'THUDI', 'Kit Rhyno', '#1e1e1e']];
const shot = async (p, q, file, clipH) => {
  await p.goto(`${base}?${q}`); await p.waitForSelector('body[data-ready="1"]');
  const el = await p.$('#wrap'); const b = await el.boundingBox();
  await p.screenshot({ path: path.join(out, file), clip: { x: 0, y: 0, width: b.width, height: clipH || b.height } });
};
(async () => {
  const br = await chromium.launch();
  const p2 = await br.newPage({ deviceScaleFactor: 2, viewport: { width: 1100, height: 1000 } });
  for (const [f, w, n, pr, pb] of products)
    await shot(p2, `w=${w}&name=${encodeURIComponent(n)}&preset=${encodeURIComponent(pr)}&face=${FX}${f}.png&plateBase=${encodeURIComponent(pb)}`, `product_${f}.png`, 150);
  const S = [['default', ''], ['hover-save', '&hover=save'], ['pressed-next', '&pressed=next'], ['focus-b', '&focus=b'],
             ['edited-b-on', '&edited=1&on=b'], ['bypassed', '&on=a,bypass'], ['copy-disabled', '&disabled=copy,paste']];
  for (const [s, extra] of S)
    await shot(p2, `w=1000&name=ANBU&preset=${encodeURIComponent('Lead Vocal – Smooth')}&plate=%237a1c1c&plateBase=%237a1c1c&h=40${extra}`, `state_${s}.png`);
  // light plates: dark ink mode (plate colours sampled from Kural and Atelier captures)
  for (const [n, col] of [['kural', '#e8edf1'], ['atelier', '#ece6d8']])
    for (const [s, extra] of [['default', ''], ['edited-b-on', '&edited=1&on=b'], ['bypassed', '&on=a,bypass'], ['focus-b', '&focus=b']])
      await shot(p2, `ink=dark&w=1000&name=${n.toUpperCase()}&preset=Default&plate=${encodeURIComponent(col)}&plateBase=${encodeURIComponent(col)}&h=40${extra}`, `dark_${n}_${s}.png`);
  await shot(p2, `ink=dark&w=580&name=KURAL&preset=Default&plate=%23e8edf1&plateBase=%23e8edf1&h=40`, `dark_kural_compact.png`);
  for (const sc of [1, 1.25, 1.5, 2]) {
    const p = await br.newPage({ deviceScaleFactor: sc, viewport: { width: 1100, height: 400 } });
    await shot(p, `w=1000&name=MQ-5&preset=Air%20Lift&plate=%23151515&plateBase=%23151515&h=40`, `scale_${sc * 100}.png`);
    await p.close();
  }
  await br.close();
})();
