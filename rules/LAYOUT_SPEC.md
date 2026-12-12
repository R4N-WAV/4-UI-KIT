# 4 face layout: no clipping, and proportion — v1.0.0

**Status:** confirmed 2026-12-12. The owner's words: "No allowed clipping of any element in any design. As well as proportionality being an important thing to understand when creating the layouts. Does everything sit and feel proportional to the rest of the plugin? Or does it just feel randomly placed? Proportionality is important."
The numbers below are delegated to Claude and live in `tokens/layout.tokens.json`.
**Checks:** `tools/face_check.py` F8 (no clipping) and F9 (proportion), from the element boxes in the face description. The top bar and preset menu have their own fit checks, which test the same no-clipping rule.

## 1. No clipping, anywhere (P11)
Nothing is ever cut off: not by the window edge, the bar zone, another element, a list's edge or a screen's bezel. This holds for faces, the top bar, the preset menu and any window a plugin opens.

| Situation | What to do instead |
|---|---|
| A label doesn't fit its slot | Use the typography width ladder (Archivo Expanded → Archivo → Archivo Narrow), a shorter word, or a bigger slot. Never cut a fixed label. |
| A list is taller than its box | Show whole rows only, and scroll. The preset menu's height snaps down to whole rows. |
| A name the user or the preset library supplies is too long | End it in "…": a visible, deliberate shortening, used only for such names (preset names, user text), never for the plugin's own fixed labels. |
| An element runs into the bar zone or past an edge | Move or resize it. The face check fails it (F8). |
| Two elements cut into each other | Separate them, or make one fully contain the other (a section around its controls). Half-overlaps fail F8. |
| A screen's text is wider than the screen | Shorter text or a wider screen. A readout's longest value must fit (`READOUT_SPEC.md`). |

## 2. Proportion (P12)
A face should look designed as a whole: every part sized and placed in relation to the others and to the window, never dropped in at random. Ask of every layout: does everything sit and feel proportional to the rest of the plugin?

**Build it on a few deliberate measures:**
1. **One grid.** Every position and size sits on the 1 mm grid (4 px at the kit's render scale). Off-grid placement reads as accidental. *(F9 checks it.)*
2. **Balanced margins.** Left and right margins are equal. The space between the bar zone and the first element, and the bottom margin, are in balance with each other (neither more than twice the other) and in proportion to the side margins. As a starting point, make margins about 4–6 % of the face width. *(F9 checks left = right and the vertical balance.)*
3. **A spacing rhythm.** Use a few spacing values on purpose: for example a base gap *g* inside a group and *2g* between groups. Related things sit closer than unrelated ones, so groups read without boxes. *(F9 flags more than three different gaps between neighbours.)*
4. **Clear size steps.** Controls are either the same size or clearly different: at least 1.2× apart, in a short series tied to their importance (the main control largest, P2). Near-identical sizes (56 next to 60 px) look like mistakes. *(F9 checks it.)*
5. **Shared lines.** Controls in a row share a centre line (or a top or bottom line). Columns share centres. Labels sit at the same distance from their controls across the face. *(F9 checks rows of controls.)*
6. **Balance of weight.** The visual weight (large controls, displays, dark or bright areas) is balanced around the face's centre, or deliberately off it with a reason, for example one large display on the left balanced by a column of controls on the right.
7. **The window's own proportion.** Choose the window's aspect ratio for the content: a strip (the 460 px minimum) flows top to bottom; a wide face flows left to right. Don't stretch a layout made for one into the other.
8. **Check it by eye as well.** Squint at the face: do the groups and the main control read at once? Mirror it left to right: does it still feel balanced? Lay the 1 mm grid over it. The automatic checks catch the obvious; judgement does the rest.

## 3. The face description
The face check needs every element with its box in px (window coordinates, before the bar is drawn):
```json
"elements": [
  {"name": "Formant section", "kind": "section", "box": [40, 64, 440, 216]},
  {"name": "Pitch", "kind": "control", "box": [200, 96, 120, 120]}
]
```
`kind` is `control`, `display`, `section`, `label`, `wordmark` or `other`. Size steps and row alignment are checked between `control`s; a `section` may contain other elements. See `tools/face_check_example.json`.
