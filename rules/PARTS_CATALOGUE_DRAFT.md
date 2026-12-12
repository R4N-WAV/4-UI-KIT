# 4 parts catalogue — PARKED (2026-12-12)

> **Parked by the owner:** "maybe not create default knobs, but instead create rendering and lighting guidelines". Consistency is now handled by `RENDERING_GUIDE_DRAFT.md`. This file is kept as reference: the inch size series and the knob study may still be useful.

## Original draft (round 1)

**The owner's principle:** "real analog hardware doesn't have the ability to craft a billion dozen unique knobs as we do. they had standard different type of knobs, sizes, switches, etc. real electronic parts, and had to work around that."

**So:**
- 4 plugins are built only from a short catalogue of standard parts, like a hardware maker buying from a parts list.
- A product may arrange the parts however it likes, but it can't invent a new knob, switch or lamp.
- A new part enters the catalogue (with a part number) only after the owner approves it, and then every product may use it.

**Status:** everything below is **proposed** unless marked confirmed. Visual study: `review/round10_knobs_*.png` (renderer: Anbu's height-field renderer, one light, upper left).

## 1. Physical scale
- **4 logical px = 1 mm** at 100 % host scale. This is the scale Cry's render already used ("1 px ≈ 0.25 mm").
- Every part has a real size in millimetres or inches, and its pixel size follows from that.

## 2. Standard sizes (one series for every round part)
Real knobs are sold in inch sizes, so the catalogue uses four of them:

| Size | Inch | mm | px at 100 % | Existing knob it matches |
|---|---|---|---|---|
| S | 3/8″ | 9.5 | 38 | Anbu NOISE (40) |
| M | 9/16″ | 14.3 | 57 | Anbu INPUT / OUTPUT / MIX (54) |
| L | 3/4″ | 19.1 | 76 | Cry PITCH (72) |
| XL | 1″ | 25.4 | 102 | Anbu PEAK REDUCTION (98) |

- No other diameters.
- A face uses **at most three sizes**.
- The **main control is one size larger** than anything else on the face. This is the owner's Isai lesson: no rows of identical small knobs.

## 3. Part classes (what kinds of parts exist)
One part per job. A job never gets a second look-alike part.

| Class | Job | Candidates in the round-1 study | Decided? |
|---|---|---|---|
| **K: pot knob** | continuous parameter, end-stopped, 300° travel | K1 knurl (Anbu's), K2 facet (Cry's), K3 collet | **open: pick one family** |
| **S: selector** | stepped choice, 2–12 positions | S1 pointer (bakelite style), sizes M, L, XL | open |
| **E: encoder** | endless: browse, data entry | E1 wheel (spun aluminium, finger dimple), sizes L, XL | open |
| **T: trim** | set-and-forget, rarely touched | T1 slotted trimmer, 1/4″ (25 px) | open |
| **W: switch** | 2–3 position toggle | (round 2: bat lever like Cry FORMANT, rocker like Anbu AUTO GAIN) | not studied |
| **B: push key** | momentary or latching key, with or without a lamp | (round 2: Anbu's keys, MQ-5's, Thudi's soft keys) | not studied |
| **L: lamp** | status light | the bar's 75° LED is already fixed; panel lamps in round 2 | not studied |
| **F: fader** | linear travel | (round 2: Anbu COLOR fader) | not studied |
| **M: meter** | level / reduction | (round 3: Anbu's VU, LED ladders) | not studied |
| **D: display** | text, pages, values | (round 3: Thudi's LCD, which the owner loved) | not studied |
| **P: print** | scales, labels, numbers | the round-1 study uses one standard tick scale (11 ticks, longer at ends and centre) | not studied |
| **X: hardware** | screws, bezels | (round 3) | not studied |

## 4. Rules for every part (proposed)
1. **Same light, same renderer**: soft key light from the upper left, shadows to the lower right. Every part is rendered in the same setup.
2. **Colour comes from the plate** unless the part is a real "bought" material (black plastic, aluminium, nickel, bakelite). This shows in round 1:
   - K2 facet takes the plate's hue (red-black on Anbu, blue-black on Cry).
   - K1 knurl and K3 collet stay neutral.
3. **Pointers are painted or engraved in the panel ink**, never coloured per product.
4. **Real travel:**
   - pots turn 300° (like a real potentiometer)
   - selectors have detents
   - encoders turn endlessly
   - a part never moves in a way its real counterpart can't.
5. **Wear and tolerance stay subtle**: parts a hair off-centre, light grain. No fake grime.
6. **Part numbers are permanent**: K1-M means the knurl knob in size M in every product, forever. A redesign gets a new number.

## 5. Where this goes next
- **Round 1 (now):** the rotary parts. Pick the pot-knob family; confirm the size series and the selector, encoder and trimmer.
- **Round 2:** switches, push keys, lamps, faders.
- **Round 3:** meters, displays, print/scales, screws and bezels.
- **Then:** tokens (`tokens/parts.tokens.json`), a reference render of every part number, and the frame-by-frame knob assets a plugin uses.
