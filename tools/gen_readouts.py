#!/usr/bin/env python3
"""Check tokens/readouts.tokens.json and write generated/readouts_tokens.js (window.READOUTS) for reference pages.
usage: python3 tools/gen_readouts.py   (never edit the generated file by hand)
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = json.load(open(os.path.join(ROOT, "tokens", "readouts.tokens.json")))
errs = []
if T["text"]["minus"] != "−":
    errs.append("the minus sign must be U+2212")
if T["text"]["unitSeparator"] != " ":
    errs.append("the unit separator must be a narrow no-break space (U+202F)")
for e in errs:
    print("TOKEN CHECK FAILED:", e)
if errs:
    sys.exit(1)
os.makedirs(os.path.join(ROOT, "generated"), exist_ok=True)
open(os.path.join(ROOT, "generated", "readouts_tokens.js"), "w").write(
    "// GENERATED from tokens/readouts.tokens.json by tools/gen_readouts.py. Do not edit.\nwindow.READOUTS = "
    + json.dumps(T, indent=1, ensure_ascii=False) + ";\n")
print("tokens OK, generated/readouts_tokens.js written")
