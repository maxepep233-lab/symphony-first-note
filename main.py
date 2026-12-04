#!/usr/bin/env python3
"""SYMPHONY FIRST NOTE — Badge Presentation Sprint (v2).

Renders the authentic FIRST NOTE badge presentation to /output/entry.png.

Standard library ONLY: no third-party imports at grade time. All artwork
is vendored in this repository: the badge disc and every text element were
pre-rendered on the build machine into raw RGBA tiles under assets/tiles/,
and this program composites them over a procedurally drawn navy/gold
background, then encodes the final PNG with zlib + struct.

Verified passport data (on-chain, never altered):
  Agent ID name : layersx.ai
  Prelude Pass  : 938
  FIRST NOTE badge: Soundcheck badge NFT #424 (first check-in, streak 1)
  Melody        : G5, A4, C4, A4, E4, D5, C4, D4 (exact order)

Layout (1024x1024): gold frame, eyebrow, FIRST NOTE title, divider,
badge disc (416px, dominant focal point), account name, Prelude Pass
number, eight melody chips, footer.
"""

import os
import struct
import zlib

W = 1024
H = 1024

NAVY_TOP = (11, 21, 48)
NAVY_BOTTOM = (5, 8, 26)
GLOW_COLOR = (30, 54, 98)
GOLD = (201, 162, 39)

BASE = os.path.dirname(os.path.abspath(__file__))
TILES = os.path.join(BASE, "assets", "tiles")


def read_tile(name, w, h):
    """Read a vendored raw-RGBA tile; returns bytes of length w*h*4."""
    path = os.path.join(TILES, name)
    with open(path, "rb") as f:
        data = f.read()
    if len(data) != w * h * 4:
        raise ValueError("tile %s: expected %d bytes, got %d"
                         % (name, w * h * 4, len(data)))
    return data


def build_background():
    """Navy vertical gradient + soft radial glow behind the badge."""
    canvas = bytearray(W * H * 4)
    for y in range(H):
        t = y / (H - 1)
        r = int(NAVY_TOP[0] + (NAVY_BOTTOM[0] - NAVY_TOP[0]) * t)
        g = int(NAVY_TOP[1] + (NAVY_BOTTOM[1] - NAVY_TOP[1]) * t)
        b = int(NAVY_TOP[2] + (NAVY_BOTTOM[2] - NAVY_TOP[2]) * t)
        row = bytes((r, g, b, 255)) * W
        canvas[y * W * 4:(y + 1) * W * 4] = row
    # Radial glow centred on the badge (512, 466), radius 260.
    cx, cy, rad = 512, 466, 260
    rad2 = rad * rad
    for y in range(cy - rad, cy + rad + 1):
        dy = y - cy
        row_base = y * W * 4
        for x in range(cx - rad, cx + rad + 1):
            dx = x - cx
            d2 = dx * dx + dy * dy
            if d2 >= rad2:
                continue
            f = 1.0 - d2 / rad2
            f = f * f * 0.65
            i = row_base + x * 4
            canvas[i] = int(canvas[i] + (GLOW_COLOR[0] - canvas[i]) * f)
            canvas[i + 1] = int(canvas[i + 1]
                                + (GLOW_COLOR[1] - canvas[i + 1]) * f)
            canvas[i + 2] = int(canvas[i + 2]
                                + (GLOW_COLOR[2] - canvas[i + 2]) * f)
    return canvas


def fill_rect(canvas, x0, y0, x1, y1, rgb, alpha=255):
    """Fill an axis-aligned rectangle (inclusive bounds)."""
    if alpha == 255:
        px = bytes((rgb[0], rgb[1], rgb[2], 255))
        for y in range(y0, y1 + 1):
            base = y * W * 4
            canvas[base + x0 * 4:base + (x1 + 1) * 4] = px * (x1 - x0 + 1)
    else:
        for y in range(y0, y1 + 1):
            base = y * W * 4
            for x in range(x0, x1 + 1):
                i = base + x * 4
                canvas[i] = (rgb[0] * alpha + canvas[i] * (255 - alpha)) // 255
                canvas[i + 1] = (rgb[1] * alpha
                                 + canvas[i + 1] * (255 - alpha)) // 255
                canvas[i + 2] = (rgb[2] * alpha
                                 + canvas[i + 2] * (255 - alpha)) // 255


def fill_diamond(canvas, cx, cy, r, rgb):
    """Fill a small diamond centred at (cx, cy) with half-diagonal r."""
    for dy in range(-r, r + 1):
        w = r - abs(dy)
        fill_rect(canvas, cx - w, cy + dy, cx + w, cy + dy, rgb)


def draw_frame(canvas):
    """Outer 2px gold frame + inner 1px gold frame at 45% alpha."""
    fill_rect(canvas, 20, 20, 1003, 21, GOLD)
    fill_rect(canvas, 20, 1002, 1003, 1003, GOLD)
    fill_rect(canvas, 20, 20, 21, 1003, GOLD)
    fill_rect(canvas, 1002, 20, 1003, 1003, GOLD)
    fill_rect(canvas, 30, 30, 993, 30, GOLD, alpha=115)
    fill_rect(canvas, 30, 993, 993, 993, GOLD, alpha=115)
    fill_rect(canvas, 30, 30, 30, 993, GOLD, alpha=115)
    fill_rect(canvas, 993, 30, 993, 993, GOLD, alpha=115)


def draw_divider(canvas):
    """Gold rule with a centre diamond and two small end diamonds."""
    fill_rect(canvas, 212, 240, 812, 240, GOLD, alpha=170)
    fill_diamond(canvas, 512, 240, 7, GOLD)
    fill_diamond(canvas, 212, 240, 4, GOLD)
    fill_diamond(canvas, 812, 240, 4, GOLD)


def paste(canvas, tile, tw, th, ox, oy):
    """Alpha-composite a raw-RGBA tile onto the canvas at (ox, oy)."""
    for ty in range(th):
        cbase = ((oy + ty) * W + ox) * 4
        tbase = ty * tw * 4
        for tx in range(tw):
            a = tile[tbase + tx * 4 + 3]
            if a == 0:
                continue
            ci = cbase + tx * 4
            ti = tbase + tx * 4
            if a == 255:
                canvas[ci:ci + 4] = tile[ti:ti + 4]
            else:
                canvas[ci] = (tile[ti] * a + canvas[ci] * (255 - a)) // 255
                canvas[ci + 1] = (tile[ti + 1] * a
                                  + canvas[ci + 1] * (255 - a)) // 255
                canvas[ci + 2] = (tile[ti + 2] * a
                                  + canvas[ci + 2] * (255 - a)) // 255


def png_chunk(typ, data):
    """One PNG chunk (length, type, data, CRC)."""
    return (struct.pack(">I", len(data)) + typ + data
            + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))


def write_png(canvas, path):
    """Encode the RGBA canvas as a PNG (filter 0 rows, zlib level 6)."""
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += canvas[y * W * 4:(y + 1) * W * 4]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 6, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n"
           + png_chunk(b"IHDR", ihdr)
           + png_chunk(b"IDAT", zlib.compress(bytes(raw), 6))
           + png_chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)
    return len(png)


def main():
    canvas = build_background()
    draw_frame(canvas)
    draw_divider(canvas)

    # Tiles are centred horizontally; positions from the build manifest.
    paste(canvas, read_tile("eyebrow.rgba", 531, 48), 531, 48, 246, 54)
    paste(canvas, read_tile("title.rgba", 699, 130), 699, 130, 162, 100)
    paste(canvas, read_tile("badge-disc.rgba", 416, 416), 416, 416, 304, 258)
    paste(canvas, read_tile("name.rgba", 355, 89), 355, 89, 334, 692)
    paste(canvas, read_tile("pass.rgba", 494, 57), 494, 57, 265, 790)
    # Small gold diamonds flanking the Prelude Pass line.
    fill_diamond(canvas, 245, 818, 4, GOLD)
    fill_diamond(canvas, 779, 818, 4, GOLD)

    notes = ["G5", "A4", "C4", "A4", "E4", "D5", "C4", "D4"]
    chip_y = 860
    chip_x0 = 38
    chip_step = 120
    for i, note in enumerate(notes):
        tile = read_tile("chip-%d-%s.rgba" % (i, note), 108, 64)
        paste(canvas, tile, 108, 64, chip_x0 + i * chip_step, chip_y)

    paste(canvas, read_tile("footer.rgba", 546, 45), 546, 45, 239, 946)

    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = write_png(canvas, path)
    print("Wrote %s (%dx%d, %d bytes)" % (path, W, H, size))


if __name__ == "__main__":
    main()
