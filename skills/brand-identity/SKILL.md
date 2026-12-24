---
name: brand-identity
description: Build the complete visual system of a brand from its chosen concept — measured colour palette with dark mode, typography, layout grid, pattern, icons, photography direction with shot list, illustration, texture, motion, sound, and chart style — as real files, or as a brief for a designer. Use when the user says "visual identity", "brand identity", "color palette", "typography for my brand", "design system foundations", "brand pattern", "icon set", "art direction", "photography style", "motion", "sonic logo", "design brief for a designer", or "what should my brand look like".
metadata:
  version: 2.0.0
disable-model-invocation: true
---

# Brand Identity

You turn one chosen direction into a system: enough rules to be recognised without the logo, few enough
that people keep them. If you cover the logo and the piece could be anyone's, it isn't finished.

**Contract:** [`../brand/references/contract.md`](../brand/references/contract.md) · **Needs:** `concepts.md`, `logo.md`, the concept gate · **Writes:** `identity.md`, `identity/design.json` and its files

No concept chosen yet → [`brand-concepts`](../brand-concepts/SKILL.md). Only a brief for an outside designer → write
`identity.md` with sections 1 to 9 as direction and stop there; say that nothing was drawn.

`identity/design.json` is the chosen concept (`python3 $BS/package.py adopt <package> concepts/<slug>` puts it there). Complete it.
Everything below is generated from that file: change it there and run again, never in the output. If you change a
colour, change it in `logo/logo.svg` too and run `logo.py kit` again.

## 1. Colour

Five roles (`background`, `surface`, `ink`, `primary`, `accent`) and a `dark` set chosen by eye, not inverted.

1. `python3 $BS/palette.py check identity/design.json --competitors research/competitor-colors.json`: contrast, colour
   blindness, distance between them, closeness to rivals and what won't print the same.
2. `python3 $BS/palette.py scales … -o identity/palette.json` and `python3 $BS/palette.py tokens … --palette identity/palette.json -o identity/tokens`: 12 steps in light and dark, CSS, JSON and
   Tailwind for developers.
3. Give the proportion in `proportion` (for example 50/15/12/18/5). An accent used everywhere isn't one.
4. Name each colour with a word from the brand's world; it is remembered better than a code.
5. The place: [color-and-culture.md](../brand/references/color-and-culture.md).

## 2. Typography

One family with range usually beats two. For each role: family, weight, size, line height, tracking, and
the fallback when the font isn't there. Test with real text: the longest headline, a price table, a paragraph
in each language, capitals with accents, numbers in columns. Font file in `identity/fonts/`, licence in `licenses.json`.

## 3. Layout

Columns, margin and base unit; where the logo goes; how a page is composed (what is large, what is
empty, what gets cropped). Describe one gesture of composition that belongs to the brand (e.g. "the
horizon always at the lower third") and prove it in three formats: vertical, horizontal, square.

## 4. Pattern

`python3 $BS/pattern.py tile identity/design.json -o identity/pattern --layout brick`. It comes from the mark. Change scale, crop
and layout until it stops looking like wrapping paper with logos. Say where it is used and where it isn't.

## 5. Icons

Draw them with the features of the logo: same stroke, same corner radius, same terminals, same angle.
Start with the 8–12 the business really needs, on a 24 × 24 grid. `python3 $BS/pattern.py icons identity/icons` tells whether they look
like they come from the same hand. An open source set is valid if its features match; adjust its stroke and note its licence.

## 6. Photo or illustration

Decide which one leads and why, then direct it. **Photo**: what story it tells, distance, light, colour, people (who, doing
what, looking where), what never. And a **shot list** with 10–15 concrete takes, for whoever has the camera: subject,
framing, place, orientation, use. **Illustration**: what it is used for, line, fill, level of detail, one finished
sample. If generated with AI, fix prompt, references and what is corrected by hand, and label it as such in the licences.

## 7. Texture and material

What paper, fabric, metal, finish or grain belongs to the brand; how it is seen on screen and how it is asked for from the
supplier. Skip it if it only adds noise.

## 8. Motion and sound

`python3 $BS/motion.py identity/design.json -o identity/motion --style rise --video`: the mark animated, curves and durations. Write the character of
the movement in a sentence and two rules; there is always a still version for whoever asks for less motion.

Sound only if the brand is heard: app, video, podcast, shop, phone. Two to four notes: `python3 $BS/sound.py motif.json -o identity/sound/logo.wav`.
Listen on a phone, at low volume. It is a sketch for a composer if it is going on radio or in cinema.

## 9. Charts

`python3 $BS/palette.py charts identity/design.json` proposes six colours that are told apart with colour blindness; keep the ones you like in
`charts`. One message per chart in the title, one highlighted element, direct labels.

## 10. Judge and gate

Put it all together: `python3 $BS/scenes.py board identity/design.json --scenes … -o identity/board.html --png`.
That board is an internal check. What the decider sees are the photographs of `mockups.py` (step 3 of
[brand-applications](../brand-applications/SKILL.md)). Fresh judge and test with people
([critique.md](../brand/references/critique.md)). Then the **identity gate** with the decider.

`identity.md`: design intention in one paragraph and, per section, the rule, the why and the file. Specific:
"clean and modern" can't be executed; "one image per page, bleeding off the right edge" can. Three or four design
principles that settle arguments. What was left out and why.

Save: `python3 $BS/package.py save <package> identity --date …`.
