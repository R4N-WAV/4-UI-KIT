# four_ui: the shared JUCE code for the top bar and the preset menu

One JUCE module that every JUCE-based 4 plugin uses for its **top bar** (`rules/TOP_BAR_SPEC.md`) and its
**preset menu** (`rules/PRESET_MENU_SPEC.md`). It reads every number from the generated headers
(`generated/TopBarTokens.h`, `generated/PresetMenuTokens.h`) and embeds its two fonts
(`generated/FourUiFontData.inc`, from `juce/four_ui/fonts/` by `tools/gen_juce_fonts.py`; SIL OFL 1.1).

**The browser reference stays the authority.** `reference/juce_compare/run.sh` builds this module, checks its
behaviour, renders the shared cases in JUCE and in the browser, and compares them. It must print `PASS`.

## Use in a plugin (CMake)
```cmake
juce_add_module (${FOUR_UI_KIT_DIR}/juce/four_ui)        # keep the kit checkout whole: the module includes ../../generated
target_link_libraries (MyPlugin PRIVATE four_ui)
```

```cpp
#include <four_ui/four_ui.h>

struct Editor : juce::AudioProcessorEditor
{
    four::ui::TopBar bar;
    four::ui::PresetMenu presetMenu;

    Editor (Proc& p) : juce::AudioProcessorEditor (p)
    {
        bar.setInkMode (four::ui::InkMode::light);          // measured: TopBar::chooseInkMode on the face's bar zone
        bar.setPlateBase (juce::Colour (0xff7a1c1c));       // the product's plateBase
        bar.setProductName ("ANBU");
        bar.setMarkImages (white4, black4);                 // assets/brand/4_white.png, 4_black.png (tools/make_mark_variants.py), never redrawn
        bar.attachBypassParameter (*p.bypassParam);         // BYPASS = the host bypass parameter, one gesture per click
        bar.onPrevPreset = [&] { /* product's preset system */ };
        bar.onOpenPresetMenu = [&] { presetMenu.showIn (*this); };
        presetMenu.onLoad = [&] (const juce::String& name) { /* load; then */ bar.setPresetName (name, false); };
        addAndMakeVisible (bar);
    }
    void resized() override { bar.setBounds (0, 0, getWidth(), bar.getHeightForWidth (getWidth())); }   // 40 px per row
};
```
The face paints its own plate under the bar; the bar lays its smoked glass over it (a blur of the face behind, tint, sheen). Preset loading stays the product's own
code and never runs on the audio thread.

## What it implements
| Spec | In the module |
|---|---|
| Bar order, pairs, item sizes; one row from 842 px, two rows down to the 460 px minimum (nothing hidden); scaled only if a host forces less | from `TopBarTokens.h` (`kOrder`, `kPairs`, `kGroupItems`, geometry), the same steps as `reference/top_bar/layout.js`; layout equals the browser within 0.05 px |
| Smoked glass: 8 px blur of the face behind, tint, sheen (TOP_BAR_SPEC §1.1) | yes; the blur is taken when the bar is laid out or resized, and again on `refreshBackdrop()` |
| Ink modes, shade, rule, separators, 75° cut, LED, text shadow | yes; outlines snapped to whole device pixels (1 px at 100/125 %, 2 px at 150/200 %) |
| States: hover, pressed, on (label in `plateBase`), focus ring, disabled | yes (`setForcedState` only for snapshots) |
| BYPASS = host parameter, one gesture per click | `attachBypassParameter` |
| The bar zone the face keeps clear | `getHeightForWidth (w)` (40 or 80); `getRows()` |
| Ink choice by measurement through the glass (§6.3) | `TopBar::chooseInkMode` |
| Accessible names, Tab order, Space/Return, arrows on the preset window | yes |
| Menu: inside the window under the (possibly wrapped) bar, proportional, 1 or 2 columns, ellipsis, scroll marks | yes; layout equals the browser within 0.02 px |
| Menu surface per ink mode: glass, sheen, edge, shadow, 6 px blur of the face behind | yes; the blur is taken once when the menu opens |
| Arrow keys load and keep the menu open; one click loads and closes; typing searches; Return closes | yes |
| Rename / Delete disabled for factory presets | yes |
| *Proposed:* Esc and click-outside close; the unsaved-edits row | Esc / click-outside behind `setProposedClosing (true)`, off by default; the unsaved row is not built |

## Tested (Linux, JUCE 8.0.8, headless under Xvfb), and not tested
- `four_ui_snapshot --behaviour`: 30 checks PASS (clicks, keys, every key shown at full size in at most two rows from
  939 down to 460 px, the scaled safety net, BYPASS gesture on a real `AudioParameterBool`, ink choice, menu keys and
  clicks, the menu in the smallest windows under one- and two-row bars).
- 19 shared cases (12 bars, 7 menus, both ink modes, 400 to 1600 px, one and two bar rows): every bar item within
  0.05 px and every menu part within 0.02 px of the browser; mean pixel difference 0.8–6.6 / 255 at 2×. What remains is text
  anti-aliasing and the outline snapping, which the browser reference doesn't do.
- **Not tested:** Windows, macOS, FL Studio, other JUCE versions (X uses JUCE 9, Thudi 8.0.4), 100/125/150 % scale
  (only 2× was compared), screen readers, real mouse hover in a host.

## Known differences from the browser reference
- The fonts lack ▼, ★ and ✕. The browser takes them from a fallback system font (Chromium on Linux). The module
  draws them as shapes in glyph boxes of the same width. The reference should draw shapes too (spec §4: never a
  system font); until then its look of those three symbols depends on the machine.
- Cry (VSTGUI) and MQ-5 (Win32) can't use a JUCE module. They need a port of `four_ui` to their framework, checked
  with the same cases.
