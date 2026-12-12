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

## Open after round 2
- What specifically makes Anbu feel right.
- What "near" perfect means for Cry.
- Whether review material may be committed to the public 4-UI-KIT repo (Neethi and Isai are private).
