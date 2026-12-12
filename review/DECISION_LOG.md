# 4 UI KIT — decision log

Status values: confirmed · proposed · rejected · unresolved. Appearance and behaviour are logged separately. Silence is not approval.

| Date | ID / component | Owner's actual words | Resulting rule | Scope | Kind | Status | Supersedes |
|---|---|---|---|---|---|---|---|
| 2026-12-12 | Logo | "The standalone blackletter 4 … is the permanent logo. Use that mark alone on plugin faces, with the product name given its own space. Do not append 'Audio'." | The 4 alone on faces; product name separate; never "4 Audio" on artwork. | Family | Appearance | confirmed | – |
| 2026-12-12 | Logo | "Preserve the supplied artwork and proportions … Never silently redraw it or substitute a font glyph." | Use `logo/4_original_as_supplied.png` as master; any variant shown beside it for approval. | Family | Appearance | confirmed | – |
| 2026-12-12 | Naming | "Use 4 Audio (spoken 'Four Audio') … provisional." | Working company name only in design studies; never in namespaces, IDs, paths. | Family | – | confirmed (provisional name) | – |
| 2026-12-12 | Repo | "The shared design system lives in 4 UI KIT." | Use the exact name "4 UI KIT" in docs. | Kit | – | confirmed | – |
| 2026-12-12 | MQ-5 spectrum | "Preserve spectrum-on by default and the option to work by ear." | Spectrum on by default; a clear off switch stays. | MQ-5 | Behaviour | confirmed | – |
| 2026-12-12 | Interface style | "Avoid assuming gothic typography, a particular palette, hardware realism or a flat aesthetic." | No style assumed from the logo until you decide. | Family | Appearance | confirmed | – |
| 2026-12-12 | Cry FORMANT lever | – (my observation) | State may not be readable at a glance. | Cry | Appearance | unresolved | – |
| 2026-12-12 | Logo on every face | "every single release needs to have the 4 stamped in them, just like soundtoys does with their plugins." | The 4 appears on every plugin face as a consistent maker's stamp. Position/size/finish to be designed; Phase 2 checks what Soundtoys actually does. | Family | Appearance | confirmed | – |
| 2026-12-12 | ANB-01 | "the UI of Anbu is absolutely perfect for me." | Anbu is the quality reference. Which parts carry it: not yet isolated. | Anbu / family | Appearance | confirmed (specifics unresolved) | – |
| 2026-12-12 | CRY-01 | "Cry too, has a near perfect UI in my eyes." | Keep Cry close to current; what "near" means is open. | Cry | Appearance | confirmed (gap unresolved) | – |
| 2026-12-12 | THU-01 | "thudi looks cool as well." | Thudi's look is valued. | Thudi | Appearance | confirmed | – |
| 2026-12-12 | MQ5-02 | "MQ-5 is also on the way to becoming something great." | Direction right, not finished. | MQ-5 | Appearance | confirmed | – |
| 2026-12-12 | Family | "none of them feel like they are from the same family. rendered in the same way. come from the same company. thats an important thing i want to fix" | Main goal: shared rendering and maker identity, keeping what each product does well. | Family | Appearance | confirmed (goal) | – |
| 2026-12-12 | ISA-01..06 | "i've never actually even felt tempted to use Isai because of its billion identical tiny knobs." | Avoid rows of identical small controls with no hierarchy; Isai needs a clear main layer. | Isai + family | Appearance + behaviour | confirmed | – |
| 2026-12-12 | Workflow friction | "i haven't used these plugins enough to determine this." | No usage friction known; don't invent it. Revisit after real sessions. | Family | Behaviour | unresolved | – |
| 2026-12-12 | First impression | "profession. high quality. analog. NON-AI. as if it actually came from a team of designers and plugin developers." | Test for every screen: professional, high quality, analog, visibly made by a team, nothing that reads as AI-generated. | Family | Appearance | confirmed | – |
| 2026-12-12 | Render pipelines | – (my observation, round2_family_strip.png) | The four liked UIs use four render setups (own NumPy/C++ renderer; three separate Blender scenes) and four font sets. Likely root cause of "not the same family". | Family | Appearance | proposed | – |
| 2026-12-12 | Repo purpose | "what we put and declare in this repository are distinct rules for the design of 4 audio plugins." | 4 UI KIT declares 4's own rules. Competitor research informs them but is never copied (no red-LED-in-wood Soundtoys look, no UA-style badge). | Kit | – | confirmed | – |
| 2026-12-12 | ANB-01 | "What i liked about Anbu was the overall texture and feel of the plugin. The knobs were somewhat excellent and the coloring and theme is beautiful." | Keep: Anbu's surface texture and overall feel, its colouring and theme. Its knobs are strong candidates. | Anbu → family reference | Appearance | confirmed | Refines ANB-01 "perfect" entry |
| 2026-12-12 | CRY-01 knob | "Cry has an almost perfect knob design that were designed based on the specified request i gave at an earlier date." | The Cry knob (faceted, grooved skirt; textured cap; painted pointer; colours from the plate hue; deliberate small imperfections, per `cry-vst/ui/src/scene.py`) is the leading family-knob candidate. The original written request was not found in the repo. | Cry → family | Appearance | confirmed (as Cry's) / proposed (as family) | – |
| 2026-12-12 | CRY-01 panel | "It's panel and texture and vibes are also great." | Keep Cry's panel, texture and feel. | Cry | Appearance | confirmed | – |
| 2026-12-12 | THU-01 LCD | "In Thudi i only liked the screen a lot. That was impressivly good design." | Keep Thudi's LCD (live-drawn, pixel grid + glass, VT323, inverted selection, page tabs). Everything else in Thudi is open to change. Candidate family display. | Thudi → family? | Appearance | confirmed (screen) / proposed (family) | Narrows THU-01 "looks cool" |
| 2026-12-12 | MQ5-02 | "MQ-5 gave me a good feel of a technical eq plugin … a bunch of features that doesn't feel messy … there are major flaws in the UI design, but the proportions and the UI layout is clean." | Keep MQ-5's proportions and layout as the reference for dense, technical tools. Its flaws are still to be named. | MQ-5 → dense-tool reference | Appearance | confirmed (proportions/layout); flaws unresolved | – |
| 2026-12-12 | Light (code finding) | – (my observation) | Anbu (`anbu/tools/hw/render.cpp`) and Cry (`scene.py`) already use the same light: soft key from the upper left, shadows to the lower right, dim fill from the viewer side. Thudi (overhead) and MQ-5 (dim top) differ. | Family | Appearance | proposed | – |

| 2026-12-12 | Top bar refs | "My favorite right now is UAD and Soundtoys top bar." | Bar studies start from those two. | Family bar | Appearance | confirmed | – |
| 2026-12-12 | Bar typography | "the logo itself is a blackletter version font. use fonts and design that compliments the logo. this bar would decide a lot of our design principles" | Bar type and shapes must be chosen for how they relate to the 4; the bar sets brand principles. | Family | Appearance | confirmed | – |
| 2026-12-12 | Round 5, direction B "Crossbar" | "I liked B the best in this round." | Develop B: narrow grotesk, keys and windows cut at the 4's 75° crossbar angle. A, C–F parked (not rejected). | Family bar | Appearance | confirmed (as direction to develop) | – |

| 2026-12-12 | Round 6: B1, B4, B6 | "I liked B1, B4 but also B6. Commence more like this." | Keep exploring: quiet amber active state + 75° LEDs (B1), group-level cuts with 75° dividers (B4), cut outlines on flat black (B6). | Family bar | Appearance | confirmed (as direction) | – |
| 2026-12-12 | Transparent bar | "Try out some transparent designs. So that the backplate of the plugins continue into under the bar." | Study bars that let the faceplate continue underneath. | Family bar | Appearance | proposed (owner's idea, to evaluate) | – |

| 2026-12-12 | Top bar = T2 "Silkscreen" | "I liked T2 the best. That is the winner. Now cement down the rules for how it is supposed to be built, so that it always stays the exact same in every plugin." | T2 is the 4 top bar. Built only from `tokens/top_bar.tokens.json` per `rules/TOP_BAR_SPEC.md`; identical in every plugin. | Family bar | Appearance + behaviour | confirmed | Supersedes the opaque bar studies (V1–V3, A–F, B1–B8, N1–N4, T1, T3, T4) |
| 2026-12-12 | 4 colour | "The 4 logo can be white, btw, the same colour as the rest of the text." | A white version of the 4 (same artwork and alpha, colour only) is approved for the bar, in the bar's ink colour. Bar ink = white for every plugin. | Brand / bar | Appearance | confirmed | Replaces the "cream PROPOSED" version for the bar |

| 2026-12-12 | Power key | "BYPASS button." | The bar's power key is BYPASS; lit (solid ink + amber LED) while bypassed. | Family bar | Appearance + behaviour | confirmed | Replaces "IN" in v1.0.0 |
| 2026-12-12 | Light plugins | "change color for lighter plugins." | Interpreted as: the bar's ink turns black on light plates (the 4 in its original black). Chosen by measured plate luminance. | Family bar | Appearance | confirmed (interpretation stated to owner) | – |
| 2026-12-12 | Learn | "learn is useless yes." | Learn removed from the bar. | Family bar | Behaviour | confirmed | v1.0.0 Learn key |

| 2026-12-12 | Parts principle | "if a plugin from 4 audio had a few default knobs, how would they look? real analog hardware doesn't have the ability to craft a billion dozen unique knobs as we do. they had standard different type of knobs, sizes, switches, etc." | 4 plugins are built from a short, numbered catalogue of standard parts in standard sizes; products arrange parts but don't invent them. | Family | Appearance + behaviour | confirmed (principle) | – |

| 2026-12-12 | Parts catalogue | "lets backtrack a little bit. maybe not create default knobs, but instead create rendering and lighting guidelines to make alle the plugins look consistently made." | No default knobs. Parts stay free per product; consistency comes from one rendering and lighting guide (rules/RENDERING_GUIDE_DRAFT.md). | Family | Appearance | confirmed | Parks PARTS_CATALOGUE_DRAFT.md (knob study kept as reference) |

| 2026-12-12 | Light rig | "L1 Studio" | Rig L1 "Studio 45" is the 4 Studio light: key upper left 45°, soft, warm-neutral reflections, fill 0.34, rim 1.1. In tokens/render.tokens.json, checked by tools/light_panel. | Family | Appearance | confirmed | Rigs L2–L4 rejected |
| 2026-12-12 | Wear level | "each one picks" | Each product declares one wear level (0 clean, 1 handled, 2 used) for its whole face. | Family rule | Appearance | confirmed | – |
| 2026-12-12 | Kit scope | "dont focus on one and one plugins. Right now we are building the repo so that in another session i can refer to this repo while redesigning and changing the plugins one by one." | Kit rules stay family-wide; product specifics go to products/PRODUCT_NOTES.md; CLAUDE.md is the entry point for future sessions. X's 3D view is left to X's own session (rendering guide §9 exceptions). | Kit | – | confirmed | – |

| 2026-12-12 | Preset menu | "Preset menu" → (after M1/M2/M3 study) "M2 is beautiful." | The preset menu is M2 "Browser sheet": search, source tabs, category column, two-column preset list, footer actions, on dark smoked glass in the bar's type, ink and 75° cut. | Family | Appearance | confirmed (direction) | M1, M3 not chosen |

| 2026-12-12 | Preset menu size | "make it proportionally okay for small plugins. it cannot extend past the edge." | The sheet always stays inside the plugin window and scales to it (max 960 x 420; min window 580 x 240 still shows 3 rows). | Family | Appearance | confirmed | Replaces the proposed detached window |
| 2026-12-12 | Preset menu surface | "idk, make it contextually correct." | The menu follows the bar's ink mode: dark glass + white ink on dark plugins, light frosted glass + black ink on light plugins. | Family | Appearance | confirmed (delegated) | – |
| 2026-12-12 | Preset menu actions | "the first ones you mentioned." | Save as…, Rename, Delete, Show folder. No import/export, default or sort. | Family | Behaviour | confirmed | – |
| 2026-12-12 | Preset audition | "arrow keys should load presets without closing the menu. a single click should load presets and close menu as usual." | Arrow keys load immediately and keep the menu open; a single click loads and closes. | Family | Behaviour | confirmed | – |

| 2026-12-12 | Next specs | "do control behaviour, readouts and panel typography next. one by one." | Order: control behaviour → readouts → panel typography. | Kit | – | confirmed | – |

| 2026-12-12 | Control behaviour | "i honestly dont know." (on drag speed, reset, typed entry, detent) | Delegated: Claude's recommended values adopted (250 px, double-click + Ctrl+click reset, typed entry on readout, 6 px centre detent). Retune globally after the first FL Studio test. | Family | Behaviour | confirmed (delegated) | – |

| 2026-12-12 | Readouts | "what if i dont want readouts in some plugins…" then "i think this exact thing about readouts shouldn't be standardized. each plugin should choose on its own." | Readouts are not a family rule: presence, timing and look are per product. The formatter and style studies stay as an optional toolkit. Typed entry no longer depends on a readout (Return on focus, or the host's type-in). | Family | Appearance + behaviour | confirmed | Supersedes the readout draft v0.1.0 and the 'value shown on hover' line of control behaviour v1.0.0 |

| 2026-12-12 | Panel typography | (after comparing Soundtoys and UAD) "1. Soundtoys-style." | Functional print on every face (control labels, range labels, section headings) uses one shared typeface system; product wordmarks and display/screen text stay free per product. | Family | Appearance | confirmed (principle; typeface to choose) | Makes proposed P8 concrete |

| 2026-12-12 | Panel typeface | "Idk. These plugins are supposed to feel like real pieces of hardware so maybe that may give you a point." | Delegated: Archivo Expanded for all panel print (engraved-hardware look, same family as the bar), with a width ladder Expanded → Archivo → Archivo Narrow when space is tight; units keep their real spelling ("20 kHz"). | Family | Appearance | confirmed (delegated) | P8 proposed → confirmed |

| 2026-12-12 | Face text is print | "make it a rule that any UI text on the face of the plugin HAS to be apart of the 3d render and not some 2d thing typed on top. it has to look like it was actually printed on top." | Static face text (incl. the top bar's fixed lettering) is printed in the render; changing text is drawn through print-response maps (diffuse D + sheen S), proven within dE2000 0.5 of baked print; displays are emissive behind glass. | Family | Appearance | confirmed | Replaces 'live-drawn vector UI' for text |

| 2026-12-12 | Bar vs face rules | "no the top bar has to always remain seperate from the face rules. that can remain exactly as we already agreed upon." | The top bar (and its preset menu) are exempt from all face rules, including the print rule; they stay exactly as specified. | Family | Appearance | confirmed | Reverts the bar part of the print-rule entry above |

| 2026-12-12 | Next work | "Lets do 6, 7, 8, and somewhat 10." | Blender light panel, face check tool, shared JUCE code for bar + menu, and plugin metadata. | Kit | – | confirmed | – |
| 2026-12-12 | Vendor | "make sure that the vendor is 4 Audio." | Vendor name in every plugin, installer and DAW listing is 4 Audio. | Family | – | confirmed | BRAND N1 'provisional' → vendor confirmed |
| 2026-12-12 | Categories | "make sure that each plugin is categorized so that they appear where they belong in the different DAW's sorting algorithms. E.g. FL Studio." | Each plugin declares correct VST3 subcategories, instrument/effect type, AU type and CLAP features from one metadata file. | Family | Behaviour | confirmed | – |
| 2026-12-12 | No backward compatibility | "stop caring about previous projects and user presets and this and that. when we are finished with everything i plan to clean up everything so that the old R4N versions gets replaced by the 4 audio ones." | The 4 Audio versions replace R4N cleanly: vendor folders, preset paths, bundle IDs and installers may all change; old projects/presets need not load. Codes may be unified (owner to confirm the code). | Family | – | confirmed | Supersedes P10 / BRAND N2 compatibility clauses |

## Open items (see CLAUDE.md for the current list)
- Bar style: in the faces' own language, or a neutral software strip (`round3b_bars.png`).
- The family knob: Cry's alone, or Cry's body with Anbu's lit arc?
- MQ-5's "major flaws": which ones?
- Tamil names on every face, only where they exist now, or none.
- Whether review material may be committed to the public 4-UI-KIT repo (Neethi and Isai are private).
