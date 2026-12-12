# 4 rendering and lighting guide — "4 Studio" v1.1.1

**Status:** approved 2026-12-12. The owner chose rig **L1 Studio 45** and decided that **each product picks its own wear level**.
**Authoritative values:** `tokens/render.tokens.json`. This guide explains them and never overrides them.
**Check:** `tools/light_panel/run.sh` renders the 4 light test panel and compares it with `reference/light_panel/` (PASS/FAIL). `tools/light_panel/blender_run.sh` does the same in Blender (v1.1.1).

**The principle:** every 4 plugin is **photographed in the same studio, by the same camera, under the same light, and developed the same way.**
- What stands in front of the camera is the product's own business: its knobs, plate, layout and colours.
- How it is lit, shadowed, exposed and coloured is not.

This guide covers rendered faces (Blender, the height-field renderer, any future renderer) **and** live-drawn UI (vector graphics, displays, the top bar).

---

## 1. Camera
| Rule | Value |
|---|---|
| Projection | **Orthographic**, looking straight along the panel normal. No perspective, tilt or 3D object views |
| Physical scale | **4 px = 1 mm at 100 %** host scale. Parts are modelled at their real size |
| Render | at 2× (8 px/mm), supersampled 2×, delivered at **1× and 2×** (add 3× only if a host needs it) |

A product that wants a non-frontal view needs an approved exception (section 10).

## 2. Light: rig L1 "Studio 45"
| Light | Setting |
|---|---|
| **Key** | from the **upper left** (azimuth 135°), **45° up**; soft (angular radius 0.11 rad); gain 3.2 |
| Key colour | neutral on matte surfaces; slightly warm (1.0, 0.96, 0.90) in reflections |
| **Fill** | soft hemisphere from above-front, gain 0.34, neutral, with ambient occlusion |
| **Rim** | one, low from the right, gain 1.1 |
| Panel fall-off | brightest at the upper left, about 0.85× at the lower right (the softbox is near) |
| Forbidden | a light directly overhead on the camera axis (it mirrors straight into the lens off glossy parts); any second key; coloured lights |

- **Shadows fall to the lower right.** They're soft, with ambient occlusion in creases, and never hard black.
- **Why the rig is fixed:** the rig decides how materials read. In the round-11 study, a high key turned dark anodised knob tops grey. Materials are judged only under this rig.

## 3. Exposure and colour
1. **Linear workflow:** author colours in sRGB, render in linear light, output 8-bit sRGB.
2. **One tone curve for every product:** linear up to 0.82, then a soft tanh roll-off to 1.0.
   - Blender scenes render linear (view transform **Standard**, no look, exposure 0, saved as 32-bit EXR) and get the same curve in post, as `tools/light_panel/blender_panel.py` does. Never AgX or Filmic.
   - Never one transform for one product and another for the next.
3. **Exposure is measured:** the GREY 18 patch of the light test panel renders at **sRGB 118 ± 3**. The L1 reference measures 119.4.
4. **No colour grading per product.** A product's colours come from its materials.

## 4. Materials
- **Albedo** stays within sRGB 20–235. No pure black or pure white surfaces.
- **Roughness classes:**

  | Surface | Roughness |
  |---|---|
  | Flock / sand-textured cap | 0.8 |
  | Paint, plate | 0.55–0.7 |
  | Satin anodised | 0.4 |
  | Gloss plastic, glass | 0.06–0.2 |

- **Plate-derived colours:** the darks, lights and metals on a face are derived from its plate colour, so different products' colours still belong to the same world.
- **"Bought" materials stay what they are:** black plastic, nickel, aluminium, bakelite.

## 5. Imperfection: the "analog, non-AI" rule
| | Limit |
|---|---|
| Plate grain | albedo variation ≤ 3 %, height variation ≤ 0.01 mm |
| Mechanical tolerance | parts ≤ 0.1 mm off-centre, ≤ 1° rotated ("real parts are not perfect") |
| **Wear level** | **each product declares one** for its whole face: **0 clean** · **1 handled** (fine dust, slightly chipped pointer paint) · **2 used** (stains, edge wear) |
| Never | random grime, scratches over printing, glow added for effect |

## 6. Light sources on the panel
- **Lamps and LEDs:** one amber family (lamp #FFB341, top-bar LED #FFB347). Light spills onto the plate as two Gaussians, 2.2 mm and 7 mm.
- **Displays behind glass** glow faintly. They may light their own bezel, never the whole panel.

## 7. Print: all face text is part of the render (v1.1.0)
**Owner's rule (2026-12-12):** "any UI text on the face of the plugin HAS to be apart of the 3d render and not some 2d thing typed on top. it has to look like it was actually printed on top."

**Scope: the face only.** The top bar and the preset menu that opens from it are **not** part of the face and are not covered by this rule. They stay exactly as specified in `TOP_BAR_SPEC.md` and `PRESET_MENU_SPEC.md` (owner: "the top bar has to always remain seperate from the face rules").

| Kind | Examples | How it is made |
|---|---|---|
| **Static print** | labels, headings, scales, range labels, notes, the product wordmark | **printed in the 3D render** as ink on the plate (0.005 mm ink, roughness 0.42, takes the plate's grain and the product's wear, registration within 0.05 mm) |
| **Changing print** | e.g. a face control's on-state legend, a switch position that lights up as print | drawn at run time **through the face's print-response maps**, so it takes exactly the same light, fall-off and sheen as baked ink |
| **Displays** | LCDs, lit value windows, screens | physical displays **behind glass**: emissive, under the glass, never floating on the plate |

**Print-response maps:** each face ships two maps per delivered scale, rendered from the bare plate with two flat test colours:
- **D**, diffuse light: the key light, fall-off and ambient occlusion
- **S**, sheen: the specular part, the same for any ink colour

Changing ink is drawn as `inkColour × D + S`.

**Proven** (`tools/light_panel/print_check.py`): text composited this way matches text baked into the render within mean ΔE2000 0.24–0.46 on red, blue and light plates, against a limit of 3.0. The first attempt (one light map) failed at 3–8, which is why there are two maps.

**Forbidden:** vector or system text drawn on top of a face, text with no lighting, text that ignores the plate's grain, fall-off or wear.

## 8. Live-drawn parts (non-text)
Anything else drawn at run time (meters, moving needles, glowing lamps) follows the same light:
- highlights on upper-left edges
- shadow offsets to the lower right (1 px at 100 %)
- nothing that contradicts the rendered face

## 9. The light test panel (calibration)
**The panel holds one of every surface type a face uses:**
- a knurled knob with a lit light ring
- a faceted knob
- a small knob
- two push keys, one lit
- a lit display behind glass
- screws and printed ink
- seven swatches: WHITE, GREY 18, BLACK, ALUMINIUM, GLOSS BLACK, RED PLATE, BLUE PLATE

The knobs on it are **test objects, not standard parts**: each product still designs its own.

**Rules:**
- Any pipeline used to render a 4 face must render this panel and pass `compare.py`: every swatch within **ΔE2000 3.0** of the reference, and GREY 18 on target.
- A product's assets are accepted only when its pipeline passes.
- A Blender pipeline proves itself with `tools/light_panel/blender_panel.py` (below). A product's own Blender scene must light and develop its face **the same way** as that scene: same camera, same lights, same world, same post curve.

**Rig L1 in Blender (Cycles, Blender 4.2), as built by `blender_panel.py`:**
| Part | Setting |
|---|---|
| Units | 1 Blender unit = 1 design unit (1 px at 100 %, 4 units = 1 mm) |
| Camera | orthographic, looking straight down the panel normal; ortho scale = face width; output at 2× |
| Key | a **Sun** from azimuth 135°, elevation 45°; angle = 2 × `key.angularRadiusRad`; strength = `key.diffuseGain` × π; colour `key.diffuseColour`; **glossy visibility off** |
| Fill | the **world, for diffuse rays**: uniform, colour `fill.colour`, strength `fill.gain` × 0.9775 (the reference fill on a flat face) |
| Studio reflections | the **world, for glossy rays** (Light Path → *Is Glossy Ray*): dim base, ceiling softbox, the key disc (gain `key.gain`, colour `key.reflectionColour`), the rim card low on the right (gain `rim.gain`), dim red below the horizon. Same formulas as `render_rig.cpp` `env()` |
| Bounces | max 2, diffuse 1, glossy 1, no caustics |
| Colour | Standard view transform, linear EXR, then the §3 tone curve and sRGB in post |

No constant in that table was fitted: all come from `tokens/render.tokens.json`.

**Tested:** the L1 reference passes. The Blender scene passes too (Blender 4.2.0 Cycles on Linux, 64 samples, denoised): worst swatch ΔE2000 0.90 (WHITE), GREY 18 = 118.0. The same Blender scene with the key at 60° and the fill at 0.5 fails (GREY 18 = 134, BLUE PLATE ΔE 4.8).

**Reference renderer tests:** Renders of the same panel under the rejected rigs L3 and L4 fail (L3: GREY 18 = 137, ΔE up to 8; L4: GREY 18 = 106).

## 10. Exceptions
A product may break a rule only with the owner's explicit approval, recorded in `review/DECISION_LOG.md` with the reason and scope. The rule then names the exception. There are no silent exceptions.

## 11. Changing this guide
1. Change `tokens/render.tokens.json` and bump its version.
2. Re-render with `tools/light_panel/run.sh` and `tools/light_panel/blender_run.sh`; both must pass.
3. If the owner approves the new look: `python3 tools/light_panel/compare.py tools/light_panel/out/light_panel.png --write-reference`, and replace `reference/light_panel/light_panel_L1.png`.
4. Log the decision.
