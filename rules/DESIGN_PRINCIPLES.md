# 4 design principles (family-wide)

**Status per line:**
- **confirmed** means the owner decided it.
- **proposed** means it's recommended, but a product session must ask the owner before relying on it.

Product-specific preferences live in `products/PRODUCT_NOTES.md`, not here.

## The specs these principles point to
| Area | Document | Status |
|---|---|---|
| Brand, logo, names | `rules/BRAND.md` | confirmed |
| Top bar (identical in every plugin) | `rules/TOP_BAR_SPEC.md` + `tokens/top_bar.tokens.json` | confirmed v1.3.0 |
| Preset menu ("Browser sheet") | `rules/PRESET_MENU_SPEC.md` + `tokens/preset_menu.tokens.json` | confirmed v1.3.0 |
| Panel typography | `rules/PANEL_TYPOGRAPHY_SPEC.md` + `tokens/typography.tokens.json` | confirmed v1.0.0 |
| Rendering and lighting | `rules/RENDERING_GUIDE.md` + `tokens/render.tokens.json` | confirmed v1.1.1 |
| Face layout: no clipping, proportion | `rules/LAYOUT_SPEC.md` + `tokens/layout.tokens.json` | confirmed v1.0.0 |

## Principles
| # | Principle | Status |
|---|---|---|
| P1 | **Same maker, own personality.** Products are recognisably from one maker because of the shared frame (top bar), the shared studio (rendering guide) and the 4, not because their faces look alike. Layout, plate colour, controls, wordmark and the main feature belong to each product. | confirmed |
| P2 | **Hierarchy:** every face has one obvious main control or display. No rows of identical small controls. (Owner on Isai: "never felt tempted to use Isai because of its billion identical tiny knobs.") | confirmed |
| P3 | **No default parts.** There is no standard knob library: each product designs its own parts, and the rendering guide makes them look made in the same studio. (The parked parts study is in `rules/PARTS_CATALOGUE_DRAFT.md`.) | confirmed |
| P4 | **Analog, honest, not AI-looking:** real materials, real scale, small real imperfections, one light. See rendering guide sections 4–5. | confirmed |
| P5 | **Faces must make room for the top bar:** the plate runs up to the top edge, the bar zone (40 px, or 80 px with a two-row bar) stays clear, and the bar zone passes the contrast rule. See top-bar spec §6. | confirmed (follows from the bar) |
| P6 | **No preset controls inside a face.** Presets, A/B and bypass live only in the top bar. | proposed |
| P7 | **State is readable without colour alone:** every on/off or mode state also changes shape, position, light or text. | proposed |
| P8 | **One panel typeface system, shipped with every plugin:** Archivo Expanded for all functional print on faces, stepping to Archivo / Archivo Narrow only when space is tight; the top bar uses Archivo Narrow. Wordmarks, screens and readouts are free. See `PANEL_TYPOGRAPHY_SPEC.md`. Never a system font. | confirmed |
| P9 | **Dense tools** may follow MQ-5's proportions as a model: a header, one large display, a row of identical modules. | confirmed as a reference, not a template |
| P10 | **No backward compatibility with the R4N versions** (owner, 2026-12-12): parameter IDs, codes, paths and state may change in the 4 Audio versions. Within the 4 Audio versions, once released, IDs and codes stay stable. | confirmed |
| P11 | **No clipping, in any design** (owner, 2026-12-12: "No allowed clipping of any element in any design."): no element, label, row or text is ever cut off by an edge, the bar, a list or another element. Names that the user or the preset library supplies may end in "…"; the plugin's own labels never do. See `LAYOUT_SPEC.md` §1. | confirmed |
| P12 | **Proportion** (owner: "Does everything sit and feel proportional to the rest of the plugin? Or does it just feel randomly placed? Proportionality is important."): every part is sized and placed in relation to the others and to the window: one grid, balanced margins, a spacing rhythm, clear size steps, shared lines, balanced weight. See `LAYOUT_SPEC.md` §2. | confirmed |
