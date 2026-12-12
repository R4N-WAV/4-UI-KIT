#!/usr/bin/env bash
# Build the renderer, render the 4 light test panel in the 4 Studio rig, and check it against the reference.
# usage: tools/light_panel/run.sh            (needs g++, python3 with numpy scipy pillow; fonts via tools/fetch_fonts.sh)
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p bin out
[ -x bin/render_rig ] && [ bin/render_rig -nt render_rig.cpp ] || g++ -O3 -std=c++17 -pthread render_rig.cpp -o bin/render_rig
[ -f fonts/BarlowSemiCondensed-600.ttf ] || ../fetch_fonts.sh
python3 light_panel.py out/light_panel.png
python3 compare.py out/light_panel.png
