// GENERATED from tokens/top_bar.tokens.json by tools/gen_top_bar.py. Do not edit.
window.TOPBAR = {
 "$schema_note": "4 UI KIT top bar tokens. The ONLY source of values for the bar. Units: logical px at 100% host scale unless stated. Generated outputs: tools/gen_top_bar.py.",
 "component": "top_bar",
 "name": "Silkscreen",
 "version": "1.0.0",
 "status": "approved 2026-12-12 (owner chose T2); values below are the approved study values",
 "geometry": {
  "barHeight": 40,
  "padX": 10,
  "itemGap": 6,
  "controlHeight": 26,
  "controlTop": 7,
  "cutAngleDeg": 75,
  "cutOffset": 7,
  "stroke": 1,
  "keyPadX": 11,
  "keyMinWidth": 28,
  "pairGap": 3,
  "iconSize": 14,
  "markHeight": 26,
  "markGapRight": 2,
  "nameGapX": 4,
  "separatorBox": 9,
  "separatorStroke": 1.4,
  "ruleInsetX": 10,
  "ruleThickness": 1,
  "presetWidthFraction": 0.25,
  "presetMaxWidth": 270,
  "presetPadX": 16,
  "compactBreakpoint": 760,
  "compactPresetFraction": 0.22,
  "compactPresetMinWidth": 120,
  "ledWidth": 9,
  "ledHeight": 5,
  "focusOffset": 2,
  "activeUnderlineInset": 11
 },
 "colour": {
  "ink": "#FFFFFF",
  "led": "#FFB347",
  "ledGlowBlur": 5,
  "ledOff": "rgba(0,0,0,0.45)",
  "presetFill": "rgba(0,0,0,0.45)",
  "shadeTop": "rgba(0,0,0,0.10)",
  "shadeBottom": "rgba(0,0,0,0)",
  "textShadow": "0 1px 1px rgba(0,0,0,0.35)",
  "separatorOpacity": 0.35,
  "ruleOpacity": 0.45,
  "disabledOpacity": 0.42,
  "hoverFillOpacity": 0.12,
  "pressedFillOpacity": 0.24,
  "focusOpacity": 0.7
 },
 "type": {
  "ui": {
   "family": "Archivo Narrow",
   "weight": 600,
   "size": 11.5,
   "trackingEm": 0.1,
   "case": "upper"
  },
  "name": {
   "family": "Archivo Narrow",
   "weight": 600,
   "size": 14,
   "trackingEm": 0.18,
   "case": "upper"
  },
  "preset": {
   "family": "IBM Plex Mono",
   "weight": 500,
   "size": 13,
   "trackingEm": 0,
   "case": "as-typed"
  },
  "presetArrowSize": 9,
  "presetArrowOpacity": 0.7
 },
 "mark": {
  "assetKey": "brand.mark.4.white",
  "source": "brand.mark.4 (master artwork, as supplied)",
  "rule": "colour change only: same pixels and alpha as the master, RGB set to colour.ink"
 },
 "plate": {
  "zoneHeight": 40,
  "minContrastWithInk": 4.5,
  "coverage": 0.95,
  "maxLuminance": 0.183,
  "note": "measured on the plate WITH the bar's shade applied, over the whole bar zone"
 },
 "order": [
  "mark",
  "name",
  "separator",
  "prev",
  "next",
  "preset",
  "save",
  "revert",
  "separator",
  "a",
  "b",
  "copy",
  "paste",
  "spacer",
  "learn",
  "settings",
  "menu",
  "power"
 ],
 "pairs": [
  [
   "prev",
   "next"
  ],
  [
   "a",
   "b"
  ],
  [
   "copy",
   "paste"
  ]
 ],
 "compactHidden": [
  "revert",
  "copy",
  "paste",
  "learn",
  "settings"
 ],
 "labels": {
  "a": "A",
  "b": "B",
  "copy": "Copy",
  "paste": "Paste",
  "learn": "Learn",
  "power": "In",
  "prev": "icon:chevron-left",
  "next": "icon:chevron-right",
  "save": "icon:disk",
  "revert": "icon:revert",
  "settings": "icon:gear",
  "menu": "icon:dots",
  "presetArrow": "▼",
  "presetEdited": " *"
 }
};
