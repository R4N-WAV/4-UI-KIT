#!/usr/bin/env bash
# Fetch the two top-bar typefaces (SIL Open Font License) for the reference page.
# usage: tools/fetch_fonts.sh   -> reference/top_bar/fonts/
set -euo pipefail
cd "$(dirname "$0")/.."
OUT=reference/top_bar/fonts; mkdir -p "$OUT"
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'
get() {  # family-query  output-file : take the latin subset
  local u; u=$(curl -fsS -A "$UA" "https://fonts.googleapis.com/css2?family=$1&display=swap" |
    awk '/\/\* latin \*\//{f=1} f&&/url\(/{match($0,/https:[^)]*/);print substr($0,RSTART,RLENGTH);exit}')
  curl -fsS -o "$OUT/$2" "$u"; echo "$2 $(wc -c <"$OUT/$2") bytes"
}
get 'Archivo+Narrow:wght@600' ArchivoNarrow-600.woff2
get 'IBM+Plex+Mono:wght@500' IBMPlexMono-500.woff2

# Light test panel (PIL needs TrueType: request without a browser user agent)
OUT2=tools/light_panel/fonts; mkdir -p "$OUT2"
getttf() {
  local u; u=$(curl -fsS "https://fonts.googleapis.com/css2?family=$1" | grep -o 'https://fonts.gstatic.com[^)]*\.ttf' | head -1)
  curl -fsS -o "$OUT2/$2" "$u"; echo "$2 $(wc -c <"$OUT2/$2") bytes"
}
getttf 'Barlow+Semi+Condensed:wght@500' BarlowSemiCondensed-500.ttf
getttf 'Barlow+Semi+Condensed:wght@600' BarlowSemiCondensed-600.ttf
getttf 'Barlow+Semi+Condensed:wght@700' BarlowSemiCondensed-700.ttf
