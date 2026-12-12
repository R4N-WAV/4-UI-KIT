# 4 — design rules (DRAFT, round 3)

These are 4's own rules for every 4 plugin. Research on other makers informs them; nothing is copied from them.
**Status:** confirmed = the owner said so · proposed = mine, awaiting approval. Nothing here is implemented yet.
Evidence and the owner's words: `review/DECISION_LOG.md`. Research: `review/research/BRAND_STUDY.md`.

## A. Brand
| # | Rule | Status |
|---|---|---|
| A1 | The blackletter 4 is the only maker mark. It is never redrawn, and never replaced by a font glyph. "Audio" is never added to the artwork. | confirmed |
| A2 | The 4 is stamped on **every** plugin face. | confirmed |
| A3 | The stamp is the **same size and finish** on every face. It has one default position and a short list of allowed alternatives for layouts that need them. | proposed |
| A4 | The 4 sits at the far left of the top bar, in white (colour change only, same artwork and alpha). | confirmed |
| A5 | Product names have their own space on the face and never merge into the 4. | confirmed |

## B. Frame: the top bar
| # | Rule | Status |
|---|---|---|
| B1 | Every plugin has the **same top bar**: "Silkscreen", built exactly to `rules/TOP_BAR_SPEC.md` and `tokens/top_bar.tokens.json`. | confirmed |
| B2 | The bar has no surface of its own: white ink printed onto the plugin's faceplate, with keys cut at the 4's 75° crossbar angle. | confirmed |
| B3 | Faces must let the plate reach the top edge and keep the 40 px bar zone clear and dark enough (spec §6). | proposed (follows from B1/B2) |
| B4 | No preset controls inside the faces (X and Thudi move theirs to the bar; Cry gains one). | proposed |

## C. Light, scale and materials (how everything is rendered)
| # | Rule | Status |
|---|---|---|
| C1 | **One light rig for all products:** a soft key light from the upper left (about 45° up), shadows falling to the lower right, and a dim fill from the viewer. Anbu and Cry already do this. | proposed |
| C2 | Faces are modelled at a real physical scale and seen square-on: no perspective skew, camera a little below centre so raised parts show a sliver of their lower side. | proposed |
| C3 | **Every dark, light and metal on a face is derived from that face's plate colour** (Cry's palette rule). Colours vary between products but always belong together. | proposed |
| C4 | Honest materials with small real imperfections: fine grain, light wear, parts a hair off-centre. No glossy CGI perfection, no random grunge, no glow for its own sake. This is the "analog, non-AI" test. | proposed (from owner's "analog, NON-AI") |
| C5 | One type family for every face, bar and display. Shipped with each plugin, never a system font. | proposed |

## D. Controls and displays
| # | Rule | Status |
|---|---|---|
| D1 | **One knob family** in at most three sizes. Base candidate: the Cry knob. Possible addition: Anbu's lit value arc. | proposed — open |
| D2 | **Hierarchy:** every face has one obvious main control. No rows of identical small knobs. | confirmed (owner on Isai) |
| D3 | **One display style** for values, names and pages. Base candidate: the Thudi LCD (live-drawn pixel grid under glass). The preset name in the bar would use it too. | proposed — open |
| D4 | Every state can be read without colour alone (shape, position, light or text as well). Prompted by Cry's formant lever and MQ-5's mode colours. | proposed |

## E. What each product decides for itself
| # | Rule | Status |
|---|---|---|
| E1 | Plate colour, layout, product wordmark and the one main feature (Anbu's meter, Cry's pitch knob, MQ-5's spectrum, Thudi's pads…) belong to the product. | proposed |
| E2 | Dense tools follow MQ-5's proportions and layout: header, one large display, a row of identical band modules. | confirmed (owner: MQ-5 proportions/layout clean) |
| E3 | Anbu's texture, feel, colouring and theme are kept as they are. | confirmed |
| E4 | Cry's knob, panel, texture and feel are kept as they are. | confirmed |
