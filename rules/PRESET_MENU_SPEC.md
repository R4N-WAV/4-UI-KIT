# 4 preset menu — "Browser sheet" — spec v0.1.0

**Status:** direction **approved 2026-12-12**. The owner picked study M2: "M2 is beautiful."
Items in §8 are **proposed** until the owner decides them.
**Values:** `tokens/preset_menu.tokens.json`. It inherits ink, type, the 75° cut and states from `tokens/top_bar.tokens.json`.
**Study:** `reference/preset_menu/menu_study.js` (`drawMenu('M2', …)`), rendered by `render_study.js`; review images `review/round12_preset_M2.png`.
**Reference implementation:** not built yet. It comes after §8 is decided.

## 1. What it is
The panel that opens from the top bar's preset window. It is the same in every plugin: same size, layout, type, ink and behaviour. Only the preset data differs.

## 2. Where it appears
- **It opens directly under the bar**, 4 px below the bar's bottom rule, aligned with the bar's left padding.
- **Size: 680 × 340**, the same in every plugin.
- **Proposed:** it is its **own pop-up window**, like a drop-down menu, so on small plugins (Cry: 580 × 240) it may extend past the plugin's edge. On plugins at least 700 × 390 it sits fully inside the plugin window anyway.
- **Engineering note:** this needs a top-level pop-up window per UI technology:
  - JUCE: a desktop component
  - Win32 (MQ-5): a `WS_POPUP` window
  - VSTGUI (Cry): its own platform window, which is the least trivial of the three

## 3. Surface
- Dark smoked glass: fill `rgba(16,16,18,0.94)`, a faint sheen from the upper left, and a 1 px ink edge at 45 %.
- A soft shadow falls to the lower right, matching the 4 Studio light.
- The face behind is blurred slightly (6 px).

## 4. Layout (top to bottom)
1. **Header row:**
   - search field: 260 wide, 26 tall, cut at 75°, with the preset window's 45 % black fill
   - source tabs **ALL · FACTORY · USER · ★** (22 tall, cut at 75°; the active tab is a solid stamp)
   - **✕** close at the far right
2. **Body**, in two parts:
   - **Category column** (170 wide), with a 1 px divider at 18 %: **ALL**, the product's factory categories in the bank's order, then **USER**. The selected category is a solid stamp.
   - **Preset list:** two columns of 24 px rows (one column if the panel is narrower than 600). A section head shows the category name or "N matches" in 10 px UI type at 55 %.
3. **Footer**, right-aligned: **SAVE AS… · RENAME · DELETE · SHOW FOLDER**, as bar-style cut keys 22 tall.

## 5. Rows
| State | Look |
|---|---|
| Current preset | solid ink stamp cut at 75°, text in the surface colour; shows " *" if edited |
| Hover / keyboard selection | ink fill at 12 %, cut at 75° |
| Favourite | 9 × 9 parallelogram in LED amber before the name |
| Factory preset selected | RENAME and DELETE disabled (42 %) |

- Preset names use the bar's preset type: IBM Plex Mono 500, 13 px.
- Tabs, heads and actions use the bar's UI type: Archivo Narrow 600, 11.5 px, uppercase.

## 6. Search
- Typing filters across all categories and sources at once.
- The head reads "N matches", and each row keeps its category visible (as in the M1 study).
- Clearing the search returns to the last category.

## 7. Keyboard and closing
- **Open:** click the preset window, or press Return when it has focus.
- **Typing** goes to search. **↑ ↓ ← →** move the selection. **Return** or a double-click loads.
- **Close:** Esc, ✕, or a click outside.
- **Loading a preset closes the panel** (proposed).

## 8. Open: needs the owner
1. **The own-window behaviour of §2:** OK for small plugins?
2. **Surface on light plugins** (dark-ink bars, e.g. Kural, Atelier): always dark glass, or light glass with black ink?
3. **Actions:** are Save as / Rename / Delete / Show folder enough? Or add Import / Export, Set as default, Sort?
4. **Audition:** do arrow keys load presets immediately while browsing, or only Return / double-click (current proposal)?
