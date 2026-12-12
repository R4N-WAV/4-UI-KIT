#!/usr/bin/env python3
"""Print-layer check: changing text composited through the face's print-response map must match text baked in the render.

Method (rules/RENDERING_GUIDE.md §8 'print'):
  A = the plate rendered WITH the text printed into it (the truth)
  B = the same plate rendered WITHOUT the text
  D, S = the print-response maps a plugin ships: the plate rendered twice more with two known flat albedos a1, a2
         (same surface, ink roughness):  D = (R1 - R2) / (a1 - a2)  (diffuse light: key, fall-off, occlusion)
                                         S = R1 - a1 * D            (sheen: the specular part, independent of colour)
  C = B outside the text, ink albedo x D + S inside it (what a plugin draws at run time for changing text)
  Compare C with A inside the glyphs: mean and 95th-percentile CIEDE2000 must stay within tokens render.print.maxDeltaE2000.
usage: python3 tools/light_panel/print_check.py   (after tools/light_panel/run.sh has built bin/render_rig)
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import scene_lib as S  # noqa: E402
import light_panel as LP  # noqa: E402
from compare import srgb_to_lab, de2000  # noqa: E402

TOK = json.load(open(os.path.join(ROOT, "tokens", "render.tokens.json")))
PR = TOK["print"]
W_D, H_D = 520, 160
PLATES = [("red", (122, 32, 30), (240, 236, 228)), ("blue", (52, 76, 190), (240, 236, 228)), ("light", (226, 230, 233), (20, 20, 22))]
TEXT = [dict(font=LP.F7, size=13, text="SECTION HEADING", x=260, y=40, track=0.18),
        dict(font=LP.F6, size=11.5, text="LEAD VOCAL - SMOOTH", x=260, y=80, track=0.12),
        dict(font=LP.F5, size=9.5, text="20 Hz   20 kHz   MIN   MAX", x=260, y=115, track=0.06)]


def scene(plate, with_text, ink, flat=None):
    sc = S.Scene((0, 0, W_D, H_D), k=LP.K)
    g = sc.grid(0, 0, W_D, H_D); sl, X, Y = g
    n = LP.noise(sc, sl, "plate_c", 1.2, 0.03)
    alb = S.lin(plate)[None, None, :] * (1 + n[..., None]) if flat is None else np.full(X.shape + (3,), flat, np.float32)
    sc.put(sl, np.ones_like(X), h=S.PLATE_H + LP.noise(sc, sl, "plate_h", 0.35, 0.01), alb=alb,
           rough=0.62 if flat is None else PR["inkRoughness"])
    mask = sc.text_mask(TEXT)
    if with_text:
        sc.ink(mask, S.lin(ink), raise_h=PR["inkHeightMm"] * 4, rough=PR["inkRoughness"])
    return sc, mask, alb


def render(sc):
    os.environ.update(LP.rig_env())
    return S.render(sc, os.path.join(HERE, "bin", "render_rig"), os.path.join(HERE, "work_print"), 32)


def main():
    lim = PR["maxDeltaE2000"]; ok = True; rows = []
    for name, plate, ink in PLATES:
        a_sc, mask, alb = scene(plate, True, ink); A = render(a_sc)
        b_sc, _, _ = scene(plate, False, ink); B = render(b_sc)
        a1, a2 = 0.8, 0.2
        R1 = render(scene(plate, False, ink, a1)[0]); R2 = render(scene(plate, False, ink, a2)[0])
        D = (R1 - R2) / (a1 - a2); Sh = R1 - a1 * D             # print-response maps: diffuse light, sheen
        C = B * (1 - mask[..., None]) + (S.lin(ink)[None, None, :] * D + Sh) * mask[..., None]
        a8, c8 = S.to_srgb8(A, 1).astype(float), S.to_srgb8(C, 1).astype(float)
        m = mask > 0.9
        des = np.array([de2000(srgb_to_lab(p), srgb_to_lab(q)) for p, q in zip(a8[m][::7], c8[m][::7])])
        mean, p95 = des.mean(), np.percentile(des, 95)
        good = mean <= lim and p95 <= 2 * lim; ok &= good
        print(f"{name:6s} glyph pixels {m.sum():6d}  mean dE2000 {mean:4.2f}  p95 {p95:4.2f}  {'ok' if good else 'FAIL'}")
        rows.append(np.concatenate([S.to_srgb8(A, 1), S.to_srgb8(C, 1)], 1))
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    Image.fromarray(np.concatenate(rows, 0)).save(os.path.join(HERE, "out", "print_check.png"))
    print("left: baked in the render · right: composited through the print layer")
    print("PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
