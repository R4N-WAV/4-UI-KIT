/*******************************************************************************
 The 4 UI KIT shared JUCE module: the top bar ("Silkscreen") and the preset menu ("Browser sheet").

 BEGIN_JUCE_MODULE_DECLARATION

  ID:                 four_ui
  vendor:             4 Audio
  version:            1.0.0
  name:               4 UI KIT shared components
  description:        The 4 top bar and preset menu, built only from the kit's generated tokens.
  website:            https://github.com/R4N-WAV/4-UI-KIT
  license:            Kit code: see the repository. Fonts: SIL Open Font License 1.1 (fonts/OFL-*.txt).
  minimumCppStandard: 17

  dependencies:       juce_gui_basics, juce_audio_processors

 END_JUCE_MODULE_DECLARATION

 Use: add this folder as a JUCE module (juce_add_module or target_link_libraries with juce::... after
 juce_add_module(<kit>/juce/four_ui)). Keep it inside the kit checkout: it includes ../../generated/.
 Specs: rules/TOP_BAR_SPEC.md, rules/PRESET_MENU_SPEC.md. If this module and the browser reference
 differ, the reference wins; reference/juce_compare/compare.js measures the difference.
*******************************************************************************/
#pragma once
#define FOUR_UI_H_INCLUDED

#include <juce_gui_basics/juce_gui_basics.h>
#include <juce_audio_processors/juce_audio_processors.h>

#include "../../generated/TopBarTokens.h"
#include "../../generated/PresetMenuTokens.h"

#include "source/FourStyle.h"
#include "source/FourTopBar.h"
#include "source/FourPresetMenu.h"
