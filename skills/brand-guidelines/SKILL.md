---
name: brand-guidelines
description: Write and draw the brand manual — logo construction, clear space, minimum size, allowed logo-on-colour table, misuse, palette, typography, layout, pattern, icons, photography, motion, voice, messaging, applications and approvals — as a designed document generated from the real files. Use when the user says "brand guidelines", "brand book", "brand manual", "style guide", "brand standards", "logo usage rules", "onboard designers or copywriters", or wants to codify brand decisions.
metadata:
  version: 2.0.0
disable-model-invocation: true
---

# Brand Guidelines

You write the document someone opens in a hurry, with a piece half done. They should find the answer in
under a minute. It teaches with drawings and examples; it doesn't retell the strategy.

**Contract:** [`../brand/references/contract.md`](../brand/references/contract.md) · **Needs:** `identity.md`, `voice.md`, the identity gate · **Writes:** `guidelines.md`, `identity/manual.json`, `identity/manual.html`, `identity/manual.pdf`

## 1. Gather, don't invent

Everything comes from the package. If a decision is missing (what happens with the logo over a photo), go back to
the skill that owns it; a rule invented here contradicts another file tomorrow. No logo or `design.json`
yet: write `guidelines.md` with what there is and say what is missing.

## 2. The words

Fill `identity/manual.json` (template: [`../brand/examples/quilla/identity/manual.json`](../brand/examples/quilla/identity/manual.json)):
`essence`, `voice`, `photo`, `illustration`, `texture`, `motion`, `sound`, `layout`, `pattern`, `icons`, `charts`, `partner`,
`people`. Each one can be a single sentence or an object like those in the template (`text`, and `yes`/`no` or `rules`); `essence`,
`voice` and `people` are always as in the template. Short sentences, in the brand's voice. For each rule, the good example and the bad one, and the reason if it
isn't obvious: people keep the rules they understand.

## 3. The drawings

```bash
python3 $BS/manual.py identity/design.json --kit logo/kit --copy identity/manual.json --icons identity/icons --mockups applications/mockups \
  -o identity/manual.html --pdf
```

It draws the clear space, the minimum size, the closed table of which logo goes on which colour with its measured
contrast, eight misuses with **this** logo, palette with proportion and print values, contrast pairs,
type specimen, layout, pattern, icons, charts, pieces in use and co-branding. English and Spanish; other
languages through `labels`. It tells you which sections it left out for lack of content: decide whether they are needed.

Colours show CMYK as an estimate and Pantone as "confirm on a printed swatch" until someone approves a
physical proof and it is written in `print` of `design.json`. Never fill in a Pantone from a converter.

It is a solid base, not the ceiling. If the brand deserves an edited manual, design it on top of this one, and
the data keeps coming from the same files.

## 4. `guidelines.md`

The same rules in text, for agents and writers who don't open PDFs: logo and allowed table, colours by role with
hex, type with sizes, voice with *we say / we don't say*, core message and approved taglines, photo in
yes/no, links to files. At the start, the ten rules that matter most; at the end, who approves what
([`brand-launch`](../brand-launch/SKILL.md)), version and date.

## 5. Check it

- Look at every page. Text cut, logo on a ground that isn't allowed, empty sections.
- **Test of use**: a fresh reader with only the manual answers five questions of the job ("which logo do I put
  on orange?", "can I tilt it?", "what do I say instead of X?", "what size is the minimum?", "who approves a
  poster?") and makes a piece. What they get wrong is corrected in the manual.
- Spelling and names, aloud.

Two sizes are enough: the complete one, and one page with logo, colours, type, voice and link for whoever will never
open the other.

Save: `python3 $BS/package.py save <package> guidelines --date …`. Next: `brand-delivery`, and in three months
check whether it is being used (`brand-measurement`).
