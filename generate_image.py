#!/usr/bin/env python3
"""Generate the 1024x1024 news image for 29 Nov 2026.
Deterministic: fixed text, fixed fonts, fixed colours, no random, no timestamps.
Run: python3 generate_image.py  -> writes entry.png (1024x1024, <1 MiB)
"""
from PIL import Image, ImageDraw, ImageFont
import textwrap

W, H = 1024, 1024
BG = (248, 246, 240)
NAVY = (16, 35, 63)
YELLOW = (255, 193, 7)
CARD = (255, 255, 255)
GREY = (90, 100, 115)
DARK = (20, 30, 45)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)

def wrap(draw, text, f, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

# Header bar
d.rectangle([0, 0, W, 172], fill=NAVY)
d.text((32, 22), "THE WORLD IN ONE DAY", font=font(22, True), fill=(180, 200, 225))
d.text((32, 48), "WORLD NEWS", font=font(68, True), fill=(255, 255, 255))
d.text((32, 122), "SUNDAY  29  NOVEMBER  2026", font=font(34, True), fill=YELLOW)
# date badge on right
d.rounded_rectangle([788, 28, 992, 148], radius=12, fill=(255, 255, 255))
d.text((818, 42), "29 NOV", font=font(36, True), fill=NAVY)
d.text((822, 88), "2026", font=font(30, True), fill=(192, 57, 43))
d.text((830, 122), "SUNDAY", font=font(18, True), fill=GREY)

# Subheader
d.text((32, 184), "Six stories  •  Europe  •  Middle East  •  Asia  •  Americas", font=font(20, True), fill=GREY)

stories = [
    ("01  SPAIN  •  ELECTION", "SPAIN VOTES RIGHT",
     "Conservatives win the general election as the far-right Vox surges. PM Pedro Sanchez concedes defeat.",
     (192, 57, 43)),
    ("02  RED SEA  •  WAR", "RED SEA STRIKES ESCALATE",
     "Saudi-led coalition and Houthis trade strikes, Ras Isa port hit. Pakistan says it will send troops to aid Saudi Arabia.",
     (230, 126, 34)),
    ("03  IRAN  •  US TENSIONS", "IRAN ACCUSED OVER STARLINK ATTACK",
     "Tehran is accused of using Starlink to target US military forces, raising fears of a wider conflict.",
     (14, 124, 123)),
    ("04  SWITZERLAND  •  ARMS", "SWISS EASE ARMS EXPORT BAN",
     "Switzerland votes to relax strict limits on weapons exports — a major shift for neutral Swiss policy.",
     (36, 113, 163)),
    ("05  RUSSIA  •  QUAKE", "6.2 QUAKE HITS KAMCHATKA",
     "A magnitude 6.2 earthquake strikes Russia's Kamchatka peninsula. No major damage reported yet.",
     (125, 60, 152)),
    ("06  USA  •  CULTURE & BANKS", "MIKE LOVE DIES, 85; US BANK SEIZED",
     "Beach Boys singer Mike Love dies at 85. United Fidelity Bank is taken over — the largest US bank failure since 2024.",
     (30, 132, 73)),
]

# Grid 2 cols x 3 rows
x0, y0 = 24, 214
cw, ch, gap = 478, 238, 14
for i, (tag, head, body, col) in enumerate(stories):
    x = x0 + (i % 2) * (cw + gap)
    y = y0 + (i // 2) * (ch + gap)
    d.rounded_rectangle([x, y, x + cw, y + ch], radius=14, fill=CARD, outline=(210, 215, 222), width=2)
    d.rectangle([x, y + 14, x + 8, y + ch - 14], fill=col)
    # tag
    d.text((x + 24, y + 16), tag, font=font(18, True), fill=col)
    # headline wrapped, max 2 lines
    hl = wrap(d, head, font(27, True), cw - 48)
    yy = y + 44
    for line in hl[:2]:
        d.text((x + 24, yy), line, font=font(27, True), fill=DARK)
        yy += 34
    # body
    bl = wrap(d, body, font(20), cw - 48)
    yy += 6
    for line in bl[:4]:
        d.text((x + 24, yy), line, font=font(20), fill=(45, 55, 70))
        yy += 27

# Footer
d.text((32, 980), "All events reported on 29 November 2026  •  29 NOV 2026", font=font(18, True), fill=GREY)

img.save("entry.png", format="PNG", optimize=True)
print("saved entry.png", img.size)
