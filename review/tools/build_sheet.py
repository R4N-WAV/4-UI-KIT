"""Build the first-session contact sheet for 4 UI KIT discovery.

Copies every reviewed capture to review/originals/<ID>.png at native size and
renders review/contact_sheet.png with all images at ONE common scale, so
relative window sizes stay honest. Labels carry ID, provenance and size.
"""
import json
import os
import shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = "/home/user/4-UI-KIT/review"
B = ROOT + "/baseline"
P = ROOT + "/project_captures"
RW = "/home/user/r4n-wav"
EV = "audit/2026-12-baseline/evidence/shots"

# provenance codes
H = "HARNESS"      # rendered headless on Linux by the 2026-12 audit (xvfb); no DAW
PW = "PROJECT-WIN"  # committed by the project, stated real-Windows capture; not re-verified
PC = "PROJECT"     # committed by the project, harness/host not recorded
M = "MOCKUP"       # offline render / concept, not the running plugin
S = "STALE"        # older version than the audited one

ITEMS = [
    # id, product, file, provenance, note
    ("CRY-01", "Cry", f"{B}/cry-vst/{EV}/cry_follow_p7.png", H, "v1.6.0 08a6bbb, +7 st, FOLLOW, IN"),
    ("CRY-02", "Cry", f"{B}/cry-vst/{EV}/cry_hold_m5_out.png", H, "-5 st, HOLD, OUT (LED dark)"),
    ("CRY-03", "Cry", f"{P}/cry/scale150.png", PC, "v1.6.0 docs, 150% scale"),
    ("CRY-04", "Cry", f"{P}/cry/local_menu_pitch.png", PC, "v1.6.0 docs, PITCH menu"),
    ("CRY-05", "Cry", f"{RW}/cry-vst/ui/out/mockup_palettes.png", M, "4 themes mockup v5.3"),
    ("X-01", "X", f"{B}/xbass/{EV}/x_808.png", H, "1.0.0 e7ded83, CLEAN 808"),
    ("X-02", "X", f"{B}/xbass/{EV}/x_init.png", H, "INIT preset"),
    ("X-03", "X", f"{P}/x/x_shape.png", S, "earlier design? SHAPE page (inferred)"),
    ("X-04", "X", f"{P}/x/x_move.png", S, "earlier design? MOVE page (inferred)"),
    ("X-05", "X", f"{P}/x/x_source.png", S, "earlier design? SOURCE page (inferred)"),
    ("X-06", "X", f"{RW}/xbass/design/concepts/X_concepts_contact_sheet.png", M, "concepts A-D"),
    ("MQ5-01", "MQ-5", f"{P}/mq-5/editor_photoreal_live.png", PW, "0.3.0-b1, right edge CROPPED"),
    ("MQ5-02", "MQ-5", f"{P}/mq-5/editor_photoreal_modes.png", PW, "0.3.0-b1, band modes"),
    ("MQ5-03", "MQ-5", f"{P}/mq-5/editor_photoreal_extremes.png", PW, "0.3.0-b1, extremes"),
    ("MQ5-04", "MQ-5", f"{P}/mq-5/editor_v0.1.1.png", S, "v0.1.1 (superseded look)"),
    ("MQ5-05", "MQ-5", f"{P}/mq-5/editor_v0.1.1_compact.png", S, "v0.1.1 compact view"),
    ("MQ5-06", "MQ-5", f"{P}/mq-5/editor_v0.1.1_settings.png", S, "v0.1.1 settings"),
    ("IH1-01", "IH1", f"{B}/ih1/{EV}/v4_editor.png", H, "software render, no GL"),
    ("IH1-02", "IH1", f"{B}/ih1/{EV}/v21_editor_grain_engine.png", H, "grain engine"),
    ("IH1-03", "IH1", f"{B}/ih1/{EV}/v21_muted_delay.png", H, "muted delay"),
    ("IH1-04", "IH1", f"{B}/ih1/{EV}/v6_fx_menu_1120x700.png", H, "fx menu @1120x700"),
    ("IH1-05", "IH1", f"{B}/ih1/{EV}/v6_presets_1120x700.png", H, "presets @1120x700"),
    ("IH1-06", "IH1", f"{P}/ih1/ui_standalone_linux.jpg", PC, "docs/img, older build"),
    ("ANB-01", "Anbu", f"{B}/anbu/{EV}/anbu_panel.png", H, "main panel"),
    ("ANB-02", "Anbu", f"{B}/anbu/{EV}/anbu_analyser.png", H, "pop-out analyser"),
    ("ANB-03", "Anbu", f"{B}/anbu/{EV}/anbu_out.png", H, "out state"),
    ("ANB-04", "Anbu", f"{B}/anbu/{EV}/anbu_clean.png", H, "clean state"),
    ("NEE-01", "Neethi", f"{B}/neethi/{EV}/neethi_panel.png", H, "Pink target, Adapt"),
    ("NEE-02", "Neethi", f"{B}/neethi/{EV}/neethi_brown.png", H, "Brown target"),
    ("NEE-03", "Neethi", f"{B}/neethi/{EV}/neethi_linear.png", H, "linear phase"),
    ("NEE-04", "Neethi", f"{B}/neethi/{EV}/neethi_menu.png", H, "preset menu"),
    ("KUR-01", "Kural", f"{B}/kural/{EV}/kural_panel.png", H, "only capture available"),
    ("ISA-01", "Isai", f"{B}/isai/{EV}/page_voice.png", H, "VOICE"),
    ("ISA-02", "Isai", f"{B}/isai/{EV}/page_play.png", H, "PLAY"),
    ("ISA-03", "Isai", f"{B}/isai/{EV}/page_mod.png", H, "MOD"),
    ("ISA-04", "Isai", f"{B}/isai/{EV}/page_fx.png", H, "FX"),
    ("ISA-05", "Isai", f"{B}/isai/{EV}/page_tape.png", H, "TAPE"),
    ("ISA-06", "Isai", f"{B}/isai/{EV}/page_match.png", H, "MATCH"),
    ("THU-01", "Thudi", f"{B}/thudi/{EV}/thudi_gui_kick.png", H, "enlarged 940x1210"),
    ("THU-02", "Thudi", f"{B}/thudi/{EV}/thudi_gui_808_env.png", H, "808 env page"),
    ("THU-03", "Thudi", f"{B}/thudi/{EV}/thudi_gui_gaerro.png", H, "Gaerro mode"),
    ("THU-04", "Thudi", f"{B}/thudi/{EV}/thudi_gui_browser.png", H, "browser"),
    ("THU-05", "Thudi", f"{B}/thudi/{EV}/thudi_gui_glow.png", H, "pad glow"),
    ("THU-06", "Thudi", f"{B}/thudi/{EV}/thudi_gui_default_size.png", H, "default 677x871"),
    ("ATL-01", "Atelier", f"{B}/sonic-lab/{EV}/main.png", H, "SYSTEM FONTS (not shipped)"),
    ("ATL-02", "Atelier", f"{B}/sonic-lab/{EV}/eq.png", H, "EQ block, system fonts"),
    ("ATL-03", "Atelier", f"{B}/sonic-lab/{EV}/comp.png", H, "Comp block, system fonts"),
    ("ATL-04", "Atelier", f"{B}/sonic-lab/{EV}/export.png", H, "Export, system fonts"),
]

COL = {H: (90, 160, 255), PW: (80, 200, 120), PC: (230, 190, 70), M: (220, 110, 220), S: (220, 90, 80)}
SCALE = 0.30
PAD = 18
LABEL_H = 44
BG = (24, 24, 26)

font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)

os.makedirs(f"{ROOT}/originals", exist_ok=True)
manifest = []
rows = {}
for iid, prod, path, prov, note in ITEMS:
    im = Image.open(path).convert("RGB")
    dst = f"{ROOT}/originals/{iid}.png"
    im.save(dst)
    manifest.append(dict(id=iid, product=prod, source=path, provenance=prov,
                         size=f"{im.width}x{im.height}", note=note))
    rows.setdefault(prod, []).append((iid, im, prov, note))

# lay out: one band per product, wrap at MAXW
MAXW = 2600
ROWLAB = 130
tiles = []
y = PAD + 60
for prod, items in rows.items():
    x = ROWLAB
    rowh = 0
    tiles.append(("prod", prod, PAD, y))
    for iid, im, prov, note in items:
        w, h = int(im.width * SCALE), int(im.height * SCALE)
        if x + w > MAXW and x > ROWLAB:
            x = ROWLAB
            y += rowh + LABEL_H + PAD
            rowh = 0
        tiles.append(("img", (iid, im.resize((w, h), Image.LANCZOS), prov, note, im.size), x, y))
        x += max(w, 300) + PAD
        rowh = max(rowh, h)
    y += rowh + LABEL_H + PAD * 2
H_TOTAL = y + 40

sheet = Image.new("RGB", (MAXW + PAD, H_TOTAL), BG)
d = ImageDraw.Draw(sheet)
d.text((PAD, PAD), "4 UI KIT - discovery contact sheet - all images at 30% of native pixels (relative sizes are real)", font=big, fill=(235, 235, 235))
lx = 1500
for k, c in COL.items():
    d.rectangle([lx, PAD + 4, lx + 14, PAD + 18], fill=c)
    d.text((lx + 20, PAD + 3), k, font=small, fill=(220, 220, 220))
    lx += 140
for kind, payload, x, yy in tiles:
    if kind == "prod":
        d.text((x, yy), payload, font=big, fill=(240, 240, 240))
        continue
    iid, thumb, prov, note, (ow, oh) = payload
    sheet.paste(thumb, (x, yy))
    d.rectangle([x - 1, yy - 1, x + thumb.width, yy + thumb.height], outline=COL[prov])
    ly = yy + thumb.height + 4
    d.rectangle([x, ly + 2, x + 10, ly + 12], fill=COL[prov])
    d.text((x + 14, ly), f"{iid}  {ow}x{oh}", font=font, fill=(240, 240, 240))
    d.text((x, ly + 19), f"{prov}: {note}"[:44], font=small, fill=(180, 180, 180))

sheet.save(f"{ROOT}/contact_sheet.png", optimize=True)
with open(f"{ROOT}/originals/MANIFEST.json", "w") as f:
    json.dump(manifest, f, indent=1)
print(sheet.size, len(manifest))
