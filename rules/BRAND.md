# 4 brand rules

**Status:** confirmed by the owner unless marked otherwise. Source quotes are in `review/DECISION_LOG.md`.

## The mark
| # | Rule | Status |
|---|---|---|
| B1 | R4N is the artist. **The standalone blackletter 4 is the permanent logo.** | confirmed |
| B2 | The master artwork is used **exactly as supplied**: never redrawn, retraced or re-proportioned, and never replaced by a font glyph. | confirmed |
| B3 | **"Audio" is never appended to the artwork.** | confirmed |
| B4 | **Every plugin carries the 4.** Today that's guaranteed by the top bar, where the 4 sits at the far left. | confirmed |
| B5 | Colour versions are **colour changes only**, made by `tools/make_mark_variants.py`. The script copies the master's alpha exactly and refuses to write if it differs. | confirmed |
| B6 | Approved colours: **black** (the master) on light surfaces, **white** on dark surfaces. The 4 always takes the ink colour of the text around it. | confirmed |
| B7 | Any other variant (small-size optical correction, outline, emboss) is shown beside the original and needs approval. | confirmed (process) |
| B8 | Whether the 4 is stamped on the face as well as in the bar, and how, is not designed yet. | open |

**Master file facts** (inspected 2026-12-12):
- 1254 × 1254 RGBA; the glyph occupies 897 × 1126.
- Black on transparent. The body alpha is 254, not 255, and the edges are anti-aliased.
- At 16 px the counter and the hook start to close up; at 24 px it reads.
- The 4's geometry, used as a design source:
  - crossbar ends cut at **75°**, both leaning the same way
  - diagonal stroke at about **54°**
  - thick-to-thin contrast about **3.6 : 1** (a broad-nib pen)

**Where the master lives:** it is not committed, because publishing the artwork in this public repo is the owner's call. Place it at `assets/private/4_master.png` (gitignored), then run:

```bash
python3 -I tools/make_mark_variants.py assets/private/4_master.png reference/top_bar/private
```

## Names
| # | Rule | Status |
|---|---|---|
| N1 | **4 Audio** (spoken "Four Audio") is a **provisional** company name, used only in design studies and About screens. | confirmed (provisional) |
| N2 | The provisional name never appears in namespaces, build targets, preset paths, product IDs or plugin codes. Manufacturer codes and plugin IDs never change. | confirmed |
| N3 | The repository is **4 UI KIT**. | confirmed |
| N4 | Each product's name gets its own space and never merges into the 4. In the top bar it is set in the bar's type. On the face, each product keeps its own wordmark (e.g. Tamil marks, Cry's stencil). | confirmed |

## Feel (the owner's success test for every screen)
"profession. high quality. analog. NON-AI. as if it actually came from a team of designers and plugin developers."
