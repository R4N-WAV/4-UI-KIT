#!/usr/bin/env bash
# Build the four_ui JUCE module's snapshot app, check its behaviour, render the shared cases in JUCE and in the
# browser reference, and compare them.
# usage: reference/juce_compare/run.sh        (FOUR_JUCE_DIR=<JUCE 8.0.8 checkout> to skip the download)
# needs: cmake, g++, the JUCE Linux packages (libfreetype-dev libfontconfig1-dev libx11-dev libxrandr-dev
#        libxinerama-dev libxcursor-dev libxext-dev libasound2-dev), xvfb-run, node with Playwright, python3 + numpy + pillow
set -euo pipefail
cd "$(dirname "$0")/../.."
BUILD=reference/juce_compare/build
cmake -S juce/snapshot -B "$BUILD" -DCMAKE_BUILD_TYPE=Release ${FOUR_JUCE_DIR:+-DFOUR_JUCE_DIR="$FOUR_JUCE_DIR"} >/dev/null
cmake --build "$BUILD" -j"$(nproc)" 2>&1 | grep -E "error|warning" || true
APP="$BUILD/four_ui_snapshot_artefacts/Release/four_ui_snapshot"
RUN=""; [ -z "${DISPLAY:-}" ] && command -v xvfb-run >/dev/null && RUN="xvfb-run -a"
$RUN "$APP" --behaviour | tail -1
$RUN "$APP" . reference/juce_compare/out >/dev/null
node reference/juce_compare/browser.js
python3 reference/juce_compare/compare.py
