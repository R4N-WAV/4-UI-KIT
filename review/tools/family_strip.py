"""Round 2: same-element crops from the four UIs the owner likes.

Every crop is shown at 2x the plugin's 100% pixels (Cry uses its own 200%
render, CRY-06), so sizes compare honestly across products.
Columns are fixed element types; rows are products.
"""
from PIL import Image, ImageDraw, ImageFont

R = "/home/user/4-UI-KIT/review/originals"
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans"
fh = ImageFont.truetype(F + "-Bold.ttf", 22)
fs = ImageFont.truetype(F + ".ttf", 15)
fb = ImageFont.truetype(F + "-Bold.ttf", 17)

COLS = ["Name / mark", "Main control", "Small control", "Value or meter", "Panel edge"]
# (file, factor to reach 2x, [(box in source px) per column], caption line)
ROWS = [
    ("Anbu  ANB-01", "ANB-01.png", 2, [
        (55, 90, 215, 160), (55, 175, 210, 325), (875, 95, 970, 195),
        (470, 120, 700, 330), (20, 55, 150, 140)],
     "own NumPy/C++ renderer · Catamaran + Barlow Semi Cond. · warm key light upper-left · cream ink"),
    ("Cry  CRY-06", "CRY-06.png", 1, [
        (70, 30, 340, 120), (400, 50, 670, 310), (835, 285, 915, 365),
        (440, 260, 630, 395), (0, 150, 90, 260)],
     "Blender 4.2 scene · Inter Display baked in · soft top light · white ink, no numeric readout"),
    ("Thudi  THU-01", "THU-01.png", 2, [
        (40, 350, 160, 402), (795, 55, 915, 210), (195, 315, 262, 405),
        (210, 55, 500, 205), (895, 0, 940, 60)],
     "Blender · Kavivanar + VT323 + Barlow Cond. · overhead light · blue LCD"),
    ("MQ-5  MQ5-02", "MQ5-02.png", 2, [
        (4, 5, 80, 48), (20, 420, 110, 495), (85, 2, 128, 48),
        (95, 425, 255, 470), (0, 560, 70, 611)],
     "Blender + Win32/GDI+ · Segoe UI (system) · dim top light · white/amber readouts"),
]
PAD, LAB = 22, 210
cells = []
heights = []
for name, f, k, boxes, cap in ROWS:
    im = Image.open(f"{R}/{f}").convert("RGB")
    row = []
    for b in boxes:
        c = im.crop(b)
        c = c.resize((int(c.width * k), int(c.height * k)), Image.LANCZOS)
        row.append(c)
    cells.append(row)
    heights.append(max(c.height for c in row))
colw = [max(cells[r][c].width for r in range(len(ROWS))) for c in range(len(COLS))]
W = LAB + sum(colw) + PAD * (len(COLS) + 1)
H = 70 + sum(h + 60 for h in heights) + 20
S = Image.new("RGB", (W, H), (30, 30, 32))
d = ImageDraw.Draw(S)
x = LAB + PAD
for c, t in enumerate(COLS):
    d.text((x, 20), t, font=fh, fill=(240, 240, 240))
    x += colw[c] + PAD
y = 64
for r, (name, f, k, boxes, cap) in enumerate(ROWS):
    d.text((PAD, y + 10), name.split("  ")[0], font=fh, fill=(240, 240, 240))
    d.text((PAD, y + 40), name.split("  ")[1], font=fs, fill=(170, 170, 170))
    x = LAB + PAD
    for c, im in enumerate(cells[r]):
        S.paste(im, (x, y))
        x += colw[c] + PAD
    d.text((LAB + PAD, y + heights[r] + 8), cap, font=fb, fill=(255, 200, 120))
    y += heights[r] + 60
S.save("/home/user/4-UI-KIT/review/round2_family_strip.png", optimize=True)
print(S.size)
