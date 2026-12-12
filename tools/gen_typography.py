#!/usr/bin/env python3
"""Check tokens/typography.tokens.json and write generated/typography_tokens.js and generated/TypographyTokens.h.
usage: python3 tools/gen_typography.py   (never edit the generated files by hand)
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = json.load(open(os.path.join(ROOT, "tokens", "typography.tokens.json")))
BAR = json.load(open(os.path.join(ROOT, "tokens", "top_bar.tokens.json")))

errs = []
w = [s["wdth"] for s in T["widthLadder"]]
if w != sorted(w, reverse=True):
    errs.append("width ladder must go from widest to narrowest")
if T["widthLadder"][-1]["name"] != BAR["type"]["ui"]["family"]:
    errs.append("the narrowest step must be the top bar's typeface (one family for bar and faces)")
for r, v in T["roles"].items():
    if v["size"] < T["minSizePx"]:
        errs.append(f"{r} is below the minimum size")
if T["ink"]["minContrast"] != BAR["plate"]["minContrastWithInk"]:
    errs.append("panel print uses the same contrast rule as the top bar")
for e in errs:
    print("TOKEN CHECK FAILED:", e)
if errs:
    sys.exit(1)
out = os.path.join(ROOT, "generated"); os.makedirs(out, exist_ok=True)
open(os.path.join(out, "typography_tokens.js"), "w").write(
    "// GENERATED from tokens/typography.tokens.json by tools/gen_typography.py. Do not edit.\nwindow.TYPOGRAPHY = "
    + json.dumps(T, indent=1, ensure_ascii=False) + ";\n")
L = ["// GENERATED from tokens/typography.tokens.json by tools/gen_typography.py. Do not edit.",
     f"// panel typography v{T['version']}. Sizes in logical px at 100% host scale.", "#pragma once",
     "namespace four::ui::type {", f'inline constexpr const char* kVersion = "{T["version"]}";',
     f'inline constexpr const char* kFamily = "{T["family"]}";',
     "inline constexpr float kWidthLadder[] = {" + ", ".join(f"{s['wdth']}f" for s in T["widthLadder"]) + "};",
     f"inline constexpr float kMinSizePx = {float(T['minSizePx'])}f;"]
for r, v in T["roles"].items():
    n = r[0].upper() + r[1:]
    L += [f"inline constexpr int k{n}Weight = {v['weight']};", f"inline constexpr float k{n}Size = {float(v['size'])}f;",
          f"inline constexpr float k{n}TrackingEm = {float(v['trackingEm'])}f;"]
L.append("}  // namespace four::ui::type")
open(os.path.join(out, "TypographyTokens.h"), "w").write("\n".join(L) + "\n")
print("tokens OK, generated/typography_tokens.js and generated/TypographyTokens.h written")
