# 4 UI KIT

The design system for the plugins carrying R4N's blackletter **4**. It makes ten very different instruments and effects look like they come from one maker, while each keeps its own personality.

**What's decided so far:**
- **The 4** is the only maker's mark: never redrawn, black or white only. → `rules/BRAND.md`
- **One top bar, "Silkscreen", in every plugin:**
  - white or black ink printed onto the plugin's own panel
  - keys cut at the 75° angle of the 4's crossbar
  - presets, A/B, Copy/Paste, settings, menu, BYPASS

  → `rules/TOP_BAR_SPEC.md`
- **One studio, "4 Studio" (rig L1):**
  - every face rendered straight-on at 4 px per mm, lit from the upper left at 45°
  - one tone curve, measured exposure, a small imperfection budget
  - checked against a light test panel

  → `rules/RENDERING_GUIDE.md`

**Layout:**
| Folder | Contents |
|---|---|
| `rules/` | the family rules (brand, principles, top bar, rendering) |
| `tokens/` | all numbers, machine-readable (the single source) |
| `generated/` | code made from tokens (C++ header, JS) |
| `tools/` | generators, the 4 colour-variant script, the light-panel renderer and check, font fetcher |
| `reference/` | reference implementations and renders (top bar, light test panel) |
| `products/` | per-product facts and the owner's preferences |
| `review/` | the design process: decision log, studies, research (private material is gitignored) |

New sessions: start with `CLAUDE.md`.
