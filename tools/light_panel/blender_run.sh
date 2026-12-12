#!/usr/bin/env bash
# Render the 4 light test panel in Blender (Cycles, rig L1) and check it against the reference.
# usage: tools/light_panel/blender_run.sh [samples]
# Uses $BPY_PYTHON if set (a Python that can `import bpy`, Blender 4.2), else makes a Python 3.11 venv with bpy 4.2.0
# in tools/light_panel/work/bpyenv (needs python3.11; about 400 MB download).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out work
[ -f fonts/BarlowSemiCondensed-600.ttf ] || ../fetch_fonts.sh
if [ -z "${BPY_PYTHON:-}" ]; then
  if [ ! -x work/bpyenv/bin/python ]; then
    python3.11 -m venv work/bpyenv
    work/bpyenv/bin/pip install -q bpy==4.2.0 numpy pillow scipy
  fi
  BPY_PYTHON=work/bpyenv/bin/python
fi
"$BPY_PYTHON" blender_panel.py out/light_panel_blender.png --samples "${1:-64}" | grep -v -E '^Fra:|^$' || true
python3 compare.py out/light_panel_blender.png
