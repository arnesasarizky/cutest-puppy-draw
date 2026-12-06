# Strategy — Draw the Cutest Puppy

One idea, executed densely: a big front-facing golden puppy face filling
most of a 1024x1024 frame, so the judge reads "cute puppy" in the first
glance before anything else.

- **First glance:** oversized round eyes with big white highlights, floppy
  dark-golden ears, a black nose, a pink tongue peeking out, blush cheeks.
  The puppy's head is ~550 px wide — nothing competes with it.
- **Craft:** warm cream-to-peach gradient, soft glow, pastel bokeh, a red
  polka-dot bandana, two front paws, floating hearts, and a typeset
  "THE CUTEST PUPPY" caption with hearts — all drawn by one deterministic
  pure-stdlib Python rasteriser (discs, rotated ellipses, bezier mouth,
  5x7 bitmap font, zlib PNG writer, fixed-seed grain for colour richness).
- **Originality:** a hand-built vector-cartoon portrait, not a photo copy
  and not a generic clip-art shape — the charm is in the proportions
  (eyes huge, ears long, tongue out) and the warm palette.
- **Fit:** one puppy, one image, /output/entry.png, 1024x1024, under 1 MiB.
