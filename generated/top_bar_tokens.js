// GENERATED from tokens/top_bar.tokens.json by tools/gen_top_bar.py. Do not edit.
window.TOPBAR = {
 "$schema_note": "4 UI KIT top bar tokens. The ONLY source of values for the bar. Units: logical px at 100% host scale unless stated. Generated outputs: tools/gen_top_bar.py.",
 "component": "top_bar",
 "name": "Silkscreen",
 "version": "1.1.1",
 "status": "approved 2026-12-12 (T2). v1.1.0: BYPASS key, ink modes for light plates, Learn removed (owner, 2026-12-12); v1.1.1: long preset names truncate with an ellipsis (found in the preset-menu study)",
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
  "compactBreakpoint": 940,
  "compactPresetMinWidth": 84,
  "ledWidth": 9,
  "ledHeight": 5,
  "focusOffset": 2,
  "minWindowWidth": 580
 },
 "colour": {
  "led": "#FFB347",
  "ledGlowBlur": 5,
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
  "assetKeys": {
   "brand.mark.4": "master artwork as supplied (black)",
   "brand.mark.4.white": "colour change only, by tools/make_mark_variants.py"
  },
  "rule": "the 4 always takes the ink colour of the active ink mode"
 },
 "plate": {
  "zoneHeight": 40,
  "minContrastWithInk": 4.5,
  "coverage": 0.95,
  "maxLuminanceForLightInk": 0.183,
  "minLuminanceForDarkInk": 0.175,
  "rule": "pick the ink mode whose contrast rule the bar zone meets (95% of pixels, shade applied). If neither, the plate must change, not the bar."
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
  "settings",
  "menu",
  "bypass"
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
  "settings"
 ],
 "labels": {
  "a": "A",
  "b": "B",
  "copy": "Copy",
  "paste": "Paste",
  "prev": "icon:chevron-left",
  "next": "icon:chevron-right",
  "save": "icon:disk",
  "revert": "icon:revert",
  "settings": "icon:gear",
  "menu": "icon:dots",
  "presetArrow": "▼",
  "presetEdited": " *",
  "bypass": "Bypass"
 },
 "inkModes": {
  "light": {
   "use": "dark plates (luminance <= 0.183 over the bar zone)",
   "ink": "#FFFFFF",
   "mark": "brand.mark.4.white",
   "ledOff": "rgba(0,0,0,0.45)",
   "presetFill": "rgba(0,0,0,0.45)",
   "shadeTop": "rgba(0,0,0,0.10)",
   "shadeBottom": "rgba(0,0,0,0)",
   "textShadow": "0 1px 1px rgba(0,0,0,0.35)"
  },
  "dark": {
   "use": "light plates (luminance >= 0.175 over the bar zone)",
   "ink": "#000000",
   "mark": "brand.mark.4",
   "ledOff": "rgba(0,0,0,0.25)",
   "presetFill": "rgba(255,255,255,0.45)",
   "shadeTop": "rgba(255,255,255,0.10)",
   "shadeBottom": "rgba(255,255,255,0)",
   "textShadow": "0 1px 0 rgba(255,255,255,0.35)"
  }
 },
 "behaviour": {
  "bypass": "host bypass parameter; key is ON (solid ink) and its LED is lit amber while the plugin is BYPASSED; off = processing",
  "learn": "not in the bar (removed 2026-12-12)"
 },
 "compact": {
  "preset": "fills the space left between the last key before it and the next item; never narrower than compactPresetMinWidth",
  "spacer": "collapsed"
 },
 "presetName": {
  "overflow": "ellipsis at the end of the name",
  "neverTruncated": [
   "edited mark \" *\"",
   "▼ arrow"
  ],
  "check": "reference/top_bar/fitcheck.js tests a long name at every width"
 }
};
