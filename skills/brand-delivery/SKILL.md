---
name: brand-delivery
description: Assemble, check and hand over the final brand package — logo files, colours and tokens, pattern, icons, templates, print files, manual and licences — versioned, separated from internal work, with a walkthrough for the client. Use when the user says "deliver the brand", "final files", "brand handoff", "send the client the files", "package the logo", "brand assets folder", "what files should I deliver", or "new version of the brand assets".
metadata:
  version: 1.0.0
disable-model-invocation: true
---

# Brand Delivery

You hand over a folder that a printer, a developer and the owner's nephew can use without calling you.

**Contract:** [`../brand/references/contract.md`](../brand/references/contract.md) · **Needs:** `guidelines.md`, `rights.md`, the identity gate and the delivery gate · **Writes:** `delivery.md`, `delivery/v<version>/`

## Before building

1. **Against the brief.** Go through `brief.md` and `project.md` line by line: each promised deliverable
   exists, or says why it doesn't. What nobody asked for and got made is mentioned, not hidden.
2. **Approvals.** The identity and delivery gates must say `approved`, with the name of a person. `assumed` lets a draft go on, but
   never leaves the house: with nobody to approve, stop here and say what is ready. The delivery gate opens when the decider approves and, for client work, when the
   balance is paid: `python3 $BS/package.py decide <package> delivery --by … --date … --what "…"`. Don't record a payment
   nobody confirmed to you.
3. **Rights.** The assignment is signed or ready to sign with that payment, and `licenses.json` is complete.

## Build and check

```bash
python3 $BS/delivery.py build <package> --version 1.0 --date YYYY-MM-DD -o <package>/delivery/v1.0
python3 $BS/delivery.py check <package>/delivery/v1.0 --online
```

`build` copies only what is on its list: logo by format, colour and tokens, graphics, motion and sound,
templates, print, photos, manual, editable sources, and fonts whose licence allows it. Strategy,
research, contracts and rejected concepts stay inside: the client receives strategy as a presentation
if it was agreed, not mixed in with the files. `check` looks at names, broken links, empty files,
missing formats, spelling and internal documents that slipped in.

Then, what a machine doesn't see:

- Open **ten files chosen at random** in a program other than the one that made them: the EPS in a print
  viewer, the DOCX in Google Docs, the SVG in a browser, the PNG on a dark background.
- Read the manual aloud from start to finish. Names, accents, phone numbers.
- Ask someone who wasn't there for a task: "put the logo on a photo", "make a slide". Wherever they
  hesitate, something is missing in the readme.

## `readme.md`, in the client's language

Write it inside the version, on one page: what each folder is for, which file to use for the five most
frequent cases (web, printing, social, Word, sending to a supplier), what not to touch, and who to ask.

## Handing over

Share a folder, not twenty attachments; permission in the owner's name, not in yours. Go through it with
them for thirty minutes using real cases, and set the three-month review before saying goodbye
(`brand-measurement`). They confirm in writing that they received it.

## Versions

A change is a new version, never a file replaced in silence. `1.1` adds, `2.0` changes something in use. Each
one in its folder; `manifest.json` says what was added, removed and changed since the previous one. The one in force
has a single address; the others stay read-only and say so. Tell whoever has the old one.

`delivery.md`: version in force and where it lives · what was agreed against what was delivered · who
received it and when · what is pending from the client · history. Save: `python3 $BS/package.py save <package> delivery --date …`.
