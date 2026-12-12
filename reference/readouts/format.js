// Reference value formatter for every 4 plugin (rules/READOUT_SPEC.md). Pure function, no DOM.
// Works in node (module.exports) and the browser (window.fmt4). Reads its rules from tokens/readouts.tokens.json.
(function (root) {
  let R;
  if (typeof module !== 'undefined' && module.exports) R = require('../../tokens/readouts.tokens.json');
  else R = root.READOUTS;
  const X = R.text, U = R.units, SEP = X.unitSeparator, MINUS = X.minus;

  const fixed = (v, d) => { const s = Math.abs(v).toFixed(d); return s; };
  // sign: bipolar values always signed except exactly 0 (after rounding); unipolar values only show minus
  function signed(v, d, bipolar) {
    const s = fixed(v, d), isZero = parseFloat(s) === 0;
    if (isZero) return s;
    if (v < 0) return MINUS + s;
    return bipolar ? X.plus + s : s;
  }
  const withUnit = (num, unit) => unit ? num + SEP + unit : num;
  function ranged(v, ranges, bipolar) {
    const a = Math.abs(v);
    for (const [lim, unit, dec, mul] of ranges) {
      const shown = parseFloat(fixed(a * mul, dec)) / mul;   // re-check the range after rounding (999.7 Hz -> 1.00 kHz)
      if (lim === null || shown < lim) return withUnit(signed(v * mul, dec, bipolar), unit);
    }
  }

  function format(value, unit, opts = {}) {
    const bip = !!opts.bipolar;
    if (opts.off) return X.off;
    switch (unit) {
      case 'dB': {
        if (value <= U.dB.floor) return U.dB.belowFloor.replace(' ', SEP);
        const d = Math.abs(value) < 100 ? 1 : 0; return withUnit(signed(value, d, bip), 'dB');
      }
      case 'Hz': return ranged(value, U.Hz.ranges, false);
      case 'ms': return ranged(value, U.ms.ranges, false);
      case '%': return withUnit(signed(value, U['%'].decimals, bip), '%');
      case 'st': return withUnit(signed(value, U.st.decimals, true), 'st');
      case 'ct': return withUnit(signed(value, U.ct.decimals, true), 'ct');
      case 'ratio': return !isFinite(value) ? U.ratio.infinite.replace(/ /g, SEP) : fixed(value, U.ratio.decimals) + SEP + ':' + SEP + '1';
      case 'Q': return fixed(value, U.Q.decimals);
      case 'dB/oct': return withUnit(signed(value, U['dB/oct'].decimals, bip), 'dB/oct');
      case 'bit': return withUnit(fixed(value, U.bit.decimals), 'bit');
      case 'BPM': return withUnit(fixed(value, U.BPM.decimals), 'BPM');
      case 'pan': { const n = Math.round(Math.abs(value)); return n === 0 ? 'C' : (value < 0 ? 'L' : 'R') + SEP + n; }
      case 'note': { const N = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']; const m = Math.round(value); return N[((m % 12) + 12) % 12] + (Math.floor(m / 12) - 1); }
      case 'sync': return value;   // already a musical label ("1/8 T")
      default: throw new Error('unknown unit ' + unit);
    }
  }
  if (typeof module !== 'undefined' && module.exports) module.exports = { format, R };
  else root.fmt4 = format;
})(typeof window !== 'undefined' ? window : globalThis);
