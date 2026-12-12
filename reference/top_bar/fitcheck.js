// Fit check: every product name, both ink modes, from 1600 px down to the 460 px minimum (and one width below it, scaled).
// Fails (exit 1) if an item is missing or leaves the padding, items overlap on a row, the preset text overflows, or the bar
// needs more than maxRows (2) rows.
const { chromium } = require('playwright'); const path = require('path');
const base = 'file://' + path.join(__dirname, 'index.html');
const window_maxRows = 2;
const window_ids = ['mark','name','prev','next','preset','save','revert','a','b','copy','paste','settings','menu','bypass'];
const names = ['ANBU','ATELIER','CRY','IH1','ISAI','KURAL','MQ-5','NEETHI','THUDI','X'];
const widths = [1600, 1000, 940, 939, 842, 841, 800, 677, 580, 500, 460, 400];
(async () => { const b = await chromium.launch(); const p = await b.newPage(); let bad = 0; const steps = {};
  for (const w of widths) for (const n of names) for (const ink of ['light','dark']) {
    await p.goto(`${base}?w=${w}&name=${n}&ink=${ink}&preset=${encodeURIComponent('A Very Long Preset Name For Testing Overflow')}&edited=1&on=a,bypass`);
    await p.waitForSelector('body[data-ready="1"]'); const d = await p.$eval('body', e => ({ ...e.dataset }));
    const k = `${d.rows} row${d.rows > 1 ? 's' : ''}${+d.scale < 1 ? ' x' + (+d.scale).toFixed(2) : ''}`;
    (steps[w] = steps[w] || new Set()).add(k);
    const items = await p.$$eval('#bar [data-id]', es => es.map(e => e.dataset.id));
    const need = window_ids;
    if (need.some(id => !items.includes(id))) { bad++; console.log('MISSING ITEM', w, n, ink); }
    if (d.fits !== '1') { bad++; console.log('OVERFLOW', w, n, ink, k); }
    if (+d.rows > window_maxRows) { bad++; console.log('TOO MANY ROWS', w, n, ink, k); } }
  console.log(widths.map(w => `${w}: ${[...steps[w]].join(' / ')}`).join('\n'));
  console.log(bad ? `${bad} overflow(s)` : `all fit: ${widths.length} widths x 10 names x 2 inks`); await b.close(); process.exit(bad ? 1 : 0); })();
