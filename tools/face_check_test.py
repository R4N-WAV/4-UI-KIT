#!/usr/bin/env python3
"""Proves face_check.py catches what it should: one good synthetic face, then one broken face per rule.
usage: python3 tools/face_check_test.py   -> PASS / FAIL (exit 1)
"""
import copy
import json
import os
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import face_check as FC  # noqa: E402

GOOD = {"product": "Test", "inkMode": "light", "plateBase": "#3a3d44", "wearLevel": 1, "renderPipeline": "height-field", "lightPanel": "PASS",
        "texts": [{"text": "FILTER", "role": "sectionHeading", "family": "Archivo Expanded", "size": 13, "weight": 700, "kind": "print"},
                  {"text": "FREQUENCY", "role": "controlLabel", "family": "Archivo", "size": 11.5, "weight": 600, "kind": "print"},
                  {"text": "−12.4 dB", "kind": "display"}],
        "elements": [{"name": "Drive", "kind": "control", "box": [288, 140, 64, 64]}]}   # centred on a 640 px face, 1 mm grid
EL = lambda *e: dict(GOOD, elements=list(e))
knob = lambda name, x, y, s: {"name": name, "kind": "control", "box": [x, y, s, s]}
centred = lambda w, y=140: EL(knob("Drive", (w - 64) // 2 // 4 * 4, y, 64))       # one knob in the middle of a w-wide face


def face(plate=(58, 61, 68), w=640, h=300, extra=None):
    rng = np.random.default_rng(1)
    a = np.clip(np.array(plate, float)[None, None, :] * (1 + 0.03 * rng.standard_normal((h, w, 1))), 0, 255).astype(np.uint8)
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    d.ellipse([w // 2 - 32, 140, w // 2 + 32, 204], fill=(18, 18, 20))   # a knob below the bar zone, centred
    if extra: extra(d)
    return im


def run(img, desc):
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "f.png"); img.save(p)
        return {k.split()[0]: ok for k, ok, _ in FC.check(p, desc)}


CASES = []
def case(name, img, desc, expect_fail):
    CASES.append((name, img, desc, expect_fail))

case("good face passes everything", face(), GOOD, None)
case("near-white plate fails contrast for white ink", face(plate=(236, 238, 240)), dict(GOOD, plateBase="#eceef0"), "F1")
case("mid-tone plate passes white ink through the bar's smoked glass", face(plate=(150, 160, 175)), dict(GOOD, plateBase="#96a0af"), None)
case("light plate passes in dark-ink mode", face(plate=(226, 230, 233)), dict(GOOD, inkMode="dark", plateBase="#e2e6e9"), None)
case("label in the bar zone fails 'clear'", face(extra=lambda d: d.text((20, 12), "SCREW + LABEL", fill=(240, 240, 240))), GOOD, "F2")
case("screw in the bar zone fails 'clear'", face(extra=lambda d: d.ellipse([10, 10, 28, 28], fill=(200, 200, 200))), GOOD, "F2")
case("separate dark frame band fails 'plate reaches top'", face(extra=lambda d: d.rectangle([0, 0, 640, 40], fill=(8, 8, 8))), dict(GOOD, plateBase="#7a1c1c"), "F3")
case("label in the second row of a two-row bar fails 'clear'", face(w=500, h=300, extra=lambda d: d.text((20, 52), "SCREW + LABEL", fill=(240, 240, 240))), dict(centred(500), barRows=2), "F2")
case("460 px wide with a two-row bar passes", face(w=460, h=300), dict(centred(460), barRows=2), None)
case("narrower than 460 px fails", face(w=400, h=300), dict(centred(400), barRows=2), "F4")
case("too short a window", face(w=500, h=200), centred(500, y=100), "F4")
case("an element past the window edge is clipped", face(), EL(knob("Drive", 600, 140, 64)), ["F8", "F9"])
case("two elements cutting into each other are clipped", face(), EL(knob("Drive", 260, 140, 64), knob("Mix", 316, 140, 64)), "F8")
case("a control in the bar zone is clipped by the bar", face(), EL(knob("Drive", 288, 20, 64)), ["F8", "F9"])
case("a section that contains its controls is fine", face(), EL({"name": "Filter", "kind": "section", "box": [200, 100, 240, 140]}, knob("Cutoff", 240, 140, 64), knob("Res", 336, 140, 64)), None)
case("unbalanced side margins fail proportion", face(), EL(knob("Drive", 100, 140, 64)), "F9")
case("near-identical sizes fail proportion", face(), EL(knob("Drive", 232, 140, 64), knob("Mix", 344, 140, 60)), "F9")
case("a row without a shared line fails proportion", face(), EL(knob("Drive", 232, 140, 64), knob("Mix", 344, 152, 64)), "F9")
case("an element off the 1 mm grid fails proportion", face(), EL(knob("Drive", 287, 141, 64)), "F9")
case("wrong size and family fail typography", face(), dict(GOOD, texts=[dict(GOOD["texts"][1], size=10, family="Segoe UI")]), "F5")
case("an overlay text fails the print rule", face(), dict(GOOD, texts=GOOD["texts"] + [{"text": "MIX", "role": "controlLabel", "family": "Archivo Expanded", "size": 11.5, "weight": 600, "kind": "overlay"}]), "F6")
case("missing light-panel pass fails declarations", face(), dict(GOOD, lightPanel=None), "F7")

bad = 0
for name, img, desc, expect in CASES:
    r = run(img, copy.deepcopy(desc))
    fails = sorted(k for k, ok in r.items() if not ok)
    want = [] if expect is None else sorted([expect] if isinstance(expect, str) else expect)
    ok = fails == want
    bad += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {name}: failed checks {fails or 'none'}{'' if ok else '  (expected ' + str(expect or 'none') + ')'}")
print("PASS" if not bad else f"FAIL ({bad})"); sys.exit(1 if bad else 0)
