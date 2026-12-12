#!/usr/bin/env python3
"""Compare a product repo's build metadata with products/plugin_metadata.json + tokens/brand.json. Read-only.

usage: python3 tools/check_metadata.py <Product> <path to product repo>       -> differences, exit 1 if any
       python3 tools/check_metadata.py --all <dir containing the repos>      -> status table for every product
JUCE products: parses juce_add_plugin(...) in the CMakeLists. VST3-SDK products (Cry, MQ-5): looks for the vendor and
category strings in the source. Paths: flags hard-coded old vendor folders (e.g. "R4N") in source and installers.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = json.load(open(os.path.join(ROOT, "tokens", "brand.json")))
M = json.load(open(os.path.join(ROOT, "products", "plugin_metadata.json")))
REPOS = {"Anbu": "anbu", "Cry": "cry-vst", "X": "xbass", "MQ-5": "mq-5", "IH1": "ih1", "Neethi": "neethi", "Kural": "kural",
         "Isai": "isai", "Thudi": "thudi", "Atelier": "sonic-lab"}
OLD = ["R4N", "X Audio"]
KEYS = {"PRODUCT_NAME", "COMPANY_CODE", "COMPANY_NAME", "COMPANY_WEBSITE", "COMPANY_EMAIL", "COMPANY_COPYRIGHT", "BUNDLE_ID", "PLUGIN_MANUFACTURER_CODE",
        "PLUGIN_CODE", "FORMATS", "VST3_CATEGORIES", "AU_MAIN_TYPE", "IS_SYNTH", "NEEDS_MIDI_INPUT", "NEEDS_MIDI_OUTPUT", "IS_MIDI_EFFECT",
        "EDITOR_WANTS_KEYBOARD_FOCUS", "COPY_PLUGIN_AFTER_BUILD", "VERSION", "ICON_BIG", "ICON_SMALL", "MICROPHONE_PERMISSION_ENABLED",
        "VST3_AUTO_MANIFEST", "PLUGIN_NAME", "DESCRIPTION", "HARDENED_RUNTIME_ENABLED", "NEEDS_CURL", "NEEDS_WEB_BROWSER", "LV2URI"}


def files(repo, exts):
    for d, dirs, fs in os.walk(repo):
        dirs[:] = [x for x in dirs if x not in (".git", "build", "external", "JUCE", "deps", "audit")]
        for f in fs:
            if f.endswith(exts) or f == "CMakeLists.txt":
                yield os.path.join(d, f)


def juce_args(repo):
    for f in files(repo, (".txt",)):
        s = open(f, errors="ignore").read()
        i = s.find("juce_add_plugin")
        if i >= 0 and "(" in s[i:i + 30]:
            j = s.index("(", i) + 1; depth = 1; k = j
            while k < len(s) and depth:          # balanced parentheses: ${VAR} and the closing ) may share a line
                depth += {"(": 1, ")": -1}.get(s[k], 0); k += 1
            body = re.sub(r"#[^\n]*", "", s[j:k - 1])
            out, cur = {}, None
            for tok in re.findall(r'"[^"]*"|\S+', body):
                if tok in KEYS:
                    cur = tok; out[cur] = []
                elif cur:
                    out[cur].append(tok.strip('"'))
            return out, f
    return None, None


def check(name, repo):
    p = M["products"][name]; issues = []
    a, where = juce_args(repo)
    if a:
        v = " ".join(a.get("COMPANY_NAME", []))
        if v != B["vendorName"]: issues.append(f'vendor "{v}" -> "{B["vendorName"]}"')
        cats = a.get("VST3_CATEGORIES", [])
        if cats != p["vst3"]: issues.append(f'VST3 categories {"|".join(cats) or "-"} -> {"|".join(p["vst3"])}')
        syn = (a.get("IS_SYNTH", ["FALSE"])[0].upper() == "TRUE")
        if syn != (p["kind"] == "instrument"): issues.append(f'IS_SYNTH {syn} -> {p["kind"] == "instrument"}')
        mid = (a.get("NEEDS_MIDI_INPUT", ["FALSE"])[0].upper() == "TRUE")
        if mid != p["midiIn"]: issues.append(f'NEEDS_MIDI_INPUT {mid} -> {p["midiIn"]}')
        mc = (a.get("PLUGIN_MANUFACTURER_CODE") or ["-"])[0]
        if B["manufacturerCode"].get("approved") and mc != B["manufacturerCode"]["value"]:
            issues.append(f'manufacturer code {mc} -> {B["manufacturerCode"]["value"]}')
        bid = (a.get("BUNDLE_ID") or ["-"])[0]
        if not bid.startswith(B["bundleIdPrefix"]): issues.append(f"bundle id {bid} -> {B['bundleIdPrefix']}.…")
    else:
        src = "\n".join(open(f, errors="ignore").read() for f in files(repo, (".cpp", ".h")))
        if f'"{B["vendorName"]}"' not in src: issues.append(f'vendor string "{B["vendorName"]}" not found (VST3 SDK factory)')
        if "|".join(p["vst3"]) not in src: issues.append(f'VST3 category "{"|".join(p["vst3"])}" not found')
    old = set()
    for f in files(repo, (".cpp", ".h", ".iss", ".nsi", ".cmake")):
        s = open(f, errors="ignore").read()
        for o in OLD:
            if re.search(r'["\\/]' + re.escape(o) + r'["\\/]', s) or re.search(r'getChildFile\s*\(\s*"' + re.escape(o) + '"', s):
                old.add(os.path.relpath(f, repo))
    if old: issues.append(f"old vendor name in paths/strings: {', '.join(sorted(old)[:4])}{' …' if len(old) > 4 else ''}")
    return issues


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--all":
        base = sys.argv[2]; bad = 0
        print("| Product | Status |\n|---|---|")
        for n, r in REPOS.items():
            path = next((os.path.join(base, c) for c in (r, r.capitalize(), r.upper()) if os.path.isdir(os.path.join(base, c))), None)
            if not path: print(f"| {n} | repo not found under {base} |"); continue
            i = check(n, path); bad += bool(i)
            print(f"| {n} | {'OK' if not i else '; '.join(i)} |")
        sys.exit(1 if bad else 0)
    if len(sys.argv) != 3: sys.exit(__doc__)
    i = check(sys.argv[1], sys.argv[2])
    print("\n".join(i) if i else "OK"); sys.exit(1 if i else 0)


if __name__ == "__main__":
    main()
