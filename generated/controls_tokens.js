// GENERATED from tokens/controls.tokens.json by tools/gen_controls.py. Do not edit.
window.CONTROLS = {
 "$schema_note": "4 UI KIT control behaviour tokens: how every knob, slider, selector and button responds to mouse, wheel and keyboard. Explained in rules/CONTROL_BEHAVIOUR_SPEC.md. Tested by reference/controls/behaviour_test.js. Distances in logical px at 100 % (they scale with the host scale).",
 "component": "controls",
 "version": "1.1.0",
 "status": "approved 2026-12-12 by delegation: the owner said \"i honestly dont know\", so Claude's recommended values were adopted (250 px drag, double-click and Ctrl+click reset, typed entry on the readout, centre detent on bipolar parameters). Retune after the first test in FL Studio on Windows; the owner may override any value.; v1.1.0 (proposed, kit 1.6.0): first hands-on retune per section 9: full-range drag 250 -> 375 px (1.5x, about one third less change for the same motion). Owner, Anbu 2.0.0-beta.2 brief: \"Knobs are too sensitive.\" -> \"Begin with 1.5x current full-scale travel\".",
 "continuous": {
  "dragAxes": "both: up or right increases, down or left decreases",
  "dragFullTravelPx": 375,
  "dragCurve": "linear, no acceleration, no velocity mode",
  "fineModifier": "Shift",
  "fineFactor": 0.1,
  "wheelPerNotch": 0.01,
  "wheelFinePerNotch": 0.001,
  "wheelGestureIdleMs": 400,
  "keyStep": 0.01,
  "keyFineStep": 0.001,
  "keyPageStep": 0.1,
  "resetGestures": [
   "double-click",
   "Ctrl+click (Cmd+click on macOS)"
  ],
  "resetTarget": "the parameter's default",
  "detent": {
   "use": "bipolar parameters (default in the middle of the range)",
   "widthPx": 6,
   "fineDragIgnoresDetent": true
  }
 },
 "stepped": {
  "clickAction": "next step; Shift+click previous step",
  "dragPxPerStep": 24,
  "wheelPerNotch": "one step",
  "keys": "arrows = one step; Home = default"
 },
 "buttons": {
  "toggle": "click toggles; latching",
  "momentary": "active while pressed",
  "resetGestures": "none (a click is the action)"
 },
 "typedEntry": {
  "open": "Return when the control has focus; or double-click the value readout if the product has one; the host's own 'type in value' always works",
  "accept": "Return or click outside",
  "cancel": "Esc",
  "units": "the parameter's own unit is optional; k = ×1000 (\"2k\" = 2000 Hz); a leading + or − is accepted; out-of-range values clamp"
 },
 "keyboard": {
  "focus": "click or Tab (Shift+Tab backwards), in visual order: top bar first, then the face left-to-right, top-to-bottom",
  "focusRing": "the bar's focus outline: a second outline 2 px outside, ink at 70 %",
  "increase": [
   "ArrowUp",
   "ArrowRight"
  ],
  "decrease": [
   "ArrowDown",
   "ArrowLeft"
  ],
  "pageUp": "PageUp",
  "pageDown": "PageDown",
  "default": [
   "Home",
   "Delete",
   "Backspace"
  ]
 },
 "host": {
  "rightClick": "always the host's parameter menu (FL Studio: automation clip, link to controller, type in value); never replaced",
  "gestures": "one automation gesture per mouse-down…mouse-up; one per wheel burst (ends after wheelGestureIdleMs idle); one per reset; one per typed value; one per key press",
  "cursor": "stays visible while dragging; no pointer warping"
 },
 "feedback": {
  "rule": "per product (owner 2026-12-12: readouts are not standardized)",
  "hoverDelayMs": 400,
  "note": "if a product shows values on hover, it waits hoverDelayMs"
 }
};
