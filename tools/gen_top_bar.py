#!/usr/bin/env python3
"""Generate framework constants from tokens/top_bar.tokens.json and check the tokens are self-consistent.

usage: python3 tools/gen_top_bar.py            (writes generated/, exits 1 on a failed check)
Outputs:
  generated/top_bar_tokens.js   window.TOPBAR = {...}  (reference page)
  generated/TopBarTokens.h      constexpr values for C++ adapters (JUCE / VSTGUI / Win32)
Never edit generated files by hand.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cpp_css import twins, str_list, cstr  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "tokens", "top_bar.tokens.json")
OUT = os.path.join(ROOT, "generated")


def check(t):
    g, errs = t["geometry"], []
    want = g["controlHeight"] * math.tan(math.radians(90 - g["cutAngleDeg"]))
    if abs(want - g["cutOffset"]) > 0.1:
        errs.append(f"cutOffset {g['cutOffset']} != controlHeight*tan(90-angle) = {want:.2f}")
    if g["controlTop"] * 2 + g["controlHeight"] != g["barHeight"]:
        errs.append("controls are not vertically centred: 2*controlTop + controlHeight != barHeight")
    if g["markHeight"] != g["controlHeight"]:
        errs.append("markHeight must equal controlHeight")
    if t["plate"]["zoneHeight"] != g["barHeight"]:
        errs.append("plate.zoneHeight must equal barHeight")
    p = t["plate"]
    maxL = 1.05 / p["minContrastWithInk"] - 0.05          # white ink
    minL = 0.05 * p["minContrastWithInk"] - 0.05          # black ink
    if abs(maxL - p["maxLuminanceForLightInk"]) > 0.002:
        errs.append(f"plate.maxLuminanceForLightInk != {maxL:.4f}")
    if abs(minL - p["minLuminanceForDarkInk"]) > 0.002:
        errs.append(f"plate.minLuminanceForDarkInk != {minL:.4f}")
    if set(t["inkModes"]["light"]) != set(t["inkModes"]["dark"]):
        errs.append("ink modes must define the same keys")
    if t["inkModes"]["light"]["ink"].upper() != "#FFFFFF" or t["inkModes"]["dark"]["ink"].upper() != "#000000":
        errs.append("ink modes: light = #FFFFFF, dark = #000000 (owner decisions)")
    import re
    for m in ("light", "dark"):
        gf = t["inkModes"][m].get("glassFill", "")
        a = re.findall(r"[\d.]+", gf)
        if len(a) != 4 or not 0.2 <= float(a[3]) <= 0.8:
            errs.append(f"inkModes.{m}.glassFill must be a translucent rgba (alpha 0.2-0.8): the plate shows through the glass")
    if not 0 < t["colour"].get("glassBlur", 0) <= 16:
        errs.append("colour.glassBlur must be 1-16 px (the bar sits on smoked glass, kit 1.5.0)")
    if "learn" in t["order"]:
        errs.append("Learn was removed from the bar (owner, 2026-12-12)")
    flat = [k for grp in t["groups"] for k in grp]
    if flat != [k for k in t["order"] if k not in ("separator", "spacer")]:
        errs.append("groups must hold every bar item except separators and the spacer, once, in bar order")
    if g["rowHeight"] != g["barHeight"]:
        errs.append("rowHeight must equal barHeight (a wrapped row is a full bar row)")
    if g["scaleBelowWidth"] != g["minWindowWidth"]:
        errs.append("scaleBelowWidth must equal minWindowWidth (scaling is only the safety net below the minimum)")
    if g["maxRows"] != 2:
        errs.append("the bar has at most two rows (owner, kit 1.3.0); reference/top_bar/fitcheck.js proves it")
    for pair in t["pairs"]:
        a, b = (t["order"].index(x) for x in pair)
        if b != a + 1:
            errs.append(f"pair {pair} is not adjacent in order")
    return errs


def cpp_name(k):
    return "k" + k[0].upper() + k[1:]


def main():
    t = json.load(open(SRC))
    errs = check(t)
    for e in errs:
        print("TOKEN CHECK FAILED:", e)
    if errs:
        sys.exit(1)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "top_bar_tokens.js"), "w") as f:
        f.write("// GENERATED from tokens/top_bar.tokens.json by tools/gen_top_bar.py. Do not edit.\n")
        f.write("window.TOPBAR = " + json.dumps(t, indent=1, ensure_ascii=False) + ";\n")
    lines = ["// GENERATED from tokens/top_bar.tokens.json by tools/gen_top_bar.py. Do not edit.",
             f"// top_bar {t['name']} v{t['version']}. Units: logical px at 100% host scale.",
             "#pragma once", "namespace four::ui::topbar {",
             f'inline constexpr const char* kVersion = "{t["version"]}";']
    for k, v in t["geometry"].items():
        lines.append(f"inline constexpr float {cpp_name(k)} = {float(v)}f;")
    def colour_lines(items, prefix=""):
        out = []
        for k, v in items:
            n = cpp_name(prefix + k[0].upper() + k[1:] if prefix else k)
            if isinstance(v, (int, float)):
                out.append(f"inline constexpr float {n} = {float(v)}f;")
            elif v.startswith("#"):
                out.append(f"inline constexpr unsigned {n} = 0xFF{v[1:].upper()}u;  // ARGB")
            else:
                out.append(f'inline constexpr const char* {n} = "{v}";')
                out += twins(n, v)
        return out
    for mode, vals in t["inkModes"].items():
        lines.append(f"namespace {mode}Ink {{")
        lines += colour_lines([(k, v) for k, v in vals.items()])
        lines.append("}")
    for k, v in t["colour"].items():
        if isinstance(v, (int, float)):
            lines.append(f"inline constexpr float {cpp_name(k)} = {float(v)}f;")
        elif v.startswith("#"):
            lines.append(f"inline constexpr unsigned {cpp_name(k)} = 0xFF{v[1:].upper()}u;  // ARGB")
        else:
            lines.append(f'inline constexpr const char* {cpp_name(k)} = "{v}";')
            lines += twins(cpp_name(k), v)
    for k, v in t["type"].items():
        if isinstance(v, dict):
            n = k[0].upper() + k[1:]
            lines += [f'inline constexpr const char* kFont{n}Family = "{v["family"]}";',
                      f"inline constexpr int kFont{n}Weight = {v['weight']};",
                      f"inline constexpr float kFont{n}Size = {float(v['size'])}f;",
                      f"inline constexpr float kFont{n}TrackingEm = {float(v['trackingEm'])}f;",
                      f"inline constexpr bool kFont{n}Upper = {'true' if v.get('case') == 'upper' else 'false'};"]
        else:
            lines.append(f"inline constexpr float kFont{k[0].upper() + k[1:]} = {float(v)}f;")
    # structure: order, pairs, compact mode, labels (a C++ bar must use these, not its own copy)
    lines += str_list("kOrder", t["order"])
    # wrapping groups: kGroupOf[i] is the group of kGroupItems[i]
    lines += str_list("kGroupItems", [k for grp in t["groups"] for k in grp])
    lines.append("inline constexpr int kGroupOf[] = { " + ", ".join(str(i) for i, grp in enumerate(t["groups"]) for _ in grp) + " };")
    lines.append(f"inline constexpr int kGroupCount = {len(t['groups'])};")
    lines += str_list("kPairs", [x for p in t["pairs"] for x in p])
    lines += str_list("kLabelIds", list(t["labels"])) + str_list("kLabels", list(t["labels"].values()))
    for k, v in t["plate"].items():
        if isinstance(v, (int, float)):
            lines.append(f"inline constexpr float kPlate{k[0].upper() + k[1:]} = {float(v)}f;")
    lines.append("}  // namespace four::ui::topbar")
    with open(os.path.join(OUT, "TopBarTokens.h"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("tokens OK, generated/top_bar_tokens.js and generated/TopBarTokens.h written")


if __name__ == "__main__":
    main()
