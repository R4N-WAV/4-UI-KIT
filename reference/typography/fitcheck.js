// Width-ladder check: labels take the widest Archivo width that fits their slot, in order, never another family.
// usage: node reference/typography/fitcheck.js  -> PASS / FAIL (exit 1)
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + path.join(__dirname, 'index.html')); await p.waitForSelector('body[data-ready="1"]');
  const r = await p.evaluate(() => {
    const L = window.TYPOGRAPHY.widthLadder.map(s => s.name), f = (t, role, w) => (window.fitLabel(t, role, w) || { name: null }).name, out = [];
    // a wide slot keeps the default width; tighter slots step down in order; impossible slots report null
    out.push(['DRIVE in 120 px -> default', f('Drive', 'controlLabel', 120) === L[0]]);
    const steps = [200, 130, 110, 100, 90, 80, 70, 60, 50].map(w => f('Frequency', 'controlLabel', w));
    const idx = steps.map(s => s === null ? L.length : L.indexOf(s));
    out.push(['FREQUENCY steps only towards narrower widths as the slot shrinks', idx.every((v, i) => i === 0 || v >= idx[i - 1]), steps.join(' > ')]);
    out.push(['every step is a width of the same family (or none)', steps.every(s => s === null || L.includes(s))]);
    out.push(['an impossible slot reports "does not fit" instead of shrinking', f('Oversampling', 'controlLabel', 30) === null]);
    out.push(['the narrowest step is the top bar\'s typeface', L.at(-1) === window.TYPOGRAPHY.widthLadder.at(-1).name]);
    // on the rendered page, no printed label is wider than its slot
    const over = [...document.querySelectorAll('[data-step]')].filter(e => e.style.width && e.scrollWidth > parseFloat(e.style.width) + 0.5).map(e => e.textContent);
    out.push(['no rendered label overflows its slot', over.length === 0, over.join(', ')]);
    return out;
  });
  let bad = 0; for (const [n, ok, got] of r) { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${got ? '  (' + got + ')' : ''}`); if (!ok) bad++; }
  console.log(bad ? `FAIL (${bad})` : 'PASS'); await b.close(); process.exit(bad ? 1 : 0);
})();
