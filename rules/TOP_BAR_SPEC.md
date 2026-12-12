# 4 top bar — "Silkscreen" — build specification v1.0.0

**Status:** approved 2026-12-12. The owner chose study T2 and said it must "always stay the exact same in every plugin."
**Authoritative values:** `tokens/top_bar.tokens.json` (v1.0.0). This document explains them; it never overrides them.
**Reference implementation:** `reference/top_bar/index.html`. It reads only the generated tokens. If a plugin differs from the reference, the plugin is wrong.
**Generated constants:** `generated/TopBarTokens.h` (C++) and `generated/top_bar_tokens.js` (reference page), made by `tools/gen_top_bar.py`.

Units are logical px at 100 % host scale. Angles are measured from horizontal.

---

## 1. What it is
The bar is **silkscreen printed onto the plugin's own faceplate**. It has no surface of its own. The faceplate runs under it, and the bar adds only:
1. white ink (text, icons, the 4, 1 px outlines)
2. a faint legibility shade
3. one bottom rule

It is identical in every 4 plugin: same height, contents, order, type, ink, angles and behaviour. A product changes only its name, its preset name and the colour that shows *through* the bar (its own plate).

## 2. Geometry
| Item | Value | Token |
|---|---|---|
| Bar height | 40 | `geometry.barHeight` |
| Side padding | 10 | `padX` |
| Gap between items | 6 | `itemGap` |
| Gap inside a pair (◀▶, A B, Copy Paste) | 3 | `pairGap` |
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
- Width = 25 % of the bar width, capped at 270 (`presetWidthFraction`, `presetMaxWidth`).
- Compact mode: 22 % of the width, at least 120.
- Inner padding 16. The ▼ sits at the right edge at 9 px, 70 % opacity.

## 3. Contents and order (fixed)
`4 · PRODUCT NAME │ ◀ ▶ · [preset name ▼] · save · revert │ A B · Copy Paste ……… Learn · settings · ⋯ · IN`

- Order comes from `tokens.order`. No plugin may add, remove or reorder items.
- Product-specific functions go on the face or in the ⋯ menu, never in the bar.
- **Compact mode** applies when the window is narrower than **760 px** (`compactBreakpoint`). Revert, Copy, Paste, Learn and settings move into ⋯. Everything else stays where it is.
- The power key reads **IN**: lit means the plugin is processing. *Open: the owner hasn't yet chosen between IN and BYPASS. Until then IN is used.*

## 4. Ink, type and the 4
| Item | Value |
|---|---|
| Ink | **#FFFFFF** for all text, icons, outlines, the rule and the 4 (`colour.ink`) |
| UI labels | Archivo Narrow 600, 11.5 px, UPPERCASE, tracking 0.10 em |
| Product name | Archivo Narrow 600, 14 px, UPPERCASE, tracking 0.18 em |
| Preset name | IBM Plex Mono 500, 13 px, as typed, tracking 0. A modified preset adds " *" |
| Text shadow | 0 1 px 1 px, black at 35 % (helps over textured plates) |
| The 4 | `brand.mark.4.white`, 26 px tall, at the far left, 2 px gap to the name |

- **The white 4** is made only by `tools/make_mark_variants.py`: colour change only. The master's alpha and proportions are copied exactly, and the script refuses to write a file if the alpha differs.
- It's never redrawn, outlined, shadowed differently from the text, or replaced by a font glyph.
- **Fonts ship with the plugin.** Both are under the SIL Open Font License; `tools/fetch_fonts.sh` fetches them. A system font is never acceptable.
- **At 100 % scale, 11.5 px is the smallest text in the bar.** It is never reduced to make content fit. Compact mode exists for that.

## 5. States (identical in every plugin)
| State | Look | Token |
|---|---|---|
| Default | 1 px ink outline, no fill | – |
| Hover | outline + ink fill at 12 % | `hoverFillOpacity` |
| Pressed | outline + ink fill at 24 % | `pressedFillOpacity` |
| On (A or B selected, IN lit) | solid ink fill. The label takes the product's plate colour (`plateBase`), so it reads as cut out of the stamp | – |
| Keyboard focus | a second 75° outline 2 px outside the key, ink at 70 % | `focusOffset`, `focusOpacity` |
| Disabled (e.g. Paste with nothing copied) | whole key at 42 % opacity, no hover | `disabledOpacity` |
| Preset window | outline + black fill at 45 % | `presetFill` |
| Power LED | 9 × 5 px parallelogram (75°). Amber #FFB347 with a 5 px glow when processing; black at 45 % when bypassed | `led`, `ledOff` |

- Only A/B and IN have an "on" state.
- Copy, Paste, Learn and settings act once, or open something; they never stay lit.

## 6. What the faceplate must provide (rules for every product's face)
The bar never changes to suit a face. The face has to suit the bar:

1. **The plate reaches the top edge.**
   - The faceplate (or the product's chosen background surface) fills the top 40 px of the window. No separate frame, gap or other colour sits behind the bar.
   - This changes Anbu, MQ-5 and Thudi, whose current faces have a dark frame along the top. Cry already complies.
2. **Keep the bar zone clear.**
   - Nothing else may be drawn in the top 40 px: no screws, labels, artwork, product wordmark or highlights stronger than the plate's own texture.
   - Screws and the product wordmark go below the bar zone.
3. **Contrast.**
   - Measured over the bar zone *with the shade applied*, at least 95 % of pixels must give white **4.5 : 1** contrast or more. That means relative luminance 0.183 or below (`plate.*`).
   - Measured on the study captures (without the shade):

     | Product | Contrast | Result |
     |---|---|---|
     | Anbu | 17 : 1 | passes |
     | MQ-5 | 17 : 1 | passes |
     | Thudi | 9 : 1 | passes |
     | Cry | 4.1 : 1 on average, brightest 5 % at 2.0 : 1 | **fails**: its top-left highlight must be toned down in the bar zone |
     | Atelier | 1.3 : 1 | **fails**: light UI |
     | Kural | not measured yet | light UI, likely fails |

   - **Open:** what light-themed products do (Kural, Atelier) is not decided. See §9.
4. **`plateBase`.** Each product declares one plate colour, used for the label of an "on" key. It's a product token, not a bar token.

## 7. Scaling and rendering
- Every value is multiplied by the host scale factor (FL Studio's plugin scaling × Windows display scaling).
- **Outlines and the rule are snapped to whole device pixels:** 1 px at 100 %, 1 px at 125 %, 2 px at 150 % and 200 %. The 125 % and 150 % study renders show soft lines without snapping.
- Polygon corners are positioned on the half-pixel so the lines stay crisp.
- The white 4 is drawn from the master-resolution white asset, scaled down. It's never stored at bar size.
- The bar is drawn by the UI thread only. It never reads audio data except the IN state and the preset name.

## 8. Behaviour (same in every plugin)
- **◀ ▶** step through presets in the current list order. **Preset window click** opens the preset menu. **Save** opens Save As. **Revert** reloads the stored preset and clears "*".
- **A / B:** two complete states held in memory. Clicking the other letter switches. **Copy** copies the active slot; **Paste** pastes into it.
- **IN:** the host-bypass parameter. A click toggles it, and the change is recorded as one automation gesture.
- **Keyboard:** Tab or Shift-Tab moves the focus in bar order; Space or Return activates; ◀ ▶ also respond to the arrow keys while the preset window has focus.
- **Accessibility:** every key has an accessible name, such as "Previous preset", "Save preset", "Compare slot A" or "Plugin on".

*To be verified in a working build: drag-free clicks, FL Studio host shortcuts, automation recording of IN.*

## 9. Open items (not decided; nothing here may be assumed)
1. **IN or BYPASS** as the power label and meaning.
2. **Light-themed products** (Kural, Atelier) under a white-ink bar. Options:
   - their plates go darker
   - a darker bar zone is allowed only on light plates
   - a black-ink version of the bar for light plates (the 4 in its original black)
3. Whether Learn stays in the bar for products without MIDI-learnable parameters (it would show disabled).
4. Final preset-menu design (not part of this bar spec).

## 10. Changing this spec
- Any change starts in `tokens/top_bar.tokens.json`: bump `version`, then run `python3 tools/gen_top_bar.py`, which re-checks the tokens.
- Re-render `reference/top_bar` (`node reference/top_bar/render.js`) and compare.
- Log the owner's words in `review/DECISION_LOG.md`. A plugin never carries its own exception to the bar.
