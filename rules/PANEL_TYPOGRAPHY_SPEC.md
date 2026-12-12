# 4 panel typography — spec v1.0.0

**Status:** approved 2026-12-12.
- Principle: the owner chose the **Soundtoys model**: one shared system for the functional print on every face, while wordmarks and screens stay free.
- Typeface: chosen **on the owner's delegation** with the direction "These plugins are supposed to feel like real pieces of hardware". The owner may change it after seeing it on a real plugin.

**Values:** `tokens/typography.tokens.json` → `generated/TypographyTokens.h` and `generated/typography_tokens.js` via `tools/gen_typography.py`.
**Reference and check:**
- `reference/typography/index.html` renders the roles from the tokens; `window.fitLabel()` is the width-ladder rule.
- `reference/typography/fitcheck.js` must print `PASS`.

## 1. Why this typeface
Real hardware is lettered by engraving machines and silk-screens: **wide, even-stroke capitals with generous spacing, one family throughout**, and a narrower cut of the same family only where space is tight.

**Archivo Expanded** gives that look, in proper weights (500/600/700). It is also **the same family as the top bar** (Archivo Narrow), so bar and faces visibly belong together.

Rejected alternatives (study `review/round15_*`, `review/round16_*`):
- Michroma: the most engraved look, but only one light weight, so small labels turn thin on screen
- T1–T4 and T7–T12: either not hardware-like enough, or no family tie to the bar

## 2. What it covers and what stays free
**Covered (must use this system):**
- section headings
- control labels
- range labels (MIN/MAX, 20 Hz … 20 kHz, DRY/WET)
- switch position labels
- small notes ("Oversampling 4×")

**Not covered:** the top bar and the preset menu. They have their own type (`TOP_BAR_SPEC.md`), separate from the face rules.

**Free per product:**
- the product wordmark (Tamil marks, Cry's stencil, X's plate …)
- display and screen text (LCDs, meter numerals)
- readouts (per product, `READOUT_SPEC.md`)
- numerals that are part of a rendered dial, if the product renders them in its own style

## 3. Roles
| Role | Weight | Size (px at 100 %) | Tracking | Case | Position |
|---|---|---|---|---|---|
| Section heading | 700 | 13 | 0.18 em | UPPER | centred, with thin 1 px ink rules (50 %) on both sides |
| Control label | 600 | 11.5 | 0.12 em | UPPER | centred above the control |
| Range label | 500 | 9.5 | 0.06 em | UPPER words, units in their own case | under the two ends of the control's travel, inside the control's slot |
| Switch label | 600 | 11.5 | 0.12 em | UPPER | beside each switch position |
| Note | 500 | 9.5 | 0.06 em | UPPER | as needed |

- **Minimum size is 9.5 px at 100 %.** Nothing printed is smaller.
- **Units keep their real spelling even in capitalised print:** "20 Hz", "20 kHz", "−24 dB". Hardware sometimes prints "KHZ"; engineers read that as a mistake.
- A minus is a real minus (−), with a narrow space before the unit.

## 4. The width ladder (fitting text the hardware way)
When a label doesn't fit its slot (a control's width), it steps to the next narrower width **of the same family**:

**Archivo Expanded → Archivo → Archivo Narrow**

- Never a smaller size, never another font, never squeezed.
- If even Archivo Narrow doesn't fit, `fitLabel()` returns "does not fit". The layout must give the control more room, or the owner approves a shorter word.
- The check proves:
  - steps only go narrower as slots shrink
  - every step stays in the family
  - impossible slots are reported, not shrunk
  - the narrowest step is the bar's typeface
  - no rendered label overflows its slot

## 5. Ink and contrast
Print uses the product's panel ink and must reach **4.5 : 1** contrast against the plate under it. That's the same test as the top bar (`TOP_BAR_SPEC.md` §6).

## 6. In a plugin
- Fonts ship inside the plugin: Archivo in its Expanded, normal and Narrow widths, weights 500–700, SIL Open Font License (fetched by `tools/fetch_fonts.sh`). Never a system font.
- **All panel print is part of the 3D render** (owner's rule; `RENDERING_GUIDE.md` §7): labels are printed as ink in the render with these tokens, never typed on top of the face. Text that changes at run time goes through the face's print-response maps.
- Size and tracking scale with the host scale.
