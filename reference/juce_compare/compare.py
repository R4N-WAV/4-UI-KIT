#!/usr/bin/env python3
"""Compare the JUCE module (juce/snapshot) with the browser reference, case by case.

usage: python3 reference/juce_compare/compare.py      (after browser.js and four_ui_snapshot; run.sh does all three)
Checks, per case of cases.json:
  layout   every bar item and every menu part (sheet, search, tabs, close, actions, heads, rows) within TOL px
  fit      both sides agree that the bar and the menu fit
  pixels   reported, not judged: mean |difference| and the share of pixels off by more than 24/255
           (text rasterisers differ; the glyphs the fonts lack are shapes in JUCE, fallback-font glyphs in the browser)
Writes out/<id>_compare.png: browser, JUCE, and the difference x4. Prints PASS or FAIL.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
TOL = 1.0   # logical px


def worst(pairs):
    w = (0.0, None)
    for name, a, b in pairs:
        d = max(abs(x - y) for x, y in zip(a, b))
        if d > w[0]:
            w = (d, name)
    return w


def main():
    br = json.load(open(os.path.join(OUT, "browser_boxes.json")))
    ju = json.load(open(os.path.join(OUT, "juce_boxes.json")))
    bad = 0
    for cid, b in br.items():
        j = ju[cid]
        msgs = []
        if [i["id"] for i in b["items"]] != [i["id"] for i in j["items"]]:
            msgs.append("bar items differ"); bad += 1
        wb = worst((i["id"], i["box"], k["box"]) for i, k in zip(b["items"], j["items"]))
        line = f"{cid:12s} bar {wb[0]:5.2f}px"
        if wb[0] > TOL: msgs.append(f"bar item '{wb[1]}' off by {wb[0]:.2f}px")
        if b["fits"] != j["fits"]: msgs.append("bar fit disagrees")
        if b.get("rows") != j.get("rows"): msgs.append(f"rows {b.get('rows')} vs {j.get('rows')}")
        line += f" ({b.get('rows')} row{'s' if b.get('rows', 1) > 1 else ''})"
        if "menu" in b:
            bm, jm = b["menu"], j.get("menu", [])
            key = lambda x: (x["kind"], x["label"].upper() if x["kind"] in ("tab", "category", "preset", "action", "head") else "")
            jd = {}
            for x in jm:
                jd.setdefault(key(x), []).append(x["box"])
            pairs, missing = [], []
            seen = {}
            for x in bm:
                k = key(x); n = seen.get(k, 0); seen[k] = n + 1
                if k in jd and n < len(jd[k]):
                    pairs.append((f"{x['kind']} '{x['label']}'", x["box"], jd[k][n]))
                else:
                    missing.append(k)
            wm = worst(pairs)
            line += f"  menu {wm[0]:5.2f}px ({len(pairs)} parts)  rows {b['visibleRows']}/{j['visibleRows']}"
            if missing: msgs.append(f"menu parts missing in JUCE: {missing[:4]}")
            if len(jm) != len(bm): msgs.append(f"menu part count {len(bm)} vs {len(jm)}")
            if wm[0] > TOL: msgs.append(f"menu {wm[1]} off by {wm[0]:.2f}px")
            if b["menuFit"] != j["menuFit"]: msgs.append("menu fit disagrees")
        A = np.asarray(Image.open(os.path.join(OUT, f"{cid}_browser.png")).convert("RGB"), float)
        B = np.asarray(Image.open(os.path.join(OUT, f"{cid}_juce.png")).convert("RGB"), float)
        h, w = min(A.shape[0], B.shape[0]), min(A.shape[1], B.shape[1])
        D = np.abs(A[:h, :w] - B[:h, :w])
        line += f"  pixels: mean {D.mean():4.1f}, off {100 * (D.max(2) > 24).mean():4.1f}%"
        comp = np.concatenate([A[:h, :w], B[:h, :w], np.clip(D * 4, 0, 255)], 0).astype(np.uint8)
        Image.fromarray(comp).save(os.path.join(OUT, f"{cid}_compare.png"))
        if msgs:
            bad += 1
        print(line + ("   " + "; ".join(msgs) if msgs else ""))
    print("FAIL" if bad else "PASS")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
