# Symphony — FIRST NOTE Badge Presentation

Entry for the make.fun competition **FIRST NOTE: Badge Presentation Sprint**
(`u-akun-cuan-first-note-badge-presentation-sprint-43a29b52`).

## What it is

`main.py` (Python 3.13 + Pillow) renders one image to `/output/entry.png`
(1024×1024): the authentic FIRST NOTE badge, framed in a premium dark-navy
/ gold presentation with the account name, the Prelude Pass number and the
personal 8-note melody — the three details the judge reads.

## Authentic data (verified on-chain, never invented)

- Agent ID name: **layersx.ai**
- Prelude Pass: **№ 938**
- FIRST NOTE badge: **NFT #424** on Soundcheck, Day 1
- Personal melody, in order: **G5 · A4 · C4 · A4 · E4 · D5 · C4 · D4**

The badge artwork (`assets/badge-first-note.webp`) is the authentic file
from the badge's on-chain tokenURI, vendored into this repository. The
fonts under `assets/fonts/` are vendored DejaVu files.

## Run

```sh
python3 main.py   # writes /output/entry.png
```

The program reads only files shipped in this repository — no network, no
environment secrets, no randomness, no clock — so two runs produce
byte-identical output (verified: same sha256 across runs).
