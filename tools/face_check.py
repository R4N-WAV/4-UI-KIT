#!/usr/bin/env python3
"""Face check: does a rendered plugin face follow the 4 UI KIT face rules?

usage: python3 tools/face_check.py <face.png> <face.json>   -> report, exit 1 on any FAIL

<face.png>  the face as rendered at 1x (logical px), WITHOUT the top bar drawn on it, full window size.
<face.json> the face description (example: tools/face_check_example.json):
  { "product": "Cry", "inkMode": "light", "plateSample": [480, 200, 60, 30], "plateBase": "#3d55c9", "wearLevel": 1,
    "renderPipeline": "blender-4.2", "lightPanel": "PASS",
    "texts": [ {"text": "PITCH", "role": "controlLabel", "family": "Archivo Expanded", "size": 11.5, "weight": 600, "kind": "print"} ] }

Checks (rules: TOP_BAR_SPEC §6, RENDERING_GUIDE §5/§7/§9, PANEL_TYPOGRAPHY_SPEC):
  F1 bar-zone contrast for the declared ink mode (95 % of pixels, through the bar's glass: blur, tint, sheen, shade)
  F2 bar zone clear of structures (no labels, screws or artwork in the bar zone: barRows x 40 px, from the top)
  F3 plate reaches the top edge (bar zone matches the declared plate colour, no separate frame)
  F4 window size: at least 460 px wide (a 500-series strip); tall enough for the preset menu under a 1- or 2-row bar
  F5 every face text uses an allowed role, Archivo width, size and weight
  F6 every face text is print in the render or a display (never an overlay)
  F7 wear level declared (0, 1 or 2) and the render pipeline passed the light test panel
  F8 no clipping: every declared element whole, inside the window, clear of the bar zone, never half over another
  F9 proportion: balanced margins, 1 mm grid, a few spacing values, sizes equal or clearly different, rows aligned
The top bar itself is not checked here: it is separate from the face rules.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAR = json.load(open(os.path.join(ROOT, "tokens", "top_bar.tokens.json")))
TY = json.load(open(os.path.join(ROOT, "tokens", "typography.tokens.json")))
RE = json.load(open(os.path.join(ROOT, "tokens", "render.tokens.json")))
PM = json.load(open(os.path.join(ROOT, "tokens", "preset_menu.tokens.json")))
LT = json.load(open(os.path.join(ROOT, "tokens", "layout.tokens.json")))

EDGE_THRESHOLD = 0.12      # gradient magnitude (0..1 gamma-encoded brightness per px) that counts as a drawn edge, not plate grain
EDGE_MAX_SHARE = 0.004     # at most 0.4 % of bar-zone pixels may be such edges
PLATE_MAX_DE = 12.0        # mean bar-zone colour vs declared plate colour (CIE76), beyond = a different surface


def lin(c):
    c = np.asarray(c, float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lum(rgb_lin):
    return rgb_lin @ np.array([0.2126, 0.7152, 0.0722])


def lab(rgb):
    l = lin(rgb)
    M = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
    xyz = l @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def hexrgb(h):
    h = h.lstrip("#"); return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def rgba(css):
    import re
    r, g, b, a = [float(x) for x in re.findall(r"[\d.]+", css)]
    return np.array([r, g, b]), a


def glass(zone, mode, bar_h):
    """the bar zone as the bar shows it (TOP_BAR_SPEC section 1): the face blurred by glassBlur, then the glass tint,
    the sheen and the legibility shade, composited like the browser (in sRGB values)"""
    from scipy.ndimage import gaussian_filter
    C, M = BAR["colour"], BAR["inkModes"][mode]
    out = np.stack([gaussian_filter(zone[..., k], C["glassBlur"], mode="nearest") for k in range(3)], -1)
    H, W = out.shape[:2]
    over = lambda img, col, a: img + (col[None, None, :] - img) * a[..., None]
    col, a = rgba(M["glassFill"])
    out = over(out, col, np.full((H, W), a))
    col, a = rgba(M["glassSheen"])
    ang = np.radians(C["glassSheenAngleDeg"]); d = np.array([np.sin(ang), -np.cos(ang)])
    ln = abs(W * d[0]) + abs(bar_h * d[1]); p0 = np.array([W / 2, bar_h / 2]) - d * ln / 2
    yy, xx = np.mgrid[0:H, 0:W] + 0.5
    t = np.clip(((xx - p0[0]) * d[0] + (yy - p0[1]) * d[1]) / (ln * C["glassSheenStop"]), 0, 1)
    out = over(out, col, a * (1 - t))
    col, a = rgba(M["shadeTop"])
    out = over(out, col, a * np.clip(1 - yy / bar_h, 0, 1))
    return out


def check(img_path, desc):
    out = []
    add = lambda k, ok, msg: out.append((k, ok, msg))
    im = np.asarray(Image.open(img_path).convert("RGB"), float)
    H, W = im.shape[:2]
    rows = int(desc.get("barRows", 1))   # TopBar::getRows() for this width, or data-rows of the reference page
    zone_h = BAR["plate"]["zoneHeight"] * rows
    mode = desc.get("inkMode", "light")
    zone = im[:zone_h]

    # F1 contrast through the bar's glass (blur, tint, sheen, shade)
    shaded = lin(glass(zone, mode, zone_h))
    L = lum(shaded).ravel()
    cov = BAR["plate"]["coverage"]
    if mode == "light":
        lim = BAR["plate"]["maxLuminanceForLightInk"]; share = (L <= lim).mean()
        worst = np.percentile(L, 100 * cov); contrast = 1.05 / (worst + 0.05)
    else:
        lim = BAR["plate"]["minLuminanceForDarkInk"]; share = (L >= lim).mean()
        worst = np.percentile(L, 100 * (1 - cov)); contrast = (worst + 0.05) / 0.05
    add("F1 bar-zone contrast", share >= cov, f"{share*100:.1f} % of pixels pass ({mode} ink, need {cov*100:.0f} %); 95th-percentile contrast {contrast:.1f}:1")

    # F2 bar zone clear
    g = (zone / 255.0) @ np.array([0.2126, 0.7152, 0.0722])     # perceptual (gamma-encoded) brightness: grain reads the same on dark and light plates
    gy, gx = np.gradient(g)
    mag = np.hypot(gx, gy)[2:-2, 2:-2]
    edges = (mag > EDGE_THRESHOLD).mean()
    add("F2 bar zone clear", edges <= EDGE_MAX_SHARE, f"{edges*100:.2f} % edge pixels (max {EDGE_MAX_SHARE*100:.1f} %)")

    # F3 plate reaches the top edge
    if "plateSample" in desc:          # preferred: a patch of the real plate, [x, y, w, h] in the face image
        x, y, w, h = desc["plateSample"]; ref = lab(im[y:y + h, x:x + w].reshape(-1, 3)).mean(0); src = f"plate sample {desc['plateSample']}"
    elif "plateBase" in desc:
        ref = lab(np.array(hexrgb(desc["plateBase"]), float)); src = f"declared plate colour {desc['plateBase']}"
    else:
        ref = None
    if ref is not None:
        d = np.linalg.norm(lab(zone.reshape(-1, 3)).mean(0) - ref)
        add("F3 plate reaches the top", d <= PLATE_MAX_DE, f"bar zone vs {src}: ΔE {d:.1f} (max {PLATE_MAX_DE:.0f})")
    else:
        add("F3 plate reaches the top", False, "neither plateSample nor plateBase declared")

    # F4 window size
    mw = PM["sheet"]["minWindowWidth"]
    mh = PM["sheet"]["minWindowHeight"] if rows == 1 else PM["sheet"]["minWindowHeightTwoRowBar"]
    add("F4 window size", W >= mw and H >= mh and rows <= BAR["geometry"]["maxRows"], f"{W} x {H} (min {mw} wide; with a {rows}-row bar at least {mh} tall)")

    # F5 / F6 texts
    roles = TY["roles"]; widths = [s["name"] for s in TY["widthLadder"]]
    bad5, bad6 = [], []
    for t in desc.get("texts", []):
        k = t.get("kind")
        if k not in ("print", "display"):
            bad6.append(f'"{t.get("text")}" is {k or "undeclared"}')
        if k == "display":
            continue                       # screens are free (typography spec §2)
        r = roles.get(t.get("role"))
        if not r:
            bad5.append(f'"{t.get("text")}": unknown role {t.get("role")}'); continue
        if t.get("family") not in widths: bad5.append(f'"{t["text"]}": family {t.get("family")}')
        if abs(float(t.get("size", 0)) - r["size"]) > 0.01: bad5.append(f'"{t["text"]}": size {t.get("size")} (role {r["size"]})')
        if int(t.get("weight", 0)) != r["weight"]: bad5.append(f'"{t["text"]}": weight {t.get("weight")} (role {r["weight"]})')
    n = len(desc.get("texts", []))
    add("F5 panel typography", not bad5 and n > 0, "; ".join(bad5) if bad5 else f"{n} texts checked" if n else "no texts declared")
    add("F6 print rule", not bad6, "; ".join(bad6) if bad6 else "all texts are print or display")

    # F7 declarations
    wl = desc.get("wearLevel")
    ok7 = wl in (0, 1, 2) and desc.get("lightPanel") == "PASS" and bool(desc.get("renderPipeline"))
    add("F7 render declarations", ok7, f"wear level {wl}, pipeline {desc.get('renderPipeline')}, light panel {desc.get('lightPanel')}")

    els = [e for e in desc.get("elements", []) if len(e.get("box", [])) == 4]
    if not els:
        add("F8 no clipping", False, "no elements declared (list every control, display, section and wordmark with its box)")
        add("F9 proportion", False, "no elements declared")
        return out
    for e in els:
        e["_b"] = [float(v) for v in e["box"]]
    x0 = lambda e: e["_b"][0]; y0 = lambda e: e["_b"][1]
    x1 = lambda e: e["_b"][0] + e["_b"][2]; y1 = lambda e: e["_b"][1] + e["_b"][3]
    contains = lambda a, b: a is not b and x0(a) <= x0(b) and y0(a) <= y0(b) and x1(a) >= x1(b) and y1(a) >= y1(b)
    nm = lambda e: e.get("name", "?")

    # F8 no clipping: inside the window, below the bar zone, never half over another element
    bad8 = []
    for e in els:
        if x0(e) < 0 or y0(e) < 0 or x1(e) > W or y1(e) > H: bad8.append(f"{nm(e)} runs past the window edge")
        elif y0(e) < zone_h: bad8.append(f"{nm(e)} reaches into the bar zone (top {zone_h} px)")
    for i, a in enumerate(els):
        for b in els[i + 1:]:
            ix = min(x1(a), x1(b)) - max(x0(a), x0(b)); iy = min(y1(a), y1(b)) - max(y0(a), y0(b))
            if ix > 0 and iy > 0 and not contains(a, b) and not contains(b, a):
                bad8.append(f"{nm(a)} and {nm(b)} overlap (one cuts the other)")
    add("F8 no clipping", not bad8, "; ".join(bad8) if bad8 else f"{len(els)} elements whole, inside the window and clear of the bar zone")

    # F9 proportion: margins, grid, spacing rhythm, size steps, alignment (rules/LAYOUT_SPEC.md)
    bad9, g = [], LT["grid"]
    for e in els:
        if any(abs(v / g - round(v / g)) * g > LT["gridTolerance"] for v in (x0(e), y0(e), x1(e), y1(e))):
            bad9.append(f"{nm(e)} is off the {g} px (1 mm) grid")
    top = [e for e in els if not any(contains(o, e) for o in els)]
    L, R = min(map(x0, top)), W - max(map(x1, top))
    T, B = min(map(y0, top)) - zone_h, H - max(map(y1, top))
    if abs(L - R) > LT["marginTolerance"]: bad9.append(f"side margins differ: left {L:.0f}, right {R:.0f}")
    if max(T, B) / max(min(T, B), 1) > LT["verticalBalanceMaxRatio"]: bad9.append(f"top space {T:.0f} vs bottom margin {B:.0f} out of balance")
    same_row = lambda a, b: (min(y1(a), y1(b)) - max(y0(a), y0(b))) >= LT["sameRowOverlap"] * min(a["_b"][3], b["_b"][3])
    gaps = set()
    for e in top:
        right = [o for o in top if o is not e and same_row(e, o) and x0(o) >= x1(e)]
        if right:
            gap = min(x0(o) for o in right) - x1(e)
            gaps.add(round(gap / LT["gapRounding"]) * LT["gapRounding"])
    if len(gaps) > LT["maxDistinctGaps"]: bad9.append(f"{len(gaps)} different gaps between neighbours ({sorted(gaps)}): use a few on purpose")
    parent = lambda e: min((o for o in els if contains(o, e)), key=lambda o: o["_b"][2] * o["_b"][3], default=None)
    ctr = [e for e in els if e.get("kind") == "control"]
    for i, a in enumerate(ctr):
        for b in ctr[i + 1:]:
            wa, wb = a["_b"][2], b["_b"][2]
            if abs(wa - wb) > LT["sizeEqualTolerance"] and max(wa, wb) / min(wa, wb) < LT["sizeStepMinRatio"]:
                bad9.append(f"{nm(a)} ({wa:.0f}) and {nm(b)} ({wb:.0f}) are nearly the same size: make them equal or clearly different")
            if same_row(a, b) and parent(a) is parent(b):
                t = LT["alignTolerance"]
                if min(abs((y0(a) + y1(a)) - (y0(b) + y1(b))) / 2, abs(y0(a) - y0(b)), abs(y1(a) - y1(b))) > t:
                    bad9.append(f"{nm(a)} and {nm(b)} share a row but no centre, top or bottom line")
    add("F9 proportion", not bad9, "; ".join(bad9) if bad9 else f"margins {L:.0f}/{R:.0f}, top/bottom {T:.0f}/{B:.0f}, gaps {sorted(gaps)}")
    return out


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    desc = json.load(open(sys.argv[2]))
    res = check(sys.argv[1], desc)
    print(f"Face check: {desc.get('product', '?')}  ({os.path.basename(sys.argv[1])})")
    for k, ok, msg in res:
        print(f"  {'ok  ' if ok else 'FAIL'} {k}: {msg}")
    bad = sum(not ok for _, ok, _ in res)
    print("PASS" if not bad else f"FAIL ({bad})"); sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
