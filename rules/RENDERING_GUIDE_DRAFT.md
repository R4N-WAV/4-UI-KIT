# 4 rendering and lighting guide — DRAFT, round 1 (2026-12-12)

**The owner's goal:** "create rendering and lighting guidelines to make all the plugins look consistently made."
Parts stay free per product: no default knobs (see `PARTS_CATALOGUE_DRAFT.md`, now parked).

**The principle:** every 4 plugin is **photographed in the same studio, by the same camera, under the same light, and developed the same way.**
- The objects in front of the camera may differ completely.
- The way they are lit, shadowed, exposed and coloured may not.

**Status:** every rule is *proposed* until the owner confirms it. ★ marks where the owner has to choose.
**Study:**
- `review/round11_light_rigs*.png`: one test panel under four light rigs.
- Scene: `review/parts_study/testpanel.py`.
- Renderer: `review/parts_study/render_rig.cpp`, a study copy of Anbu's renderer with the light rig exposed. Anbu's own file is unchanged.

## 0. What the products do today (from their render code)
| | Anbu | Cry | Thudi | MQ-5 | X |
|---|---|---|---|---|---|
| Renderer | own C++ height-field | Blender 4.2 Cycles | Blender Cycles | Blender Cycles | Blender (3D unit) |
| Camera | orthographic, frontal | frontal, 10° from below with lens shift | orthographic, frontal | orthographic, frontal | perspective 3D object |
| Key | soft, upper left, 45° up | softbox upper left | small, low, warm, upper left | broad, upper left | (not reviewed) |
| Fill | hemisphere + AO | broad, from the viewer | cool, from the right | none (dim world only) | – |
| Rim / extra | low from the right | thin overhead strip | cool, bottom-right | cards right + bottom | – |
| Colour transform | own highlight knee | exposure −1.3 | Standard | AgX (Standard for studies) | – |
| Scale | design units | 1 px ≈ 0.25 mm | – | 1 unit = 1 px | – |

**The four products already share one thing: the key light comes from the upper left.** Everything else differs, and that's what the rules below fix.

## 1. Camera
- **R1.1** Orthographic, looking straight along the panel normal. No perspective, no tilt, no 3D object views.
  - Anbu, Thudi and MQ-5 already work this way.
  - Cry's 10° tilt from below would go.
  - X's 3D cabinet does not fit this rule. ★ The owner decides whether X becomes a flat faceplate or stays an exception.
- **R1.2** Physical scale: **4 px = 1 mm at 100 %**. Parts are modelled at real-world size.
- **R1.3** Assets are rendered at **2× (8 px/mm)** and supersampled, then delivered at 1× and 2×. 3× is added if 300 % hosts need it.

## 2. Light rig (one rig for every product) ★ choose L1–L4 or a mix
| | Key elevation | Key size (angular radius) | Key colour | Fill | Rim |
|---|---|---|---|---|---|
| **L1 Studio 45** (Anbu today) | 45° | 0.11 rad (soft) | warm-neutral (1, 0.96, 0.90) on reflections | 0.34, neutral | 1.1 |
| **L2 Workshop low** | 30° | 0.06 rad (smaller) | warmer (1, 0.93, 0.84) | 0.24 | 0.8 |
| **L3 Soft daylight** | 58° | 0.24 rad (big) | neutral | 0.44 | 0.5 |
| **L4 Cool dark studio** | 40° | 0.10 rad | neutral | 0.20, cool (0.82, 0.88, 1.0) | 1.6 |

These hold whichever rig is chosen:
- **R2.1** Key **azimuth 135°**: from the upper left, so shadows fall to the lower right. This is confirmed by every current product.
- **R2.2** Exactly one key, one fill, and one rim from the low right. Never a light directly overhead along the camera axis: it mirrors straight into the lens on glossy parts (MQ-5's finding).
- **R2.3** A gentle panel-wide fall-off from the softbox: brightest at the upper left, about −15 % at the lower right (Anbu's `light_falloff`). This applies to the whole window, including the top-bar zone, and still has to meet the bar's contrast rule.
- **R2.4** Soft shadows, with ambient occlusion in creases. No hard black shadows.
- **Finding:** the rig changes how materials read. Under L3 the dark anodised knob tops turn grey. So the rig is chosen once, and every material is judged under that rig only.

## 3. Exposure and colour
- **R3.1** Linear workflow: colours are authored in sRGB, converted to linear for rendering, and output as 8-bit sRGB.
- **R3.2** **One tone curve for everything**: linear up to 0.82, then a soft highlight roll-off (Anbu's tanh knee). Blender scenes use the equivalent fixed curve. Never AgX in one product and Standard in another.
- **R3.3** **Exposure is calibrated, not judged by eye:** the GREY 18 patch on the test panel must render at sRGB 118 ± 3 in the key-lit area.
- **R3.4** No colour grading per product: the product's own colours come from its materials, not from post-processing.

## 4. Materials
- **R4.1** Albedo stays within sRGB 20–235. No pure black or pure white surfaces.
- **R4.2** Roughness classes:
  - flock / sand cap: 0.8
  - paint / plate: 0.55–0.7
  - satin anodised: 0.4
  - gloss plastic or glass: 0.06–0.2
- **R4.3** A surface is either metal or not. Satin aluminium is a known case to calibrate on the test panel (round 1 used a 0.45 metal blend to keep it light; to be replaced by a proper environment).
- **R4.4** Darks, lights and metals on a face are derived from that face's plate colour (Cry's palette rule). This is a confirmed preference for Cry and proposed for all products.

## 5. Imperfection budget (the "analog, non-AI" rule)
- **R5.1** Plate grain: albedo variation of 3 % or less, height variation of 0.01 mm or less. It's visible up close and invisible at a glance.
- **R5.2** Mechanical tolerance: parts up to 0.1 mm off-centre and up to 1° rotated (Cry's rule: "real parts are not perfect").
- **R5.3** Wear levels: **0 clean** (Anbu) · **1 handled** (fine dust, slightly chipped pointer paint) · **2 used** (stains, edge wear, like Cry's panel). ★ Does the family allow one wear level, or does each product pick one?
- **R5.4** Never random grime, fake scratches over printing, or glow added for effect.

## 6. Light sources on the panel
- **R6.1** Lamps and LEDs: one amber family (#FFB347 in the top bar, Anbu's lamp #FFB341), with fixed spill: a 2.2 mm and a 7 mm Gaussian, like Anbu's.
- **R6.2** Displays behind glass glow faintly. They light their bezel a little and never light up the whole panel (MQ-5's analog-display study).
- **R6.3** Live-drawn parts (the top bar, Thudi's LCD, meters, vector UI) follow the same light: highlights on the upper-left edges, shadow offsets to the lower right (1 px at 100 %). They must never contradict the render.

## 7. Calibration: how "consistent" is checked
- **R7.1** Every pipeline (Anbu's renderer, each Blender scene) must be able to render the **4 light test panel**.
- **R7.2** Its swatches must match the reference within **ΔE2000 3 or less**, and the GREY 18 patch must meet R3.3. A script will compare them.
- **R7.3** A product's assets are accepted only when its pipeline passes R7.2.

## 8. Next steps
1. The owner chooses the rig (★ section 2), the wear-level rule (★ R5.3) and X's exception (★ R1.1).
2. Build the Blender version of the test panel, and the comparison script.
3. Re-render one product's face (proposal: Cry, the smallest) in the chosen rig as the first proof.
