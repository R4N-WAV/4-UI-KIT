# Product notes, for per-plugin redesign sessions

These are facts and the owner's confirmed preferences per product, collected during the 4 UI KIT sessions (2026-12-12).
- The family rules in `rules/` always apply.
- This file only says what to keep, what's known and what still needs checking.
- **Before relying on a row marked "check", verify it in the product repo:** branches move.

## Where the code is (as audited 2026-12-11/12)
| Product | Repo | Audited branch → commit | UI tech | Note |
|---|---|---|---|---|
| Anbu | R4N-WAV/anbu | clever-knuth → e57fd34 | JUCE 8.0.8, pre-rendered bitmaps (`tools/hw`, own height-field renderer) | its renderer is the basis of `tools/light_panel` |
| Cry | R4N-WAV/cry-vst | hopeful-planck → 08a6bbb (v1.6.0) | VST3 SDK + VSTGUI, Blender 4.2 assets | two version lines: default branch admiring-wright is v1.0.0 |
| X | R4N-WAV/xbass | clever-knuth → e7ded83 | JUCE 9.0.6, Blender 3D unit | X's 3D cabinet is not frontal: needs an exception or a redesign (rendering guide §1, §10) |
| MQ-5 | R4N-WAV/MQ-5 | elegant-pasteur → fa737a0 (0.3.0-beta.2) | VST3 SDK, native Win32/GDI+ editor, Blender assets | default branch is v0.1.x |
| IH1 | R4N-WAV/ih1 | clever-knuth → bad885d | JUCE 9.0.5, OpenGL | |
| Neethi | R4N-WAV/Neethi (private) | clever-knuth → 5e73ba9 | JUCE 8.0.8, vector | |
| Kural | R4N-WAV/Kural | clever-knuth → e7e20c2 | JUCE 8.0.8, vector | light UI → dark-ink top bar |
| Isai | R4N-WAV/Isai (private) | clever-knuth → 2043922 | JUCE 8.0.8 | main is README-only |
| Thudi | R4N-WAV/thudi | clever-knuth → f05e26f | JUCE 8.0.4, Blender assets, live LCD | |
| Atelier | R4N-WAV/Sonic-Lab | clever-knuth → 7fd3cbb | JUCE 8.0.9, vector | internal workbench; light UI → dark-ink top bar |

- **Print rule (2026-12-12):** Neethi, Kural, IH1 and Atelier draw their faces as vector graphics today, and Isai's labels are live text. Under `RENDERING_GUIDE.md` §7 their face text must become print in a rendered face (static) or go through print-response maps (changing). Plan for a render pipeline in those sessions.
- The baseline audit PDFs are on each repo's `claude/blissful-fermat-h1ueeg` branch under `audit/2026-12-baseline/`.
- **No product has been tested in FL Studio by these sessions.**

## Shared bar and menu code (2026-12-12)
- JUCE products (Anbu 8.0.8, Thudi 8.0.4, X 9.0.6, and the other JUCE repos) use the `four_ui` module (`juce/README.md`). It is tested only with JUCE 8.0.8 on Linux, so building it in each product is its first test with that product's JUCE version.
- Cry (VSTGUI) and MQ-5 (Win32/GDI+) need a port of `four_ui` to their framework, checked against `reference/juce_compare/cases.json`.

## Plugin width and the bar (kit 1.2.0)
- Any width works, and the bar never hides a key. Narrower than about 840 px, the bar wraps onto two rows (80 px), so the face keeps the top 80 px clear.
- **Cry** (580 × 240 today): two-row bar. Its preset menu needs a window at least 290 px tall, or Cry grows 50 px.
- **Thudi** (677 wide): two-row bar.
- Measure each product's rows with `TopBar::getHeightForWidth` or the reference page (`data-rows`), and put `barRows` in its face description.

## The owner's confirmed preferences
| Product | Keep (owner's words) | Known issues / to decide in that product's session |
|---|---|---|
| **Anbu** | "the overall texture and feel… The knobs were somewhat excellent and the coloring and theme is beautiful." Called the UI "absolutely perfect". | Face has a dark frame at the top: the plate must reach the top edge for the bar. |
| **Cry** | "almost perfect knob design… designed based on the specified request i gave at an earlier date." "Its panel and texture and vibes are also great." | **Check:** the FORMANT lever looked the same in HOLD and FOLLOW captures (audit). Very small MIX control. Bright top-left highlight fails the bar contrast (4.1 : 1 average, 2.0 : 1 brightest). No preset UI today. Camera tilted 10° (the rendering guide says frontal). |
| **Thudi** | "In Thudi i only liked the screen a lot. That was impressively good design." (the LCD) | Everything except the LCD is open. The preset/kit lives on the LCD: move it to the bar (P6, proposed). |
| **MQ-5** | "a good feel of a technical eq plugin… a bunch of features that doesn't feel messy… the proportions and the UI layout is clean." | "major flaws in the UI design" not yet named by the owner. Candidates: unlabelled per-band key (it opens the band overlay), tiny SHELF/HP lever, modes shown mainly by colour, Segoe UI system font. |
| **Isai** | – | "never felt tempted to use Isai because of its billion identical tiny knobs" → needs a clear main layer (P2). |
| **X** | – | 3D cabinet vs frontal camera; preset display inside the unit (move to the bar). |
| Neethi, Kural, IH1, Atelier | – | No owner feedback yet. |

## Top-bar fit (from `rules/TOP_BAR_SPEC.md` §6, measured on audit captures)
| Product | Bar-zone contrast with white | Ink mode |
|---|---|---|
| Anbu | 17 : 1 | light (white) |
| MQ-5 | 17 : 1 | light |
| Thudi | 9 : 1 | light |
| Cry | 4.1 : 1 average, 2.0 : 1 brightest | light, after toning down the highlight |
| Atelier | 1.3 : 1 | dark (black) |
| Kural | not measured | dark (expected) |
| Neethi, IH1, Isai, X | not measured | measure in the product session |

## Face check on today's faces (image checks only, 2026-12-12, faces extended upward for the study)
| Product | F1 bar-zone contrast | F2 clear | F3 plate reaches top |
|---|---|---|---|
| Cry | **fail**: 63 % of pixels pass, 2.1 : 1 | ok | **fail**: ΔE 14.4 (the bright top-left highlight) |
| Anbu | ok, 17 : 1 | ok | **fail**: ΔE 23.6 (dark frame band where the plate should be) |
| Thudi | ok, 9.4 : 1 | ok | ok |
| MQ-5 | ok, 16.8 : 1 | ok | ok |

Typography, print-rule and render checks need each product's face description; they are written in the product session.
