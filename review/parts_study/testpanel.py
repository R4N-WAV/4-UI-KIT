"""4 light test panel: one panel holding every surface type the plugins use, rendered under several light rigs.
Private design study. Renderer: bin/render_rig (study copy of Anbu's renderer with the rig exposed).
usage: python3 testpanel.py -> out/rig_<name>.png
"""
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, "/home/user/r4n-wav/anbu/tools/hw")
import hw  # noqa: E402
from knobs import knob_facet, ticks, noise, lin  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
P = hw.PLATE_H
INK = (232, 224, 206)

RIGS = {   # name: env for bin/render_rig
    "L1_studio45": dict(KEY_AZ=135, KEY_EL=45, KEY_RAD=0.11, FILL=0.34, RIM=1.1, KEY_R=1.0, KEY_G=0.96, KEY_B=0.90),
    "L2_workshop_low": dict(KEY_AZ=135, KEY_EL=30, KEY_RAD=0.06, FILL=0.24, RIM=0.8, KEY_R=1.0, KEY_G=0.93, KEY_B=0.84,
                            DKEY_R=1.0, DKEY_G=0.95, DKEY_B=0.88),
    "L3_soft_daylight": dict(KEY_AZ=135, KEY_EL=58, KEY_RAD=0.24, FILL=0.44, RIM=0.5, KEY_R=1.0, KEY_G=1.0, KEY_B=1.0, KEY_GAIN=2.6),
    "L4_cool_dark_studio": dict(KEY_AZ=135, KEY_EL=40, KEY_RAD=0.10, FILL=0.20, RIM=1.6, KEY_R=0.97, KEY_G=0.98, KEY_B=1.0,
                                FILL_R=0.82, FILL_G=0.88, FILL_B=1.0),
}


def rect(sc, x0, y0, x1, y1, h, alb, rough, metal=0.0, r=3.0, aniso=0.0):
    g = sc.grid(x0 - 1, y0 - 1, x1 + 1, y1 + 1); sl, X, Y = g
    d = hw.sd_rrect(X, Y, x0, y0, x1 - x0, y1 - y0, r)
    m = sc.cov(d)
    edge = np.clip(-d / 1.2, 0, 1)
    sc.put(sl, m, h=P + h * edge ** 0.5 if h > 0 else P + h * edge, alb=lin(alb), rough=rough, metal=metal,
           aniso=aniso, t=(np.ones_like(X), np.zeros_like(X)))
    return sl, m


def key(sc, x, y, w, hgt, lit):
    """push key: raised, rounded, slightly dished top; legend lights amber when on"""
    rect(sc, x, y, x + w, y + hgt, 4.5, (58, 56, 54), 0.45, r=3)
    return dict(font=hw.F_BAR6, size=11, text="KEY", x=x + w / 2, y=y + hgt / 2, track=0.12, lit=lit)


def window(sc, x, y, w, hgt):
    """recessed glass display: bezel, dark glass, glowing amber text"""
    rect(sc, x - 4, y - 4, x + w + 4, y + hgt + 4, 1.2, (30, 29, 28), 0.35, r=4)
    rect(sc, x, y, x + w, y + hgt, -1.4, (8, 8, 9), 0.06, r=2)


def build(k):
    Wd, Hd = 900, 420
    sc = hw.Scene((0, 0, Wd, Hd), k=k)
    g = sc.grid(0, 0, Wd, Hd); sl, X, Y = g
    n = noise(sc, sl, "plate_c", 1.2, 0.03)
    sc.put(sl, np.ones_like(X), h=P + noise(sc, sl, "plate_h", 0.35, 0.01), alb=lin((58, 56, 54))[None, None, :] * (1 + n[..., None]), rough=0.62)
    for cx, cy in [(16, 16), (Wd - 16, 16), (16, Hd - 16), (Wd - 16, Hd - 16)]:
        hw.screw(sc, cx, cy, 30)
    # knobs: Anbu's knurl with its lit light pipe, Cry's facet, a small knurl
    hw.lamp_ring(sc, 120, 150, 62, lit=True)
    ticks(sc, 120, 150, 70)
    hw.knob(sc, 120, 150, 102, 40, ridges=76)
    ticks(sc, 290, 150, 38)
    knob_facet(sc, 290, 150, 76, -30, (58, 56, 54))
    ticks(sc, 420, 150, 28.5)
    hw.knob(sc, 420, 150, 57, 60, ridges=44)
    # keys, one lit
    texts = []
    k1 = key(sc, 520, 120, 70, 44, False); k2 = key(sc, 610, 120, 70, 44, True)
    # display window
    window(sc, 710, 110, 160, 70)
    # calibration swatches
    sw = [("WHITE", (230, 228, 224), 0.7, 0.0), ("GREY 18", (118, 118, 118), 0.7, 0.0), ("BLACK", (20, 20, 20), 0.7, 0.0),
          ("ALUMINIUM", (190, 190, 192), 0.34, 0.45), ("GLOSS BLACK", (16, 16, 16), 0.12, 0.0),
          ("ANBU RED", (122, 32, 30), 0.62, 0.0), ("CRY BLUE", (52, 76, 190), 0.62, 0.0)]
    for i, (name, col, rough, metal) in enumerate(sw):
        x = 40 + i * 120
        rect(sc, x, 290, x + 96, 350, 0.6, col, rough, metal, r=2, aniso=1.0 if metal else 0.0)
        texts.append(dict(font=hw.F_BAR6, size=10, text=name, x=x + 48, y=372, track=0.12))
    texts += [dict(font=hw.F_BAR7, size=13, text="4 LIGHT TEST PANEL", x=40, y=40, anchor="l", track=0.18),
              dict(font=hw.F_BAR6, size=11, text="KNURL XL + LIT RING", x=120, y=250, track=0.1),
              dict(font=hw.F_BAR6, size=11, text="FACET L", x=290, y=250, track=0.1),
              dict(font=hw.F_BAR6, size=11, text="KNURL M", x=420, y=250, track=0.1),
              dict(font=hw.F_BAR6, size=11, text="KEYS", x=600, y=250, track=0.1),
              dict(font=hw.F_BAR6, size=11, text="DISPLAY", x=790, y=250, track=0.1)]
    sc.ink(sc.text_mask(texts), lin(INK), raise_h=0.02)
    # key legends: printed dark; the lit one glows amber
    for kk in (k1, k2):
        m = sc.text_mask([kk])
        sc.ink(m, lin((235, 230, 220)) if not kk["lit"] else lin((255, 190, 90)), raise_h=0.01,
               emis=(np.array(lin((255, 170, 70))) * 1.4) if kk["lit"] else None)
    dm = sc.text_mask([dict(font=hw.F_BAR6, size=22, text="-12.4 dB", x=790, y=145, track=0.04)])
    sc.ink(dm, lin((255, 180, 80)), raise_h=0.0, rough=0.06, emis=np.array(lin((255, 160, 60))) * 1.2)
    return sc


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    k = float(os.environ.get("K", 2.0)); S = int(os.environ.get("SAMPLES", 32))
    sc = build(k)
    for name, env in RIGS.items():
        os.environ.update({a: str(b) for a, b in env.items()})
        img = hw.render(sc, os.path.join(HERE, "bin", "render_rig"), os.path.join(HERE, "work"), S)
        Image.fromarray(hw.to_srgb8(img, 1)).save(os.path.join(HERE, "out", f"rig_{name}.png"))
        for a in env: os.environ.pop(a, None)
        print(name, sc.W, sc.H)
