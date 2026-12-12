#!/usr/bin/env python3
"""Face check: does a rendered plugin face follow the 4 UI KIT face rules?

usage: python3 tools/face_check.py <face.png> <face.json>   -> report, exit 1 on any FAIL

<face.png>  the face as rendered at 1x (logical px), WITHOUT the top bar drawn on it, full window size.
<face.json> the face description (example: tools/face_check_example.json):
  { "product": "Cry", "inkMode": "light", "plateSample": [480, 200, 60, 30], "plateBase": "#3d55c9", "wearLevel": 1,
    "renderPipeline": "blender-4.2", "lightPanel": "PASS",
    "texts": [ {"text": "PITCH", "role": "controlLabel", "family": "Archivo Expanded", "size": 11.5, "weight": 600, "kind": "print"} ] }

Checks (rules: TOP_BAR_SPEC §6, RENDERING_GUIDE §5/§7/§9, PANEL_TYPOGRAPHY_SPEC):
  F1 bar-zone contrast for the declared ink mode (95 % of pixels, bar shade applied)
  F2 bar zone clear of structures (no labels, screws or artwork in the bar zone: barRows x 40 px, from the top)
  F3 plate reaches the top edge (bar zone matches the declared plate colour, no separate frame)
  F4 window tall enough (no minimum width; the bar wraps onto barRows rows in narrow windows)
  F5 every face text uses an allowed role, Archivo width, size and weight
  F6 every face text is print in the render or a display (never an overlay)
  F7 wear level declared (0, 1 or 2) and the render pipeline passed the light test panel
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


def shade_alpha(mode, H):
    """the bar's legibility shade: a vertical gradient from shadeTop to transparent, as (rgb, alpha) per row"""
    import re
    s = BAR["inkModes"][mode]["shadeTop"]
    r, g, b, a = [float(x) for x in re.findall(r"[\d.]+", s)]
    rows = np.linspace(a, 0, H)
    return np.array([r, g, b]) / 255.0, rows


def check(img_path, desc):
    out = []
    add = lambda k, ok, msg: out.append((k, ok, msg))
    im = np.asarray(Image.open(img_path).convert("RGB"), float)
    H, W = im.shape[:2]
    rows = int(desc.get("barRows", 1))   # TopBar::getRows() for this width, or data-rows of the reference page
    zone_h = BAR["plate"]["zoneHeight"] * rows
    mode = desc.get("inkMode", "light")
    zone = im[:zone_h]

    # F1 contrast with the shade applied
    col, alpha = shade_alpha(mode, zone_h)
    zl = lin(zone)
    shaded = zl * (1 - alpha[:, None, None]) + lin(col * 255)[None, None, :] * alpha[:, None, None]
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
    mh = PM["sheet"]["minWindowHeight"] + (rows - 1) * BAR["geometry"]["rowHeight"]
    add("F4 window size", W >= 1 and H >= mh, f"{W} x {H} (any width; with a {rows}-row bar at least {mh} tall"
        + (f"; narrow windows need more for the preset menu: reference/preset_menu/fitcheck.js)" if W < PM["sheet"]["narrowBelowWindowWidth"] else ")"))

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
