# Short surveys that can be trusted

A survey counts; it does not discover. Ask the interviews first. Eight questions at most, open ones
before closed ones, and the brand named only after the unaided question.

## Baseline (repeat it word for word after launch)

1. When you think of [category] in [place], which brands come to mind? *(open: unaided awareness)*
2. Which of these do you know? *(list with 5–6, random order, one invented to detect whoever says yes to everything)*
3. What comes to mind with [brand]? *(open, three words)*
4. If you had to choose today, which one? *(list)*
5. Why that one? *(open)*
6. Have you bought from [brand]? When?
7. How likely are you to buy again? *(only customers, 0–10)*

Code 1, 2 and 4 as 0/1 columns per person. `survey.py wave before.csv after.csv` compares both dates.

## Choosing between concepts

One concept per person when measuring understanding and recall; all of them, in random order, when asking
for preference. See [critique.md](../../brand/references/critique.md). `survey.py choice votes.csv` says whether there is a winner.

## Who and how many

- The sample should look like whoever buys, or could buy. Followers of the brand already like it: report
  them separately.
- With 30 answers a percentage moves about ±18 points; with 100, ±10; with 400, ±5. Say it next to the
  number. For "did it change?", the same amount in both waves.
- Write where they came from, dates, how many started and how many finished. No personal data that
  isn't needed.
- Never "how much do you like our new modern logo?": no adjectives, no "new", no leading.
