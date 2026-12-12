#!/usr/bin/env python3
"""Check a render of the 4 light test panel against the reference.

usage:  python3 tools/light_panel/compare.py <render.png>             -> PASS/FAIL, exit 0/1
        python3 tools/light_panel/compare.py <render.png> --write-reference   (owner-approved changes only)
Measures the mean sRGB of the inner 60 % of each swatch, converts to CIELAB (D65) and reports CIEDE2000
against reference/light_panel/reference_swatches.json. Also checks the GREY 18 exposure target.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
TOK = json.load(open(os.path.join(ROOT, "tokens", "render.tokens.json")))
REF = os.path.join(ROOT, TOK["calibration"]["reference"])


def boxes():
    from light_panel import swatch_boxes
    return swatch_boxes()


def srgb_to_lab(c):
    c = np.asarray(c, float) / 255.0
    l = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
    x, y, z = M @ l / np.array([0.95047, 1.0, 1.08883])
    f = lambda t: t ** (1 / 3) if t > (6 / 29) ** 3 else t / (3 * (6 / 29) ** 2) + 4 / 29
    fx, fy, fz = f(x), f(y), f(z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def de2000(l1, l2):
    L1, a1, b1 = l1; L2, a2, b2 = l2
    C1, C2 = math.hypot(a1, b1), math.hypot(a2, b2); Cb = (C1 + C2) / 2
    G = 0.5 * (1 - math.sqrt(Cb ** 7 / (Cb ** 7 + 25 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p, h2p = math.degrees(math.atan2(b1, a1p)) % 360, math.degrees(math.atan2(b2, a2p)) % 360
    dLp, dCp = L2 - L1, C2p - C1p
    dhp = 0 if C1p * C2p == 0 else (h2p - h1p if abs(h2p - h1p) <= 180 else h2p - h1p - 360 if h2p > h1p else h2p - h1p + 360)
    dHp = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dhp / 2))
    Lbp, Cbp = (L1 + L2) / 2, (C1p + C2p) / 2
    hbp = h1p + h2p if C1p * C2p == 0 else ((h1p + h2p) / 2 if abs(h1p - h2p) <= 180 else (h1p + h2p + 360) / 2 if h1p + h2p < 360 else (h1p + h2p - 360) / 2)
    T = 1 - 0.17 * math.cos(math.radians(hbp - 30)) + 0.24 * math.cos(math.radians(2 * hbp)) + 0.32 * math.cos(math.radians(3 * hbp + 6)) - 0.20 * math.cos(math.radians(4 * hbp - 63))
    SL = 1 + 0.015 * (Lbp - 50) ** 2 / math.sqrt(20 + (Lbp - 50) ** 2); SC = 1 + 0.045 * Cbp; SH = 1 + 0.015 * Cbp * T
    RT = -2 * math.sqrt(Cbp ** 7 / (Cbp ** 7 + 25 ** 7)) * math.sin(math.radians(60 * math.exp(-((hbp - 275) / 25) ** 2)))
    return math.sqrt((dLp / SL) ** 2 + (dCp / SC) ** 2 + (dHp / SH) ** 2 + RT * (dCp / SC) * (dHp / SH))


def measure(path):
    im = np.asarray(Image.open(path).convert("RGB"), float)
    return {n: [round(float(v), 2) for v in im[y0:y1, x0:x1].reshape(-1, 3).mean(0)] for n, (x0, y0, x1, y1) in boxes().items()}


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    m = measure(sys.argv[1])
    if "--write-reference" in sys.argv:
        os.makedirs(os.path.dirname(REF), exist_ok=True)
        json.dump({"rig": TOK["rig"]["id"], "renderTokensVersion": TOK["version"], "swatchesSrgb": m}, open(REF, "w"), indent=1)
        print("reference written:", REF); return
    ref = json.load(open(REF))["swatchesSrgb"]
    lim = TOK["calibration"]["maxDeltaE2000"]; ok = True
    for n, v in m.items():
        d = de2000(srgb_to_lab(ref[n]), srgb_to_lab(v)); ok &= d <= lim
        print(f"{n:12s} sRGB {v}  ref {ref[n]}  dE2000 {d:5.2f}  {'ok' if d <= lim else 'FAIL'}")
    ex = TOK["colour"]["exposureCheck"]; g = float(np.mean(m[ex["patch"]]))
    eok = abs(g - ex["targetSrgb"]) <= ex["tolerance"]; ok &= eok
    print(f"exposure: {ex['patch']} = {g:.1f} (target {ex['targetSrgb']} +/- {ex['tolerance']})  {'ok' if eok else 'FAIL'}")
    print("PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
