---
name: brand-legal
description: Protect a brand — screen the name and the logo for conflicts, prepare a trademark filing (classes, territories, evidence, calendar), assign the rights from whoever designed it to the owner, and list the licences of fonts, photos, icons and AI-generated images. Use when the user says "register the trademark", "trademark", "is this logo too similar", "who owns the logo", "copyright assignment", "font license", "can we use this font in the logo", "INDECOPI", "USPTO", "EUIPO", or before printing or launching anything.
metadata:
  version: 1.0.0
disable-model-invocation: true
---

# Brand Legal

You leave the owner able to say "this is ours" with papers. You prepare and organise; you don't give
legal advice, sign or file. The owner or their lawyer files, and a specialist reviews before a brand with
real money behind it is launched.

**Contract:** [`../brand/references/contract.md`](../brand/references/contract.md) · **Needs:** `context.md`, and `naming.md` or `logo.md` depending on what is being checked · **Writes:** `legal.md`, `rights.md`, `licenses.json`

It runs twice, and each pass has its own file: the **name** before drawing anything (`legal.md`, sections 1 and 3), and the
**logo, rights and licences** before delivering (`rights.md`, sections 2, 4 and 5). The first never stands in for the second.

## 1. The name

Run [`naming`](../naming/SKILL.md) in `validar` mode for each country where it will be sold. Its verdict
(free, risk, taken) goes into `legal.md` with links and date. Don't repeat it here.

## 2. The logo

1. `python3 $BS/logo.py similar logo/logo.svg --against research/logos/` against the SVGs of the category.
2. Search by image in the [WIPO Global Brand Database](https://branddb.wipo.int/) and, when the office
   has it, in the national registry, filtered by the classes that matter. Also a reverse image search.
3. Search by description: the Vienna classification codes of what is drawn (a boat, a sun, a letter Q).
4. Compare what a distracted buyer would remember: same idea, same structure, same trade. Legal risk is
   confusion, not a pixel match; two different drawings of the same animal in the same category can conflict.

Write each candidate with image, owner, class, status, link and date, and a reading: *no conflict seen /
ask a lawyer / change it*. A search that finds nothing covers only the places searched: write which ones.

## 3. Registration file

Prepare the folder so filing takes an hour:

- **What**: the word mark protects the name in any drawing; the figurative or mixed one protects the
  drawing. With budget for one, usually the word; the logo when the name is descriptive.
- **Whose**: the company or the person who will exploit it, never the designer or the agency.
- **Where**: rights are territorial. Countries where it sells now and in the next two or three years. Check
  if a [Madrid](https://www.wipo.int/madrid/en/) filing serves the owner's country and the destination ones.
- **For what**: [Nice classes](https://www.wipo.int/classifications/nice/en/) of what is really sold, and what is coming.
  An overly broad list costs more, and non-use can lose it: in the Andean Community a mark unused for three
  consecutive years can be [cancelled](https://www.wipo.int/wipolex/es/text/583279) (Decision 486, art. 165).
- **When**: file before announcing. In many countries the first to file wins; in others, using the mark also gives rights.
  Ask the lawyer which applies, and keep dated proof of first use either way.
- **Calendar**: publication, opposition period, response, renewal (commonly every ten years) with an owner
  and a reminder. `®` only after it is granted and only where it was; `™` has no effect in many countries.
- **Fees and forms**: read them on the official site the day you prepare the file and note the date.
  Peru: [Indecopi](https://www.gob.pe/333-registrar-la-marca-de-producto-o-servicio-de-tu-negocio-en-indecopi). United States: [USPTO](https://www.uspto.gov/trademarks). European Union: [EUIPO](https://www.euipo.europa.eu/).

Domains and handles in the name of the same owner, with renewal on the same calendar.

## 4. Who owns what was designed

Paying for a logo does not always transfer it. In many countries the author keeps the economic rights
until they are assigned **in writing**, and the moral rights always. Every person who drew, photographed,
wrote or composed something signs, freelancers included. What the document must say, clause by clause, and a
text to take to the lawyer: [references/assignment.md](references/assignment.md).

Generated with AI: in several jurisdictions what a machine produced without human creative contribution has
no copyright. Keep the sketches and decisions that show who designed what, read the terms of the
generator, and rely on the trademark for protection.

## 5. Licences

`licenses.json`, one row per font, photo, icon, illustration, sound and generated image:

```json
[{"asset": "Bricolage Grotesque", "kind": "font", "license": "SIL OFL 1.1", "source": "https://…",
  "holder": "Everyone (open licence)", "allows": ["logo", "web", "print", "app", "redistribute"], "alternative": ""}]
```

- **Fonts**: look separately for logo use, web, app and number of seats. The OFL
  [allows logos](https://openfontlicense.org/ofl-faq/). Paid ones are bought in the **client's** name; give a free
  alternative for whoever doesn't have a seat. Add `redistribute` only if the licence lets you hand over the file.
- **Photos**: licence and also permission from the people, the place and the works that appear.
- **Icons and illustrations**: some free licences require attribution or forbid use in logos.
- **References from moodboards** never go into the delivery.

`brand-delivery` refuses to build the package if a font or photo of the design is missing from here.

## `legal.md`

Status in one line · name by country · registration file and calendar · what a lawyer has to look at.
Save: `python3 $BS/package.py save <package> legal --date …`.

## `rights.md`

Logo: what was searched, where and what appeared · assignments: who signed and what is missing · licences
with a problem · what a lawyer has to look at. Save: `python3 $BS/package.py save <package> rights --date …`.
