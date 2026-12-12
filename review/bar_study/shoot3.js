const { chromium } = require('playwright'); const path = require('path');
const base = 'file://' + path.join(__dirname, 'bar3.html');
const faces = [['anbu',1000,'ANBU','Lead Vocal – Smooth'],['mq5',1000,'MQ-5','Air Lift'],['cry',580,'CRY','Default']];
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ deviceScaleFactor: 2, viewport: { width: 1100, height: 900 } });
  for (const v of '12345678') {
    for (const [f,w,n,pr] of faces) {
      await p.goto(`${base}?v=${v}&face=${f}&w=${w}&name=${encodeURIComponent(n)}&preset=${encodeURIComponent(pr)}`);
      await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(120);
      await (await p.$('#wrap')).screenshot({ path: path.join(__dirname,'out',`r6_${v}_${f}.png`) });
    }
    for (const st of ['default','edited','bypass']) {
      await p.goto(`${base}?v=${v}&w=1000&name=ANBU&preset=${encodeURIComponent('Lead Vocal – Smooth')}&state=${st}`);
      await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(120);
      await (await p.$('#bar')).screenshot({ path: path.join(__dirname,'out',`r6_${v}_state_${st}.png`) });
    }
  }
  // close-up at 4x: left third of the bar
  const p4 = await b.newPage({ deviceScaleFactor: 4, viewport: { width: 1100, height: 300 } });
  for (const v of '12345678') {
    await p4.goto(`${base}?v=${v}&w=1000&name=ANBU&preset=${encodeURIComponent('Lead Vocal – Smooth')}`);
    await p4.evaluate(() => document.fonts.ready); await p4.waitForTimeout(120);
    await p4.screenshot({ path: path.join(__dirname,'out',`r6_${v}_closeup.png`), clip: { x: 0, y: 0, width: 470, height: 40 } });
  }
  await b.close();
})();
