"""Round 3: crops from the owner-supplied brand images (review/research/supplied).
Private research only. Upscaled crops of web images: low resolution, for layout only.
"""
from PIL import Image, ImageDraw, ImageFont

S = "/home/user/4-UI-KIT/review/research/supplied"
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans"
fh = ImageFont.truetype(F + "-Bold.ttf", 22)
fs = ImageFont.truetype(F + ".ttf", 16)


def strip(title, items, out, width=1500):
    tiles = []
    for label, f, box in items:
        im = Image.open(f"{S}/{f}").convert("RGB").crop(box)
        k = min(width / im.width, 3.0)
        tiles.append((label, im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)))
    H = 60 + sum(t.height + 46 for _, t in tiles)
    c = Image.new("RGB", (width + 40, H), (28, 28, 30))
    d = ImageDraw.Draw(c)
    d.text((20, 16), title, font=fh, fill=(240, 240, 240))
    y = 60
    for label, t in tiles:
        d.text((20, y), label, font=fs, fill=(255, 200, 120))
        c.paste(t, (20, y + 22))
        y += t.height + 46
    c.save(out, optimize=True)
    print(out, c.size)


strip("Top bars: same order, same height, every product (FabFilter, Arturia)", [
    ("FabFilter Pro-G: mark + 'fabfilter' | product name in product colour | undo redo | A/B Copy | < preset > | Help",
     "R-3-fabfilter.png", (0, 207, 620, 248)),
    ("FabFilter Pro-Q 3: identical bar, only the name colour changes",
     "R-3-fabfilter.png", (320, 562, 1000, 590)),
    ("FabFilter Pro-R: identical again", "R-3-fabfilter.png", (0, 676, 620, 700)),
    ("Arturia Filter MINI: 'A' mark + PRODUCT NAME | menu | library | preset name < > ... | Bypass CPU at bottom",
     "R-4-arturia.png", (340, 430, 720, 456)),
    ("Arturia Comp FET-76: same bar above a completely different faceplate", "R-4-arturia.png", (20, 22, 280, 44)),
], "/home/user/4-UI-KIT/review/round3_topbars.png")

strip("Soundtoys: the maker stamp is on every face, but its position adapts", [
    ("FilterFreak: house title style + descriptor top-left, stamp top-right (most common)",
     "R-1-soundtoys.png", (20, 12, 760, 70)),
    ("Devil-Loc: bespoke boxed wordmark in the centre, stamp top-left", "R-1-soundtoys.png", (30, 870, 760, 945)),
    ("Decapitator: bespoke stencil wordmark, stamp moves to a bottom strip with the style keys",
     "R-1-soundtoys.png", (30, 1100, 760, 1410)),
    ("Little AlterBoy: 'little' red + name, descriptor; stamp bottom-right", "R-1-soundtoys.png", (30, 1585, 760, 1625)),
    ("PrimalTap: bespoke red wordmark between rules, stamp top-right inside the rules", "R-1-soundtoys.png", (815, 465, 1530, 510)),
], "/home/user/4-UI-KIT/review/round3_soundtoys_logos.png", width=1300)

# Our own products: what sits where the preset bar would be today
O = "/home/user/4-UI-KIT/review/originals"
S = O  # strip() reads from S
strip("Our ten plugins today: ten different preset/top bars (or none)", [
    ("Anbu ANB-01: PRESETS label, < name v >, SAVE. No logo in the bar.", "ANB-01.png", (0, 0, 1000, 36)),
    ("Neethi NEE-01: Tamil mark + by R4N | PRESETS < name v > SAVE | DELTA BYPASS", "NEE-01.png", (0, 0, 1320, 54)),
    ("Kural KUR-01: Tamil mark | < Default INIT > Save | A B | KEY SCALE | BYPASS", "KUR-01.png", (0, 0, 1100, 48)),
    ("Isai ISA-01: < > Init | BROWSE | A B | UNDO REDO | page tabs | 100% | MENU", "ISA-01.png", (0, 0, 1600, 62)),
    ("MQ-5 MQ5-02: name + knobs | AUTO GAIN BYPASS A COPY | < Init > | meters", "MQ5-02.png", (0, 0, 1000, 50)),
    ("IH1 IH1-01: IH1 | < Signal Collapse > (no bar; floating header)", "IH1-01.png", (0, 0, 480, 70)),
    ("Atelier ATL-01 (system fonts)", "ATL-01.png", (0, 0, 1600, 60)),
    ("X X-01: preset is an amber display inside the rendered unit", "X-01.png", (440, 225, 1140, 300)),
    ("Thudi THU-01: preset/kit lives on the LCD", "THU-01.png", (205, 50, 775, 105)),
    ("Cry CRY-01: no preset bar at all (host presets only)", "CRY-01.png", (0, 0, 580, 60)),
], "/home/user/4-UI-KIT/review/round3_our_topbars.png", width=1500)

# Round 3b: the two bars the owner supplied afterwards
S = "/home/user/4-UI-KIT/review/research/supplied"
strip("Soundtoys and UAD top bars (owner-supplied, 2026-12-12)", [
    ("Soundtoys MicroShift: < > | red LED preset name | save, revert ...... pinwheel button | menu | BYPASS. Bar sits OUTSIDE the wood frame.",
     "R-8-soundtoys_microshift.png", (0, 0, 2000, 120)),
    ("Soundtoys (other version): same left side; right side = gear (green when on) | i | BYPASS",
     "R-10-soundtoys_collage.png", (0, 455, 640, 485)),
    ("UADx: < > | preset name with corner | IN | A B | COPY PASTE ...... MIDI learn | ... menu. Flat, neutral, no logo in the bar.",
     "R-11-uadx_ableton.png", (110, 230, 545, 262)),
    ("UADx LA-2A: same bar; UA diamond logo sits on the faceplate, top centre", "R-11-uadx_ableton.png", (865, 95, 1470, 215)),
], "/home/user/4-UI-KIT/review/round3b_bars.png", width=1500)
