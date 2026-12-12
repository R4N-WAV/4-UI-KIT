#!/usr/bin/env python3
"""Generate per-plugin build metadata from tokens/brand.json + products/plugin_metadata.json.

usage: python3 tools/gen_metadata.py
Writes, per product:
  generated/metadata/<Product>.cmake   variables + FOUR_<KEY>_JUCE_ARGS for juce_add_plugin(... ${FOUR_<KEY>_JUCE_ARGS})
  generated/metadata/<Product>.h       constants for VST3-SDK plugins (vendor, category string, URL, e-mail, paths)
Checks: categories use the official vocabularies; instruments are Instrument/aumu/Generators, effects Fx/aufx|aumf/Effects.
The manufacturer code is only emitted once tokens/brand.json marks it approved.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = json.load(open(os.path.join(ROOT, "tokens", "brand.json")))
M = json.load(open(os.path.join(ROOT, "products", "plugin_metadata.json")))
OUT = os.path.join(ROOT, "generated", "metadata")


def key(name):
    return re.sub(r"[^A-Z0-9]", "", name.upper())


def check():
    e = []
    for n, p in M["products"].items():
        for c in p["vst3"]:
            if c not in M["vst3SubcategoryVocabulary"]:
                e.append(f"{n}: unknown VST3 subcategory {c}")
        for c in p["clap"]:
            if c not in M["clapFeatureVocabulary"]:
                e.append(f"{n}: unknown CLAP feature {c}")
        inst = p["kind"] == "instrument"
        if inst != (p["vst3"][0] == "Instrument") or inst != (p["au"] == "aumu") or inst != (p["flStudio"] == "Generators") or inst != ("instrument" in p["clap"]):
            e.append(f"{n}: instrument/effect flags disagree")
        if p["au"] == "aumf" and not p["midiIn"]:
            e.append(f"{n}: aumf needs MIDI input")
        if not re.fullmatch(r"[A-Za-z0-9]{4}", p["code"]):
            e.append(f"{n}: plugin code must be 4 characters")
    mc = B["manufacturerCode"]["value"]
    if not (re.fullmatch(r"[A-Za-z0-9]{4}", mc) and re.search(r"[A-Z]", mc)):
        e.append("manufacturer code must be 4 characters with at least one capital")
    return e


def main():
    errs = check()
    for x in errs:
        print("METADATA CHECK FAILED:", x)
    if errs:
        sys.exit(1)
    os.makedirs(OUT, exist_ok=True)
    approved = B["manufacturerCode"].get("approved", False)
    for n, p in M["products"].items():
        k = key(n); inst = p["kind"] == "instrument"
        bundle = f'{B["bundleIdPrefix"]}.{re.sub(r"[^a-z0-9]", "", n.lower())}'
        cats = " ".join(f'"{c}"' for c in p["vst3"])
        lines = [f"# GENERATED from tokens/brand.json + products/plugin_metadata.json by tools/gen_metadata.py. Do not edit.",
                 f'set(FOUR_{k}_VENDOR "{B["vendorName"]}")', f'set(FOUR_{k}_BUNDLE_ID "{bundle}")',
                 f'set(FOUR_{k}_VST3_CATEGORY "{"|".join(p["vst3"])}")',
                 f"set(FOUR_{k}_JUCE_ARGS", f'    PRODUCT_NAME "{n}"', f'    COMPANY_NAME "{B["vendorName"]}"',
                 f'    COMPANY_COPYRIGHT "{B["copyright"]}"', f'    BUNDLE_ID "{bundle}"', f'    PLUGIN_CODE {p["code"]}',
                 f"    VST3_CATEGORIES {cats}", f'    AU_MAIN_TYPE {dict(aufx="kAudioUnitType_Effect", aumf="kAudioUnitType_MusicEffect", aumu="kAudioUnitType_MusicDevice")[p["au"]]}',
                 f'    IS_SYNTH {"TRUE" if inst else "FALSE"}', f'    NEEDS_MIDI_INPUT {"TRUE" if p["midiIn"] else "FALSE"}',
                 "    NEEDS_MIDI_OUTPUT FALSE", "    IS_MIDI_EFFECT FALSE"]
        if approved:
            lines.append(f'    PLUGIN_MANUFACTURER_CODE {B["manufacturerCode"]["value"]}')
        else:
            lines.append(f'    # PLUGIN_MANUFACTURER_CODE: not emitted until the owner approves it in tokens/brand.json (proposed {B["manufacturerCode"]["value"]})')
        lines.append(")")
        open(os.path.join(OUT, f"{n}.cmake"), "w").write("\n".join(lines) + "\n")
        h = ["// GENERATED from tokens/brand.json + products/plugin_metadata.json by tools/gen_metadata.py. Do not edit.", "#pragma once",
             f"namespace four::meta::{k.lower()} {{",
             f'inline constexpr const char* kVendor = "{B["vendorName"]}";',
             f'inline constexpr const char* kVendorUrl = "{B["vendorUrl"]}";',
             f'inline constexpr const char* kVendorEmail = "{B["vendorEmail"]}";',
             f'inline constexpr const char* kProductName = "{n}";',
             f'inline constexpr const char* kVst3Category = "{"|".join(p["vst3"])}";',
             f'inline constexpr bool kIsInstrument = {"true" if inst else "false"};',
             f'inline constexpr const char* kPresetFolder = "{B["paths"]["userPresets"].replace("{product}", n)}";',
             "}"]
        open(os.path.join(OUT, f"{n}.h"), "w").write("\n".join(h) + "\n")
    print(f"metadata OK for {len(M['products'])} products, written to generated/metadata/"
          + ("" if approved else " (manufacturer code pending owner approval)"))


if __name__ == "__main__":
    main()
