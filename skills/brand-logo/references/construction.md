# Building each type of logo

The eye rules over the ruler. Construct with geometry and then correct until it *looks* right; a grid
drawn afterwards to impress proves nothing, and the golden ratio does not improve a weak shape.

## Common to all

- **One unit.** Choose the thickness of the main stroke as the unit and derive gaps, radii and margins
  from it (1×, ½×, 2×). The smallest gap should be at least as wide as half a stroke or it closes in print.
- **Overshoot.** Circles and points go past flat edges by 1–3 % of the height, or they look smaller.
- **Horizontals thinner** than verticals by 3–8 % to look equal. Diagonals sit in between.
- **Optical centre**: slightly above the geometric one. A triangle in a circle moves toward its base.
- **Joints**: where strokes meet it gets dark; open the angle or thin the stroke.
- **Nodes** at the extremes (0°, 90°, 180°, 270°), as few as possible, smooth handles aligned.
- **Negative version**: light on dark looks heavier; if it is noticeable, thin the strokes slightly.
- Design at 1000 units and look at 16 px, 32 px and on a wall. Print it. Turn it upside down.

## Wordmark

1. Compare the name in 15–20 typefaces of different structure. Choose by the difficult letters of *that*
   name, not by the alphabet.
2. Spacing first: read it as dark and light areas. Straight–straight pairs need the most space,
   round–round less, `AV`, `LT`, `To` the least. Blur it: no lump should appear.
3. Change **one** thing that belongs to the idea: a cut, a ligature, a terminal. Three changes compete.
4. If you change a letter, change its relatives: the terminal of `a` returns in `r` and `c`.
5. Check accents, `ñ` and dots: they are part of the design.
6. Read it as a stranger: does it spell another word? Do `rn` and `m`, `cl` and `d`, `I` and `l` get confused?

## Monogram

Letters that share a stroke or a counter, not two letters glued together. Test which one is read first; if
it reads in another order, it is another monogram. Search the initials: two letters belong to many companies.

## Symbol

1. Three shapes at most. Say it in a sentence; if someone can redraw it from the sentence, it will
   be remembered.
2. Closed silhouette: fill it with black. If the idea disappears, it was in the details.
3. Build it with circles, rectangles and boolean operations; round corners with one radius or two.
4. It has to work alone in a square and in a circle; long symbols suffer in avatars.
5. With the name: symbol height between the x-height and 1.5 × cap height as a starting point; the
   distance between them, about half a symbol. Align with the baseline or with the x-height, never "more or less".

## Emblem

Two levels: what is read from afar (one shape, one word) and what rewards coming close. Text on a circle
with more tracking than usual; the bottom text reversed so it is not upside down. A `submark` without the ring and
without small text is mandatory.

## Family or system

Fix what does not change (structure, letter, proportion) and what does (one shape, one colour, one word).
Draw the first, the third and the ninth product before approving it.

## Redrawing an existing logo

Ask for the original vector. If it doesn't exist: scan at high resolution, trace by hand over it, respect
the oddities people recognise, and show the before and after superimposed. Automatic tracing leaves
hundreds of nodes and `logo.py check` will tell you.
