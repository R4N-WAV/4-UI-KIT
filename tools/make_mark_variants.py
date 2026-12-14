#!/usr/bin/env python3
"""Make the approved colour versions of the 4 from the master artwork. Colour change only.

usage: python3 -I tools/make_mark_variants.py [<master.png> <out_dir>]   (default: assets/brand/4_master.png -> assets/brand/)
The master is never modified. Every output keeps the master's exact alpha channel and size
(cropped to the glyph's alpha bounding box); only RGB is replaced. The script verifies that.
Approved versions: white (top bar, light ink) and black (= the master's own colour, dark ink), 2026-12-12.
"""
import json
import os
import sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_T = json.load(open(os.path.join(ROOT, "tokens", "top_bar.tokens.json")))
VARIANTS = {"4_white.png": _T["inkModes"]["light"]["ink"], "4_black.png": _T["inkModes"]["dark"]["ink"]}


def main(master, out):
    os.makedirs(out, exist_ok=True)
    src = Image.open(master).convert("RGBA")
    a = src.getchannel("A")
    box = a.getbbox()
    a = a.crop(box)
    for name, hexcol in VARIANTS.items():
        rgb = tuple(int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
        im = Image.merge("RGBA", [Image.new("L", a.size, c) for c in rgb] + [a])
        if im.getchannel("A").tobytes() != a.tobytes():
            sys.exit("alpha changed: refusing to write " + name)
        im.save(os.path.join(out, name))
        print(f"{name}: {im.size[0]}x{im.size[1]}, colour {hexcol}, alpha identical to master crop {box}")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        main(os.path.join(ROOT, "assets", "brand", "4_master.png"), os.path.join(ROOT, "assets", "brand"))
    elif len(sys.argv) == 3:
        main(sys.argv[1], sys.argv[2])
    else:
        sys.exit(__doc__)
