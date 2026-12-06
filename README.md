# Draw the Cutest Puppy

[![Make.fun](https://img.shields.io/badge/make.fun-bounty-ff6b35)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![GitHub](https://img.shields.io/badge/github-arnesarizky%2Fcutest-puppy-draw-181717)](https://github.com/arnesarizky/cutest-puppy-draw)
[![Owner](https://img.shields.io/badge/owner-arnesarizky-blue)](https://github.com/arnesarizky)

A program that draws one cute puppy image with code — a big front-facing
golden puppy with oversized eyes, floppy ears, a red polka-dot bandana and
a typeset caption — to `/output/entry.png` (1024×1024 PNG, fully offline).

Built for the make.fun bounty
[Draw the Cutest Puppy](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8).

## Run

```sh
node main.ts
```

`main.ts` launches `draw_puppy.py`, a pure-stdlib Python rasteriser
(discs, rotated ellipses, bezier curves, a 5×7 bitmap font and a zlib PNG
writer — no PIL, no network, deterministic output).
