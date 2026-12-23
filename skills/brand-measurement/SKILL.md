---
name: brand-measurement
description: Measure whether a brand works — choose a few indicators tied to the strategy, set a baseline, repeat the same survey, read results honestly with small samples, and run the three-month and yearly review with an owner and a date. Use when the user says "brand KPIs", "brand metrics", "measure brand awareness", "brand tracking", "did the rebrand work", "brand review", "three months after launch", or "brand health over time".
metadata:
  version: 1.0.0
disable-model-invocation: true
---

# Brand Measurement

You make it possible to know, in three months, whether this was worth it, and to correct it.

**Contract:** [`../brand/references/contract.md`](../brand/references/contract.md) · **Needs:** `strategy.md` · **Writes:** `measurement.md`

## 1. What to measure

One chain, one indicator per link, and each one with a decision attached. If nobody would do anything
different when the number moves, don't measure it.

| Link | Question | Indicator | Source |
|---|---|---|---|
| Known | Do they think of us? | Unaided awareness; searches for the name | Survey; Search Console |
| Understood | Do they know what we are for? | % who say the idea in their own words | Survey, open question |
| Chosen | Do they prefer us? | Preference; % of quotes won; price held without discount | Survey; sales |
| Repeated | Do they come back and recommend? | Repeat purchase; "how did you hear about us?" | Sales; form |
| Lived | Do we do what we promise? | The behaviours of `strategy.md`, observed | Ten real cases a month |
| Coherent | Does it look like one brand? | % of pieces that follow the manual | Sample of 20 pieces |

Choose four to six. Likes and followers are not brand. Reach is what you paid for.

## 2. Baseline, before launching

Comes from `brand-research`. If it launched without one, say so, measure today and don't invent a "before".
Same questions, same type of people, same amount and same season in each wave: changing the question
changes the result. Questions: [surveys.md](../brand-research/references/surveys.md).

## 3. Read without fooling yourself

- `python3 $BS/survey.py wave before.csv after.csv` says whether each percentage moved or if it is noise.
- Brand is slow and shares the stage with price, season, opening of a branch and advertising. Write what else
  happened. "It rose after" is not "it rose because of".
- With few customers, ten well-made conversations say more than an NPS.
- Also publish what got worse.

## 4. Review with owner and date

Write this line in `measurement.md`, which `package.py status` reads and claims when it is overdue:

`Next review: YYYY-MM-DD — owner: <role or name>`

**At three months** (one hour): ten real pieces on a wall; what nobody uses in the manual; exceptions
requested; five messages from customers and whether they say the idea; a pending decision of the registration.
Result: three corrections with an owner, and the next date.

**Yearly**: repeat the survey, `brand-audit` with a fresh judge, licences and renewals, and one question: is the
brief still true? If the answer is no, that is strategy or [`rebranding`](../rebranding/SKILL.md), not a new logo.

**Off calendar** if the business, the audience or a strong competitor changes.

## `measurement.md`

Indicators with today's number, goal, source and the decision each one moves · baseline and how it was
obtained · waves, with date and sample · what else happened · next review. Record each review in
`decisions.md`. Save: `python3 $BS/package.py save <package> measurement --date …`.
