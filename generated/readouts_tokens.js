// GENERATED from tokens/readouts.tokens.json by tools/gen_readouts.py. Do not edit.
window.READOUTS = {
 "$schema_note": "4 UI KIT readout tokens: how every value is WRITTEN (formatting) and SHOWN (style). Explained in rules/READOUT_SPEC.md. Formatting is tested by reference/readouts/format_test.js.",
 "component": "readouts",
 "version": "0.1.0",
 "status": "draft 2026-12-12: formatting proposed; display style to be chosen by the owner (round14 study)",
 "text": {
  "minus": "−",
  "plus": "+",
  "unitSeparator": " ",
  "signOnBipolar": "always show + or − except at exactly zero",
  "zero": "shown without a sign (0.0 dB)",
  "infinity": "∞",
  "off": "OFF",
  "caseOfWords": "UPPERCASE for words (OFF, ON, C, L, R); units keep their own case"
 },
 "units": {
  "dB": {
   "decimals": [
    [
     100,
     1
    ],
    [
     null,
     0
    ]
   ],
   "floor": -120,
   "belowFloor": "−∞ dB",
   "unit": "dB"
  },
  "Hz": {
   "ranges": [
    [
     100,
     "Hz",
     1,
     1
    ],
    [
     1000,
     "Hz",
     0,
     1
    ],
    [
     10000,
     "kHz",
     2,
     0.001
    ],
    [
     null,
     "kHz",
     1,
     0.001
    ]
   ]
  },
  "ms": {
   "ranges": [
    [
     10,
     "ms",
     2,
     1
    ],
    [
     100,
     "ms",
     1,
     1
    ],
    [
     1000,
     "ms",
     0,
     1
    ],
    [
     10000,
     "s",
     2,
     0.001
    ],
    [
     null,
     "s",
     1,
     0.001
    ]
   ]
  },
  "%": {
   "decimals": 0,
   "unit": "%"
  },
  "st": {
   "decimals": 2,
   "unit": "st",
   "note": "semitones; 0.01 st = 1 cent"
  },
  "ct": {
   "decimals": 0,
   "unit": "ct"
  },
  "ratio": {
   "decimals": 1,
   "format": "{v} : 1",
   "infinite": "∞ : 1"
  },
  "Q": {
   "decimals": 2,
   "unit": ""
  },
  "dB/oct": {
   "decimals": 1,
   "unit": "dB/oct"
  },
  "bit": {
   "decimals": 1,
   "unit": "bit"
  },
  "BPM": {
   "decimals": 1,
   "unit": "BPM"
  },
  "pan": {
   "format": "L {n} / C / R {n}",
   "decimals": 0
  },
  "note": {
   "format": "C, C#, D … B followed by the octave; A4 = 440 Hz reference",
   "sharp": "#"
  },
  "sync": {
   "format": "1/4, 1/8, 1/8 T (triplet), 1/8 D (dotted)"
  }
 },
 "style": {
  "chosen": null,
  "candidates": [
   "R1 lit window",
   "R2 printed",
   "R3 pixel window"
  ],
  "digits": "tabular (fixed-width) figures so values don't jitter while changing",
  "alignment": "right-aligned on the unit's left edge, so units line up",
  "maxChars": 11
 }
};
