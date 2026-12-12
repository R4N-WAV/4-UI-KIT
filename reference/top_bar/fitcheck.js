// Fit check: every product name, both ink modes, narrowest and breakpoint widths. Fails (exit 1) if the last key overflows.
const { chromium } = require('playwright'); const path = require('path');
const base = 'file://' + path.join(__dirname, 'index.html');
const names = ['ANBU','ATELIER','CRY','IH1','ISAI','KURAL','MQ-5','NEETHI','THUDI','X'];
(async () => { const b = await chromium.launch(); const p = await b.newPage(); let bad = 0;
  for (const w of [580, 677, 939, 940, 1000, 1600]) for (const n of names) for (const ink of ['light','dark']) {
    await p.goto(`${base}?w=${w}&name=${n}&ink=${ink}&preset=${encodeURIComponent('A Very Long Preset Name For Testing Overflow')}&edited=1`);
    await p.waitForSelector('body[data-ready="1"]'); const f = await p.$eval('body', e => e.dataset.fits);
    if (f !== '1') { bad++; console.log('OVERFLOW', w, n, ink); } }
  console.log(bad ? `${bad} overflow(s)` : 'all fit: 6 widths x 10 names x 2 inks'); await b.close(); process.exit(bad ? 1 : 0); })();
