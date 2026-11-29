#!/usr/bin/env python3
"""Draw the front page for 29 November 2026 as a 1024x1024 PNG.

Everything is drawn from scratch with Pillow: no downloaded images, no
network. The layout is a newspaper front page: masthead, one lead story,
a band of the day's numbers, then six more stories in a grid.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (24, 24, 24)
RED = (163, 18, 27)
GREY = (96, 90, 82)
BAND = (28, 32, 40)
BAND_TEXT = (238, 234, 224)
LINE = (180, 172, 156)
FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, max_w, leading, color=INK):
    lines = wrap(draw, text, fnt, max_w)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=color)
        y += leading
    return y


def rule(draw, x, y, w, color=INK, thickness=2):
    draw.rectangle([x, y, x + w, y + thickness - 1], fill=color)


def motif(draw, kind, cx, cy, s, color):
    """A tiny geometric motif for a story card, drawn with shapes only."""
    if kind == "ballot":
        draw.rectangle([cx - s, cy - s // 2, cx + s, cy + s // 2], outline=color, width=3)
        draw.line([cx - s // 2, cy, cx - s // 6, cy + s // 3, cx + s // 2, cy - s // 3],
                  fill=color, width=3)
    elif kind == "bag":
        draw.rectangle([cx - s // 2, cy - s // 3, cx + s // 2, cy + s // 2], outline=color, width=3)
        draw.arc([cx - s // 3, cy - s, cx + s // 3, cy], 180, 360, fill=color, width=3)
    elif kind == "drone":
        draw.ellipse([cx - s, cy - s // 3, cx - s // 3, cy + s // 3], outline=color, width=3)
        draw.ellipse([cx + s // 3, cy - s // 3, cx + s, cy + s // 3], outline=color, width=3)
        draw.rectangle([cx - s // 2, cy - s // 4, cx + s // 2, cy + s // 4], fill=color)
    elif kind == "blast":
        for a in range(8):
            import math
            ang = a * math.pi / 4
            x2 = cx + int(math.cos(ang) * s)
            y2 = cy + int(math.sin(ang) * s)
            draw.line([cx, cy, x2, y2], fill=color, width=3)
        draw.ellipse([cx - s // 3, cy - s // 3, cx + s // 3, cy + s // 3], fill=color)
    elif kind == "coin":
        draw.ellipse([cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2], outline=color, width=3)
        draw.text((cx - 7, cy - 13), "$", font=SANS_B(24), fill=color)
    elif kind == "sat":
        draw.rectangle([cx - s // 3, cy - s // 4, cx + s // 3, cy + s // 4], fill=color)
        draw.line([cx - s, cy, cx - s // 3, cy, cx + s // 3, cy, cx + s, cy], fill=color, width=3)
        draw.line([cx - s, cy - s // 4, cx - s, cy + s // 4], fill=color, width=3)
        draw.line([cx + s, cy - s // 4, cx + s, cy + s // 4], fill=color, width=3)


LEAD_HEAD = "NETANYAHU OFFERS RIVAL FIRST TURN AS PRIME MINISTER"
LEAD_DECK = ("In a bid to end Israel's deadlock after an inconclusive election, "
             "the prime minister says he will step aside first so Gadi Eisenkot "
             "can lead a unity government. The two met on Sunday in Herzliya.")

STATS = [
    ("53", "Netanyahu alliance\nseats of 120"),
    ("48", "Eisenkot bloc\nseats"),
    ("$13.1bn", "Black Friday\nonline spend"),
    ("1,246", "drones Russia says\nit downed overnight"),
    ("10", "students killed in\nAfghan school blast"),
]

STORIES = [
    ("SPAIN VOTES", "ballot",
     "Spain votes in snap election with far right in reach of power",
     "Conservatives tipped to finish first and need Vox to govern."),
    ("BLACK FRIDAY", "bag",
     "Black Friday online spend hits record $13.1bn",
     "US online sales rose 11%, Adobe Analytics says, beating forecasts."),
    ("UKRAINE WAR", "drone",
     "Russia says it downed 1,246 Ukrainian drones overnight",
     "One of the highest counts of the war; strikes killed at least 10."),
    ("AFGHANISTAN", "blast",
     "Blast near Afghan school kills 10 students",
     "About 110 people were wounded in the explosion in Kunar province."),
    ("BUSINESS", "coin",
     "Buffett gives $11.4bn of Berkshire stock away",
     "Shares go to four family foundations in this year's donation."),
    ("SPACE", "sat",
     "FCC clears SpaceX to launch up to 1m satellites",
     "Approval is for Starmind, a space-based AI data-centre network."),
]


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # frame
    d.rectangle([14, 14, W - 15, H - 15], outline=INK, width=3)
    d.rectangle([22, 22, W - 23, H - 23], outline=LINE, width=1)

    # masthead
    y = 40
    d.text((W // 2, y), "THE WORLD IN ONE DAY", font=SERIF_B(62),
           fill=INK, anchor="ma")
    y += 78
    rule(d, 60, y, W - 120, INK, 3)
    y += 14
    d.text((W // 2, y), "S A T U R D A Y   ·   2 9   N O V E M B E R   2 0 2 6",
           font=SANS_B(24), fill=RED, anchor="ma")
    y += 44
    rule(d, 60, y, W - 120, INK, 3)

    # lead story
    y += 22
    d.text((60, y), "ISRAEL  —  UNITY TALKS", font=SANS_B(20), fill=RED)
    y += 32
    y = para(d, 60, y, LEAD_HEAD, SERIF_B(42), W - 120, 50)
    y += 8
    y = para(d, 60, y, LEAD_DECK, SERIF(21), W - 120, 29, color=(58, 54, 48))

    # stat band
    y += 14
    band_h = 88
    d.rectangle([40, y, W - 40, y + band_h], fill=BAND)
    cell = (W - 80) // len(STATS)
    for i, (num, label) in enumerate(STATS):
        cx = 40 + cell * i + cell // 2
        d.text((cx, y + 10), num, font=SANS_B(28), fill=BAND_TEXT, anchor="ma")
        for j, ln in enumerate(label.split("\n")):
            d.text((cx, y + 48 + j * 17), ln, font=SANS(13), fill=(180, 176, 164),
                   anchor="ma")
        if i:
            d.line([40 + cell * i, y + 12, 40 + cell * i, y + band_h - 12], fill=(90, 94, 104))
    y += band_h + 16

    # story grid: 2 columns x 3 rows
    col_w = (W - 120) // 2
    row_h = 96
    for idx, (kick, kind, head, deck) in enumerate(STORIES):
        col = idx % 2
        row = idx // 2
        x0 = 60 + col * col_w
        y0 = y + row * row_h
        if row:
            rule(d, 60, y0 - 8, W - 120, LINE, 1)
        motif(d, kind, x0 + 26, y0 + 24, 24, RED)
        d.text((x0 + 62, y0), kick, font=SANS_B(15), fill=RED)
        hy = para(d, x0 + 62, y0 + 21, head, SERIF_B(20), col_w - 82, 24)
        # deck: one line only, truncated to fit
        dtext = deck
        while d.textlength(dtext, font=SANS(15)) > col_w - 82 and len(dtext) > 3:
            dtext = dtext[:-4] + "…"
        d.text((x0 + 62, hy + 2), dtext, font=SANS(15), fill=GREY)

    # footer
    fy = H - 62
    rule(d, 60, fy, W - 120, INK, 2)
    d.text((60, fy + 12),
           "Reported 29 November 2026  ·  Sources: Reuters, Adobe Analytics, AP, BBC",
           font=SANS(15), fill=GREY)
    d.text((W - 60, fy + 12), "make.fun", font=SANS_B(15), fill=GREY, anchor="ra")
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    img = build()
    img.save(os.path.join(out_dir, "entry.png"), format="PNG", optimize=True)


if __name__ == "__main__":
    main()
