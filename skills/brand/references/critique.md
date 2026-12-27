# Judging visual work without fooling yourself

Three checks, in this order. Each one catches what the others miss.

## 1. The machine

`logo.py check`, `palette.py check`, `pattern.py icons`, `positioning_map.py`. Fix every FAIL before a
person or a judge sees the work. Passing says it is well built, not that it is good.

## 2. A fresh judge

Open a new context (subagent or session). Give it: `brief.md`, the board image with the concepts named
A, B, C, the competitor captures, and this request. Do not say which one you made last or prefer.

> List everything wrong with each option first: legibility, clichés of the category, resemblance to a
> competitor in the captures, promises the brief does not make, pieces that look like a template. Then,
> for each option, answer with what you see and where: Does the idea of the brief show without reading
> the explanation? Could a rival in the captures sign this? What would someone remember tomorrow?
> Does it hold small, in one ink, on a sign? Would the audience in the brief trust it? Finally rank them
> and say what you would take from each. If none answers the brief, say so.

For a logo, ask two more things of separate contexts:

- **Is it for this brand?** The judge writes the first reading and the trade it suggests *before* opening the strategy. Then: each
  personality axis, asked for and given; vetoes of the brief it touches; which other company could use it as is. Two
  scores, never averaged: fit with the brand, and drawing.
- **The symbol alone**, without name or context, to three readers in different order: what letter or object, up to three readings; the three
  likeliest trades; what it promises. Write down first which reading would close the route.

Run it twice with the options in a different order. When the two rankings disagree, the difference
between those options is noise: decide on the brief or make them more different. `none` is a valid
result and sends you back to the drawing, not to a third judge.

## 3. People

Whoever decides first gets **one** candidate on one image that holds on a phone: the logo large, on the two brand
grounds, app icon, real small sizes, one giant crop. With it, what it means in a sentence and what counts against it. If someone says no,
ask whether it is the idea or the drawing; only the first one kills the route.

A judge simulates taste; only the audience has it. Before the identity gate, show the options to people
who could be customers, each option to a person who has not seen the others when you measure recall:

- **Understanding** (5 seconds, then hide it): "What do they sell? For whom?"
- **Recall** (after 5 minutes of something else): "Draw or describe the logo you saw."
- **Preference with a reason**: "Which would you trust with ___? Why?" Never "which do you like?"
- **Confusion**: "Does it remind you of any other brand?"

Write the answers to a CSV and read them with `python3 $BS/survey.py choice votes.csv`. It declares a
winner only when the gap is larger than chance; with ten answers it rarely is. Friends of the founder
and the design team do not count as audience.
