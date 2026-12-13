# 4 UI KIT — start here

**Kit version 1.6.0 — proposed** (2026-12-13, branch only; 1.5.0 of 2026-12-13, the smoked-glass bar, is the last approved version; see `CHANGELOG.md` and the `VERSION` file). Every plugin redesign follows the approved version.

This repo holds the **design system for every plugin made under the 4** (R4N's blackletter 4; working company name "4 Audio", provisional). Future sessions use it while redesigning the plugins **one at a time**.

## Authoritative files (read before touching a plugin's UI)
| What | File | Status |
|---|---|---|
| Family principles (incl. P11 **no clipping** and P12 **proportion**) | `rules/DESIGN_PRINCIPLES.md` | confirmed / proposed per line |
| **Face layout: no clipping, proportion** | `rules/LAYOUT_SPEC.md`; values in `tokens/layout.tokens.json` | confirmed v1.0.0 (numbers by delegation) |
| Brand, logo, names (the 4 is in the bar only, never stamped on the face) | `rules/BRAND.md` | confirmed |
| **Top bar** (identical in every plugin) | `rules/TOP_BAR_SPEC.md`; values in `tokens/top_bar.tokens.json` | confirmed v1.4.0 (min 460 px; one or two rows, never hides; on smoked glass); v1.5.0 one A/B key **proposed** |
| **Preset menu** ("Browser sheet", opens from the bar) | `rules/PRESET_MENU_SPEC.md`; values in `tokens/preset_menu.tokens.json` | confirmed v1.3.0 (two small items proposed) |
| Control behaviour (drag, fine, reset, wheel, keys, typed entry) | `rules/CONTROL_BEHAVIOUR_SPEC.md`; values in `tokens/controls.tokens.json` | confirmed v1.0.1 (by delegation); v1.1.0 first retune, 375 px drag, **proposed** |
| Readouts | `rules/READOUT_SPEC.md` | **not a family rule**: each product decides; optional formatter and style ideas |
| **Panel typography** (all functional print on faces) | `rules/PANEL_TYPOGRAPHY_SPEC.md`; values in `tokens/typography.tokens.json` | confirmed v1.0.0 (typeface by delegation) |
| **Rendering and lighting** ("4 Studio", rig L1), incl. **all face text is print in the render** (faces only; not the bar or menu) | `rules/RENDERING_GUIDE.md`; values in `tokens/render.tokens.json` | confirmed v1.1.1 |
| **Vendor, codes, DAW categories** | `products/METADATA.md`; values in `tokens/brand.json` + `products/plugin_metadata.json` | confirmed v1.1.0 (manufacturer code `4Aud`) |
| Product facts and the owner's preferences | `products/PRODUCT_NOTES.md` | per product |
| Every decision, in the owner's words | `review/DECISION_LOG.md` | log |

- **Token files are the only source of numbers.** Docs explain them and never override them.
- Generated code (`generated/`) comes from tokens via `tools/gen_top_bar.py`, `tools/gen_preset_menu.py`, `tools/gen_controls.py`, `tools/gen_readouts.py` and `tools/gen_typography.py`, plus the embedded bar fonts via `tools/gen_juce_fonts.py`. Never edit it by hand.
- **Shared JUCE code** for the top bar and preset menu: the `four_ui` module in `juce/` (`juce/README.md`).

## Rules for a session that works on this kit or on a plugin
0. **Changing the kit itself** follows `CHANGELOG.md` ("Changing the kit after 1.0.0"): version bump, log entry, tag. A plugin session doesn't change the kit unless the owner asks.
1. **Read the decision log first.** Don't ask the owner again about anything marked confirmed. Silence is never approval: proposed stays proposed.
2. **One plugin at a time.** Read-only inspection of product repos unless the owner authorises edits to that repo. No backward compatibility with the R4N versions is needed (P10); within the 4 Audio versions, keep IDs stable once released.
3. **Never redraw the 4.** Colour versions come only from `tools/make_mark_variants.py`.
4. **Exceptions** to a family rule need the owner's explicit approval, logged with reason and scope (rendering guide §10). A plugin never carries a silent exception.
5. **Report honestly:** a browser or Linux render is not an FL Studio or Windows test. Say which one you ran.
6. **Private material stays out of git:**
   - product screenshots: `review/originals`, `review/baseline`, `review/project_captures`
   - third-party references: `review/research/supplied`
   - the logo master: `assets/private/`

   These folders are gitignored because the repo is public.

## Commands
```bash
tools/fetch_fonts.sh
```
Fetches the open-licence fonts for the top-bar reference and the light test panel.

```bash
python3 tools/gen_top_bar.py
```
Checks the top-bar tokens and regenerates `generated/TopBarTokens.h` and `generated/top_bar_tokens.js`. It fails on inconsistent tokens.

```bash
node reference/top_bar/fitcheck.js
```
Must print `all fit`: 10 product names × 12 widths (1600 down to the 460 px minimum, plus 400 scaled) × 2 ink modes, every item present, at most two rows.

```bash
python3 tools/gen_preset_menu.py
```
Checks the preset-menu tokens (including that the smallest window still fits) and regenerates `generated/preset_menu_tokens.js` and `generated/PresetMenuTokens.h`.

```bash
node reference/preset_menu/fitcheck.js
```
Must print `all fit`: the menu fits 11 windows from 460 × 260 (two-row bar) and 842 × 240 (one-row bar) up to 1600 × 1000, in both ink modes, with nothing clipped (fixed labels fit, whole rows only).

```bash
node reference/preset_menu/render.js
```
Renders the reference menu (arrow-key audition, search, light plugin, small and large windows) to `reference/preset_menu/out/`.

```bash
reference/juce_compare/run.sh
```
Builds the `four_ui` JUCE module's snapshot app (JUCE 8.0.8; set `FOUR_JUCE_DIR` to a checkout to skip the download), runs its 30 behaviour checks, renders 19 shared bar and menu cases in JUCE and in the browser, and compares every item's box. Must print `PASS`.

```bash
python3 tools/gen_controls.py
```
```bash
node reference/controls/behaviour_test.js
```
Regenerates the control-behaviour constants, then operates the reference controls and checks 23 rules. Must print `PASS`.

```bash
node reference/readouts/format_test.js
```
Checks the optional value formatter (units, precision, signs, minus sign, length). Must print `PASS`.

```bash
python3 tools/gen_typography.py
```
```bash
node reference/typography/fitcheck.js
```
Regenerates the panel-typography constants, then checks the width ladder (Archivo Expanded → Archivo → Archivo Narrow) and that no label overflows its slot. Must print `PASS`.

```bash
python3 tools/face_check.py <face.png> <face.json>
```
Checks a rendered face (without the bar) against the face rules: bar-zone contrast, bar zone clear (`barRows` × 40 px), plate reaches the top, window size, panel typography, print rule, wear level and light-panel pass, **no clipping** (F8) and **proportion** (F9: margins, 1 mm grid, spacing rhythm, size steps, shared lines) from the declared element boxes. The description format is in `tools/face_check_example.json`. Must print `PASS`.

```bash
python3 tools/face_check_test.py
```
Proves the face check catches each broken rule (22 synthetic cases). Must print `PASS`.

```bash
python3 tools/gen_metadata.py
```
```bash
python3 tools/check_metadata.py --all <dir with the product repos>
```
Generates each plugin's vendor/category build settings, then lists what each product repo still has to change.

```bash
node reference/top_bar/render.js
```
Renders the bar's states, ink modes and scales to `reference/top_bar/out/`. The product shots need private captures.

```bash
python3 -I tools/make_mark_variants.py assets/private/4_master.png reference/top_bar/private
```
Makes the white and black versions of the 4 (colour only, alpha verified).

```bash
tools/light_panel/run.sh
```
Builds the renderer, renders the 4 light test panel in rig L1 and checks it against `reference/light_panel/`. Must print `PASS`.

```bash
tools/light_panel/blender_run.sh
```
Builds the same panel in Blender 4.2 (Cycles) with rig L1 and runs the same check. Must print `PASS`. Uses `$BPY_PYTHON` if set, otherwise makes a Python 3.11 venv with `bpy` 4.2.0 under `tools/light_panel/work/` (about 400 MB).

```bash
python3 tools/light_panel/print_check.py
```
Proves the print layer: text composited through the print-response maps matches text baked into the render. Must print `PASS`.

Requirements: python3 with numpy, scipy and pillow; g++ (C++17); node with Playwright (Chromium); for the Blender check, python3.11 (or a Blender 4.2 `bpy`); for the JUCE check, cmake, xvfb-run and JUCE's Linux packages (listed in `reference/juce_compare/run.sh`).

## How to redesign a plugin with this kit (checklist)
1. Read `products/PRODUCT_NOTES.md` for the product: what the owner wants kept, known issues, which branch is current.
   Apply `generated/metadata/<Product>.cmake` (or `.h`) and run `tools/check_metadata.py` until it prints `OK`: vendor 4 Audio, categories, paths.
2. **Top bar:**
   - JUCE products use the `four_ui` module (`juce/README.md`) for the bar and the menu. Other frameworks build them from `generated/TopBarTokens.h` following `TOP_BAR_SPEC.md` (order, cut, states, compact mode, BYPASS, ink mode) and check against `reference/juce_compare/cases.json`.
   - Remove preset/bypass controls from the face (P6: ask first).
   - The preset window opens the Browser sheet, built from `generated/PresetMenuTokens.h` following `PRESET_MENU_SPEC.md`.
3. **Face layout:** at least 460 px wide (a 500-series strip). The plate reaches the top edge, the bar zone (`TopBar::getHeightForWidth`: 40 px, or 80 px below 842 px wide where the bar has two rows) is clear, and it passes the contrast rule. Choose the ink mode by measurement.
4. **Rendering:** render the face in the 4 Studio rig.
   - Pass the light test panel with that pipeline first. A Blender product lights and develops its face exactly as `tools/light_panel/blender_panel.py` does (rendering guide §9).
   - Declare the product's wear level (0, 1 or 2).
   - **All face text is printed in the render** (labels, headings, scales, wordmark). Changing face text goes through the print-response maps D and S. No text typed on top of the face (rendering guide §7).
   - **The top bar and preset menu are separate from all face rules.** Build them exactly per their own specs.
5. **Live-drawn parts** (meters, needles, lamps) follow the same light (rendering guide §8).
   **Controls** behave per `CONTROL_BEHAVIOUR_SPEC.md`, built from `generated/ControlTokens.h`.
   **Panel print** (headings, control/range/switch labels, notes) follows `PANEL_TYPOGRAPHY_SPEC.md`, built from `generated/TypographyTokens.h`; wordmarks and screens stay free.
   **Readouts** are the product's own choice (the optional toolkit is in `READOUT_SPEC.md`); record the choice in `PRODUCT_NOTES.md`.
6. **Layout and face check:** nothing clipped anywhere (P11), and every part in proportion to the others and to the window (P12, `LAYOUT_SPEC.md`): ask "does it sit and feel proportional, or randomly placed?" Write the product's face description with every element's box (`tools/face_check_example.json` format) and run `tools/face_check.py` on the rendered face until it prints `PASS`; then judge it by eye as well (squint, mirror, grid overlay).
7. **Verify** at 100/125/150/200 % and in FL Studio on Windows when possible, and log what was and wasn't tested.

## Open items (owner has not decided)
- Kit 1.6.0 (proposed 2026-12-13 from the Anbu beta.2 brief): the one-key A/B and the 375 px drag. Approve to tag and merge, or say what to change.
- IH1's DAW category (`products/METADATA.md`).
- Preset menu: the proposed unsaved-edits row and Esc / click-outside behaviour (`PRESET_MENU_SPEC.md` §8).
- Proposed principles P6–P7.
- Whether private review material may ever be committed.
