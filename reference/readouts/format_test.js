// Formatting test: every unit, edge cases, and the inconsistencies found in today's plugins.
// usage: node reference/readouts/format_test.js  -> PASS / FAIL (exit 1)
const { format } = require('./format.js');
const S = ' ', M = '−';
const cases = [
  // dB
  [0, 'dB', { bipolar: true }, `0.0${S}dB`], [-3, 'dB', { bipolar: true }, `${M}3.0${S}dB`], [2.54, 'dB', { bipolar: true }, `+2.5${S}dB`],
  [-0.04, 'dB', { bipolar: true }, `0.0${S}dB`], [-12.4, 'dB', {}, `${M}12.4${S}dB`], [6, 'dB', {}, `6.0${S}dB`], [-150, 'dB', {}, `${M}∞${S}dB`],
  // Hz (MQ-5 wrote "70.00 Hz", Thudi "99.0Hz", X "160 HZ")
  [70, 'Hz', {}, `70.0${S}Hz`], [99, 'Hz', {}, `99.0${S}Hz`], [160, 'Hz', {}, `160${S}Hz`], [999.7, 'Hz', {}, `1.00${S}kHz`],
  [1966, 'Hz', {}, `1.97${S}kHz`], [12400, 'Hz', {}, `12.4${S}kHz`], [20000, 'Hz', {}, `20.0${S}kHz`],
  // ms / s
  [2.5, 'ms', {}, `2.50${S}ms`], [22, 'ms', {}, `22.0${S}ms`], [180, 'ms', {}, `180${S}ms`], [1250, 'ms', {}, `1.25${S}s`], [12000, 'ms', {}, `12.0${S}s`],
  // %  (IH1 wrote "0.00%" and "50.0%")
  [0, '%', {}, `0${S}%`], [50, '%', {}, `50${S}%`], [100, '%', {}, `100${S}%`], [-25, '%', { bipolar: true }, `${M}25${S}%`], [40, '%', { bipolar: true }, `+40${S}%`],
  // pitch
  [7, 'st', {}, `+7.00${S}st`], [-3.27, 'st', {}, `${M}3.27${S}st`], [0, 'st', {}, `0.00${S}st`], [16, 'st', {}, `+16.00${S}st`], [-12, 'ct', {}, `${M}12${S}ct`],
  // others
  [4, 'ratio', {}, `4.0${S}:${S}1`], [Infinity, 'ratio', {}, `∞${S}:${S}1`], [0.7, 'Q', {}, '0.70'], [-3.5, 'dB/oct', { bipolar: true }, `${M}3.5${S}dB/oct`],
  [12, 'bit', {}, `12.0${S}bit`], [120, 'BPM', {}, `120.0${S}BPM`], [-35, 'pan', {}, `L${S}35`], [0, 'pan', {}, 'C'], [35, 'pan', {}, `R${S}35`],
  [69, 'note', {}, 'A4'], [70, 'note', {}, 'A#4'], [21, 'note', {}, 'A0'], ['1/8 T', 'sync', {}, '1/8 T'], [0, 'dB', { off: true }, 'OFF'],
];
let fails = 0;
for (const [v, u, o, want] of cases) {
  const got = format(v, u, o); const ok = got === want; if (!ok) fails++;
  const show = s => s.replace(/ /g, '·').replace(/−/g, '−');
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${String(v).padStart(7)} ${u.padEnd(7)} -> ${show(got)}${ok ? '' : '   (want ' + show(want) + ')'}`);
}
// longest strings fit the readout width
const R = require('../../tokens/readouts.tokens.json');
const longest = Math.max(...cases.map(([v, u, o]) => format(v, u, o).length));
if (longest > R.style.maxChars) { fails++; console.log(`FAIL longest value is ${longest} chars > maxChars ${R.style.maxChars}`); }
else console.log(`ok   longest value ${longest} chars <= maxChars ${R.style.maxChars}`);
console.log(fails ? `FAIL (${fails})` : `PASS (${cases.length + 1} checks)`); process.exit(fails ? 1 : 0);
