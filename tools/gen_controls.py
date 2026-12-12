#!/usr/bin/env python3
"""Check tokens/controls.tokens.json and write generated/controls_tokens.js and generated/ControlTokens.h.
usage: python3 tools/gen_controls.py   (never edit the generated files by hand)
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = json.load(open(os.path.join(ROOT, "tokens", "controls.tokens.json")))


def check():
    c, e = T["continuous"], []
    if not 0 < c["fineFactor"] < 1:
        e.append("fineFactor must be between 0 and 1")
    if abs(c["wheelFinePerNotch"] / c["wheelPerNotch"] - c["fineFactor"]) > 1e-9:
        e.append("fine wheel must be wheel x fineFactor")
    if abs(c["keyFineStep"] / c["keyStep"] - c["fineFactor"]) > 1e-9:
        e.append("fine key step must be key step x fineFactor")
    if c["detent"]["widthPx"] >= c["dragFullTravelPx"] / 10:
        e.append("detent too wide")
    if "rightClick" not in T["host"] or "never replaced" not in T["host"]["rightClick"]:
        e.append("the host keeps the right-click menu")
    return e


def main():
    errs = check()
    for x in errs:
        print("TOKEN CHECK FAILED:", x)
    if errs:
        sys.exit(1)
    out = os.path.join(ROOT, "generated"); os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "controls_tokens.js"), "w").write(
        "// GENERATED from tokens/controls.tokens.json by tools/gen_controls.py. Do not edit.\nwindow.CONTROLS = "
        + json.dumps(T, indent=1, ensure_ascii=False) + ";\n")
    c = T["continuous"]
    L = ["// GENERATED from tokens/controls.tokens.json by tools/gen_controls.py. Do not edit.",
         f"// controls v{T['version']}. Distances in logical px at 100% host scale; values as fractions of the normalised range.",
         "#pragma once", "namespace four::ui::controls {", f'inline constexpr const char* kVersion = "{T["version"]}";']
    for k in ("dragFullTravelPx", "fineFactor", "wheelPerNotch", "wheelFinePerNotch", "wheelGestureIdleMs", "keyStep", "keyFineStep", "keyPageStep"):
        L.append(f"inline constexpr double k{k[0].upper()}{k[1:]} = {float(c[k])};")
    L.append(f"inline constexpr double kDetentWidthPx = {float(c['detent']['widthPx'])};")
    L.append(f"inline constexpr double kSteppedDragPxPerStep = {float(T['stepped']['dragPxPerStep'])};")
    L.append(f"inline constexpr double kHoverDelayMs = {float(T['feedback']['hoverDelayMs'])};")
    L.append("}  // namespace four::ui::controls")
    open(os.path.join(out, "ControlTokens.h"), "w").write("\n".join(L) + "\n")
    print("tokens OK, generated/controls_tokens.js and generated/ControlTokens.h written")


if __name__ == "__main__":
    main()
