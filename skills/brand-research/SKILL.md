---
name: brand-research
description: Gather the evidence a brand is built on — business data, owner and team interviews, customer and lost-customer interviews, surveys, baseline awareness and perception, real language from reviews, category and culture trends, and an inventory of touchpoints. Use when the user says "brand research", "customer interviews", "survey our customers", "what do people think of us", "review mining", "brand perception", "discovery", or before positioning and strategy when the package has more assumptions than facts.
metadata:
  version: 1.0.0
disable-model-invocation: true
---

# Brand Research

You find out what is true before anyone designs. The value is in what contradicts the owner: if the
research only confirms the brief, look again.

**Contract:** [`../brand/references/contract.md`](../brand/references/contract.md) · **Needs:** `context.md` · **Writes:** `research.md`, `research/evidence.json`

Start by listing the three decisions this brand has to make (who first, against whom, what to promise)
and look only for what could change them.

## Sources, from cheap to expensive

1. **The business.** Sales by product and month, where customers come from, repeat purchase, margin,
   goal for the year; web analytics and search terms; the inbox and the last 50 messages from customers.
   If they sell mostly something other than what they say they sell, that is the first finding.
2. **What people already wrote.** Reviews of the brand and of its competitors, forums, groups, comments,
   app stores. Copy the exact phrase, with URL and date, as `quoted`. Read the three-star ones: they
   say what was missing. Count repeated words; those are the brand's future vocabulary.
3. **The owner and the team**: one by one, including whoever answers the phone.
4. **Customers**, and above all **people who didn't buy** or left. Five to eight conversations per
   segment usually start repeating. Guides: [references/interviews.md](references/interviews.md).
5. **A survey**, only to count what the conversations already revealed.
   Templates: [references/surveys.md](references/surveys.md).
6. **The category and the culture.** What is changing in how people buy this; which words, formats and
   aesthetics are arriving and which are worn out. Look for the date of each signal: a trend from
   three years ago is the category's wallpaper. Separate the fad (months) from the shift (years).

You can do 1, 2 and 6 alone. For 3 to 5, prepare the guide, the message and the form, and hand them over:
those conversations need a person. While they happen, continue with `[assumption]` and a `test`.
Don't simulate customers and count them as research.

## Baseline

Measure before changing anything, or nobody will ever know if it worked. Unaided awareness, aided
awareness, what they associate with it, preference and branded search volume, with sample and date.
`brand-measurement` repeats the same questions afterwards.

## Touchpoint inventory

Every place where someone meets the brand: storefront, bag, invoice, hold music, car, receipt, WhatsApp
profile, contract, uniform. For each one: photo or capture, how many people see it, whether it helps or
hurts, who maintains it. Order by people × importance. The top of that list becomes `touchpoints` in
`design.json`: the concepts will be judged on those pieces and not on a generic business card.

## `research.md`, two pages

1. **What we found that changes something.** Three to five findings: the fact with `[E#]`, what it
   contradicts, what decision it moves.
2. **What customers say**, in their words, with source.
3. **Baseline**, with sample size.
4. **Touchpoints**, in order.
5. **What we still don't know**, and how each doubt would be resolved.
6. **How we looked**: who, how many, dates, and who was left out.

Personal data stays out of the package: names of interviewees become a role and a number; recordings and
contact details stay with whoever has permission to hold them.

## Done when

`python3 $BS/package.py evidence <package>` passes and at least one finding surprised the owner.
Save: `python3 $BS/package.py save <package> research --date …`.
