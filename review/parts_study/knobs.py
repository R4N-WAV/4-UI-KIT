"""4 parts study, round 1: knobs and other rotary parts, rendered with ONE light and ONE renderer.

Uses Anbu's height-field renderer (render.cpp, compiled into bin/) and its Scene helpers, read-only
from the Anbu checkout. Private design study; not product code.

Scale: 4 design units = 1 mm, so standard knob diameters in mm map to fixed sizes.
usage: python3 knobs.py  -> out/knobs_<plate>.png
"""
import math
import os
import sys

import numpy as np
from PIL import Image

HW = "/home/user/r4n-wav/anbu/tools/hw"
sys.path.insert(0, HW)
import hw  # noqa: E402  (Anbu's scene helpers; nothing in the Anbu repo is modified)

HERE = os.path.dirname(os.path.abspath(__file__))
BIN = os.path.join(HERE, "bin", "render")
UPMM = 4.0                       # design units per millimetre
SIZES_IN = [("3/8", 3/8), ("9/16", 9/16), ("3/4", 3/4), ("1", 1.0)]   # standard inch knob sizes
SIZES_MM = [round(v * 25.4, 2) for _, v in SIZES_IN]                      # 9.53, 14.29, 19.05, 25.4
SWEEP = 300.0                    # degrees of travel, like a real potentiometer
P = hw.PLATE_H


def lin(c): return hw.lin(c)


_N = {}
def noise(sc, sl, name, sigma_u, amp):
    """smooth noise over the whole sheet (same field for every part), unit std, times amp"""
    import zlib
    from scipy import ndimage
    key = (name, sc.k, sc.W, sc.H)
    if key not in _N:
        rng = np.random.default_rng(zlib.crc32(name.encode()))
        n = ndimage.gaussian_filter(rng.standard_normal((sc.H, sc.W)).astype(np.float32), max(0.5, sigma_u * sc.k))
        _N[key] = n / (n.std() + 1e-9)
    return _N[key][sl] * amp


# ---------------------------------------------------------------- plate and print
def plate(sc, col):
    g = sc.grid(sc.x0, sc.y0, sc.x0 + sc.w, sc.y0 + sc.h)
    sl, X, Y = g
    n = noise(sc, sl, "plate_c", 1.2, 0.03)
    sc.put(sl, np.ones_like(X), h=P + noise(sc, sl, "plate_h", 0.35, 0.010), alb=lin(col)[None, None, :] * (1 + n[..., None]), rough=0.62)


def ticks(sc, cx, cy, R, n=11, ink=(232, 224, 206)):
    """printed scale: n ticks over the sweep, ends and centre longer"""
    g = sc.grid(cx - R - 12, cy - R - 12, cx + R + 12, cy + R + 12)
    sl, X, Y = g
    dx, dy = X - cx, Y - cy
    r = np.hypot(dx, dy); th = np.degrees(np.arctan2(dx, -dy))
    m = np.zeros_like(X)
    for i in range(n):
        a = -SWEEP / 2 + SWEEP * i / (n - 1)
        long = i in (0, n // 2, n - 1)
        r0, r1 = R + 2.5, R + (8.5 if long else 6.0)
        ar = math.radians(a)
        u = dx * math.sin(ar) - dy * math.cos(ar); v = dx * math.cos(ar) + dy * math.sin(ar)
        d = np.maximum(np.abs(v) - (0.9 if long else 0.6), np.maximum(r0 - u, u - r1))
        m = np.maximum(m, sc.cov(d))
    full = np.zeros((sc.H, sc.W), np.float32); full[sl] = m
    sc.ink(full, lin(ink), raise_h=0.02)


def tint(col, k):  # derive a part colour from the plate hue (rule C3)
    c = np.asarray(col, float); return tuple(np.clip(c * k, 0, 255))


# ---------------------------------------------------------------- parts
def knob_knurl(sc, cx, cy, D, ang, col):
    """K1 'Anbu': anodised cone, knurled skirt, spun top, engraved cream pointer (Anbu's own builder)"""
    hw.knob(sc, cx, cy, D, ang, ridges=max(24, int(D * 0.75)))


def knob_facet(sc, cx, cy, D, ang, col, n=9):
    """K2 'Cry': nine-facet skirt with V grooves, small flat cap with sand grain, painted pointer stripe"""
    R = D / 2; Rc = 0.72 * R
    g = sc.grid(cx - R - 2, cy - R - 2, cx + R + 2, cy + R + 2); sl, X, Y = g
    dx, dy = X - cx, Y - cy; r = np.hypot(dx, dy); th = np.arctan2(dx, -dy)
    a = math.radians(ang); seg = 2 * math.pi / n
    t = np.mod(th - a, seg) - seg / 2
    poly = R * math.cos(seg / 2) / np.cos(t)
    dd = seg / 2 - np.abs(t)
    gw = 0.06; groove = (0.03 * D) * np.clip(1 - dd / gw, 0, 1)
    rs = poly - groove
    skirt = sc.cov(r - rs)
    Hs = 0.14 * D; Hc = 0.26 * D
    s = np.clip((rs - r) / (0.12 * D), 0, 1)
    hs = P + Hs * (1 - (1 - s) ** 2)
    cap = sc.cov(r - Rc)
    e = np.clip((r - (Rc - 0.04 * D)) / (0.04 * D), 0, 1)
    hc = P + Hc - 0.03 * D * e ** 2
    h = hs * (1 - cap) + hc * cap
    skirt_col = lin(tint(col, 0.22)); cap_col = lin(tint(col, 0.30))
    sc.put(sl, skirt, h=h, alb=skirt_col, rough=0.35)
    grain = noise(sc, sl, "sand", 0.18, 1.0)
    sc.put(sl, cap, alb=cap_col[None, None, :] * (1 + 0.10 * grain[..., None]), rough=0.82)
    sc.hgt[sl] += 0.02 * grain * cap
    # pointer stripe: on the cap from near the centre to the rim, continuing onto the skirt ledge
    u = dx * math.sin(a) - dy * math.cos(a); v = dx * math.cos(a) + dy * math.sin(a)
    pw = 0.058 * D
    pm = sc.cov(np.maximum(np.abs(v) - pw / 2, np.maximum(0.12 * R - u, u - (R - 0.04 * D))))
    sc.put(sl, pm * skirt, alb=lin((205, 205, 200)), rough=0.55)


def knob_collet(sc, cx, cy, D, ang, col):
    """K3 'collet': straight-sided ribbed body, flat aluminium cap with an engraved line, no skirt"""
    R = D / 2; Rc = 0.78 * R
    g = sc.grid(cx - R - 2, cy - R - 2, cx + R + 2, cy + R + 2); sl, X, Y = g
    dx, dy = X - cx, Y - cy; r = np.hypot(dx, dy); th = np.arctan2(dx, -dy)
    a = math.radians(ang)
    body = sc.cov(r - R)
    ribs = 0.18 * np.abs(np.sin(max(24, int(D * 0.9)) / 2 * (th - a)))
    h = P + 0.30 * D + ribs * np.clip((r - Rc) / (R - Rc), 0, 1)
    sc.put(sl, body, h=h, alb=lin((24, 24, 26)), rough=0.5)
    cap = sc.cov(r - Rc)
    sc.put(sl, cap, h=P + 0.32 * D, alb=lin((178, 178, 180)), rough=0.38, metal=0.45, aniso=1.0, t=(np.ones_like(X), np.zeros_like(X)))
    u = dx * math.sin(a) - dy * math.cos(a); v = dx * math.cos(a) + dy * math.sin(a)
    pm = sc.cov(np.maximum(np.abs(v) - 0.03 * D, np.maximum(-u, u - (Rc - 0.04 * D))))
    sc.put(sl, pm * cap, h=P + 0.32 * D - 0.3, alb=lin((20, 20, 20)), rough=0.6, metal=0.0, aniso=0.0)


def knob_pointer(sc, cx, cy, D, ang, col):
    """S1 'pointer' (stepped selector): bakelite body with a tapered pointer and a white line"""
    R = D / 2; Rb = 0.50 * R
    g = sc.grid(cx - R - 2, cy - R - 2, cx + R + 2, cy + R + 2); sl, X, Y = g
    dx, dy = X - cx, Y - cy; a = math.radians(ang)
    u = dx * math.sin(a) - dy * math.cos(a); v = dx * math.cos(a) + dy * math.sin(a)
    # tapered pointer from -0.55R to +R, width 0.5R at the hub to 0.16R at the tip
    w = np.interp(u, [-0.55 * R, -0.2 * R, 0.35 * R, R], [0.16 * R, 0.30 * R, 0.16 * R, 0.07 * R])
    dp = np.maximum(np.abs(v) - w, np.maximum(-0.55 * R - u, u - R))
    dh = np.hypot(dx, dy) - Rb
    d = np.minimum(dp, dh)
    m = sc.cov(d)
    inside = np.clip(-d / (0.25 * R), 0, 1)
    h = P + 0.12 * D + 0.14 * D * np.sqrt(inside)
    sc.put(sl, m, h=h, alb=lin((18, 16, 15)), rough=0.22)
    lm = sc.cov(np.maximum(np.abs(v) - 0.025 * D, np.maximum(0.1 * R - u, u - 0.9 * R)))
    sc.put(sl, lm * m, alb=lin((225, 220, 205)), rough=0.4)


def knob_wheel(sc, cx, cy, D, ang, col):
    """E1 'wheel' (endless encoder): spun aluminium disc, knurled rim, finger dimple"""
    R = D / 2
    g = sc.grid(cx - R - 2, cy - R - 2, cx + R + 2, cy + R + 2); sl, X, Y = g
    dx, dy = X - cx, Y - cy; r = np.hypot(dx, dy); th = np.arctan2(dx, -dy)
    m = sc.cov(r - R)
    rim = np.clip((r - 0.86 * R) / (0.14 * R), 0, 1)
    kn = 0.25 * np.abs(np.sin(int(D * 1.6) / 2 * th)) * (rim > 0)
    h = P + 0.22 * D - 0.06 * D * rim ** 2 + kn
    sc.put(sl, m, h=h, alb=lin((190, 190, 192)), rough=0.34, metal=0.45, aniso=1.0, t=(-dy / (r + 1e-6), dx / (r + 1e-6)))
    a = math.radians(ang); px, py = cx + 0.6 * R * math.sin(a), cy - 0.6 * R * math.cos(a)
    rd = np.hypot(X - px, Y - py); dm = sc.cov(rd - 0.12 * R)
    sc.hgt[sl] -= 0.05 * D * np.sqrt(np.clip(1 - (rd / (0.12 * R)) ** 2, 0, 1)) * dm


def trimmer(sc, cx, cy, D, ang, col):
    """T1 'trimmer' (set-and-forget): flush metal ring, recessed slotted rotor"""
    R = D / 2
    g = sc.grid(cx - R - 2, cy - R - 2, cx + R + 2, cy + R + 2); sl, X, Y = g
    dx, dy = X - cx, Y - cy; r = np.hypot(dx, dy)
    ring = sc.cov(r - R); rot = sc.cov(r - 0.72 * R)
    sc.put(sl, ring, h=P + 0.4, alb=lin((168, 164, 156)), rough=0.4, metal=0.45)
    sc.put(sl, rot, h=P - 0.6 + 0.8 * np.sqrt(np.clip(1 - (r / (0.72 * R)) ** 2, 0, 1)), alb=lin((140, 138, 132)), rough=0.42, metal=0.45)
    a = math.radians(ang)
    u = dx * math.sin(a) - dy * math.cos(a); v = dx * math.cos(a) + dy * math.sin(a)
    slot = sc.cov(np.maximum(np.abs(v) - 0.07 * D, np.abs(u) - 0.62 * R))
    sc.put(sl, slot * rot, h=P - 1.2, alb=lin((20, 19, 18)), rough=0.8, metal=0.2)


# ---------------------------------------------------------------- sheet
ROWS = [("K1", "KNURL", knob_knurl, SIZES_MM), ("K2", "FACET", knob_facet, SIZES_MM), ("K3", "COLLET", knob_collet, SIZES_MM),
        ("S1", "POINTER", knob_pointer, SIZES_MM[1:]), ("E1", "WHEEL", knob_wheel, SIZES_MM[2:]), ("T1", "TRIM", trimmer, [6.35])]


def build(plate_col, k):
    colw = [max(SIZES_MM) * UPMM + 110] * 4
    rowh = max(SIZES_MM) * UPMM + 70
    Wd = 230 + sum(colw); Hd = 70 + rowh * len(ROWS)
    sc = hw.Scene((0, 0, Wd, Hd), k=k)
    plate(sc, plate_col)
    texts = []
    for c, s in enumerate(SIZES_MM):
        texts.append(dict(font=hw.F_BAR6, size=13, text=f"{SIZES_IN[c][0]} IN  ·  {s:.1f} MM  ·  {round(s*UPMM)} PX", x=230 + sum(colw[:c]) + colw[c] / 2, y=30, track=0.12))
    for ri, (pid, name, fn, sizes) in enumerate(ROWS):
        cy = 70 + rowh * ri + rowh / 2
        texts.append(dict(font=hw.F_BAR7, size=15, text=pid, x=30, y=cy - 10, anchor="l", track=0.1))
        texts.append(dict(font=hw.F_BAR5, size=12, text=name, x=30, y=cy + 12, anchor="l", track=0.14))
        for s in sizes:
            c = SIZES_MM.index(s) if s in SIZES_MM else 0
            cx = 230 + sum(colw[:c]) + colw[c] / 2
            D = s * UPMM
            if pid != "T1":
                ticks(sc, cx, cy, D / 2 if pid not in ("S1",) else D / 2)
            ang = {"S1": -60, "E1": 30, "T1": 40}.get(pid, 45)
            fn(sc, cx, cy, D, ang, plate_col)
    sc.ink(sc.text_mask(texts), lin((232, 224, 206)), raise_h=0.02)
    return sc


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    k = float(os.environ.get("K", 2.0)); ss = int(os.environ.get("SSD", 1))
    for name, col in [("graphite", (44, 43, 46)), ("anbu_red", (122, 32, 30)), ("cry_blue", (52, 76, 190))][: int(os.environ.get("NPLATES", 3))]:
        sc = build(col, k)
        img = hw.render(sc, BIN, os.path.join(HERE, "work"), int(os.environ.get("SAMPLES", 16)))
        Image.fromarray(hw.to_srgb8(img, ss)).save(os.path.join(HERE, "out", f"knobs_{name}.png"))
        print(name, sc.W, sc.H)
