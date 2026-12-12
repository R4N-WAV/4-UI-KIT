#!/usr/bin/env python3
"""Make the approved colour versions of the 4 from the master artwork. Colour change only.

usage: python3 -I tools/make_mark_variants.py <master.png> <out_dir>
The master is never modified. Every output keeps the master's exact alpha channel and size
(cropped to the glyph's alpha bounding box); only RGB is replaced. The script verifies that.
Approved versions: white (top bar ink, 2026-12-12). Black = the master itself.
"""
import json
import os
import sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VARIANTS = {"4_white.png": json.load(open(os.path.join(ROOT, "tokens", "top_bar.tokens.json")))["colour"]["ink"]}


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
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
