# 4 preset menu — "Browser sheet" — spec v1.1.0

**Status:** approved 2026-12-12.
- The owner chose study M2 ("M2 is beautiful").
- Then decided: it stays inside the plugin and scales to it; its surface follows the context; the actions are Save as / Rename / Delete / Show folder; arrow keys load without closing, and a single click loads and closes.

Lines marked *(proposed)* still need the owner.

**v1.1.0 (owner):** any plugin width, nothing hidden ("Nothing must lose its functionality. Everything must still be readable, and nothing should be hidden into the three dots"): a narrow layout below 580 px (§2.1).

**Values:** `tokens/preset_menu.tokens.json`. It inherits ink, type, the 75° cut and states from `tokens/top_bar.tokens.json`.
**Reference implementation:** `reference/preset_menu/menu.js`, which reads only `generated/preset_menu_tokens.js` and the bar tokens.
- If a plugin differs from it, the plugin is wrong.
- Checked by `reference/preset_menu/fitcheck.js`, which must print `all fit`.

**JUCE implementation:** the `four_ui` module (`juce/README.md`), compared with the reference by `reference/juce_compare/run.sh`.

**Separate from the face rules (owner, 2026-12-12):** like the top bar it opens from, the menu is not part of the face. The face print, typography and rendering rules don't apply to it.

## 1. What it is
The panel that opens from the top bar's preset window. It is the same in every 4 plugin: layout, type, ink, cut, states and behaviour. Only the preset data differs.

## 2. Size and position: always inside the plugin
- **Never past the plugin's edge** (owner: "it cannot extend past the edge").
- **Proportional to the window:**
  - width = window width − 2 × 10, at most **960**
  - height = window height − the bar's height (40 per bar row) − 4 − 8, at most **420**
  - it starts 4 px under the bar (under its last row when it wraps), at the bar's left padding
- It adapts to the space:

  | Part | Rule |
  |---|---|
  | Search field | 30 % of the sheet width, between 130 and 260 |
  | Category column | 20 % of the sheet width, between 104 and 170 |
  | Preset list | **two columns from 720 px of sheet width**, otherwise one. Two columns read down the first column, then the second |
  | Long names | end in "…" |
  | Overflow | lists that don't fit clip and show a 2 px scroll mark at the right edge |

- **There is no minimum width.** At least 3 preset rows must still show, so narrow windows need some height. With a one-row bar the menu works down to a 240 px tall window. `fitcheck.js` measures the minimum height per width:

  | Window width | Needs at least | Why |
  |---|---|---|
  | about 460–840 (2-row bar) | 290 | the bar's second row |
  | 380 | 360 | 3-row bar, actions on 2 rows |
  | 300 | 440 | 5-row bar |
  | 240 | 470 | tabs and actions on 2 rows |
  | 200 | 530 | |
  | 170 | 640 | 8-row bar, actions on 4 rows |
  | 160, 120 | 610, 460 | everything scaled (below 170) |

### 2.1 Narrow windows (below 580 px): nothing hidden
- **One column.** The category column becomes rows of the list: ALL, the banks, USER, each with a › . A category opens in place; its head (`‹ VOCALS`) goes back. Keys: ← goes back, ↑ ↓ choose a category, → or Return opens it; inside a category the arrows audition presets as always.
- **Header:** the search field fills the first row next to ✕ (at least 80 px). The four source tabs wrap onto rows below it (28 px each).
- **Footer:** all four actions stay. They wrap onto more rows (28 px each), right-aligned.
- **Below 170 px** the menu is laid out at 170 and scaled with the bar.

## 3. Surface: follows the context
The menu takes the **same ink mode as the bar** of its plugin:

| Bar ink | Menu surface |
|---|---|
| **Light (white)**, dark plugins | dark smoked glass `rgba(16,16,18,0.94)`, white ink, white edge at 45 % |
| **Dark (black)**, light plugins | light frosted glass `rgba(238,236,232,0.95)`, black ink, black edge at 45 % |

In both modes:
- a faint sheen from the upper left
- a soft shadow to the lower right (the 4 Studio light)
- 6 px blur of the face behind

## 4. Layout
1. **Header (38 tall):** search field (cut at 75°, filled like the bar's preset window) · tabs **ALL · FACTORY · USER · ★** · **✕** at the far right.
2. **Body:**
   - category column: **ALL**, the product's factory categories in bank order, **USER**
   - a 1 px divider at 18 %
   - the preset list, with a section head ("Vocals", or "N matches" when searching)
3. **Footer (34 tall), right-aligned:** **SAVE AS… · RENAME · DELETE · SHOW FOLDER**.
   - Rename and Delete are disabled (42 %) while a factory preset is current.

## 5. Rows (24 tall)
| State | Look |
|---|---|
| Loaded preset | solid ink stamp cut at 75°, text in the surface colour; " *" when edited |
| Keyboard selection / hover | ink fill at 12 %, cut at 75° |
| Selected category / source tab | solid ink stamp |
| Favourite | 9 × 9 parallelogram in LED amber before the name |
| Search result | the row also shows its category, small, at the right |
| Unsaved edits *(proposed)* | while the menu is open, the first row "↩ Unsaved: ‹name› *" brings the edited state back |

- Preset names: IBM Plex Mono 500, 13 px.
- Labels, tabs, heads and actions: Archivo Narrow 600, 11.5 px, uppercase.

## 6. Behaviour
| Input | Result |
|---|---|
| Click the preset window, or Return when it has focus | opens the menu |
| **Arrow keys** | move the selection **and load that preset immediately; the menu stays open** (owner) |
| **Single click on a preset** | **loads it and closes the menu** (owner) |
| Typing | goes to search; filters across all categories and sources |
| Return | closes, keeping the loaded preset |
| Esc, ✕, click outside *(proposed)* | closes, keeping the loaded preset |

- Loading from the menu works like ◀ ▶ in the bar: the bar's preset window shows the new name, and " *" disappears.
- **Unsaved edits *(proposed)*:** if the preset had unsaved edits when the menu opened, they stay reachable through the unsaved row until the menu closes. Arrow-key auditioning then can't lose work by accident.

## 7. Engineering notes
- Everything is drawn inside the plugin's own editor, with no extra windows. That holds for every framework the products use: JUCE, VSTGUI and Win32.
- Preset loading must stay off the audio thread and follow each product's existing preset system. Parameter IDs and saved state never change.

## 8. Open
- The proposed lines above: the unsaved row, and Esc / click-outside behaviour.
- Import / Export, Set as default and Sort are **not** included (owner chose only the first four actions).
