const { chromium } = require('playwright'); const path = require('path');
const base = 'file://' + path.join(__dirname, 'bar4.html');
const V = ['N1','N2','N3','N4','T1','T2','T3','T4'];
const faces = [['anbu',1000,'ANBU','Lead Vocal – Smooth'],['mq5',1000,'MQ-5','Air Lift'],['cry',580,'CRY','Default'],['thudi',677,'THUDI','Kit Rhyno']];
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ deviceScaleFactor: 2, viewport: { width: 1100, height: 1000 } });
  const go = async (q) => { await p.goto(`${base}?${q}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150); };
  for (const v of V) {
    for (const [f,w,n,pr] of faces) {
      await go(`v=${v}&face=${f}&w=${w}&name=${encodeURIComponent(n)}&preset=${encodeURIComponent(pr)}`);
      await (await p.$('#wrap')).screenshot({ path: path.join(__dirname,'out',`r7_${v}_${f}.png`) });
    }
    // states on Anbu (transparent bars need a plate behind them)
    for (const st of ['default','edited','bypass']) {
      await go(`v=${v}&face=anbu&w=1000&name=ANBU&preset=${encodeURIComponent('Lead Vocal – Smooth')}&state=${st}`);
      await p.screenshot({ path: path.join(__dirname,'out',`r7_${v}_state_${st}.png`), clip: { x: 0, y: 0, width: 1000, height: v[0]==='T' ? 60 : 40 } });
    }
  }
  const p4 = await b.newPage({ deviceScaleFactor: 4, viewport: { width: 1100, height: 400 } });
  for (const v of V) {
    await p4.goto(`${base}?v=${v}&face=anbu&w=1000&name=ANBU&preset=${encodeURIComponent('Lead Vocal – Smooth')}`);
    await p4.evaluate(() => document.fonts.ready); await p4.waitForTimeout(150);
    await p4.screenshot({ path: path.join(__dirname,'out',`r7_${v}_closeup.png`), clip: { x: 0, y: 0, width: 470, height: v[0]==='T' ? 60 : 40 } });
  }
  await b.close();
})();
