#!/usr/bin/env python3
"""Check tokens/preset_menu.tokens.json against itself and the top bar, and write generated constants.

usage: python3 tools/gen_preset_menu.py
Outputs: generated/preset_menu_tokens.js (window.PRESETMENU), generated/PresetMenuTokens.h. Never edit them by hand.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cpp_css import twins, str_list  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = json.load(open(os.path.join(ROOT, "tokens", "preset_menu.tokens.json")))
BAR = json.load(open(os.path.join(ROOT, "tokens", "top_bar.tokens.json")))


def check():
    e, s, l, bg = [], T["sheet"], T["layout"], BAR["geometry"]
    if s["insetX"] != bg["padX"]:
        e.append("sheet.insetX must equal the bar's padX")
    if s["minWindowWidth"] != bg["minWindowWidth"]:
        e.append("sheet.minWindowWidth must equal the bar's minWindowWidth")
    # the normal layout must fit the narrowest window: search + four tabs + close in the header
    sw = s["minWindowWidth"] - 2 * s["insetX"]
    if sw < 430:
        e.append(f"at the minimum width the sheet is {sw} px; the header needs 430 (measured by reference/preset_menu/fitcheck.js)")
    # the smallest windows (one-row and two-row bar) must still show header, minVisibleRows and footer
    need = l["headerHeight"] + l["sectionHeadHeight"] + s["minVisibleRows"] * l["rowHeight"] + l["footerHeight"]
    for rows, H in ((1, s["minWindowHeight"]), (2, s["minWindowHeightTwoRowBar"])):
        h = H - rows * bg["rowHeight"] - s["gapBelowBar"] - s["insetBottom"]
        if h < need:
            e.append(f"a {H} px window with a {rows}-row bar gives {h} px of sheet, needs {need}")
    if set(T["surfaces"]["light"]) != set(T["surfaces"]["dark"]):
        e.append("both surfaces must define the same keys")
    if set(T["surfaces"]) - {"light", "dark", "backdropBlur", "rule"}:
        e.append("unknown surface mode")
    if set(BAR["inkModes"]) != {"light", "dark"}:
        e.append("bar ink modes changed: update the menu surfaces")
    if l["footerActions"] != ["Save as…", "Rename", "Delete", "Show folder"]:
        e.append("footer actions are owner-approved: Save as…, Rename, Delete, Show folder")
    return e


def main():
    errs = check()
    for x in errs:
        print("TOKEN CHECK FAILED:", x)
    if errs:
        sys.exit(1)
    out = os.path.join(ROOT, "generated"); os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "preset_menu_tokens.js"), "w") as f:
        f.write("// GENERATED from tokens/preset_menu.tokens.json by tools/gen_preset_menu.py. Do not edit.\n")
        f.write("window.PRESETMENU = " + json.dumps(T, indent=1, ensure_ascii=False) + ";\n")
    L = ["// GENERATED from tokens/preset_menu.tokens.json by tools/gen_preset_menu.py. Do not edit.",
         f"// preset_menu {T['name']} v{T['version']}. Units: logical px at 100% host scale.", "#pragma once",
         "namespace four::ui::presetmenu {", f'inline constexpr const char* kVersion = "{T["version"]}";']
    for grp in ("sheet", "layout"):
        for k, v in T[grp].items():
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                L.append(f"inline constexpr float k{grp.capitalize()}{k[0].upper()}{k[1:]} = {float(v)}f;")
    for mode in ("light", "dark"):
        L.append(f"namespace {mode}Ink {{")
        for k, v in T["surfaces"][mode].items():
            if k == "use":
                continue
            if isinstance(v, (int, float)):
                L.append(f"inline constexpr float k{k[0].upper()}{k[1:]} = {float(v)}f;")
            elif v.startswith("#"):
                L.append(f"inline constexpr unsigned k{k[0].upper()}{k[1:]} = 0xFF{v[1:].upper()}u;  // ARGB")
            else:
                L.append(f'inline constexpr const char* k{k[0].upper()}{k[1:]} = "{v}";')
                L += twins(f"k{k[0].upper()}{k[1:]}", v)
        L.append("}")
    L.append(f'inline constexpr const char* kLayoutSearchPlaceholder = "{T["layout"]["searchPlaceholder"]}";')
    L.append(f"inline constexpr float kSurfacesBackdropBlur = {float(T['surfaces']['backdropBlur'])}f;")
    L += str_list("kLayoutTabs", T["layout"]["tabs"]) + str_list("kLayoutFooterActions", T["layout"]["footerActions"])
    L.append(f"inline constexpr bool kLayoutFooterAlignRight = {'true' if T['layout']['footerAlign'] == 'right' else 'false'};")
    L.append("}  // namespace four::ui::presetmenu")
    with open(os.path.join(out, "PresetMenuTokens.h"), "w") as f:
        f.write("\n".join(L) + "\n")
    print("tokens OK, generated/preset_menu_tokens.js and generated/PresetMenuTokens.h written")


if __name__ == "__main__":
    main()
