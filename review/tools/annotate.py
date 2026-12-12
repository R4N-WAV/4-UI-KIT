"""Enlarged, annotated examples for the first visual review (Cry, X, MQ-5).

Each output pairs the capture (numbered markers) with a legend. Legend text
marks O = observation (what is visible) and R = recommendation/question.
Nothing here states the owner's preferences: none are confirmed yet.
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

ROOT = "/home/user/4-UI-KIT/review"
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans"
f_num = ImageFont.truetype(F + "-Bold.ttf", 20)
f_head = ImageFont.truetype(F + "-Bold.ttf", 26)
f_txt = ImageFont.truetype(F + ".ttf", 17)
f_txtb = ImageFont.truetype(F + "-Bold.ttf", 17)
ACC = (255, 70, 120)


def build(src, scale, title, sub, marks, out, legend_w=760):
    im = Image.open(src).convert("RGB")
    im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    d0 = ImageDraw.Draw(im)
    for i, (x, y, _h, _t) in enumerate(marks, 1):
        cx, cy = int(x * scale), int(y * scale)
        d0.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=ACC, outline=(255, 255, 255), width=2)
        s = str(i)
        w = d0.textlength(s, font=f_num)
        d0.text((cx - w / 2, cy - 12), s, font=f_num, fill=(255, 255, 255))
    # legend height estimate
    lines = []
    for i, (_x, _y, head, txt) in enumerate(marks, 1):
        lines.append((f"{i}  {head}", True))
        for para in txt.split("\n"):
            for ln in textwrap.wrap(para, 78):
                lines.append(("    " + ln, False))
        lines.append(("", False))
    leg_h = 110 + 23 * len(lines)
    W = im.width + legend_w + 40
    Hh = max(im.height + 110, leg_h)
    canvas = Image.new("RGB", (W, Hh), (22, 22, 24))
    d = ImageDraw.Draw(canvas)
    d.text((20, 18), title, font=f_head, fill=(245, 245, 245))
    d.text((20, 56), sub, font=f_txt, fill=(170, 170, 170))
    canvas.paste(im, (20, 95))
    y = 95
    x = im.width + 40
    for ln, bold in lines:
        d.text((x, y), ln, font=f_txtb if bold else f_txt,
               fill=(255, 255, 255) if bold else (205, 205, 205))
        y += 23
    canvas.save(out, optimize=True)
    print(out, canvas.size)


# ---------------- Cry (CRY-01, 580x200, shown at 2x) ----------------
build(
    f"{ROOT}/originals/CRY-01.png", 2.0,
    "Example A - Cry (CRY-01)  |  compact effect, 1 hero control",
    "HARNESS capture, Linux xvfb, VST3 SDK host classes, v1.6.0 08a6bbb, 580x200 at 100% (shown 2x). Not a DAW.",
    [
        (100, 40, "Stencil 'cry' wordmark",
         "O: Custom cut-stencil lettering, light on the blue plate; no R4N/4 mark on the face.\n"
         "R: Decide whether product wordmarks stay individual (this, X's plate, the Tamil marks) "
         "while the 4 gives the shared signature."),
        (265, 95, "PITCH knob: the whole product in one control",
         "O: Largest object; -12..+12 semitone scale with 0 at top, ticks every semitone, "
         "white pointer. Reads 'how far' instantly.\n"
         "R: Candidate family idea: one hero control sized for the main task. Cents and exact "
         "value are not visible (entry is via host menu, see CRY-04)."),
        (437, 107, "FORMANT lever HOLD / FOLLOW",
         "O: The audit notes the lever looks the same in CRY-01 (FOLLOW) and CRY-02 (HOLD "
         "requested) at 100%. Compare them yourself.\n"
         "R: If confirmed, formant state is NOT readable at a glance - a real usability gap, "
         "not a style issue."),
        (55, 140, "IN/OUT LED + button",
         "O: Blue LED lit = IN; dark = OUT (CRY-02). Clear, but the LED is ~8 px.\n"
         "R: Bypass state is a strong cross-family candidate for one shared convention."),
        (437, 163, "MIX micro-knob",
         "O: Smallest control on the panel; label 'MIX' ~6 px tall at 100%.\n"
         "R: Likely below a comfortable size at FL's default scaling - verify at 125/150%."),
        (20, 100, "Rack screws / plate",
         "O: Hardware cues (screws, brushed blue plate, 4 swappable themes in CRY-05).\n"
         "R: Ask: is the 'object' feeling part of what you want the 4 to mean?"),
    ],
    f"{ROOT}/annotated_A_cry.png", legend_w=820)

# ---------------- X (X-01, 1600x1000, shown 0.75x) ----------------
build(
    f"{ROOT}/originals/X-01.png", 0.75,
    "Example B - X (X-01)  |  instrument, browse-and-shape workflow",
    "HARNESS capture (xuitest), Linux xvfb, JUCE 9.0.6, 1.0.0 e7ded83, 1600x1000, CLEAN 808 preset. Not a DAW.",
    [
        (318, 262, "VANTA ENGINE plate (product badge)",
         "O: X logo + 'VANTA ENGINE' on an engraved plate; R4N appears tiny under the X.\n"
         "R: The audit found VANTA names two engines; the badge's meaning is still open."),
        (640, 270, "Preset display: amber segment type + category chip",
         "O: 'CLEAN 808' in amber on black glass with an '808' chip. Very fast to read.\n"
         "R: Strong candidate to keep: the value-display treatment repeats in 6 readouts."),
        (320, 392, "Category grid (ALL / 808 / SUB / ...)",
         "O: Getting to an 808 = one click here, then pick from the list.\n"
         "R: Good for 'find an 808 fast'. Grid + list + search use ~22% of the width."),
        (785, 455, "V-FLUX tube (animated display)",
         "O: Largest element on the face; signature visual. What it encodes for the "
         "player is not labelled.\n"
         "R: Question for you: is it identity, information, or both? Behaviour needs a "
         "recording - a still can't show it."),
        (1210, 430, "Macro column WEIGHT / BITE / MOTION",
         "O: Big knobs, each with an amber % readout beside it - value always visible.\n"
         "R: 'Shape its attack': BITE is the likely macro, but true attack/decay sit "
         "behind ADVANCED (7)."),
        (1270, 290, "VU meter",
         "O: Analogue VU with red zone; skeuomorphic, low resolution for a sub-bass level.\n"
         "R: Decide later whether meters are a shared family component."),
        (787, 898, "ADVANCED button",
         "O: Envelopes/filter pages live behind this (earlier-design pages X-03..05).\n"
         "R: One extra click for attack shaping - ask whether that bothers you in practice."),
        (120, 90, "3D chassis framing",
         "O: Rendered unit, cables, top vents: ~25% of the window is decoration.\n"
         "R: Big identity cost/benefit question; also heavy to re-render for every scale."),
    ],
    f"{ROOT}/annotated_B_x.png", legend_w=820)

# ---------------- MQ-5 (MQ5-02, 1000x611, shown 1.2x) ----------------
build(
    f"{ROOT}/originals/MQ5-02.png", 1.2,
    "Example C - MQ-5 (MQ5-02)  |  dense multiband tool, 4 modes x 5 bands",
    "PROJECT-supplied real-Windows capture, 0.3.0-beta.1 (editor code identical to audited fa737a0). Harness/scaling not recorded. Not re-verified.",
    [
        (100, 45, "Header: INPUT / OUTPUT knobs + dB readouts",
         "O: Small knobs paired with boxed numeric values - the readout does the work."),
        (360, 45, "AUTO GAIN / BYPASS / A / COPY",
         "O: Same-weight dark keys with tiny status dots; on/off is hard to tell apart "
         "at this size."),
        (640, 25, "Preset  < Init >",
         "O: Centred preset bar with arrows; '*' marks a modified preset (MQ5-01)."),
        (985, 45, "SPECTRUM toggle (+ IN/OUT meters, +/-6 dB range)",
         "O: Your brief: spectrum ON by default, with a way to work by ear. This is that "
         "switch.\nR: Preserve; check its on-state reads clearly."),
        (312, 300, "Response curve + value flag",
         "O: White curve, mode-tinted segments (blue under band 3 = COMP), '-18.0 dB' flag."),
        (45, 385, "Band mode rotary: EQ / PUMP / COMP / CLIP",
         "O: Rotary with a coloured LED at the active mode. Band 4 shows PUMP (orange).\n"
         "R: Mode is legible mostly through the LED + value label colour - verify for "
         "colour-blind use."),
        (598, 447, "Mode value window (COMP 40%)",
         "O: Label changes with mode and colour: GAIN white, COMP blue, DEPTH orange, "
         "CLIP red. Direction is the sign (+/-).\n"
         "R: 'Zero' is not marked on the knob itself - the number is the only cue."),
        (130, 410, "SHELF / HP lever (bands 1 and 5)",
         "O: Tiny toggle lever, ~12 px. Hard to see which way it points."),
        (570, 380, "Square key per band",
         "O: Opens that band's settings overlay (bypass, channel, slope, pump timing...; "
         "confirmed in mq5_editor_win.cpp). Nothing on the face says so.\n"
         "R: One of the biggest targets per band, but unlabelled - candidate for a clearer cue."),
    ],
    f"{ROOT}/annotated_C_mq5.png", legend_w=820)
