# 4 UI KIT — version 1.5.1

The design system for every plugin carrying R4N's blackletter **4** (vendor: **4 Audio**). It makes ten very different instruments and effects look and behave like they come from one maker, while each keeps its own personality.

**Version 1.5.1** (2026-12-14, the `VERSION` file) is the current kit. Every plugin redesign follows it. What's in it, and what's still open: `CHANGELOG.md`.

## For a session redesigning a plugin
1. Read `CLAUDE.md`: the authoritative files, the commands, and the step-by-step redesign checklist.
2. Read `review/DECISION_LOG.md`. Anything marked confirmed is decided; don't ask the owner again.
3. Read the product's entry in `products/PRODUCT_NOTES.md`.
4. Work on that one plugin only, following the checklist, and report what was and wasn't tested (a Linux or browser render is not an FL Studio test).

## What the kit fixes for every plugin
| Part | Rule | File |
|---|---|---|
| **The 4** | The only maker's mark, in the top bar only (never stamped on the face). Never redrawn; white or black only. | `rules/BRAND.md` |
| **Vendor and DAW categories** | Vendor "4 Audio", manufacturer code `4Aud`; VST3, AU, CLAP and FL Studio categories per plugin. | `products/METADATA.md` |
| **Top bar "Silkscreen"** | The same bar in every plugin: white or black ink on a strip of smoked glass over the plugin's own panel, keys cut at the 4's 75° angle; presets, A/B, Copy/Paste, settings, ⋯, BYPASS. Plugins are at least 460 px wide (a 500-series strip); below 842 px the bar takes a second row and never hides a key. | `rules/TOP_BAR_SPEC.md` |
| **Preset menu "Browser sheet"** | Opens from the bar, always inside the plugin; arrow keys audition, a click loads and closes. | `rules/PRESET_MENU_SPEC.md` |
| **Shared JUCE code** | The bar and the menu as a JUCE module, checked against the reference. | `juce/README.md` |
| **Control behaviour** | Drag, fine adjust, reset, wheel, keys, typed entry. | `rules/CONTROL_BEHAVIOUR_SPEC.md` |
| **Layout** | Nothing is ever clipped, and every part sits in proportion to the rest: one grid, balanced margins, a spacing rhythm, clear size steps. | `rules/LAYOUT_SPEC.md` |
| **Panel typography** | Archivo Expanded for all functional print on faces. | `rules/PANEL_TYPOGRAPHY_SPEC.md` |
| **Rendering "4 Studio", rig L1** | Every face photographed the same way: straight-on, lit from the upper left at 45°, one tone curve, measured exposure. All face text is printed in the render. | `rules/RENDERING_GUIDE.md` |
| **Readouts** | Not a family rule: each plugin decides (optional toolkit). | `rules/READOUT_SPEC.md` |

The top bar and the preset menu are separate from all face rules.

## Layout
| Folder | Contents |
|---|---|
| `rules/` | the family rules |
| `tokens/` | all numbers, machine-readable (the only source) |
| `generated/` | code made from tokens (C++ headers, JS, per-plugin metadata, embedded fonts); never edited by hand |
| `juce/` | the `four_ui` JUCE module and its snapshot app |
| `tools/` | generators, checks (face check, metadata, light test panel in the height-field renderer and in Blender), the 4 colour-variant script, font fetcher |
| `reference/` | reference implementations, renders and comparisons |
| `products/` | per-product facts, the owner's preferences, metadata |
| `review/` | the design process: decision log, studies, research (private material is gitignored) |
