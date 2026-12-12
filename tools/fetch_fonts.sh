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
