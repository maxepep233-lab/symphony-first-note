#!/usr/bin/env python3
"""Symphony FIRST NOTE badge presentation (v3, "Limber Lemma").

Stdlib-only program. Composites pre-rendered PNG tiles (the real FIRST NOTE
badge artwork plus large legible detail tiles) onto a 1024x1024 canvas and
writes /output/entry.png. No network, no fonts at runtime, no randomness:
the same commit always renders the same image.

Layout (canvas 1024x1024, top to bottom):
  gold frame -> eyebrow -> the real FIRST NOTE badge, large and central ->
  NAME (Epep Max) -> PRELUDE PASS (#938) -> MELODY (8 note chips) -> footer
  (badge #424, soulbound, check-in date).
The three details the judge reads -- name, Pass number, melody -- are set
in the largest type on the canvas so they read without squinting.
"""
import os
import struct
import sys
import zlib

W = 1024
H = 1024

BG_TOP = (14, 20, 36)
BG_BOTTOM = (7, 10, 19)
HALO_COLOR = (30, 38, 70)
HALO_CENTRE = (512, 334)
HALO_RADIUS = 330
GOLD = (201, 162, 39)
FRAME_INSET = 24
FRAME_WIDTH = 3


# ---------------------------------------------------------------- PNG decode
def _paeth(a, b, c):
    p = a + b - c
    pa = abs(p - a)
    pb = abs(p - b)
    pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def decode_png(data):
    """Decode an 8-bit non-interlaced RGB/RGBA PNG -> (w, h, bytearray RGBA)."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    pos = 8
    width = height = None
    bit_depth = color_type = None
    idat = bytearray()
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        if ctype == b"IHDR":
            width, height, bit_depth, color_type, _comp, _filt, interlace = \
                struct.unpack(">IIBBBBB", chunk)
            if bit_depth != 8 or interlace != 0 or color_type not in (2, 6):
                raise ValueError("unsupported PNG: depth=%d type=%d "
                                 "interlace=%d" % (bit_depth, color_type,
                                                   interlace))
        elif ctype == b"IDAT":
            idat += chunk
        elif ctype == b"IEND":
            break
        pos += 12 + length
    if width is None:
        raise ValueError("no IHDR")
    bpp = 3 if color_type == 2 else 4
    raw = zlib.decompress(bytes(idat))
    stride = width * bpp
    px = bytearray(width * height * 4)
    prev = bytearray(stride)
    off = 0
    for y in range(height):
        ftype = raw[off]
        line = bytearray(raw[off + 1:off + 1 + stride])
        off += 1 + stride
        if ftype == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + _paeth(a, b, c)) & 0xFF
        elif ftype != 0:
            raise ValueError("bad PNG filter %d" % ftype)
        dst = y * width * 4
        if bpp == 4:
            px[dst:dst + width * 4] = line
        else:
            for x in range(width):
                s = x * 3
                d = dst + x * 4
                px[d] = line[s]
                px[d + 1] = line[s + 1]
                px[d + 2] = line[s + 2]
                px[d + 3] = 255
        prev = line
    return width, height, px


def encode_png(rgb, width, height):
    """Encode an RGB bytearray as a PNG (filter 0 rows, zlib level 6)."""
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(ctype, payload):
        out = struct.pack(">I", len(payload)) + ctype + payload
        out += struct.pack(">I", zlib.crc32(ctype + payload) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + chunk(b"IEND", b""))


# ------------------------------------------------------------------- canvas
class Canvas(object):
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.px = bytearray(width * height * 3)

    def fill_vertical_gradient(self, top, bottom):
        for y in range(self.h):
            t = y / float(self.h - 1)
            r = int(top[0] + (bottom[0] - top[0]) * t)
            g = int(top[1] + (bottom[1] - top[1]) * t)
            b = int(top[2] + (bottom[2] - top[2]) * t)
            row = bytes((r, g, b)) * self.w
            self.px[y * self.w * 3:(y + 1) * self.w * 3] = row

    def soft_halo(self, centre, radius, color, peak):
        cx, cy = centre
        r2 = radius * radius
        x0 = max(0, cx - radius)
        x1 = min(self.w, cx + radius)
        y0 = max(0, cy - radius)
        y1 = min(self.h, cy + radius)
        for y in range(y0, y1):
            dy = y - cy
            base = y * self.w * 3
            for x in range(x0, x1):
                dx = x - cx
                d2 = dx * dx + dy * dy
                if d2 >= r2:
                    continue
                s = 1.0 - d2 / float(r2)
                a = peak * s * s
                o = base + x * 3
                self.px[o] = int(self.px[o] + (color[0] - self.px[o]) * a)
                self.px[o + 1] = int(self.px[o + 1]
                                    + (color[1] - self.px[o + 1]) * a)
                self.px[o + 2] = int(self.px[o + 2]
                                    + (color[2] - self.px[o + 2]) * a)

    def fill_rect(self, x, y, w, h, color):
        row = bytes(color) * w
        for yy in range(y, y + h):
            o = (yy * self.w + x) * 3
            self.px[o:o + w * 3] = row

    def frame(self, inset, width, color):
        self.fill_rect(inset, inset, self.w - 2 * inset, width, color)
        self.fill_rect(inset, self.h - inset - width,
                       self.w - 2 * inset, width, color)
        self.fill_rect(inset, inset, width, self.h - 2 * inset, color)
        self.fill_rect(self.w - inset - width, inset, width,
                       self.h - 2 * inset, color)

    def blit(self, tile, tx, ty):
        tw, th, px = tile
        for y in range(th):
            dy = ty + y
            if dy < 0 or dy >= self.h:
                continue
            for x in range(tw):
                dx = tx + x
                if dx < 0 or dx >= self.w:
                    continue
                s = (y * tw + x) * 4
                a = px[s + 3]
                if a == 0:
                    continue
                o = (dy * self.w + dx) * 3
                if a == 255:
                    self.px[o] = px[s]
                    self.px[o + 1] = px[s + 1]
                    self.px[o + 2] = px[s + 2]
                else:
                    af = a / 255.0
                    self.px[o] = int(px[s] * af + self.px[o] * (1 - af))
                    self.px[o + 1] = int(px[s + 1] * af
                                     + self.px[o + 1] * (1 - af))
                    self.px[o + 2] = int(px[s + 2] * af
                                     + self.px[o + 2] * (1 - af))


def load_tile(path):
    with open(path, "rb") as fh:
        return decode_png(fh.read())


# -------------------------------------------------------------------- render
# Tile files shipped in assets/ with their centred x and top y.
LAYOUT = [
    ("tile_eyebrow.png", 178, 52),
    ("badge.png", 282, 104),
    ("tile_name.png", 258, 580),
    ("tile_pass.png", 272, 686),
    ("tile_melody.png", 94, 792),
    ("tile_footer.png", 76, 956),
]


def render(asset_dir):
    cv = Canvas(W, H)
    cv.fill_vertical_gradient(BG_TOP, BG_BOTTOM)
    cv.soft_halo(HALO_CENTRE, HALO_RADIUS, HALO_COLOR, 0.62)
    for name, x, y in LAYOUT:
        cv.blit(load_tile(os.path.join(asset_dir, name)), x, y)
    # Thin gold rule between the badge and the detail rows: a deliberate
    # seam that separates the stamp from the three details it certifies.
    cv.fill_rect((W - 220) // 2, 571, 220, 2, GOLD)
    cv.frame(FRAME_INSET, FRAME_WIDTH, GOLD)
    return cv


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    asset_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "assets")
    cv = render(asset_dir)
    data = encode_png(cv.px, W, H)
    out_dir = os.path.dirname(out_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "wb") as fh:
        fh.write(data)
    print("wrote %s (%dx%d, %d bytes)" % (out_path, W, H, len(data)))


if __name__ == "__main__":
    main()
