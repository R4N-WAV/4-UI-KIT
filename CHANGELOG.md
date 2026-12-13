# 4 UI KIT versions

## 1.6.0 (2026-12-13) — PROPOSED, not yet approved by the owner (branch only: no tag, not merged)
Owner, on testing Anbu 2.0.0-beta.1 (Anbu beta.2 brief, items 2 and 5): "A and B occupy separate buttons." -> "One A/B button toggles each accepted click, displays the active slot"; "Knobs are too sensitive." -> "Begin with 1.5× current full-scale travel".
Both are family rules (the bar is identical in every plugin; drag speed is "never tuned per plugin"), so they change here, not in Anbu.
- **Top bar 1.5.0: one A/B key** (on top of the 1.4.0 smoked glass). `order`/`groups` hold `ab` instead of `a`, `b`; the A/B pair is gone from `pairs`. The key is two cells split at the 75° cut, each padded by `keyPadX` (no new tokens); the active half is solid ink with the letter in `plateBase`. One click = one switch; accessible name "Compare, A active, switch to B". JUCE: `onSelectSlot` now receives the other slot and the host confirms with `setActiveSlot`. Reference, fit check (all fit), JUCE compare (34 behaviour checks incl. one switch per click, Space, 100 clicks; 19 cases within 0.05 px) updated and passing.
- **Control behaviour 1.1.0: 375 px drag** for the full range (was 250 px), the first retune foreseen by the spec's §9. Fine (Shift ×0.1), wheel, keys and detent unchanged. Behaviour test PASS.
- First product on it: Anbu 2.0.0-beta.2. Other plugins pick it up when they move to 1.6.0.

## 1.5.0 (2026-12-13)
Owner: "The top bar needs to have this "smoked glass"/blur effect in its background."
- **Top bar 1.4.0: smoked glass.** The bar zone is now a strip of glass over the face: the face behind is blurred (8 px), then a translucent tint (the preset menu's glass at about half strength, 50 % / 40 %: dark smoked on dark plates, light frosted on light plates), the menu's sheen and the existing shade. The plate still shows through. Reference (`backdrop-filter`) and the `four_ui` JUCE module (`TopBar::refreshBackdrop()`); `Style::blurred` is now shared by the bar and the menu.
- **Contrast is measured through the glass** (TOP_BAR_SPEC §6.3): `tools/face_check.py` F1 and `TopBar::chooseInkMode`. Mid-tone plates now pass with white ink; near-white plates still need dark ink. Face-check self-test: 22 cases.
- The blur, tint and sheen numbers are Claude's, chosen to match the menu; the owner hasn't judged them by eye yet.

## 1.4.0 (2026-12-12)
Owner: "No allowed clipping of any element in any design. As well as proportionality being an important thing to understand when creating the layouts. Does everything sit and feel proportional to the rest of the plugin? Or does it just feel randomly placed? Proportionality is important."
- **P11 No clipping** and **P12 Proportion** are family principles. New `rules/LAYOUT_SPEC.md` and `tokens/layout.tokens.json`.
- **Face check:** F8 (no clipping) and F9 (proportion: balanced margins, 1 mm grid, at most three spacing values between neighbours, sizes equal or at least 1.2× apart, controls in a row on a shared line). Face descriptions now list every element's box. Self-test: 21 cases.
- **Preset menu 1.3.0, clipping fixed:**
  - Lists no longer cut off their last row: the sheet's height snaps to whole rows.
  - The category column grows to fit its longest name ("MIX & MASTER" was cut at 460 px).
  - The search placeholder is "Search" ("Type to search" was cut at 460 px).

  Both the reference and the JUCE module; the fit check now fails on any clipped fixed label or partial row.

## 1.3.0 (2026-12-12)
Owner: "this looks horrible. how wide are usual strip plugins? make it so that 500 series type slim plugin width is the minimal. that can maybe give you some room to operate within to make both the preset menu readable and keep all the buttons up front."
- **Minimum width 460 px**, a 500-series strip: 1.5 in at three times the kit's 4 px/mm is 457 px. It is also about where Pro Tools starts padding narrow plugin windows.
- **Top bar 1.3.0: one row from 842 px, two rows below, never more.** Every key stays up front at full size. The 3–8-row bars of 1.2.0 are gone. If a host forces a narrower window, the bar is drawn scaled as a safety net.
- **Preset menu 1.2.0: one layout everywhere.** The normal layout, with all four tabs, the category column and all four actions, fits at 460 px. The narrow layout of 1.1.0 is gone. Smallest windows: 460 × 260 under a two-row bar, 240 tall under a one-row bar.
- Face check: at least 460 px wide; bar zone 40 or 80 px.

## 1.2.0 (2026-12-12)
Owner: "I should be able to make plugins slimmer than 580px width, and the top menu bar needs to scale accordingly. It's lazy work to just give up at minimum 580px. Find a solution." Then: "Nothing must lose its functionality. Everything must still be readable, and nothing should be hidden into the three dots; if possible though."
- **Any plugin width.** The 580 px minimum is gone.
- **Top bar 1.2.0: nothing is ever hidden.** Compact mode (Revert, Copy, Paste, settings into ⋯ below 940 px) is gone. Where one row doesn't fit, the bar **wraps onto more 40 px rows** in fixed groups, using the fewest rows and splitting them evenly. Text stays 11.5 px. Only below 170 px is the whole bar drawn scaled. The rule is one function, `reference/top_bar/layout.js`, ported step for step to the JUCE module.
- **Preset menu 1.1.0:** sits under the wrapped bar; below 580 px one column, categories open in place, tabs and actions wrap. Nothing hidden.
- **Faces:** the bar zone is the bar's height for the window width (`TopBar::getHeightForWidth`, face description `barRows`). The face check has no minimum width.
- **Consequence:** windows narrower than about 840 px get a two-row bar (80 px), Cry's 580 px and Thudi's 677 px included. Cry's menu then needs a window at least 290 px tall.
- Checks: bar fit at 16 widths, 1600 down to 120 px; menu fit with minimum heights per narrow width; JUCE: 34 behaviour checks, 21 cases matching the browser.

## 1.1.0 (2026-12-12)
- **Manufacturer code `4Aud`** for every plugin (owner: "4Aud"), replacing R4Nx, R4Nw, R4nW, R4Nn and XAud. `tokens/brand.json` 1.1.0; the generated metadata now sets `PLUGIN_MANUFACTURER_CODE 4Aud`. Once released it never changes.
- Open items now: IH1's DAW category; the preset menu's unsaved-edits row and Esc / click-outside closing; principles P6 and P7; whether private review material may ever be committed.

## 1.0.0 (2026-12-12): the current kit
Declared by the owner: "lets set a line here and declare this as the current version of the 4-UI-KIT. For any of the plugins to follow this kit, i will forward them to this repo right here."

Every plugin redesign follows this version. The `VERSION` file holds the current kit version.

| Part | Version | Status |
|---|---|---|
| Brand, logo, names (`rules/BRAND.md`) | – | confirmed; B8 decided: the 4 is **not** stamped on the face |
| Top bar "Silkscreen" | 1.1.1 | confirmed |
| Preset menu "Browser sheet" | 1.0.0 | confirmed; unsaved-edits row and Esc / click-outside still proposed |
| Control behaviour | 1.0.1 | confirmed by delegation; retune after the first FL Studio test |
| Readouts | toolkit 0.2.0 | not a family rule: each product decides |
| Panel typography | 1.0.0 | confirmed (typeface by delegation) |
| Rendering and lighting "4 Studio", rig L1, incl. the print rule | 1.1.1 | confirmed |
| Vendor, codes, DAW categories | 1.0.0 | confirmed; manufacturer code `FrAu` proposed |
| `four_ui` JUCE module (bar + menu) | 1.0.0 | tested on Linux with JUCE 8.0.8 only |
| Face check, light test panel (height field and Blender) | – | tools; all self-tests pass |

**Open at 1.0.0** (the owner hasn't decided; a plugin session asks before relying on them):
- the manufacturer code (`FrAu` proposed)
- IH1's DAW category
- the preset menu's unsaved-edits row and Esc / click-outside closing
- proposed principles P6 and P7
- whether private review material may ever be committed

**Not tested at 1.0.0:** anything in FL Studio or on Windows/macOS; the bar and menu at 100/125/150 % scale; JUCE versions other than 8.0.8.

## Changing the kit after 1.0.0
- A change to a part bumps that part's token `version` and follows its spec's "Changing this spec" section.
- The kit version then bumps too: patch for fixes that change nothing a plugin shows, minor for added or changed rules, major when plugins already built on the kit must change.
- Each kit version updates `VERSION`, gets an entry here (and a git tag where the repo allows it), and the owner's words go in `review/DECISION_LOG.md`.
