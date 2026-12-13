# 4 top bar — "Silkscreen" — build specification v1.4.0

**Status:** approved 2026-12-12. The owner chose study T2 and said it must "always stay the exact same in every plugin."
**v1.1.0 (same day, owner):** the power key is BYPASS; lighter plugins get a dark-ink version of the bar; Learn is removed.
**v1.2.0 (owner):** any plugin width, and **nothing is ever hidden**: "I should be able to make plugins slimmer than 580px width" and "Nothing must lose its functionality. Everything must still be readable, and nothing should be hidden into the three dots; if possible though." The bar wraps onto more rows instead of hiding keys (§3). Compact mode is gone.
**v1.3.0 (owner):** "this looks horrible. how wide are usual strip plugins? make it so that 500 series type slim plugin width is the minimal." The narrowest window is **460 px**, and the bar has **at most two rows**.
**v1.4.0 (owner, 2026-12-13):** "The top bar needs to have this "smoked glass"/blur effect in its background." The bar sits on smoked glass, the same glass as the preset menu but translucent (§1.1).
**Authoritative values:** `tokens/top_bar.tokens.json` (v1.4.0). This document explains them; it never overrides them.
**Reference implementation:** `reference/top_bar/index.html`. It reads only the generated tokens. If a plugin differs from the reference, the plugin is wrong.
**Separate from the face rules (owner, 2026-12-12):** the bar is not part of the face. Face rules (rendering guide print rule, panel typography, face rendering) do not apply to it. It is built exactly as this spec says.

**Generated constants:** `generated/TopBarTokens.h` (C++) and `generated/top_bar_tokens.js` (reference page), made by `tools/gen_top_bar.py`.
**JUCE implementation:** the `four_ui` module (`juce/README.md`), compared with the reference by `reference/juce_compare/run.sh`.

Units are logical px at 100 % host scale. Angles are measured from horizontal.

---

## 1. What it is
The bar is **silkscreen printed on a strip of smoked glass laid over the plugin's own faceplate** (v1.4.0). The faceplate runs under it and shows through, blurred, and the bar adds only:
1. the **smoked glass** (§1.1)
2. one ink colour for text, icons, the 4 and 1 px outlines: **white** on dark plates, **black** on light plates (§4)
3. a faint legibility shade
4. one bottom rule

It is identical in every 4 plugin: same height, contents, order, type, ink, angles and behaviour. A product changes only its name, its preset name and the colour that shows *through* the glass (its own plate). The ink colour is not a choice: it follows from the plate's brightness (§6).

### 1.1 The smoked glass
Bottom to top, over the whole bar zone (40 px, or 80 px with two rows):

| Layer | Light ink (dark plates) | Dark ink (light plates) | Token |
|---|---|---|---|
| The face behind, **blurred** | Gaussian blur, 8 px | same | `colour.glassBlur` |
| Glass tint | dark smoked glass `rgba(16,16,18,0.50)` | light frosted glass `rgba(238,236,232,0.40)` | `inkModes.*.glassFill` |
| Sheen, lit from the upper left | white at 6 %, a 160° gradient fading out at 40 % of its length | white at 35 %, same gradient | `inkModes.*.glassSheen`, `colour.glassSheenAngleDeg`, `colour.glassSheenStop` |
| Legibility shade | as before | as before | `inkModes.*.shadeTop`, `shadeBottom` |

- The tint is the preset menu's glass colour at about half strength (the frosted one a little weaker, so a black plate still can't pass black ink), so the bar and its menu read as one material. The menu stays nearly opaque (it must hide the face); the bar stays translucent, so **the plate still shows through** and still decides the ink (§6.3).
- The glass has no edge, no shadow and no outline of its own. The bottom rule marks its lower edge.
- **Reference:** CSS `backdrop-filter: blur()` and the layered background in `reference/top_bar/index.html`.
- **JUCE:** the module captures the face behind the bar zone (without the bar), blurs it once, and redraws from that image. It recaptures when the bar's size changes; a product calls `TopBar::refreshBackdrop()` when its plate under the bar changes. Nothing live may sit under the bar anyway (§6.2), so the capture never goes stale on its own.
- Faces still keep the bar zone clear (§6.2): the glass softens the plate's texture, it isn't a licence to put artwork under the bar.

## 2. Geometry
| Item | Value | Token |
|---|---|---|
| Bar height | 40 | `geometry.barHeight` |
| Side padding | 10 | `padX` |
| Gap between items | 6 | `itemGap` |
| Gap inside a pair (◀▶, Copy Paste) | 3 | `pairGap` |
| Control height / top | 26 / 7 (vertically centred) | `controlHeight`, `controlTop` |
| Key padding / minimum width | 11 / 28 | `keyPadX`, `keyMinWidth` |
| Icon box | 14 × 14 | `iconSize` |
| Outline stroke | 1 | `stroke` |
| Bottom rule | 1 px, inset 10 from each side, on the bar's bottom edge | `ruleThickness`, `ruleInsetX` |

### 2.1 The cut (the signature)
Every key, the preset window, the separators and the power LED are **parallelograms cut at 75°**, the angle of the crossbar ends of the 4.
- Horizontal offset over the 26 px control height: **7 px** (`cutOffset` = 26 × tan 15°; the generator checks this).
- **Direction:** the top edge is shifted *left* relative to the bottom edge, as on the 4's crossbar. Polygon for a box W × H:
  `(0,0) (W−7,0) (W,H) (7,H)`, with the 7 scaled by H/26 for other heights.
- **Never** use mirrored, rounded or right-angled keys in the bar.

### 2.2 Separators
- A 1.4 px slanted line in a 9 px box, running the same direction as the cut, in ink at 35 % opacity.
- One sits after the product name, one before A/B.

### 2.3 Preset window
- One-row bar: 25 % of the bar width, capped at 270 (`presetWidthFraction`, `presetMaxWidth`); it shrinks to `presetMinWidth` (150) before the bar wraps.
- Wrapped bar: it fills the free width of its row.
- Inner padding 16. The ▼ sits at the right edge at 9 px, 70 % opacity.
- **A long preset name truncates with "…"** at the end. The edited mark " *" and the ▼ are never truncated (v1.1.1). `fitcheck.js` tests a long name at every width.

## 3. Contents and order (fixed)
`4 · PRODUCT NAME │ ◀ ▶ · [preset name ▼] · save · revert │ [A|B] · Copy Paste ……… settings · ⋯ · BYPASS`

- Order comes from `tokens.order`. No plugin may add, remove or reorder items.
- Product-specific functions go on the face or in the ⋯ menu, never in the bar.
- **Nothing is ever hidden** (owner, v1.2.0). Every item is in the bar at every width; the ⋯ menu holds only the product's own functions.
- **Narrowest window: 460 px** (`minWindowWidth`), the width of a 500-series strip: a module is 1.5 in (38.1 mm) wide, which at three times the kit's 4 px/mm is 457 px. It is also about where Pro Tools starts padding narrow plugin windows.
- **One row or two, never more** (`maxRows`). Every key stays at full size, and nothing moves into ⋯.
  - **One row** while everything fits with the preset window at least `presetMinWidth` (150) wide: down to 842 px with the longest name (ATELIER), 786 px with X.
  - **Two rows** below that, 80 px in all (`rowHeight` 40). Typically row 1 is `4 NAME │ ◀ ▶ [preset] save revert` and row 2 is `[A|B] Copy Paste ……… settings ⋯ BYPASS`.
  - The items keep their order in groups that never split: `4 NAME` · `◀ ▶ preset` · `save revert` · `[A|B]` · `Copy Paste` · `settings ⋯` · `BYPASS`. The split is as even as possible, preferring breaks where a separator or the spacer stands. The preset window fills its row, groups after the spacer stay right-aligned, a separator never starts a row, and the bottom rule sits under the last row. The rule is one function, `reference/top_bar/layout.js`, and the JUCE module follows it step for step.
  - At 460 px with ATELIER, the tightest case, the preset window shows about 12 characters; shorter names leave it more.
  - If a host forces a window narrower than 460 px anyway, the bar is laid out at 460 and drawn scaled (`scaleBelowWidth`), so it never breaks. That is a safety net, not a supported size.
  - `reference/top_bar/fitcheck.js` checks every product name in both ink modes at 12 widths from 1600 down to 460 (and 400, scaled): every item present, inside the padding, nothing overlapping, the preset text inside its window, at most two rows.
- The power key reads **BYPASS** (owner, 2026-12-12). It is **on** (solid ink, LED lit) while the plugin is bypassed, and off while it's processing.
- **Learn is not in the bar** (owner: "learn is useless"). MIDI learn, where a product has it, lives on the controls or in the ⋯ menu.

## 4. Ink, type and the 4
| Item | Value |
|---|---|
| Ink | **light mode #FFFFFF** on dark plates; **dark mode #000000** on light plates (`inkModes`). One ink per bar: all text, icons, outlines, the rule and the 4 use it |
| UI labels | Archivo Narrow 600, 11.5 px, UPPERCASE, tracking 0.10 em |
| Product name | Archivo Narrow 600, 14 px, UPPERCASE, tracking 0.18 em |
| Preset name | IBM Plex Mono 500, 13 px, as typed, tracking 0. A modified preset adds " *" |
| Text shadow | light mode: 0 1 px 1 px black at 35 %. Dark mode: 0 1 px 0 white at 35 % (a faint letterpress edge) |
| The 4 | 26 px tall, at the far left, 2 px gap to the name. Light mode: `brand.mark.4.white`. Dark mode: `brand.mark.4`, the master in its original black |

- **The white 4 (and the black crop used by the reference)** is made only by `tools/make_mark_variants.py`: colour change only. The master's alpha and proportions are copied exactly, and the script refuses to write a file if the alpha differs.
- It's never redrawn, outlined, shadowed differently from the text, or replaced by a font glyph.
- **Fonts ship with the plugin.** Both are under the SIL Open Font License; `tools/fetch_fonts.sh` fetches them. A system font is never acceptable.
- **At 100 % scale, 11.5 px is the smallest text in the bar.** It is never reduced to make content fit: below 842 px the bar takes a second row instead (§3).

## 5. States (identical in every plugin)
| State | Look | Token |
|---|---|---|
| Default | 1 px ink outline, no fill | – |
| Hover | outline + ink fill at 12 % | `hoverFillOpacity` |
| Pressed | outline + ink fill at 24 % | `pressedFillOpacity` |
| On (BYPASS while bypassed; the active half of the A/B key) | solid ink fill. The label takes the product's plate colour (`plateBase`), so it reads as cut out of the stamp | – |
| Keyboard focus | a second 75° outline 2 px outside the key, ink at 70 % | `focusOffset`, `focusOpacity` |
| Disabled (e.g. Paste with nothing copied) | whole key at 42 % opacity, no hover | `disabledOpacity` |
| Preset window | outline + fill: black at 45 % (light mode) or white at 45 % (dark mode) | `inkModes.*.presetFill` |
| BYPASS LED | 9 × 5 px parallelogram (75°). **Amber #FFB347 with a 5 px glow while bypassed** (a warning, in both modes); otherwise black at 45 % (light mode) or 25 % (dark mode) | `led`, `inkModes.*.ledOff` |

- Only the A/B key (its active half) and BYPASS have an "on" state.
- Copy, Paste and settings act once, or open something; they never stay lit.

## 6. What the faceplate must provide (rules for every product's face)
The bar never changes to suit a face. The face has to suit the bar:

1. **The plate reaches the top edge.**
   - The faceplate (or the product's chosen background surface) fills the **bar zone**: the top 40 px of the window, or 80 px where the bar has two rows (`TopBar::getHeightForWidth`, or `data-rows` of the reference page). No separate frame, gap or other colour sits behind the bar.
   - This changes Anbu, MQ-5 and Thudi, whose current faces have a dark frame along the top. Cry already complies.
2. **Keep the bar zone clear.**
   - Nothing else may be drawn in the bar zone: no screws, labels, artwork, product wordmark or highlights stronger than the plate's own texture.
   - Screws and the product wordmark go below the bar zone.
3. **Contrast decides the ink.**
   - Measured over the whole bar zone **through the glass** (blur, tint, sheen and shade applied, §1.1), at least 95 % of pixels must meet **4.5 : 1** with the ink. `tools/face_check.py` (F1) and `TopBar::chooseInkMode` both measure this way.
   - Since v1.4.0 the smoked glass lets most mid-tone plates pass with white ink (a mid-grey `#96A0AF` plate now passes). Near-white plates still need dark ink. Where both modes pass, the mode with more passing pixels wins.
   - **Light ink (white):** plate luminance 0.183 or below.
   - **Dark ink (black):** plate luminance 0.175 or above.
   - The product uses whichever mode its plate passes. A plate that passes neither (mixed or mid-tone) must change; the bar never does.
   - Measured on the study captures (without the shade or glass, before v1.4.0; re-measure through the glass when each product is redesigned):

     | Product | Contrast | Result |
     |---|---|---|
     | Anbu | 17 : 1 | passes |
     | MQ-5 | 17 : 1 | passes |
     | Thudi | 9 : 1 | passes |
     | Cry | 4.1 : 1 on average, brightest 5 % at 2.0 : 1 | **fails**: its top-left highlight must be toned down in the bar zone |
     | Atelier | 1.3 : 1 with white | light plate → **dark ink** |
     | Kural | not measured yet | light plate → **dark ink** (expected) |

4. **`plateBase`.** Each product declares one plate colour, used for the label of an "on" key. It's a product token, not a bar token.

## 7. Scaling and rendering
- Every value is multiplied by the host scale factor (FL Studio's plugin scaling × Windows display scaling).
- **Outlines and the rule are snapped to whole device pixels:** 1 px at 100 %, 1 px at 125 %, 2 px at 150 % and 200 %. The 125 % and 150 % study renders show soft lines without snapping.
- Polygon corners are positioned on the half-pixel so the lines stay crisp.
- The white 4 is drawn from the master-resolution white asset, scaled down. It's never stored at bar size.
- The bar is drawn by the UI thread only. It reads no audio data; only the bypass state and the preset name.

## 8. Behaviour (same in every plugin)
- **◀ ▶** step through presets in the current list order. **Preset window click** opens the preset menu. **Save** opens Save As. **Revert** reloads the stored preset and clears "*".
- **A / B (v1.5.0, proposed in kit 1.6.0):** two complete states held in memory, shown on **one key** with one hit region and one accessible node. The key is two cells, "A" and "B", each padded by `keyPadX` and split by a line at the 75° cut. The active slot's cell is solid ink with its letter in `plateBase` (cut out of the stamp); the other cell is outlined. Each accepted click (or Space / Return) switches to the other slot, once. Its accessible name says the state and the action: "Compare, A active, switch to B". **Copy** copies the active slot; **Paste** pastes into it.
- **BYPASS:** the host bypass parameter. A click toggles it, and the change is recorded as one automation gesture. Lit = bypassed.
- **Keyboard:** Tab or Shift-Tab moves the focus in bar order; Space or Return activates; ◀ ▶ also respond to the arrow keys while the preset window has focus.
- **Accessibility:** every key has an accessible name, such as "Previous preset", "Save preset", "Compare, A active, switch to B" or "Bypass plugin".

*To be verified in a working build: drag-free clicks, FL Studio host shortcuts, automation recording of BYPASS.*

## 9. Decisions and open items
Decided on 2026-12-12 by the owner:
1. The power key is **BYPASS**.
2. Lighter plugins **change the bar's colour**: dark-ink mode.
3. **Learn** is removed.

Decided on 2026-12-13 by the owner:
4. The bar sits on **smoked glass** (v1.4.0). The blur, tint and sheen values were chosen by Claude to match the preset menu; the owner hasn't seen them yet.

Still open:
- The final preset-menu design (not part of this bar spec).

## 10. Changing this spec
- Any change starts in `tokens/top_bar.tokens.json`: bump `version`, then run `python3 tools/gen_top_bar.py`, which re-checks the tokens.
- Re-render `reference/top_bar` (`node reference/top_bar/render.js`), run `node reference/top_bar/fitcheck.js` (must say "all fit"), and compare.
- Log the owner's words in `review/DECISION_LOG.md`. A plugin never carries its own exception to the bar.
