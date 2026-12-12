# Plugin metadata: vendor, codes, categories (v1.0.0)

**Owner's decisions (2026-12-12):**
- "make sure that the vendor is 4 Audio."
- "make sure that each plugin is categorized so that they appear where they belong in the different DAW's sorting algorithms. E.g. FL Studio."
- "stop caring about previous projects and user presets … the old R4N versions gets replaced by the 4 audio ones."

## Sources of truth
| File | Holds |
|---|---|
| `tokens/brand.json` | the maker: vendor name **4 Audio**, folders, bundle-ID prefix `com.fouraudio`, copyright, the logo's asset key, the (proposed) manufacturer code. Renaming the maker = editing this one file |
| `products/plugin_metadata.json` | per plugin: plugin code, instrument or effect, VST3 subcategories, AU type, CLAP features, MIDI input, where FL Studio files it |

**Generated:** `python3 tools/gen_metadata.py` writes `generated/metadata/<Product>.cmake` and `generated/metadata/<Product>.h`.
- **JUCE plugins** use the CMake file: `juce_add_plugin(<target> ${FOUR_<PRODUCT>_JUCE_ARGS} FORMATS … VERSION …)`.
- **VST3-SDK plugins** (Cry, MQ-5) use the header's `kVendor` and `kVst3Category` in `BEGIN_FACTORY_DEF` / `DEF_CLASS2`.

**Check:** `python3 tools/check_metadata.py <Product> <repo>` (or `--all <dir>`). It is read-only, and lists every difference, including old vendor names left in preset paths and installers.

## Categories
| Plugin | Type | VST3 subcategories | AU | CLAP features | FL Studio |
|---|---|---|---|---|---|
| Anbu | effect | Fx\|Dynamics | aufx | audio-effect, compressor, limiter, mixing | Effects |
| Cry | effect | Fx\|Pitch Shift | aufx | audio-effect, pitch-shifter | Effects |
| X | instrument | Instrument\|Synth | aumu | instrument, synthesizer | Generators |
| MQ-5 | effect | Fx\|EQ\|Dynamics | aufx | audio-effect, equalizer, compressor, mixing | Effects |
| IH1 | effect | Fx\|Modulation\|Delay\|Reverb *(confirm)* | aufx | audio-effect, multi-effects, granular, delay, reverb | Effects |
| Neethi | effect | Fx\|EQ\|Mastering | aufx | audio-effect, equalizer, mastering | Effects |
| Kural | effect (takes MIDI) | Fx\|Pitch Shift | aumf | audio-effect, pitch-correction, pitch-shifter | Effects |
| Isai | instrument | Instrument\|Synth | aumu | instrument, synthesizer | Generators |
| Thudi | instrument | Instrument\|Drum\|Synth | aumu | instrument, drum-machine, synthesizer | Generators |
| Atelier | effect | Fx\|Analyzer\|Tools | aufx | audio-effect, analyzer, utility | Effects |

**Why these:**
- Categories only use Steinberg's official VST3 subcategory list and the official CLAP feature list; the generator rejects anything else.
- Instrument and effect flags are cross-checked: VST3 Instrument = AU `aumu` = CLAP `instrument` = FL **Generators**.
- **IH1** is the only real judgement call: it's a chain of very different effects. Confirm in its session.

## How DAWs use this
| DAW | What it reads |
|---|---|
| **FL Studio** | Instrument vs Fx decides **Generators** vs **Effects**; the vendor name groups the plugins. *Whether FL also sorts by VST3 subcategory in its Plugin Manager is not verified: check on Windows after the first rebuilt plugin.* |
| Ableton Live | groups plug-ins by vendor |
| Bitwig, Studio One, Cubase, Reaper | browse by VST3 subcategory; Bitwig and Reaper also by CLAP feature |
| Logic | AU manufacturer name and AU type |

## Codes
- **Plugin codes** stay per product (`products/plugin_metadata.json`). Cry and MQ-5 are VST3-SDK plugins with their own class IDs; their codes apply only if they move to JUCE.
- **Manufacturer code:** today five different ones (R4Nx, R4Nw, R4nW, R4Nn, XAud), which can make DAWs treat the plugins as five makers. Proposed: **one code for all**, `FrAu` (4 characters, one capital, as Apple requires). **Not approved yet**, so the generator doesn't emit it. Once approved and released, it never changes.

## Status of the product repos (`check_metadata.py --all`, 2026-12-12, audited branches)
| Product | Status |
|---|---|
| Anbu | vendor "R4N" -> "4 Audio"; bundle id com.r4n.anbu -> com.fouraudio.…; old vendor name in paths/strings: CMakeLists.txt, Source/Presets.cpp, Source/Presets.h, packaging/windows/anbu.iss |
| Cry | vendor string "4 Audio" not found (VST3 SDK factory); VST3 category "Fx|Pitch Shift" not found |
| X | vendor "X Audio" -> "4 Audio"; bundle id - -> com.fouraudio.…; old vendor name in paths/strings: CMakeLists.txt, Source/Installer/InstallEngine.cpp |
| MQ-5 | vendor string "4 Audio" not found (VST3 SDK factory); VST3 category "Fx|EQ|Dynamics" not found; old vendor name in paths/strings: installer/mq5_installer.nsi, src/vst3/mq5_editor_win.cpp, src/vst3/mq5_factory.cpp, src/vst3/mq5_ids.h |
| IH1 | vendor "R4N" -> "4 Audio"; VST3 categories Fx -> Fx|Modulation|Delay|Reverb; bundle id com.r4n.ih1 -> com.fouraudio.…; old vendor name in paths/strings: plugin/CMakeLists.txt |
| Neethi | vendor "R4N" -> "4 Audio"; bundle id com.r4n.neethi -> com.fouraudio.…; old vendor name in paths/strings: CMakeLists.txt, Source/Presets.cpp, Source/Presets.h, packaging/windows/neethi.iss |
| Kural | vendor "R4N" -> "4 Audio"; bundle id com.r4n.kural -> com.fouraudio.…; old vendor name in paths/strings: CMakeLists.txt, Source/Presets.cpp, packaging/windows/kural.iss |
| Isai | vendor "R4N" -> "4 Audio"; bundle id com.r4n.isai -> com.fouraudio.…; old vendor name in paths/strings: CMakeLists.txt, Source/PluginProcessor.cpp, Source/PluginProcessor.h, Source/Tape/TapeRecorder.cpp … |
| Thudi | vendor "R4N" -> "4 Audio"; bundle id com.r4n.thudi -> com.fouraudio.…; old vendor name in paths/strings: CMakeLists.txt, packaging/windows/thudi.iss, src/plugin/PluginEditor.cpp, src/plugin/PluginProcessor.cpp … |
| Atelier | vendor "R4N" -> "4 Audio"; VST3 categories Fx|Analyzer -> Fx|Analyzer|Tools; bundle id com.r4n.atelier -> com.fouraudio.…; old vendor name in paths/strings: installer/atelier.iss, plugin/CMakeLists.txt |

Every difference is expected: nothing has been changed in the product repos yet. Each product session fixes its own row.
