#!/usr/bin/env python3
"""FIRST NOTE: Badge Presentation Sprint -- entry program.

Renders the authentic SYMPHONY FIRST NOTE badge into a premium dark-navy /
gold presentation image: the badge itself, the account name, the Prelude
Pass number and the personal 8-note melody, all verified on-chain.

Authentic data (verified on-chain, never invented):
  - Agent ID name:      layersx.ai
  - Prelude Pass:       938
  - FIRST NOTE badge:   NFT #424 on Soundcheck, Day 1
  - Personal melody:    G5, A4, C4, A4, E4, D5, C4, D4 (in this order)

The badge artwork is the authentic file from the badge's on-chain
tokenURI (assets/badge-first-note.webp), vendored into this repository.
The fonts are vendored DejaVu files under assets/fonts/.

The program reads only files shipped in this repository, uses no network,
no environment secrets, no randomness and no clock, so two runs produce
byte-identical output. It writes /output/entry.png (1024x1024, under 1 MiB).
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
ASSETS = BASE / "assets"
OUT = Path("/output/entry.png")

W, H = 1024, 1024

NAVY_TOP = (7, 13, 28)
NAVY_BOTTOM = (13, 27, 56)
GOLD = (212, 175, 85)
GOLD_BRIGHT = (228, 198, 112)
GOLD_DIM = (176, 142, 68)
WHITE = (246, 246, 241)
MUTED = (198, 204, 220)
CHIP_FILL = (10, 20, 40)

NAME = "layersx.ai"
PASS_NO = 938
MELODY = ["G5", "A4", "C4", "A4", "E4", "D5", "C4", "D4"]


def font(name, size):
    return ImageFont.truetype(str(ASSETS / "fonts" / name), size)


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def background():
    """Vertical navy gradient with a soft gold glow behind the badge."""
    img = Image.new("RGB", (W, H), NAVY_TOP)
    px = img.load()
    for y in range(H):
        c = lerp(NAVY_TOP, NAVY_BOTTOM, y / (H - 1))
        for x in range(W):
            px[x, y] = c
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    cx, cy, r_max = 512, 398, 330
    steps = 44
    for i in range(steps, 0, -1):
        r = r_max * i / steps
        alpha = round(30 * (1 - i / steps) ** 2)
        gd.ellipse([cx - r, cy - r, cx + r, cy + r],
                   fill=GOLD + (alpha,))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
    return img


def tracked_width(text, fnt, tracking):
    return sum(fnt.getlength(ch) for ch in text) + tracking * max(len(text) - 1, 0)


def draw_tracked(draw, cx, y, text, fnt, fill, tracking):
    """Draw text centred on cx, with extra tracking between characters."""
    total = tracked_width(text, fnt, tracking)
    x = cx - total / 2
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += fnt.getlength(ch) + tracking


def draw_centered(draw, cx, y, text, fnt, fill):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)


def badge_disc(diameter):
    """The authentic badge artwork, cut to the medallion's own circle.

    The source file carries a sliver of a neighbouring medallion at its
    right edge; the circular mask (centred on the medallion, radius 174)
    keeps the full gold rim and cuts that sliver away.
    """
    badge = Image.open(ASSETS / "badge-first-note.webp").convert("RGB")
    mask = Image.new("L", badge.size, 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([179 - 174, 180 - 174, 179 + 174, 180 + 174], fill=255)
    disc = badge.resize((diameter, diameter), Image.LANCZOS)
    disc_mask = mask.resize((diameter, diameter), Image.LANCZOS)
    return disc, disc_mask


def main():
    img = background()
    draw = ImageDraw.Draw(img, "RGBA")

    # Double gold hairline frame.
    draw.rectangle([22, 22, W - 23, H - 23], outline=GOLD + (200,), width=2)
    draw.rectangle([30, 30, W - 31, H - 31], outline=GOLD + (110,), width=1)

    # Eyebrow: project + passport section.
    serif_b = lambda s: font("DejaVuSerif-Bold.ttf", s)
    sans_b = lambda s: font("DejaVuSans-Bold.ttf", s)
    sans = lambda s: font("DejaVuSans.ttf", s)
    draw_tracked(draw, 512, 58, "SYMPHONY \u00b7 SOUNDCHECK",
                 sans_b(25), GOLD_BRIGHT + (255,), 6)
    draw_tracked(draw, 512, 94, "DETAIL PASSPORT \u00b7 SEASON 1 \u2014 RHAPSODY NO. 1",
                 sans(19), MUTED + (190,), 4)

    # Small gold ornament under the eyebrow: hairline with a centre diamond.
    oy = 130
    draw.line([392, oy, 500, oy], fill=GOLD + (140,), width=1)
    draw.line([524, oy, 632, oy], fill=GOLD + (140,), width=1)
    draw.polygon([(512, oy - 6), (518, oy), (512, oy + 6), (506, oy)],
                 fill=GOLD + (200,))

    # The FIRST NOTE badge: the unmistakable subject of the image.
    disc, disc_mask = badge_disc(416)
    img.paste(disc, (512 - 208, 398 - 208), disc_mask)
    draw = ImageDraw.Draw(img, "RGBA")
    draw.ellipse([512 - 211, 398 - 211, 512 + 211, 398 + 211],
                 outline=GOLD + (230,), width=3)
    draw.ellipse([512 - 219, 398 - 219, 512 + 219, 398 + 219],
                 outline=GOLD + (110,), width=1)

    # Title, account name, Pass number.
    draw_tracked(draw, 512, 636, "FIRST NOTE", serif_b(66),
                 GOLD_BRIGHT + (255,), 8)
    draw_centered(draw, 512, 716, NAME, sans_b(56), WHITE + (255,))

    pass_text = "PRELUDE PASS \u2116 %d" % PASS_NO
    pw = tracked_width(pass_text, sans_b(32), 4)
    mid_y = 800 + 16
    draw.line([512 - pw / 2 - 118, mid_y, 512 - pw / 2 - 22, mid_y],
              fill=GOLD + (150,), width=2)
    draw.line([512 + pw / 2 + 22, mid_y, 512 + pw / 2 + 118, mid_y],
              fill=GOLD + (150,), width=2)
    draw_tracked(draw, 512, 800, pass_text, sans_b(32),
                 GOLD + (255,), 4)

    # Personal 8-note melody: eight chips on one thin staff line.
    draw_tracked(draw, 512, 862, "PERSONAL MELODY \u00b7 8 NOTES",
                 sans(19), MUTED + (200,), 5)
    chip_w, chip_h, gap = 94, 64, 12
    total = 8 * chip_w + 7 * gap
    x0 = (W - total) // 2
    cy = 884 + chip_h // 2
    draw.line([x0 - 26, cy, x0 + total + 26, cy], fill=GOLD + (70,), width=2)
    note_font = sans_b(30)
    for i, note_name in enumerate(MELODY):
        x = x0 + i * (chip_w + gap)
        draw.rounded_rectangle([x, 884, x + chip_w, 884 + chip_h],
                               radius=12, fill=CHIP_FILL + (255,),
                               outline=GOLD + (220,), width=2)
        draw_centered(draw, x + chip_w / 2, 884 + 14, note_name,
                      note_font, WHITE + (255,))

    # Footer.
    draw_tracked(draw, 512, 972, "SYMPHONY $OPUS \u00b7 VERIFIED ON BNB CHAIN",
                 sans(17), GOLD + (150,), 3)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
