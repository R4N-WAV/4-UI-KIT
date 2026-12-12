// Render every bar variant over every face at deviceScaleFactor 2.
const { chromium } = require('playwright');
const path = require('path');
const base = 'file://' + path.join(__dirname, 'bar.html');
const faces = [
  ['anbu', 1000, 'ANBU', 'Lead Vocal – Smooth'],
  ['mq5', 1000, 'MQ-5', 'Air Lift'],
  ['thudi', 677, 'THUDI', 'Kit Rhyno'],
  ['cry', 580, 'CRY', 'Default'],
];
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ deviceScaleFactor: 2, viewport: { width: 1100, height: 1000 } });
  for (const v of ['1', '2', '3']) {
    for (const [f, w, name, preset] of faces) {
      await p.goto(`${base}?v=${v}&face=${f}&w=${w}&name=${encodeURIComponent(name)}&preset=${encodeURIComponent(preset)}`);
      await p.waitForTimeout(150);
      await (await p.$('#wrap')).screenshot({ path: path.join(__dirname, 'out', `v${v}_${f}.png`) });
    }
    for (const st of ['default', 'edited', 'bypass']) {
      await p.goto(`${base}?v=${v}&face=none&w=1000&name=ANBU&preset=${encodeURIComponent('Lead Vocal – Smooth')}&state=${st}`);
      await p.waitForTimeout(150);
      await (await p.$('#bar')).screenshot({ path: path.join(__dirname, 'out', `v${v}_state_${st}.png`) });
    }
  }
  await b.close();
})();
