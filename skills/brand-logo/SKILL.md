---
name: brand-logo
description: Draw, construct, check and export a logo — choose the right logo type, build the symbol and wordmark in vector, versions for each use (primary, horizontal, stacked, wordmark, submark, symbol), and the complete kit in SVG, PDF, EPS, PNG, favicon and app icon. Use when the user says "design a logo", "logo", "wordmark", "monogram", "logo variations", "favicon", "app icon", "vectorize our logo", "logo files for print", or "check our logo".
metadata:
  version: 1.0.0
disable-model-invocation: true
---

# Brand Logo

You make a mark that a stranger can recognise at 16 pixels, embroidered and in one ink. A logo identifies;
it does not explain the business. The bar is that it belongs to **this** brand: well drawn, original and legible are conditions,
and a mark that would suit another company just as well has not passed.

**Contract:** [`../brand/references/contract.md`](../brand/references/contract.md) · **Needs:** `concepts.md`, `naming.md`, `legal.md`, the concept gate and `identity/design.json`, which `package.py adopt` creates (a sketch for a concept comes before all that) · **Writes:** `logo.md`, `logo/logo.svg`, `logo/master.svg`, `logo/kit/`

## 1. What type of logo

Decide with facts, not taste:

| If… | Then |
|---|---|
| The name is short (up to ~8 letters) and distinctive | **Wordmark**: the name does the work |
| The name is long or people already shorten it | **Monogram** plus the full name |
| It lives small, without room for text: app, avatar, tap, label | **Symbol + name**, and the symbol has to hold alone |
| A tradition, a club or a place that has to be seen as a seal | **Emblem**, with a simplified version for small sizes |
| Family of products | One system: a fixed part and a part that changes (`architecture.md`) |
| New brand with little budget to teach a symbol | Wordmark with one distinctive letter; the symbol can come later |

An abstract symbol costs years of repetition before it means anything. Say so when someone asks for one.

## 2. Find the shape

Draw many, small and in black before refining one. Ideas come from the bridge in `concepts.md`; for each
one write the shape in words first ("a hull and a paddler that together read as a face-on person"). Look
for the drawing where two things are one. Then discard: what looks like the captures of the competitors,
what needs explaining, what dies at 16 px, what only works in colour.

Sketch from the phrases of the strategy, not from the initial: one page of a dozen symbols per phrase that says what the
customer should feel. If a shape that tells the phrase can also be read as the initial, take the gift.

**A symbol that is the initial, next to the full name**, works while it does not look like the same typeface: another
construction, slant or height. Otherwise it reads as a repeated letter. Do not let it replace the first letter unless readers
who do not know the name read the whole word. Where the name is already nearby, use the symbol alone.

How to construct each type (grids, optical corrections, joints, letter by letter):
[references/construction.md](references/construction.md).

For the name, start from a real typeface and change it on purpose:

`uv run $BS/wordmark.py --font Font.ttf --text "Quilla" --axes wght=700 --kern '{"1": -12}' --letters -o concepts/a/wordmark.svg`

Write SVG paths by hand or with code: few nodes, exact tangents, symmetric where it says it is. Image
generators serve to look for an idea, not to deliver: retrace what you choose as clean shapes.

## 3. Check

`logo.svg` has only filled shapes in the colours of `design.json`, in groups `symbol`, `wordmark` and, if
the mark loses detail at small size, `submark`, drawn **to one side**, never on top.

1. `python3 $BS/logo.py check <design.json>`: exit 1 = not ready.
2. `python3 $BS/logo.py sheet <design.json> -o logo/proof.html`: open it and look. 16 px, one ink,
   negative, blurred, mirrored, in a circle. The blurred one tells whether the silhouette is recognised.
3. `python3 $BS/logo.py similar logo/logo.svg --against research/logos/`: silhouettes of the rivals,
   as SVG. It is a first filter; the serious search is in `brand-legal`.
4. A fresh judge with the strategy in hand, and readers who see only the symbol ([critique.md](../brand/references/critique.md)).

Look for similar marks **before** polishing or photographing. Then correct the same idea in rounds, with numbers; change idea only
when a reading you wrote down beforehand as fatal comes up.

## 4. Versions and files

`python3 $BS/logo.py kit identity/design.json -o logo/kit`

It creates every layout in every colour, in SVG, PDF, EPS and PNG, plus favicon and app icon, and `kit.json`
with the closed list of which version goes on which ground. **Run it again whenever the logo or a colour changes**:
`brand-delivery` refuses anything generated before the last change to the design. Each version has a job:

- **Primary**: the first choice wherever it fits. **Horizontal**: headers, signatures, side of a van.
- **Stacked**: square spaces. **Wordmark**: where the symbol is already nearby.
- **Submark**: small sizes, app icon, stamps, embroidery (only if you drew one; otherwise the symbol does it).
  **Symbol**: larger, only where the name is already present.

Keep `logo/master.svg` with the **live text**, and in `logo.md` the recipe: typeface, version, axes,
tracking, kerning and what was redrawn. Curves cannot be corrected; whoever has to add an accent in two
years will need it.

## `logo.md`

Type chosen and why · the idea in one sentence · construction (drawing with its measures) · recipe of the
master · job of each version · result of the checks and what the judge objected · similar marks found.

Save: `python3 $BS/package.py save <package> logo --date …`.
