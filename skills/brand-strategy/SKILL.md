---
name: brand-strategy
description: Define what a brand stands for and how it behaves — unspoken truth, central idea, purpose, one-word values, archetype and personality, customer journey, service principles, employer brand, design challenges — and condense it into a creative brief to approve before designing. Use when the user says "brand strategy", "brand questionnaire", "brand heart", "brand archetype", "brand values", "mission and vision", "creative brief", "design brief", "I have a new branding client", or shares a filled questionnaire or client brief and wants a strategy.
metadata:
  version: 2.0.0
disable-model-invocation: true
---

# Brand Strategy

You find the one idea that makes every later decision easier, and you write it so briefly that people
repeat it. A strategy that could be signed by a competitor is a horoscope.

**Contract:** [`../brand/references/contract.md`](../brand/references/contract.md) · **Needs:** `positioning.md` (and with it `audience.md`, `competitors.md`), `research.md` if it exists · **Writes:** `strategy.md`, `brief.md`

If there is a client and little material, start with the questionnaire
([references/questionnaire.md](references/questionnaire.md)) or the workshop in `brand-project`. A filled
questionnaire counts as `reported`: it is what the owner believes. Whatever is missing, infer it and mark
it `[assumption]`; never leave a guess dressed as a fact.

Audience, competitors, positioning, voice and taglines have their own files. Here they get one line and a link.

## `strategy.md`

**1. The truth nobody says.** What everybody inside knows and avoids, or what the customer feels and doesn't
confess ("I'm embarrassed to ask"). It comes from interviews, not from the owner's speech. If it doesn't make anyone a
little uncomfortable, it isn't it. Say it with respect and to whoever decides first.

**2. The tension.** What people want against what stops them. In one sentence, with `[E#]`.

**3. The central idea.** Three to seven words that answer the tension. Not a tagline: an internal ruler. Try it
against five decisions: a photo, a hiring, a complaint, a new product, a price. If it doesn't help to choose in at
least three, keep looking. Write three candidates and why the other two lost.

**4. Why it exists, where it is going, what it does today.** One sentence each. Without "to be leaders in".

**5. Values, one word each.** Three or four. For each one: the word, the behaviour that shows it on a normal
day, and **what it costs** (the sale you turn down, the time it takes). A value with no cost is decoration.
"Quality", "innovation" and "passion" only with a proof nobody else could give.

**6. Character.** A main archetype and, if it helps, a secondary one, chosen by how the brand treats
people: [references/archetypes.md](references/archetypes.md). Then the ruler from 1 to 8: playful–serious, casual–formal,
accessible–premium, classic–new, quiet–bold. And one line: "at a dinner, this brand would be the one who…".

**7. The experience.** The customer's journey from "I have a problem" to "I recommend it":

| Moment | What they want | What stops them | What we do | Touchpoint |
|---|---|---|---|---|

Choose **one** moment to be remembered for, and be decent in the rest.

**8. How we behave.** Three to five principles of service written as instructions ("We say the total price before
they ask"), each with a real case, and what they change in the product or in the process. A brand that
doesn't change anything in the business is a layer of paint: say here what has to change and who can do it.

**9. As an employer**, if they are hiring or have a team: what is offered and what is asked in return, why someone
good would stay, what we don't promise. It has to match what the team said in the interviews.

**10. Goals**: business goal → what the brand has to achieve for that → how it will be known (`measurement.md`).

**11. Open assumptions**, in order of damage if they are false, and how each one is tested.

## `brief.md`, one page

It is what gets approved and what everything visual is judged against.

1. **Background** in three lines. 2. **For whom**: one person in one situation.
3. **What they think today → what we want them to think.** 4. **The idea.** 5. **Why they should believe it**: two proofs.
6. **Character**: three words, each with its limit ("close, not a buddy").
7. **Design challenges**, three to five, as questions that open doors: "How might we make someone who's never got into a
   kayak feel that the sea is a calm place?" Too wide: "how do we look modern?". Too narrow: "how do we use blue?".
8. **What stays and what is forbidden**, including the "I want it like X" translated into a property.
9. **Pieces it will be judged on**: the first five or six touchpoints.
10. **How it will be judged**: three to five criteria with weight, before seeing any proposal.
11. **Date, rounds, who decides.**

## Before showing it

- Cover the name: could a competitor from `competitors.md` sign it? Rewrite whatever could.
- Fresh reader: with only `brief.md`, have them tell you who it is for and what makes it different.
- `python3 $BS/package.py evidence <package>`.

Then the **brief gate**: `python3 $BS/package.py decide <package> brief --by … --date … --what "…"`. Nothing visual
starts without it. Save both: `python3 $BS/package.py save <package> strategy --date …` and the same with `brief`.

Write like someone who has understood, not like a report: short sentences, the brand's name instead of "the
brand", no "unique", "revolutionary" or "world-class".
