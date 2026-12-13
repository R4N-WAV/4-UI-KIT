// GENERATED from tokens/top_bar.tokens.json by tools/gen_top_bar.py. Do not edit.
window.TOPBAR = {
 "$schema_note": "4 UI KIT top bar tokens. The ONLY source of values for the bar. Units: logical px at 100% host scale unless stated. Generated outputs: tools/gen_top_bar.py.",
 "component": "top_bar",
 "name": "Silkscreen",
 "version": "1.5.0",
 "status": "approved 2026-12-12 (T2). v1.1.0: BYPASS key, ink modes for light plates, Learn removed (owner, 2026-12-12); v1.1.1: long preset names truncate with an ellipsis (found in the preset-menu study); v1.2.0: wraps instead of hiding keys (owner: \"nothing should be hidden into the three dots\"); v1.3.0: minimum width 460 px, the width of a 500-series strip (owner: \"make it so that 500 series type slim plugin width is the minimal\"): at most two rows; v1.4.0: the bar sits on smoked glass, a blur of the face behind under a translucent tint (owner: \"The top bar needs to have this \\\"smoked glass\\\"/blur effect in its background.\"); v1.5.0 (proposed, kit 1.6.0): A/B is ONE key that toggles and shows the active slot (owner, Anbu beta.2 brief: \"A and B occupy separate buttons\")",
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
  "ledWidth": 9,
  "ledHeight": 5,
  "focusOffset": 2,
  "scaleBelowWidth": 460,
  "presetMinWidth": 150,
  "rowHeight": 40,
  "breakPenalty": 24,
  "minWindowWidth": 460,
  "maxRows": 2
 },
 "colour": {
  "led": "#FFB347",
  "ledGlowBlur": 5,
  "separatorOpacity": 0.35,
  "ruleOpacity": 0.45,
  "disabledOpacity": 0.42,
  "hoverFillOpacity": 0.12,
  "pressedFillOpacity": 0.24,
  "focusOpacity": 0.7,
  "glassBlur": 8,
  "glassSheenAngleDeg": 160,
  "glassSheenStop": 0.4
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
  "ab",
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
   "copy",
   "paste"
  ]
 ],
 "labels": {
  "ab": "A|B",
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
   "glassFill": "rgba(16,16,18,0.50)",
   "glassSheen": "rgba(255,255,255,0.06)",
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
   "glassFill": "rgba(238,236,232,0.40)",
   "glassSheen": "rgba(255,255,255,0.35)",
   "shadeTop": "rgba(255,255,255,0.10)",
   "shadeBottom": "rgba(255,255,255,0)",
   "textShadow": "0 1px 0 rgba(255,255,255,0.35)"
  }
 },
 "behaviour": {
  "bypass": "host bypass parameter; key is ON (solid ink) and its LED is lit amber while the plugin is BYPASSED; off = processing",
  "learn": "not in the bar (removed 2026-12-12)",
  "ab": "one key, one hit region, one accessible node: each accepted click (or Space / Return) switches to the other slot; the active letter's half is solid ink with the plate colour cut out (readable without colour), the other half is outlined; the halves are split by a line at the 75 degree cut and each is padded by keyPadX"
 },
 "presetName": {
  "overflow": "ellipsis at the end of the name",
  "neverTruncated": [
   "edited mark \" *\"",
   "▼ arrow"
  ],
  "check": "reference/top_bar/fitcheck.js tests a long name at every width"
 },
 "groups": [
  [
   "mark",
   "name"
  ],
  [
   "prev",
   "next",
   "preset"
  ],
  [
   "save",
   "revert"
  ],
  [
   "ab"
  ],
  [
   "copy",
   "paste"
  ],
  [
   "settings",
   "menu"
  ],
  [
   "bypass"
  ]
 ],
 "wrap": {
  "rule": "Nothing is ever hidden. The bar is one row while everything fits with the preset window at least presetMinWidth wide (down to about 842 px with the longest name); narrower, the groups (never split) fill two rows of rowHeight, as evenly as possible, preferring breaks where a separator or the spacer stands (any other break costs breakPenalty px). The preset window fills its row; groups after the spacer are right-aligned; a separator never starts a row; the bottom rule sits under the last row. The narrowest supported window is minWindowWidth (460 px, a 500-series strip: 1.5 in at 3 x the kit's 4 px/mm is 457 px), where two rows still hold every key at full size. If a host forces a narrower window anyway, the bar is laid out at minWindowWidth and drawn scaled (scaleBelowWidth), so it never breaks; that is a safety net, not a supported size.",
  "singleRowPreset": "min(presetMaxWidth, width x presetWidthFraction), shrinking to presetMinWidth before the bar wraps",
  "faceRule": "the bar zone is the bar's height for that width (rows x rowHeight): TopBar.heightFor(width)"
 },
 "glass": {
  "rule": "The bar zone is smoked glass over the face: the face behind is blurred by glassBlur, then glassFill, the glassSheen (a glassSheenAngleDeg gradient fading out at glassSheenStop of its length) and the shade are laid over it, then the rule and the ink. Same tint as the preset menu, but translucent: the plate still shows through, so the ink mode still follows the plate.",
  "contrast": "measured with the whole glass applied (blur, fill, sheen, shade): tools/face_check.py F1 and TopBar::chooseInkMode",
  "juce": "the blur is taken from the editor behind the bar when the bar is laid out; call TopBar::refreshBackdrop() after the face behind it changes"
 }
};
