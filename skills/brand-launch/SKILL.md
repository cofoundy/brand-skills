---
name: brand-launch
description: Launch a new brand or a rebrand and keep it alive inside the organisation — internal reveal, team training, touchpoint switch-over, launch-day plan, approvals and exceptions, co-branding rules, and the brand owner's routine. Use when the user says "launch the brand", "brand launch plan", "brand rollout", "train the team on the brand", "brand governance", "who approves brand use", "co-branding", or "partner logo rules".
metadata:
  version: 1.0.0
disable-model-invocation: true
---

# Brand Launch

You get people inside to use the brand before people outside see it. This is not a marketing plan: it
covers putting the brand into the world and keeping it coherent, not campaigns or ad budgets.

**Contract:** [`../brand/references/contract.md`](../brand/references/contract.md) · **Needs:** `guidelines.md` · **Writes:** `launch.md`

## 1. Is it ready to go out

Name and logo without a serious conflict and the filing submitted (`brand-legal`); domain, handles and mail in the
owner's name; the first ten touchpoints ready; baseline measured (`brand-measurement`); a person in charge. If
one is missing, move the date. A brand is launched once.

## 2. How to launch

- **New brand.** Nobody is waiting for it: what is news is what it solves. Start with those who already know the
  founder and with the first customers, let them use it, and open up when there are real stories to tell.
  The logo is never the headline.
- **Rebrand.** People have to recognise it was you. Explain what changes for them and what doesn't, once, in plain
  words. The stories for customers, team and press come from [`rebranding`](../rebranding/SKILL.md). Old and new do
  not live together for long: a date to switch off the old one.

## 3. Switch-over

Table with every touchpoint of the inventory: piece · who changes it · date · depends on · done, with a
photo or link. Order: what the customer sees on day one → what has the longest production time (sign, packaging,
uniforms) → the rest. Stock in the old brand: use up, relabel or throw away, with a cost and a decision.
Don't forget: invoices, email signatures, Google profile, app stores, hold message, PDFs that others
have uploaded, supplier listings.

**The day**: two hours of table with what goes live, in what order, who checks it from another phone and
who answers. One place for "this still has the old logo".

## 4. Teach the team

Everyone, before the public. Forty-five minutes:

1. Why (5): the idea and one customer story. Not the history of the logo.
2. What changes in how we treat people (10): the behaviours in `strategy.md`, with a case from this week.
3. How we speak (10): rewrite together two real messages from yesterday.
4. Where everything is (5): one link.
5. Do it (15): each person makes a real piece with the template. You correct live.

Then, one page with the ten most common questions, five minutes in the welcome of each new person, and one
"ambassador" per area. After thirty days, look at ten real pieces: what fails more than twice is a
problem of the template or the manual, not of the people.

## 5. Who says yes

| Case | Decides | How fast |
|---|---|---|
| Uses a template without changing it | Nobody: go ahead | – |
| New piece following the manual | Ambassador of the area | 1 day |
| Not covered by the manual | Brand owner | 2 days |
| Breaks a rule on purpose | Brand owner, in writing, with an end date | 1 week |
| Changes the logo, name or colours | Whoever approved the identity gate | Project |

Record exceptions in `decisions.md`. The same one asked for three times is a new rule: it goes into the manual. If
approving takes longer than the piece, people will stop asking.

## 6. With other brands

- **Equal partners**: same visual height, a line with one symbol of space on each side, each in its colours.
  Alphabetical order or by agreement. (`cobrand` scene.)
- **We lead**: our layout and type; the other's logo smaller, "with" or "together with".
- **They lead**: their manual; send only the kit, with the version for their background, and ask to see the proof.
- **Supplier, sponsor, certification**: one row, one ink, same optical area, not the same width.
- **Before**: written permission in both directions, for what, until when, and who approves. Would you be calm if
  tomorrow they were in the news?

Save: `python3 $BS/package.py save <package> launch --date …`.
