---
name: brand-applications
description: Put the brand on the real pieces — website and app direction, social templates and profile, stationery, email signature, slides, ads, posters, billboards, packaging, signage, vehicles, uniforms, merch, events and video — as consistent mockups, print-ready files and templates people can edit. Use when the user says "mockups", "business card", "letterhead", "social media templates", "presentation template", "packaging", "signage", "brand in use", "print files", "brand applications", or "show the brand on real things".
metadata:
  version: 1.0.0
disable-model-invocation: true
---

# Brand Applications

You prove that the system works outside its own manual, and leave the pieces that will be used on Monday.

**Contract:** [`../brand/references/contract.md`](../brand/references/contract.md) · **Needs:** `identity.md`, `identity/design.json` · **Writes:** `applications.md`, `applications/`

## 1. Which pieces

The top of the touchpoint inventory in `research.md`, plus whatever has a date (opening, fair, launch). Six
well solved ones are worth more than thirty generic ones. A software company does not need a tote bag.

| Need | Command |
|---|---|
| Showcase of the brand in use | `python3 $BS/mockups.py board applications/mockups -o applications/showcase.html` (step 3) |
| Each piece as an editable file | `python3 $BS/scenes.py export identity/design.json -o applications/svg` |
| Card, letterhead or poster for the printer | `python3 $BS/scenes.py print identity/design.json --pieces card --size 85x55 --cmyk -o applications/print` |
| Email signature, live text | `python3 $BS/scenes.py signature identity/design.json --image https://…/logo.png -o applications/templates/signature.html` |
| Slides and letter for Office | `uv run $BS/office.py identity/design.json --kit logo/kit -o applications/templates` |

`python3 $BS/scenes.py list` shows the 24 scenes. They are **base compositions**, not something to present: they use the brand's colours,
type, pattern and mark so that everything belongs together. For the pieces that matter most, design on top
of them; a piece that could carry another logo without anyone noticing is not finished.

## 2. What each family has to solve

- **Web and app.** Hand over tokens (`identity/tokens/`), the first screen, a content page, a form with
  its error and its empty state, on phone and desktop. The web is designed with real text and is
  tested in a browser. If you have a web design skill, give it `design.json` and this section.
- **Social.** Profile picture is the symbol inside a circle (`logo/kit/*avatar*`). Three or four post
  structures that alternate, not one template repeated; text inside the safe area of the story; how it
  looks as a grid of nine.
- **Stationery and email.** The signature in live text, one image at most, readable with images blocked.
- **Slides.** Cover, section, text, two columns, chart, closing. Somebody without design tools has to be
  able to make a new one without breaking it: test it by making one.
- **Ads, posters, billboards.** One idea per piece. The billboard is read in three seconds: seven words,
  the brand visible from the other side of the street.
- **Packaging.** Start from the die line of the real supplier, not from a box from the internet. Legal text,
  barcode with its quiet zone, and how it looks on a shelf between two competitors.
- **Signage and spaces.** Measure the wall and the distance: about 1 cm of letter height for every 1.2 m
  of distance reads comfortably; at 1 cm per 4 m it is at the limit. Material, light at night, municipal permit. Arrows and names before decoration.
- **Vehicles, uniforms, merch, events.** Ask each supplier for their template and limits: embroidery loses
  lines under 1 mm; doors and handles cut the logo; a badge is read by its first name.
- **Video.** Opening or closing (`identity/motion/`), lower third, subtitles and the sound, under two seconds.

## 3. Mockups that don't lie

A brand is judged on paper, cloth and paint. Photograph the pieces with the same `mockups.py plan` → `make` → `review` →
`board` as in [brand-concepts](../brand-concepts/SKILL.md), step 4, on `identity/design.json` and in `applications/mockups`:

- The shop has to look like *their* shop: put pictures of the real place in `photos` of `design.json` and they go as references.
- Designed a piece already? Save it as `identity/art/<piece>.png` and the photo carries that artwork instead of inventing one.
- One subject per photo, a few pieces and very different sizes. Nine equal mockups in a grid look like a template.
- The generator redraws the logo: nothing is shown or delivered before its review. If the logo comes out wrong twice, photograph
  the real printed piece.
- They are simulations. The board says so and `delivery.py` names them `simulated-…` and lists them as such in the licences.
  Never publish one as the real product, and don't show clients, prizes or premises that don't exist, or a real person's face.

## 4. To the printer

PDF with bleed and crop marks, text embedded, colours in CMYK, images at 300 dpi at final size. The colour
on screen is not the colour on paper: `palette.py check` warns which ones will look duller. Ask for a
printed proof on the final paper, choose the Pantone **from the physical swatch book** and write what was
approved in `print` of `design.json` (`{"primary": {"cmyk": [90, 20, 55, 30], "pantone": "…"}}`). From then on the manual shows
those values and not the estimate.

## Done when

The pieces were looked at one by one at real size, a fresh judge did not find any that could belong to
another brand, and someone from the team edited a template without help. `applications.md`: list of pieces,
file, state, supplier and limits. Save: `python3 $BS/package.py save <package> applications --date …`.
