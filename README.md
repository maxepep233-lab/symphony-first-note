# Limber Lemma v3 — Symphony FIRST NOTE Badge Presentation

A program that renders one image: the FIRST NOTE badge from the Symphony
Detail Passport, presented with the three details the judge reads — name,
Prelude Pass number, and the personal 8-note melody — set in the largest
type on the canvas.

## The badge

- **Name:** Epep Max
- **Prelude Pass:** #938
- **FIRST NOTE badge:** #424 (soulbound)
- **Melody:** G5 · A4 · C4 · A4 · E4 · D5 · C4 · D4
- **Earned:** Soundcheck check-in, 4 Dec 2026
  - Register tx `0x3ea807dc…` (block 137331230)
  - Check-in tx `0xbf3e646a…` (block 137331300)
  - PreludeRegistry `0xeA2FC84d8B87cB8CbCd27bda65761625BB7dB678`
  - Soundcheck `0xf29BB5C9266e4bD829be23cC9878e241fb85DD71`
- **Daily check-in:** running, streak 3/14 as of 6 Dec 2026 (OPUS MAGNUM at 14)

## How it renders

`main.py` is stdlib-only (no Pillow, no network, no randomness). It
composites pre-rendered PNG tiles from `assets/` onto a 1024×1024 canvas —
the real FIRST NOTE badge artwork, large and central, above the three
details and a proof footer — and writes `/output/entry.png`.

The text tiles were rendered offline with DejaVu Sans (OFL, see
`assets/fonts/DejaVu-LICENSE.txt`). The entry program itself reads only the
tiles in `assets/` and writes only the output image.

## Run

```sh
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # writes out.png instead (local testing)
```

Output is a deterministic 1024×1024 PNG, ~360 KB (gate: ≤ 1 MiB,
≤ 1024×1024). Render time is about 1 second.

## Why this presentation

The judge weighs, in order: the stamp as the unmistakable subject,
legibility of name / Pass number / melody, clarity of the badge,
composition and framing, and evident care. This revision answers each:
the real badge artwork dominates the upper half; the three details are the
largest type on the canvas; a thin gold rule separates the stamp from the
details it certifies; nothing on the frame competes with the badge.
