#!/usr/bin/env python3
"""4 light test panel: one panel with every surface type a 4 plugin face uses, rendered in the 4 Studio rig.

It is the calibration target of rules/RENDERING_GUIDE.md: any render pipeline (this height-field renderer,
a Blender scene, ...) must reproduce its swatches within tokens/render.tokens.json calibration.maxDeltaE2000.

usage:  python3 tools/light_panel/light_panel.py [out.png] [--samples N]
needs:  tools/light_panel/bin/render_rig (build: tools/light_panel/run.sh) and fonts (tools/fetch_fonts.sh)
"""
import argparse
import json
import math
import os
import sys
import zlib

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import scene_lib as S  # noqa: E402

TOK = json.load(open(os.path.join(ROOT, "tokens", "render.tokens.json")))
FONTS = os.path.join(HERE, "fonts")
F5, F6, F7 = (os.path.join(FONTS, f"BarlowSemiCondensed-{w}.ttf") for w in (500, 600, 700))
P = S.PLATE_H
INK = (232, 224, 206)
K = 2.0                                   # render px per design unit (design unit = 1 px at 100 %; 4 units = 1 mm)
W_D, H_D = 900, 420

# swatches: name, sRGB albedo, roughness, metal  (positions are fixed: compare.py measures them)
SWATCHES = [("WHITE", (230, 228, 224), 0.7, 0.0), ("GREY 18", (118, 118, 118), 0.7, 0.0), ("BLACK", (20, 20, 20), 0.7, 0.0),
            ("ALUMINIUM", (190, 190, 192), 0.34, 0.45), ("GLOSS BLACK", (16, 16, 16), 0.12, 0.0),
            ("RED PLATE", (122, 32, 30), 0.62, 0.0), ("BLUE PLATE", (52, 76, 190), 0.62, 0.0)]
SW_X0, SW_DX, SW_W, SW_Y0, SW_Y1 = 40, 120, 96, 290, 350


def swatch_boxes(k=K):
    """inner 60 % of each swatch, in output pixels"""
    out = {}
    for i, (name, *_r) in enumerate(SWATCHES):
        x0 = SW_X0 + i * SW_DX
        mx, my = 0.2 * SW_W, 0.2 * (SW_Y1 - SW_Y0)
        out[name] = [int((x0 + mx) * k), int((SW_Y0 + my) * k), int((x0 + SW_W - mx) * k), int((SW_Y1 - my) * k)]
    return out


_N = {}
def noise(sc, sl, name, sigma_u, amp):
    key = (name, sc.k, sc.W, sc.H)
    if key not in _N:
        rng = np.random.default_rng(zlib.crc32(name.encode()))
        n = ndimage.gaussian_filter(rng.standard_normal((sc.H, sc.W)).astype(np.float32), max(0.5, sigma_u * sc.k))
        _N[key] = n / (n.std() + 1e-9)
    return _N[key][sl] * amp


def ticks(sc, cx, cy, R, n=11, sweep=300.0):
    g = sc.grid(cx - R - 12, cy - R - 12, cx + R + 12, cy + R + 12); sl, X, Y = g
    dx, dy = X - cx, Y - cy
    m = np.zeros_like(X)
    for i in range(n):
        a = math.radians(-sweep / 2 + sweep * i / (n - 1)); long = i in (0, n // 2, n - 1)
        r0, r1 = R + 2.5, R + (8.5 if long else 6.0)
        u = dx * math.sin(a) - dy * math.cos(a); v = dx * math.cos(a) + dy * math.sin(a)
        m = np.maximum(m, sc.cov(np.maximum(np.abs(v) - (0.9 if long else 0.6), np.maximum(r0 - u, u - r1))))
    full = np.zeros((sc.H, sc.W), np.float32); full[sl] = m
    sc.ink(full, S.lin(INK), raise_h=0.02)


def knob_facet(sc, cx, cy, D, ang, plate_col, n=9):
    """faceted knob (nine facets, V grooves, sand cap, painted pointer): a test object, not a standard part"""
    R = D / 2; Rc = 0.72 * R
    g = sc.grid(cx - R - 2, cy - R - 2, cx + R + 2, cy + R + 2); sl, X, Y = g
    dx, dy = X - cx, Y - cy; r = np.hypot(dx, dy); th = np.arctan2(dx, -dy)
    a = math.radians(ang); seg = 2 * math.pi / n
    t = np.mod(th - a, seg) - seg / 2
    rs = R * math.cos(seg / 2) / np.cos(t) - (0.03 * D) * np.clip(1 - (seg / 2 - np.abs(t)) / 0.06, 0, 1)
    skirt = sc.cov(r - rs)
    s = np.clip((rs - r) / (0.12 * D), 0, 1)
    hs = P + 0.14 * D * (1 - (1 - s) ** 2)
    cap = sc.cov(r - Rc)
    e = np.clip((r - (Rc - 0.04 * D)) / (0.04 * D), 0, 1)
    h = hs * (1 - cap) + (P + 0.26 * D - 0.03 * D * e ** 2) * cap
    tint = lambda k: S.lin(tuple(np.clip(np.asarray(plate_col, float) * k, 0, 255)))
    sc.put(sl, skirt, h=h, alb=tint(0.22), rough=0.35)
    grain = noise(sc, sl, "sand", 0.18, 1.0)
    sc.put(sl, cap, alb=tint(0.30)[None, None, :] * (1 + 0.10 * grain[..., None]), rough=0.82)
    sc.hgt[sl] += 0.02 * grain * cap
    u = dx * math.sin(a) - dy * math.cos(a); v = dx * math.cos(a) + dy * math.sin(a)
    pm = sc.cov(np.maximum(np.abs(v) - 0.029 * D, np.maximum(0.12 * R - u, u - (R - 0.04 * D))))
    sc.put(sl, pm * skirt, alb=S.lin((205, 205, 200)), rough=0.55)


def rect(sc, x0, y0, x1, y1, h, alb, rough, metal=0.0, r=3.0, aniso=0.0):
    g = sc.grid(x0 - 1, y0 - 1, x1 + 1, y1 + 1); sl, X, Y = g
    d = S.sd_rrect(X, Y, x0, y0, x1 - x0, y1 - y0, r); m = sc.cov(d); edge = np.clip(-d / 1.2, 0, 1)
    sc.put(sl, m, h=P + h * edge ** 0.5 if h > 0 else P + h * edge, alb=S.lin(alb), rough=rough, metal=metal,
           aniso=aniso, t=(np.ones_like(X), np.zeros_like(X)))


def build(k=K):
    sc = S.Scene((0, 0, W_D, H_D), k=k)
    g = sc.grid(0, 0, W_D, H_D); sl, X, Y = g
    n = noise(sc, sl, "plate_c", 1.2, 0.03)
    sc.put(sl, np.ones_like(X), h=P + noise(sc, sl, "plate_h", 0.35, 0.01), alb=S.lin((58, 56, 54))[None, None, :] * (1 + n[..., None]), rough=0.62)
    for cx, cy in [(16, 16), (W_D - 16, 16), (16, H_D - 16), (W_D - 16, H_D - 16)]:
        S.screw(sc, cx, cy, 30)
    S.lamp_ring(sc, 120, 150, 62, lit=True); ticks(sc, 120, 150, 70); S.knob(sc, 120, 150, 102, 40, ridges=76)
    ticks(sc, 290, 150, 38); knob_facet(sc, 290, 150, 76, -30, (58, 56, 54))
    ticks(sc, 420, 150, 28.5); S.knob(sc, 420, 150, 57, 60, ridges=44)
    rect(sc, 520, 120, 590, 164, 4.5, (58, 56, 54), 0.45); rect(sc, 610, 120, 680, 164, 4.5, (58, 56, 54), 0.45)
    rect(sc, 706, 106, 874, 184, 1.2, (30, 29, 28), 0.35, r=4); rect(sc, 710, 110, 870, 180, -1.4, (8, 8, 9), 0.06, r=2)
    texts = []
    for i, (name, col, rough, metal) in enumerate(SWATCHES):
        x = SW_X0 + i * SW_DX
        rect(sc, x, SW_Y0, x + SW_W, SW_Y1, 0.6, col, rough, metal, r=2, aniso=1.0 if metal else 0.0)
        texts.append(dict(font=F6, size=10, text=name, x=x + SW_W / 2, y=372, track=0.12))
    texts += [dict(font=F7, size=13, text=f"4 LIGHT TEST PANEL  ·  RIG {TOK['rig']['id']} {TOK['rig']['name'].upper()}", x=40, y=40, anchor="l", track=0.18)]
    for x, t in [(120, "KNURL + LIT RING"), (290, "FACET"), (420, "KNURL SMALL"), (600, "KEYS"), (790, "DISPLAY")]:
        texts.append(dict(font=F6, size=11, text=t, x=x, y=250, track=0.1))
    sc.ink(sc.text_mask(texts), S.lin(INK), raise_h=0.02)
    sc.ink(sc.text_mask([dict(font=F6, size=11, text="KEY", x=555, y=142, track=0.12)]), S.lin((235, 230, 220)), raise_h=0.01)
    sc.ink(sc.text_mask([dict(font=F6, size=11, text="KEY", x=645, y=142, track=0.12)]), S.lin((255, 190, 90)), raise_h=0.01,
           emis=np.array(S.lin((255, 170, 70))) * 1.4)
    sc.ink(sc.text_mask([dict(font=F6, size=22, text="-12.4 dB", x=790, y=145, track=0.04)]), S.lin((255, 180, 80)), raise_h=0.0,
           rough=0.06, emis=np.array(S.lin((255, 160, 60))) * 1.2)
    return sc


def rig_env():
    r = TOK["rig"]; k, f = r["key"], r["fill"]
    e = dict(KEY_AZ=k["azimuthDeg"], KEY_EL=k["elevationDeg"], KEY_RAD=k["angularRadiusRad"], KEY_GAIN=k["gain"],
             KEY_R=k["reflectionColour"][0], KEY_G=k["reflectionColour"][1], KEY_B=k["reflectionColour"][2],
             DKEY_R=k["diffuseColour"][0], DKEY_G=k["diffuseColour"][1], DKEY_B=k["diffuseColour"][2], DIFF=k["diffuseGain"],
             FILL=f["gain"], FILL_R=f["colour"][0], FILL_G=f["colour"][1], FILL_B=f["colour"][2], RIM=r["rim"]["gain"])
    return {a: str(b) for a, b in e.items()}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("out", nargs="?", default=os.path.join(HERE, "out", "light_panel.png"))
    ap.add_argument("--samples", type=int, default=32); a = ap.parse_args()
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    sc = build()
    os.environ.update(rig_env())
    img = S.render(sc, os.path.join(HERE, "bin", "render_rig"), os.path.join(HERE, "work"), a.samples)
    Image.fromarray(S.to_srgb8(img, 1)).save(a.out)
    print("rendered", a.out, sc.W, "x", sc.H, "rig", TOK["rig"]["id"])


if __name__ == "__main__":
    main()
