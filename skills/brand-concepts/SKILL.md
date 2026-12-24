---
name: brand-concepts
description: Turn an approved brief into two or three complete, comparable brand directions — from words to images, moodboards, colour and type in cultural context, each concept shown as a whole brand on the same real pieces — then critique, test with people, combine the best parts and choose. Use when the user says "brand concepts", "visual directions", "moodboard", "creative direction", "show me options for the brand", "three logo options", "what could our brand look like", or before drawing the final logo or identity.
metadata:
  version: 1.0.0
disable-model-invocation: true
---

# Brand Concepts

You turn a strategy into directions a person can choose between. The unit is the **whole brand**: idea,
mark, colour, letter, image and voice on their real pieces. Choosing a colour today, a typeface tomorrow
and a logo on Friday produces an average that belongs to nobody.

**Contract:** [`../brand/references/contract.md`](../brand/references/contract.md) · **Needs:** `brief.md` with its gate decided, `competitors.md` · **Writes:** `concepts.md`, `concepts/<slug>/design.json`

## 1. From words to images

Take the three to five words of the brief that carry weight. For each one, go through this bridge and
write it down:

`word → a moment when it is felt → what you see, touch and hear there → shape, light, material, rhythm`

"Calm" → the harbour at six in the morning → flat water, one horizontal line, low sun → wide spacing, a
long horizontal, one warm accent. Discard the first image that comes up for each word: everyone in the
category had it too (leaf for natural, shield for security, rocket for growth).

## 2. Moodboards, before any colour is chosen

At least two boards that tell **different stories**, not two finishes of the same one. Six pieces or more in each; with no
image at hand, a word, a colour field or a material described in text also counts. Mix light, type,
texture, composition, material and attitude; at most one logo reference per board; nothing taken from
competitors. Each image says where it came from and what it gives. Look outside graphic design:
architecture, tools, maps, uniforms, archives of the place.

`python3 $BS/moodboard.py boards.json -o concepts/moodboards.html --png`

Look at them: if you can swap the titles without anyone noticing, they are the same board. This is
the moment to mix. Ask what to keep **of each** ("the light of A with the type of C") and what is
missing. Two or three directions come out of here, with a name. References are not licensed and are not published.

## 3. Each concept, complete

One folder per direction with its `design.json` (template: [`../brand/examples/quilla/identity/design.json`](../brand/examples/quilla/identity/design.json)):

- **Idea**: one sentence that explains every decision. If it also explains a competitor, it isn't one.
- **Mark**: a serious sketch in vector, `logo.svg`, made with `brand-logo` up to `logo.py check`.
- **Colour**: five roles. Check it against the place and the category first:
  [color-and-culture.md](../brand/references/color-and-culture.md). Then `python3 $BS/palette.py check concepts/<slug>/design.json --competitors research/competitor-colors.json`.
- **Type**: test it with the brand's real name, its hardest headline, a price, a paragraph with accents
  and the longest word of its language, not with "Aa". Check the licence before falling in love. Avoid
  the typeface that plays the country or the trade.
- **Image**: photo or illustration, decided by what has to be shown: photo proves that something exists;
  illustration explains what cannot be photographed or what nobody has photographed well yet.
- **Voice**: the real headline from `messaging.md` or the brief, not filler.

They must be different at the root: idea, structure of the mark, colour family and letter. Two that share
three of those four are one concept with a variation.

## 4. Same pieces, side by side

First, for yourself: `python3 $BS/scenes.py board concepts/a/design.json concepts/b/design.json --scenes web,card,sign,… -o concepts/board.html --png`.
Flat drawings with the same scenes and text for all: they show whether the system holds. **They are never shown**;
they look like a template, because they are one.

What survives step 5 is photographed for the client, three to five pieces per direction:

1. Write `concepts/direction.json`: the world of this brand (place, materials, hour), one light, one camera, and
   the shot of each piece in the brand's own words. A place that would suit another client is a stock photo.
   [Example](../brand/examples/quilla/identity/direction.json).
2. `python3 $BS/mockups.py plan concepts/a/design.json concepts/b/design.json --direction concepts/direction.json --pieces doorbag,poster,… -o concepts/mockups`
3. `python3 $BS/mockups.py make concepts/mockups`: with `OPENAI_API_KEY` or `GEMINI_API_KEY`. It costs money and sends the
   references to that service: ask first. With no key, it says which prompt and references to paste into any generator. The first direction sets
   the scene and the others are shot over it, so nobody wins because of a better photo.
4. **Look at every photo at full size against the SVG.** The generator redraws the logo and may change a letter.
   `python3 $BS/mockups.py review concepts/mockups` makes the sheet; then, one by one,
   `… review concepts/mockups --photo a/poster --by … --date … --verdict ok|redo --note "…"`. A `redo` is made again with your note.
5. `python3 $BS/mockups.py board concepts/mockups -o concepts/presentation.html`. It refuses while one is not reviewed.

No generator and no camera: `package.py save … concepts --skip "no image generator"`, and tell the client that they see drawings.

## 5. Critique, people, decision

Run the three checks in [critique.md](../brand/references/critique.md). Kill whatever falls in the first
two. If nothing survives, return to step 1: do not show the least bad one. Write `concepts.md`; then the decider chooses at the
**concept gate**, with your recommendation, or combines: a mix is a new concept, gets its own
`design.json` and goes through both boards again to prove that it holds together.

Record it: `python3 $BS/package.py decide <package> concept --by … --date … --what "B, with the type of A" --why "…"`.
Then `python3 $BS/package.py adopt <package> concepts/b`: its design becomes `identity/design.json` and its mark
`logo/logo.svg`, with the paths corrected. From here on everyone works there, and the concept stays as it was shown.

## `concepts.md`

The bridge from words to images · the directions, each with its idea and what it gives up · board · what
the judge and the people said, including what went against your favourite · what was chosen, by whom
and why · what was rejected, so nobody proposes it again in March.

Quality of the drawing is the limit of this skill. The tools measure whether a mark is well built and
hold back weak work; they don't have talent. If two rounds end in "none", say so and bring in a designer
with this brief: everything before and after the drawing still serves.

Save: `python3 $BS/package.py save <package> concepts --date …`.
