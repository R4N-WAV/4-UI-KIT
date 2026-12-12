"""Scene helpers for the 4 light test panel.

Vendored from R4N-WAV/anbu tools/hw/hw.py at commit 497f1d2 (same author), so this kit renders
without an Anbu checkout. Only these functions were copied; behaviour is unchanged except:
  - the constants below are the ones those functions need,
  - render() takes the renderer binary and work dir as arguments (as before).
Do not edit casually: tools/light_panel/compare.py checks renders against the committed reference.
"""
import math
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PLATE_H = 3.0
SS = 2
K_OUT = 2
K = K_OUT * SS

def lin(c):
    c = np.asarray(c, dtype=np.float64) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def hexc(h):
    h = h.lstrip('#')
    return lin([int(h[i:i + 2], 16) for i in (0, 2, 4)])

PLATE_TOP, PLATE_BOT = hexc('9a2a26'), hexc('771b1d')
CHASSIS = hexc('1c0707')
GOLD = hexc('e8c46e')
CREAM = hexc('e9d9b8')
FACE_INK = hexc('e6dcc8')
RECESS = hexc('4f0f10')
LAMP = hexc('ffb341')
KEYON = hexc('ffe08a')

PLATE_H = 3.0


class Scene:
    def __init__(self, region, k=K, seed=1):
        self.x0, self.y0, self.w, self.h = region
        self.k = k
        self.W = int(round(self.w * k)); self.H = int(round(self.h * k))
        W, H = self.W, self.H
        self.hgt = np.zeros((H, W), np.float32)
        self.alb = np.zeros((H, W, 3), np.float32)
        self.rough = np.full((H, W), 0.6, np.float32)
        self.metal = np.zeros((H, W), np.float32)
        self.emis = np.zeros((H, W, 3), np.float32)
        self.aniso = np.zeros((H, W), np.float32)
        self.tx = np.zeros((H, W), np.float32)
        self.ty = np.zeros((H, W), np.float32)
        self.rng = np.random.default_rng(seed)

    # pixel grid of a design-unit bbox clipped to the region; returns (slices, X, Y) or None
    def grid(self, x0, y0, x1, y1):
        k = self.k
        px0 = max(0, int(math.floor((x0 - self.x0) * k))); px1 = min(self.W, int(math.ceil((x1 - self.x0) * k)))
        py0 = max(0, int(math.floor((y0 - self.y0) * k))); py1 = min(self.H, int(math.ceil((y1 - self.y0) * k)))
        if px1 <= px0 or py1 <= py0: return None
        xs = self.x0 + (np.arange(px0, px1) + 0.5) / k
        ys = self.y0 + (np.arange(py0, py1) + 0.5) / k
        X, Y = np.meshgrid(xs.astype(np.float32), ys.astype(np.float32))
        return (slice(py0, py1), slice(px0, px1)), X, Y

    def cov(self, d):   # coverage from a signed distance (units, negative inside)
        return np.clip(0.5 - d * self.k, 0, 1).astype(np.float32)

    def put(self, sl, m, h=None, alb=None, rough=None, metal=None, emis=None, aniso=None, t=None):
        if m is None: return
        if h is not None: self.hgt[sl] = self.hgt[sl] * (1 - m) + h * m
        mm = m[..., None]
        if alb is not None:
            a = np.asarray(alb, np.float32)
            self.alb[sl] = self.alb[sl] * (1 - mm) + (a if a.ndim == 3 else a[None, None, :]) * mm
        if rough is not None: self.rough[sl] = self.rough[sl] * (1 - m) + rough * m
        if metal is not None: self.metal[sl] = self.metal[sl] * (1 - m) + metal * m
        if emis is not None:
            e = np.asarray(emis, np.float32)
            self.emis[sl] = self.emis[sl] * (1 - mm) + (e if e.ndim == 3 else e[None, None, :]) * mm
        if aniso is not None: self.aniso[sl] = self.aniso[sl] * (1 - m) + aniso * m
        if t is not None:
            self.tx[sl] = self.tx[sl] * (1 - m) + t[0] * m
            self.ty[sl] = self.ty[sl] * (1 - m) + t[1] * m

    # ---- text rasterised into a coverage mask (region-sized)
    def text_mask(self, items):
        img = Image.new('L', (self.W, self.H), 0)
        d = ImageDraw.Draw(img)
        for it in items:
            font, size, s, x, y = it['font'], it['size'], it['text'], it['x'], it['y']
            anchor = it.get('anchor', 'm')     # l / m / r ; y is the cap-height centre for Latin
            track = it.get('track', 0.0)
            f = ImageFont.truetype(font, max(1, int(round(size * self.k))), layout_engine=ImageFont.Layout.RAQM)
            if it.get('baseline'):
                by = (y - self.y0) * self.k
            else:
                by = (y - self.y0 + 0.35 * size) * self.k      # Barlow cap height ~0.70 em
            px = (x - self.x0) * self.k
            if track == 0:
                d.text((px, by), s, font=f, fill=255, anchor={'l': 'ls', 'm': 'ms', 'r': 'rs'}[anchor])
            else:
                tr = track * size * self.k
                widths = [f.getlength(c) for c in s]
                total = sum(widths) + tr * (len(s) - 1)
                cx = px - (0 if anchor == 'l' else total / 2 if anchor == 'm' else total)
                for c, w in zip(s, widths):
                    d.text((cx, by), c, font=f, fill=255, anchor='ls')
                    cx += w + tr
        return np.asarray(img, np.float32) / 255.0

    def ink(self, mask, alb, raise_h=0.03, rough=0.42, metal=0.0, emis=None):
        m = mask
        if m.max() <= 0: return
        full = (slice(0, self.H), slice(0, self.W))
        self.hgt += raise_h * m
        self.put(full, m, alb=alb, rough=rough, metal=metal, emis=emis)

    def save(self, d):
        os.makedirs(d, exist_ok=True)
        for name, a in [('h', self.hgt), ('alb', self.alb), ('rough', self.rough), ('metal', self.metal),
                        ('emis', self.emis), ('aniso', self.aniso), ('tx', self.tx), ('ty', self.ty)]:
            np.ascontiguousarray(a, np.float32).tofile(os.path.join(d, name + '.f32'))


def sd_rrect(X, Y, x, y, w, h, r):
    cx, cy = x + w / 2, y + h / 2
    qx = np.abs(X - cx) - (w / 2 - r); qy = np.abs(Y - cy) - (h / 2 - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def sd_seg(X, Y, ax, ay, bx, by, r):
    px, py = X - ax, Y - ay; dx, dy = bx - ax, by - ay
    t = np.clip((px * dx + py * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
    return np.hypot(px - dx * t, py - dy * t) - r

_NOISE = {}


def screw(sc, cx, cy, slot_deg):
    r = 5.0
    g = sc.grid(cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1)
    if g is None: return
    sl, X, Y = g
    dx, dy = X - cx, Y - cy
    rr = np.hypot(dx, dy)
    m = sc.cov(rr - r)
    dome = PLATE_H + 0.3 + 1.3 * np.sqrt(np.clip(1 - (rr / r) ** 2, 0, 1))
    a = math.radians(slot_deg)
    u = dx * math.cos(a) + dy * math.sin(a); v = -dx * math.sin(a) + dy * math.cos(a)
    slot = np.clip(0.5 - (np.abs(v) - 0.6) * sc.k, 0, 1) * (np.abs(u) < r - 0.8)
    h = dome - 0.9 * slot
    sc.put(sl, m, h=h, alb=hexc('2b2626'), rough=0.38, metal=0.85)
    sc.put(sl, m * slot, alb=hexc('0c0a0a'), rough=0.7, metal=0.3)


def lamp_ring(sc, cx, cy, rr, lit=False):
    """light pipe: a 270-degree arc over the knob's travel (7 o'clock to 5 o'clock), rounded ends"""
    g = sc.grid(cx - rr - 4, cy - rr - 4, cx + rr + 4, cy + rr + 4)
    if g is None: return
    sl, X, Y = g
    dx, dy = X - cx, Y - cy
    rad = np.hypot(dx, dy)
    th = np.arctan2(dx, -dy)
    end = math.radians(135)
    e1 = (cx + rr * math.sin(-end), cy - rr * math.cos(-end)); e2 = (cx + rr * math.sin(end), cy - rr * math.cos(end))
    dist = np.where(np.abs(th) <= end, np.abs(rad - rr),
                    np.minimum(np.hypot(X - e1[0], Y - e1[1]), np.hypot(X - e2[0], Y - e2[1])))
    groove = sc.cov(dist - 1.9)
    m = sc.cov(dist - 1.4)
    sc.put(sl, groove, h=PLATE_H - 0.55, alb=hexc('150404'), rough=0.6)
    sc.put(sl, m, h=PLATE_H - 0.25, alb=hexc('3a1408'), rough=0.12, metal=0.0, emis=LAMP * 0.8 if lit else np.zeros(3))


def knob(sc, cx, cy, D, angle_deg, ridges):
    R = D / 2.0
    Rt = R * 0.80
    Hs = 4.0 + 0.9 * (R - Rt)      # skirt top above the plate (steep foot, then a 45 degree knurled cone)
    Ht = Hs + 0.025 * D + 0.8
    g = sc.grid(cx - R - 1, cy - R - 1, cx + R + 1, cy + R + 1)
    if g is None: return
    sl, X, Y = g
    dx, dy = X - cx, Y - cy
    r = np.hypot(dx, dy)
    th = np.arctan2(dx, -dy)                 # clockwise from 12 o'clock
    a = math.radians(angle_deg)
    m = sc.cov(r - R)
    # skirt: cone with knurling (ridges rotate with the knob)
    s = np.clip((R - r) / (R - Rt), 0, 1)
    foot = 1 - (1 - np.clip((R - r) / 0.9, 0, 1)) ** 2
    hs = PLATE_H + (4.0 + (Hs - 4.0) * (1 - (1 - s) ** 2)) * foot
    band = np.clip(s * 6, 0, 1) * np.clip((1 - s) * 6, 0, 1)
    kn = np.abs(np.sin(ridges / 2.0 * (th - a)))
    hs = hs + 0.45 * band * (kn ** 0.6 - 0.6)
    # top: chamfer ring, spun dish, engraved pointer
    c = 0.10 * Rt
    e = np.clip((r - (Rt - c)) / c, 0, 1)
    ht = PLATE_H + Ht - (Ht - Hs) * e ** 2 - 0.25 * (r / Rt) ** 2 * (1 - e)
    top = sc.cov(r - Rt)
    h = hs * (1 - top) + ht * top
    # pointer groove (in the knob frame)
    u = dx * math.sin(a) - dy * math.cos(a)
    v = dx * math.cos(a) + dy * math.sin(a)
    pw = max(1.4, 0.035 * D)
    pmask = sc.cov(np.maximum(np.abs(v) - pw / 2, np.maximum(0.18 * Rt - u, u - 0.86 * Rt)))
    h = h - 0.35 * pmask
    sc.put(sl, m, h=h, alb=lin([56, 57, 62]), rough=0.42, metal=1.0)   # satin black anodised
    # spun top (anisotropic, grooves run around the centre)
    tm = top * (1 - np.clip((r - (Rt - c * 1.05)) * sc.k, 0, 1))
    sc.put(sl, tm, alb=lin([82, 84, 90]), rough=0.45, metal=1.0, aniso=1.0, t=(-dy / (r + 1e-6), dx / (r + 1e-6)))
    # polished chamfer
    ring = top * np.clip((r - (Rt - c * 1.05)) * sc.k, 0, 1)
    sc.put(sl, ring, alb=lin([128, 128, 134]), rough=0.3, metal=1.0, aniso=0.0)
    sc.put(sl, pmask, alb=CREAM, rough=0.5, metal=0.0, aniso=0.0)
    # fine spin rings in the height (gives the circular sheen)
    spin = 0.006 * np.sin(r * sc.k * 2.1) * (top * (1 - e))
    sc.hgt[sl] += spin


def render(sc, binary, work, samples=24):
    d = os.path.join(work, 'maps')
    sc.save(d)
    subprocess.run([binary, d, str(sc.W), str(sc.H), str(sc.k), str(samples)], check=True)
    out = np.fromfile(os.path.join(d, 'out.f32'), np.float32).reshape(sc.H, sc.W, 3)
    # light from emitters spills onto the surroundings
    if sc.emis.max() > 0:
        e = sc.emis
        spill = np.stack([ndimage.gaussian_filter(e[..., c], 2.2 * sc.k) for c in range(3)], -1) * 0.7 \
              + np.stack([ndimage.gaussian_filter(e[..., c], 7.0 * sc.k) for c in range(3)], -1) * 0.4
        out = out + spill * (0.35 + sc.alb) + np.stack([ndimage.gaussian_filter(e[..., c], 1.0 * sc.k) for c in range(3)], -1) * 0.25
    return out


def to_srgb8(lin_img, ss=SS):
    a = lin_img
    if ss > 1:
        H, W = a.shape[0] // ss * ss, a.shape[1] // ss * ss
        a = a[:H, :W].reshape(H // ss, ss, W // ss, ss, 3).mean(axis=(1, 3))
    knee = 0.82
    a = np.where(a > knee, knee + (1 - knee) * np.tanh((a - knee) / (1 - knee)), a)
    a = np.clip(a, 0, 1)
    s = np.where(a <= 0.0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - 0.055)
    return (np.clip(s, 0, 1) * 255 + 0.5).astype(np.uint8)
