#!/usr/bin/env python3
"""Build entry.png for make.fun news-image-20261125.

A one-page newspaper front page summing up Wednesday 25 November 2026:
lead story on the Strait of Hormuz, plus Shenzhou-24, Nvidia/Huawei,
Ukraine, Spain and Cairo panels, an In Brief column and a stats strip.
Every story was first reported on 25 Nov 2026 (see evidence-register.md
in the working folder; the register is not part of this repository).

Run: python3 build_entry.py  -> writes entry.png (1024x1024, < 1 MiB).
The entrypoint main.ts then copies entry.png to /output/entry.png.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 24                      # outer margin
CW = W - 2 * M              # content width

# Palette: newsprint paper, ink, and one red accent.
PAPER = (247, 244, 236)
INK = (17, 17, 17)
NAVY = (13, 27, 42)
RED = (185, 28, 28)
TEAL = (10, 69, 63)
AMBER = (242, 193, 78)
GRAY = (107, 114, 128)
LINE = (196, 190, 178)
SKY = (16, 28, 58)
SEA = (14, 74, 66)

FD = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FD + name, size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(d, text, fnt, max_w):
    """Greedy word wrap; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, text, fnt, max_w, leading, color=INK):
    """Draw a wrapped paragraph; returns y after the last line."""
    for line in wrap(d, text, fnt, max_w):
        d.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def rule(d, x0, y, x1, width=1, color=INK):
    d.line([(x0, y), (x1, y)], fill=color, width=width)


def kicker(d, x, y, text, color=RED, size=15):
    d.text((x, y), text, font=SANS_B(size), fill=color)
    return y + size + 6


def paste_art(img, box, fn):
    """Draw fn into a temp image of the box's size and paste it, so no art
    can spill past the panel's border."""
    x0, y0, x1, y1 = box
    tmp = Image.new("RGB", (x1 - x0, y1 - y0))
    fn(ImageDraw.Draw(tmp), (0, 0, x1 - x0, y1 - y0))
    img.paste(tmp, (x0, y0))


def panel_text(d, x, y, width, kick, head, body):
    """Kicker + headline + body inside a panel; returns nothing."""
    d.text((x, y), kick, font=SANS_B(12), fill=RED)
    y += 18
    y = para(d, x, y, head, SANS_B(19), width, 24)
    para(d, x, y + 2, body, SANS(13), width, 17)


# ---------------------------------------------------------------- icons
def draw_tanker(d, box):
    """Oil tanker at night in the strait: a naval mine and a blast."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=SKY)
    for sx, sy, r in [(30, 18, 2), (90, 40, 1), (150, 14, 2), (210, 34, 1),
                      (260, 20, 2), (320, 44, 1), (60, 60, 1), (180, 55, 1)]:
        d.ellipse([x0 + sx - r, y0 + sy - r, x0 + sx + r, y0 + sy + r], fill=(255, 255, 255))
    # sea
    d.rectangle([x0, y0 + (y1 - y0) * 0.62, x1, y1], fill=SEA)
    for wx in range(0, int(x1 - x0), 46):
        d.arc([x0 + wx, y0 + (y1 - y0) * 0.62 - 8, x0 + wx + 34, y0 + (y1 - y0) * 0.62 + 8],
              200, 340, fill=(120, 200, 190), width=2)
    # tanker hull
    hx0, hx1 = x0 + 30, x1 - 90
    hy = y0 + (y1 - y0) * 0.62
    d.polygon([(hx0, hy), (hx1, hy), (hx1 - 18, hy + 34), (hx0 + 12, hy + 34)], fill=(31, 41, 55))
    d.rectangle([hx0, hy - 6, hx1, hy], fill=RED)
    # deck cargo
    for i, c in enumerate([AMBER, TEAL, (200, 200, 200), AMBER]):
        d.rectangle([hx0 + 14 + i * 34, hy - 30, hx0 + 44 + i * 34, hy - 6], fill=c,
                    outline=INK)
    # bridge tower
    d.rectangle([hx1 - 66, hy - 52, hx1 - 34, hy - 6], fill=(240, 240, 240))
    for wy in (hy - 46, hy - 34, hy - 22):
        d.rectangle([hx1 - 60, wy, hx1 - 40, wy + 8], fill=NAVY)
    # funnel
    d.rectangle([hx1 - 30, hy - 44, hx1 - 12, hy - 6], fill=RED)
    # naval mine (spiked circle) near the bow
    mx, my = x1 - 52, hy + 14
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        d.line([(mx + 10 * math.cos(a), my + 10 * math.sin(a)),
                (mx + 18 * math.cos(a), my + 18 * math.sin(a))], fill=INK, width=3)
    d.ellipse([mx - 10, my - 10, mx + 10, my + 10], fill=INK)
    # explosion burst above the mine
    bx, by = mx - 6, hy - 44
    pts = []
    for i in range(16):
        a = math.radians(i * 22.5)
        r = 26 if i % 2 == 0 else 12
        pts.append((bx + r * math.cos(a), by + r * math.sin(a)))
    d.polygon(pts, fill=(249, 115, 22))
    pts2 = []
    for i in range(12):
        a = math.radians(i * 30)
        r = 14 if i % 2 == 0 else 7
        pts2.append((bx + r * math.cos(a), by + r * math.sin(a)))
    d.polygon(pts2, fill=(250, 204, 21))
    # smoke, kept left of the burst so it never touches it
    for cx, cy, r in [(bx - 52, by - 6, 10), (bx - 68, by - 20, 13), (bx - 84, by - 36, 9)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(120, 120, 120))


def draw_rocket(d, box):
    """Shenzhou-24 climbing past the Earth, bigger than the first draft."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(16, 28, 58))
    for sx, sy, r in [(24, 14, 2), (80, 30, 1), (150, 12, 2), (220, 26, 1),
                      (280, 16, 2), (50, 48, 1), (190, 44, 1), (250, 56, 1)]:
        d.ellipse([x0 + sx - r, y0 + sy - r, x0 + sx + r, y0 + sy + r], fill=(255, 255, 255))
    cx = (x0 + x1) // 2
    top = y0 + 8
    # flame
    d.polygon([(cx - 11, top + 70), (cx + 11, top + 70), (cx, top + 98)], fill=(249, 115, 22))
    d.polygon([(cx - 6, top + 70), (cx + 6, top + 70), (cx, top + 90)], fill=(250, 204, 21))
    # body
    d.rounded_rectangle([cx - 15, top + 22, cx + 15, top + 70], radius=7, fill=(240, 240, 240))
    d.polygon([(cx - 15, top + 22), (cx + 15, top + 22), (cx, top + 2)], fill=RED)
    d.polygon([(cx - 15, top + 56), (cx - 30, top + 78), (cx - 15, top + 70)], fill=RED)
    d.polygon([(cx + 15, top + 56), (cx + 30, top + 78), (cx + 15, top + 70)], fill=RED)
    d.ellipse([cx - 7, top + 34, cx + 7, top + 48], fill=(16, 28, 58))
    # Earth as a thin arc along the bottom edge
    d.pieslice([x0 - 160, y1 - 12, x1 + 160, y1 + 150], 180, 360, fill=(37, 99, 235))
    d.arc([x0 - 160, y1 - 12, x1 + 160, y1 + 150], 180, 360, fill=(147, 197, 253), width=2)


def draw_chip(d, box):
    """A gold chip on a dark board, with the sell-off arrow clear of it."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(26, 26, 46))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2 - 8
    s = 52
    for i in range(5):
        px = cx - s // 2 + 8 + i * 18
        d.line([(px, cy - s // 2 - 12), (px, cy - s // 2)], fill=AMBER, width=3)
        d.line([(px, cy + s // 2), (px, cy + s // 2 + 12)], fill=AMBER, width=3)
        py = cy - s // 2 + 8 + i * 18
        d.line([(cx - s // 2 - 12, py), (cx - s // 2, py)], fill=AMBER, width=3)
        d.line([(cx + s // 2, py), (cx + s // 2 + 12, py)], fill=AMBER, width=3)
    d.rounded_rectangle([cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2], radius=8,
                        fill=AMBER)
    d.rounded_rectangle([cx - s // 2 + 12, cy - s // 2 + 12, cx + s // 2 - 12, cy + s // 2 - 12],
                        radius=4, fill=(26, 26, 46))
    # red down arrow, tucked in the bottom-right corner away from the pins
    ax, ay = x1 - 34, y1 - 30
    d.polygon([(ax - 11, ay - 18), (ax + 11, ay - 18), (ax + 11, ay - 2),
               (ax + 20, ay - 2), (ax, ay + 16), (ax - 20, ay - 2),
               (ax - 11, ay - 2)], fill=RED)


def draw_shield(d, box):
    """Blue-and-yellow shield carrying the '30+' of the joint statement."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(240, 240, 240))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    w, h = 84, 96
    d.polygon([(cx - w // 2, cy - h // 2), (cx + w // 2, cy - h // 2),
               (cx + w // 2, cy + 6), (cx, cy + h // 2), (cx - w // 2, cy + 6)],
              fill=(37, 99, 235))
    d.polygon([(cx - w // 2, cy + 6), (cx + w // 2, cy + 6),
               (cx, cy + h // 2)], fill=(250, 204, 21))
    d.line([(cx - w // 2, cy - h // 2), (cx + w // 2, cy - h // 2),
            (cx + w // 2, cy + 6), (cx, cy + h // 2), (cx - w // 2, cy + 6),
            (cx - w // 2, cy - h // 2)], fill=NAVY, width=4)
    d.text((cx, cy - 26), "30+", font=SANS_B(34), fill=(255, 255, 255), anchor="mm")


def draw_ballot(d, box):
    """Ballot paper dropping into a green box, ticked."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(240, 240, 240))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2 + 6
    d.polygon([(cx - 26, cy - 74), (cx + 26, cy - 74), (cx + 26, cy - 30), (cx - 26, cy - 30)],
              fill=(255, 255, 255), outline=INK)
    d.line([(cx - 18, cy - 62), (cx + 18, cy - 62)], fill=INK, width=2)
    d.line([(cx - 18, cy - 50), (cx + 10, cy - 50)], fill=INK, width=2)
    d.rectangle([cx - 58, cy - 30, cx + 58, cy + 52], fill=TEAL)
    d.rectangle([cx - 58, cy - 30, cx + 58, cy - 18], fill=NAVY)
    d.line([(cx - 30, cy + 12), (cx - 12, cy + 30), (cx + 32, cy - 12)],
           fill=AMBER, width=7, joint="curve")


def draw_flame(d, box):
    """Three-layer flame over a dark tanker hull."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(26, 26, 26))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2 + 10
    d.polygon([(cx, cy - 72), (cx + 30, cy - 10), (cx + 18, cy + 34), (cx - 18, cy + 34),
               (cx - 30, cy - 10)], fill=(220, 38, 38))
    d.polygon([(cx, cy - 44), (cx + 20, cy - 2), (cx + 12, cy + 30), (cx - 12, cy + 30),
               (cx - 20, cy - 2)], fill=(249, 115, 22))
    d.polygon([(cx, cy - 18), (cx + 11, cy + 6), (cx + 7, cy + 28), (cx - 7, cy + 28),
               (cx - 11, cy + 6)], fill=(250, 204, 21))
    d.rectangle([x0 + 24, y1 - 26, x1 - 24, y1 - 14], fill=(90, 90, 90))


# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    rule(d, M, 14, W - M, 3)
    d.text((W // 2, 24), "THE WORLD IN ONE DAY", font=SERIF_B(52), fill=INK, anchor="ma")
    d.text((W // 2, 88), "WEDNESDAY, NOVEMBER 25, 2026",
           font=SANS_B(17), fill=RED, anchor="ma")
    rule(d, M, 114, W - M, 2, RED)
    rule(d, M, 118, W - M, 2)
    rule(d, M, 122, W - M, 1)

    # ---- lead story
    y = 130
    y = kicker(d, M, y, "MIDDLE EAST  ·  STRAIT OF HORMUZ")
    d.text((M, y), "MINES HIT TANKERS", font=SERIF_B(40), fill=INK)
    y += 46
    d.text((M, y), "IN THE WORLD'S OIL ARTERY", font=SERIF_B(28), fill=INK)
    y += 36
    lx, lw = M, 560
    y2 = para(d, lx, y, "Iran says naval mines hit tankers and an LNG carrier in the "
             "Strait of Hormuz; Washington disputes how many vessels were struck.",
             SANS(15), lw, 20)
    y2 = para(d, lx, y2 + 6, "Tehran claims it shot down two U.S. drones over the strait. "
             "Trump says war funding is secured through January.", SANS(15), lw, 20)
    y2 = para(d, lx, y2 + 6, "Houthis hit Saudi Arabia's largest refinery and "
             "Riyadh's tallest tower — 11 wounded — as oil climbs.",
             SANS_B(15), lw, 20)
    # lead art
    art = (M + 580, 130, W - M, 130 + 210)
    paste_art(img, art, draw_tanker)
    para(d, M + 580, 130 + 216, "The Strait of Hormuz, through which a fifth of the "
         "world's oil moves.", SERIF(13), 396, 16, color=GRAY)
    rule(d, M, 388, W - M, 1, LINE)

    # ---- second row: three panels
    py = 400
    pw = (CW - 2 * 14) // 3
    ph = 232
    panels = [
        ("SPACE", "CHINA LOFTS PAKISTAN'S FIRST ASTRONAUT",
         "Shenzhou-24 docks at Tiangong with Muhammad Zeeshan Ali aboard — "
         "Pakistan's first astronaut.",
         draw_rocket),
        ("TECHNOLOGY", "HUANG BACK AT NVIDIA",
         "Trump's intervention restores the chip chief; Huawei convicted in a "
         "U.S. trial; AI shares slide.",
         draw_chip),
        ("EUROPE", "30 NATIONS: STOP THE CHEMICAL WEAPONS",
         "A joint demand on Russia as Kyiv hits energy sites and peace talks stir.",
         draw_shield),
    ]
    for i, (kick, head, body, art_fn) in enumerate(panels):
        x = M + i * (pw + 14)
        d.rectangle([x, py, x + pw, py + ph], outline=LINE, width=1)
        paste_art(img, (x + 1, py + 1, x + pw - 1, py + 108), art_fn)
        panel_text(d, x + 10, py + 116, pw - 20, kick, head, body)
    rule(d, M, py + ph + 12, W - M, 1, LINE)

    # ---- third row: two panels
    qy = py + ph + 26
    qw = (CW - 14) // 2
    qh = 160
    row3 = [
        ("SPAIN", "SPAIN VOTES SUNDAY",
         "Snap election looms as the far right leads the polls; the Socialists "
         "fight back on housing reform.",
         draw_ballot),
        ("EGYPT", "TANKER FIRE KILLS 30 IN CAIRO",
         "A fuel truck overturns on the ring road and catches fire; flames "
         "spread to cars and motorcycles.",
         draw_flame),
    ]
    for i, (kick, head, body, art_fn) in enumerate(row3):
        x = M + i * (qw + 14)
        d.rectangle([x, qy, x + qw, qy + qh], outline=LINE, width=1)
        paste_art(img, (x + 1, qy + 1, x + 150, qy + qh - 1), art_fn)
        tx = x + 164
        d.text((tx, qy + 12), kick, font=SANS_B(12), fill=RED)
        ty = para(d, tx, qy + 34, head, SANS_B(20), qw - 178, 25)
        para(d, tx, ty + 4, body, SANS(13), qw - 178, 17)
    rule(d, M, qy + qh + 12, W - M, 1, LINE)

    # ---- in brief
    by = qy + qh + 26
    d.text((M, by), "IN BRIEF", font=SANS_B(15), fill=INK)
    d.text((W - M, by), "ALL REPORTED 25 NOVEMBER", font=SANS_B(12), fill=GRAY, anchor="ra")
    by += 26
    briefs = [
        "U.S. charges 800+ in global anti-scam sweep",
        "Bangladesh garment wage up 36% to $139",
        "Hasina sets Dec. 16 return from exile",
        "Hong Kong fire: one year on, families mourn",
        "Gaza meningitis warning as truce frays",
        "WFP: wars put food aid for millions at risk",
        "CIA and ODNI hit by cyber breach",
        "China–Cambodia open Golden Dragon drills",
    ]
    bw = (CW - 20) // 2
    for i, b in enumerate(briefs):
        col = i % 2
        row = i // 2
        x = M + col * (bw + 20)
        yy = by + row * 21
        d.text((x, yy), "▪", font=SANS_B(13), fill=RED)
        d.text((x + 16, yy), b, font=SANS(13), fill=INK)
    fy = by + 4 * 21 + 8
    rule(d, M, fy, W - M, 2)

    # ---- footer: stats strip + date check
    d.text((M, fy + 10), "OIL +1%  ·  ASIAN STOCKS SLIDE  ·  30+ NATIONS  ·  30 KILLED IN CAIRO",
           font=SANS_B(14), fill=NAVY)
    d.text((M, fy + 30), "DATE CHECK — every story on this page was first reported on "
           "Wednesday, 25 November 2026.",
           font=SANS_B(12), fill=RED)
    d.text((M, fy + 48), "Sources: Reuters, AP, AFP, World Food Programme. "
           "A picture of one day, drawn from the wires.",
           font=SERIF(12), fill=GRAY)

    img.save("entry.png", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    main()
