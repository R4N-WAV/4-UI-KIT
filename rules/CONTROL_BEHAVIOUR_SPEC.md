# 4 control behaviour — spec v1.0.1

**Goal:** every 4 plugin *feels* the same in the hand. The same drag distance, fine key, reset, wheel, keyboard and typed entry apply to every knob, slider, selector and button, whatever it looks like.
**Status:** approved 2026-12-12 **by delegation**. The owner said "i honestly dont know", so the recommended values below were adopted. They are retuned after the first hands-on test in FL Studio (§9).
**Values:** `tokens/controls.tokens.json` → `generated/ControlTokens.h` (C++) and `generated/controls_tokens.js` via `tools/gen_controls.py`.
**Reference and test:**
- `reference/controls/index.html` is a working knob, frequency knob, bipolar knob and stepped selector built from the tokens. The drawings are placeholders; only the behaviour counts.
- `reference/controls/behaviour_test.js` operates them like a person and checks 23 rules. It must print `PASS`.

## 0. What the plugins do today (audited code)
| | Full sweep | Fine | Reset | Wheel | Axes |
|---|---|---|---|---|---|
| MQ-5 (Win32) | 600 px | Shift = ÷5 | double-click, Ctrl+click | 0.5 % / notch, Shift 0.1 % | vertical |
| Cry (VSTGUI) | per cent of pitch | Shift 10 ct/px, Ctrl/Alt 1 ct/px | host menu | own steps | – |
| Anbu (JUCE) | 320 / 260 px | – | double-click | JUCE default | both |
| Thudi (JUCE) | 220 px | – | double-click | custom | both |
| X (JUCE) | 220 / 260 px | – | – | JUCE default | vertical |
| IH1 (JUCE) | 220 px | – | double-click | custom | both |
| Neethi / Kural (JUCE) | JUCE default | (Shift handled) | double-click | – | both |
| Atelier (JUCE) | – | Shift | **Alt**+double-click | custom | vertical |

## 1. Continuous controls (knobs, sliders, faders)
| Action | Result |
|---|---|
| **Drag** | up **or** right increases; down or left decreases. **375 px** of drag = the full range (v1.1.0, proposed in kit 1.6.0; was 250 px), linear, no acceleration |
| **Shift + drag** | 10× finer (0.1×) |
| **Double-click** or **Ctrl+click** (Cmd on macOS) | back to the default |
| **Wheel** | 1 % of the range per notch; Shift 0.1 % |
| **Right-click** | the host's parameter menu, always (FL Studio: automation clip, link to controller, type in value). Never replaced |
| **Bipolar parameters** (default in the middle, e.g. ±18 dB) | a 6 px "detent" holds the default while dragging through it. Shift-drag ignores the detent |

- Distances scale with the host scale (375 px at 100 % = 750 physical px at 200 %).
- Frequency-like parameters move along their own curve (log for Hz); the drag distance still covers the whole range.

## 2. Stepped controls (selectors, mode switches)
- **Click** = next step; **Shift+click** = previous step.
- **Drag** = one step per 24 px.
- **Wheel** = one step per notch.
- **Arrow keys** = one step; **Home** = default.

## 3. Buttons and switches
- **Toggle:** a click toggles it.
- **Momentary:** active while pressed.
- No reset gesture: the click is the action.

## 4. Typed entry
- **Open:** press Return when the control has focus, or double-click the value readout **if the product has one** (v1.0.1). Double-clicking the knob itself resets it.
- The host's own entry (FL Studio: right-click → Type in value) always works.
- **Accept:** Return, or click outside. **Cancel:** Esc.
- **Accepted input:**
  - the unit is optional: `-3`, `-3 dB`, `+2.5`
  - `k` multiplies by 1000: `2k` and `2 kHz` both mean 2000 Hz
  - out-of-range values clamp to the nearest limit
- **Display:** values are shown with a true minus sign (−).

## 5. Keyboard
| Key | Result |
|---|---|
| Tab / Shift+Tab | moves focus in visual order: the top bar first, then the face left-to-right, top-to-bottom |
| ↑ → / ↓ ← | ±1 % (Shift ±0.1 %) |
| PgUp / PgDn | ±10 % |
| Home, Delete, Backspace | default |

The focus ring is the bar's focus outline: a second outline 2 px outside the control, ink at 70 %.

## 6. Host and automation
One automation gesture (begin…end) per:
- mouse-down … mouse-up
- **wheel burst** (it ends after 400 ms without a notch)
- reset
- typed value
- key press

The cursor stays visible while dragging. No pointer warping.

## 7. Value feedback
Per product (owner, 2026-12-12: readouts are not standardized).
- If a product shows the value on hover, it waits 400 ms.
- Optional formatting and style ideas: `rules/READOUT_SPEC.md`.

## 8. What the test proves (browser reference, not a plugin)
**Covered by the 23 checks:**
- drag distance on both axes
- Shift fine, wheel and Shift+wheel
- wheel burst = one gesture
- double-click, Ctrl+click and Home resets
- right-click leaves the value alone
- arrow and Shift+arrow steps, PageDown
- typed `2k`, `-3 dB`, clamping, Esc
- detent hold, release and Shift bypass
- one drag = one gesture
- stepped click and Shift+click

**Not covered:** FL Studio's own handling of modifier keys. Verify in FL on Windows that Ctrl+click and Shift+drag reach the plugin and aren't taken by FL.

## 9. Decisions and tuning
Adopted on the owner's delegation (2026-12-12):

| Question | Decision | Why |
|---|---|---|
| Drag speed | 250 px for the full range | between today's fastest (220 px) and Anbu's 320 px; MQ-5's 600 px felt slow |
| Drag speed, first retune (proposed, kit 1.6.0) | **375 px** for the full range (1.5 ×) | owner, on Anbu 2.0.0-beta.1: "Knobs are too sensitive." The brief asks for 1.5 × the full-scale travel (about one third less change for the same motion). Per the tuning rule it applies to every plugin. |
| Reset | double-click **and** Ctrl+click | double-click is what 7 of the 10 plugins already do; Ctrl+click is MQ-5's and a common habit |
| Typed entry | double-click the readout; double-clicking the knob resets | the two gestures never collide |
| Centre detent | yes, 6 px, on bipolar parameters only | makes 0 dB / centre easy to find; Shift-drag skips it |

**Tuning rule:**
- The first plugin built with this spec is tested by the owner in FL Studio on Windows.
- If drag speed, fine factor, wheel step or detent width feel wrong, they change in `tokens/controls.tokens.json` (bump the version) and apply to every plugin.
- They are never tuned per plugin.
