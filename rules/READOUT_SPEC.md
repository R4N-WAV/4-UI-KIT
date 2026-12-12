# 4 readouts — spec v0.1.0 (DRAFT)

**Goal:** every value in every 4 plugin is **written** the same way (formatting), and **shown** the same way (style).
**Status:** draft 2026-12-12.
- The formatting rules are proposed and tested.
- The display style is waiting for the owner's choice (§3).

**Values:** `tokens/readouts.tokens.json` → `generated/readouts_tokens.js` via `tools/gen_readouts.py`.
**Reference:**
- `reference/readouts/format.js`, the formatter every plugin's readouts must match
- `reference/readouts/format_test.js`, 44 checks; must print `PASS`
- the style study `reference/readouts/style_study.html` (images: `review/round14_readout_styles.png`)

## 0. What the plugins do today (`review/round14_readouts_today.png`)
| Plugin | How values are shown and written |
|---|---|
| MQ-5 | white text in dark boxes, system font, "70.00 Hz" |
| X | amber digits in glass windows, "160 HZ" in capitals |
| Thudi | blue LCD, "99.0Hz" with no space |
| Neethi | pink numbers inside the knob |
| Kural | large and small values |
| Isai | red 7-segment LEDs |
| IH1 | grey values: "0.00%" next to "50.0%" |
| Cry, Anbu | no numbers at all |

So the same unit is written four different ways today.

## 1. How values are written (all plugins, every readout, tooltip and typed-entry field)
- **Minus** is the real minus sign **−** (U+2212), never a hyphen.
- **Bipolar values** (gain ±, pitch, bipolar %) always show **+** or **−**, except exactly zero after rounding: "0.0 dB".
- **Number and unit** are separated by a **narrow no-break space**: "1.97 kHz", "40 %". Units keep their own case: dB, Hz, kHz, ms, s, %, st, ct, dB/oct, bit, BPM.
- **Words** are UPPERCASE: OFF, ON, C, L, R.
- **Digits** are tabular (fixed width), so values don't jitter while they change. Readouts are right-aligned.
- **Precision per unit:**

| Unit | Rule | Examples |
|---|---|---|
| dB | 1 decimal (0 from ±100); at or below −120: "−∞ dB" | −3.0 dB · +2.5 dB · 0.0 dB · −∞ dB |
| Hz | below 100: 1 decimal · below 1000: whole · then kHz with 2 decimals, from 10 kHz 1 decimal | 70.0 Hz · 160 Hz · 1.97 kHz · 12.4 kHz |
| ms / s | below 10 ms: 2 decimals · below 100: 1 · below 1000: whole · then s with 2 decimals, from 10 s 1 decimal | 2.50 ms · 22.0 ms · 180 ms · 1.25 s |
| % | whole number | 0 % · 50 % · +40 % (bipolar) |
| semitones | 2 decimals (0.01 st = 1 cent), always signed | +7.00 st · −3.27 st |
| cents | whole, signed | −12 ct |
| ratio | 1 decimal | 4.0 : 1 · ∞ : 1 |
| Q | 2 decimals, no unit | 0.70 |
| dB/oct | 1 decimal | −3.5 dB/oct |
| pan | L / C / R and a whole number | L 35 · C · R 35 |
| note | name + octave, A4 = 440 Hz | A4 · A#4 |
| tempo sync | musical label | 1/4 · 1/8 T · 1/8 D |

- **Rounding happens before the unit is chosen:** 999.7 Hz shows as "1.00 kHz", never "1000 Hz".
- **The longest value is 11 characters** ("−3.5 dB/oct"). Readout widths are sized for that.

## 2. When values show
Defined in the control-behaviour spec:
- on hover (after 400 ms), while dragging, scrolling or changing with the keyboard
- permanently where a product has a fixed readout

Typed entry accepts the same units (control spec §4).

## 3. Display style (★ owner's choice)
| | Style | Look |
|---|---|---|
| **R1** | **Lit window** | a recessed dark glass window cut at the 75° bar angle, amber LED digits in the bar's mono font (IBM Plex Mono); brighter while adjusted |
| **R2** | **Printed** | no window: the value is printed in the panel's own ink (white on dark panels, black on light), like the bar; full strength with a slanted underline while adjusted |
| **R3** | **Pixel window** | R1's window with Thudi-style dot-matrix digits and pixel grid |

The chosen style becomes the only single-value readout in the family. Multi-value screens (like Thudi's LCD) are a separate "display" component, decided with panel typography.
