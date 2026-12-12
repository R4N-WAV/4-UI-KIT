#!/usr/bin/env python3
"""Embed the bar's two typefaces in the JUCE module: juce/four_ui/fonts/*.ttf -> generated/FourUiFontData.inc

usage: python3 tools/gen_juce_fonts.py
The TTFs are the static Google Fonts instances (SIL OFL 1.1, licences beside them). Never edit the output.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = [("archivoNarrow600", "ArchivoNarrow-SemiBold.ttf"), ("ibmPlexMono500", "IBMPlexMono-Medium.ttf")]


def main():
    out = ["// GENERATED from juce/four_ui/fonts by tools/gen_juce_fonts.py. Do not edit.",
           "// Archivo Narrow 600 and IBM Plex Mono 500, SIL Open Font License 1.1 (juce/four_ui/fonts/OFL-*.txt).",
           "namespace four::ui::fontdata {"]
    for name, f in FONTS:
        data = open(os.path.join(ROOT, "juce", "four_ui", "fonts", f), "rb").read()
        out.append(f"static const unsigned char {name}[] = {{")
        for i in range(0, len(data), 40):
            out.append(",".join(str(b) for b in data[i:i + 40]) + ",")
        out.append("};")
        out.append(f"static const size_t {name}Size = {len(data)};")
    out.append("}  // namespace four::ui::fontdata")
    path = os.path.join(ROOT, "generated", "FourUiFontData.inc")
    open(path, "w").write("\n".join(out) + "\n")
    print("written", os.path.relpath(path, ROOT), os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
