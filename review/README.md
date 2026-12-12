# 4 UI KIT — discovery review, round 1 (2026-12-12)

Private review material. Nothing here ships. No product repo was changed, no branch switched, nothing installed.

## Files
| File | What it is |
|---|---|
| `contact_sheet.png` | All 48 captures, 10 products, every image at **30 % of native pixels** so relative window sizes are real. Colour = provenance. |
| `originals/<ID>.png` + `MANIFEST.json` | Each capture at native size, with source path, provenance, size and note. |
| `annotated_A_cry.png`, `annotated_B_x.png`, `annotated_C_mq5.png` | Enlarged, numbered examples. O = observation, R = my recommendation/question. |
| `logo/4_original_as_supplied.png` | Your 4 artwork, byte-for-byte as supplied. Not edited. |
| `logo/4_as_supplied_on_surfaces.png` | Test only: the unaltered artwork on white / dark / Cry blue / X cream at 128–16 px. |
| `baseline/<repo>/audit/2026-12-baseline/` | The ten baseline PDFs, report sources and evidence, copied from each repo's audit branch. |
| `project_captures/` | Captures committed in product repos (MQ-5 real-Windows, Cry v1.6.0 docs, X design screens, IH1 docs). |
| `tools/` | Scripts that rebuild the sheet and annotations. |

## Provenance key
- **HARNESS** — rendered by the 2026-12 audit on Linux (xvfb) with each project's own snapshot tool. Not a DAW, not Windows.
- **PROJECT-WIN** — committed by the project as a real-Windows capture; harness and scaling not recorded; not re-verified.
- **PROJECT** — committed by the project; host/harness unknown.
- **MOCKUP** — offline render or concept, not the running plugin.
- **STALE** — older version than the audited build (MQ5-04..06 are v0.1.1; X-03..05 *appear* to predate the VANTA panel — inferred from different preset list, categories and logo, not proven).

No capture anywhere in this set is from FL Studio. No DAW test is implied.

## Where things were found (checked against git, not the reports alone)
- `R4N-WAV/4-UI-KIT` is empty (no commits). No `INDEX.md` exists in it.
- Each product repo has an audit branch `claude/blissful-fermat-h1ueeg` holding `AUDIT_INDEX.md` + the PDF. The master `INDEX.md` the reports mention lived in the audit container (`/home/user/R4N_Audit/`) and was **not pushed**; `AUDIT_INDEX.md` is a copy of it.
- Audited commits are **not** the default branches: 8 audits used `claude/clever-knuth-7syfzn`, MQ-5 used `elegant-pasteur` (default `exciting-fermi` is v0.1.x), Cry used `hopeful-planck` v1.6.0 (default `admiring-wright` is v1.0.0 — two lineages). Isai's `main` is README-only.
- Atelier lives in repo `Sonic-Lab`.

## Gaps and rendering limits
- **MQ-5**: no audit captures (Win32 editor can't run on Linux). MQ5-01's right edge is cropped. No compact view / settings overlay / preset menu of 0.3.0.
- **Atelier**: harness used **system fallback fonts** (OFL fonts are fetched only in CI) — lettering differs from the shipped build. No audio fed: readouts show −inf.
- **IH1**: software render (`IH1_NO_OPENGL`); the shipped GL path draws the formation differently.
- **Kural**: one capture only (no EFFECTS tab, menus).
- **X**: no Advanced pages from the audited build; V-FLUX motion needs a recording.
- **Cry**: formant lever state cannot be confirmed from the still (audit caption). 4 themes only as a mockup (CRY-05).
- **Thudi**: audit captured at the enlarged 940×1210 size; THU-06 is the default 677×871.
- Nothing shows motion, drag response, hover or automation. Every behaviour question needs a recording or a build in your DAW.

## The 4 artwork — inspection only (nothing redrawn)
- 1254×1254 RGBA PNG; glyph occupies 897×1126 (ratio 0.80) with transparent margins.
- Black on transparent. The glyph body is alpha **254, not 255** (≈0.4 % see-through) — invisible on screen, but worth knowing before it is used as a mask or stacked.
- Edges are anti-aliased (smooth); no stray pixels in the transparent area.
- Only a black version exists, so it disappears on dark faces (see the surface test). A reversed version will be needed for 7 of the 10 current UIs; I will show any reversal beside the original for approval.
- At 16 px the inner triangle and the lower-right hook start to close up; 24 px still reads. A small-size variant may be needed — to be proposed, not made.
