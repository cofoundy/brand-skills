# The contract every brand skill follows

A brand is one body of work made by many skills over weeks. It holds together only if each one reads
what came before, says what it knows and what it guesses, and leaves its result where the next one looks.

`$BS` below is the `scripts/` folder of the `brand` skill, a sibling of the skill you are reading
(`${CLAUDE_SKILL_DIR}/../brand/scripts` in Claude Code). The tools print their options with `--help`.
Commands with short paths (`identity/…`, `research/…`) run **from inside the package**; in the others, `<package>` is its path
(`.` if you are already there).

## 1. Load

Find `brand.yaml` in `./`, `./brand/` or `brands/<slug>/`. Read it, `context.md`, `decisions.md` and
the files your skill names under **Needs**. Never ask again for something already written there.
No package → run `brand-init`. An old `.agents/brand-context.md` → read it and move it into the package.

Write deliverables in the brand's first language (`languages` in `brand.yaml`). Spanish or a
Latin American market → read [localization-es-latam.md](localization-es-latam.md) first.

## 2. Know or guess, never blur them

Each fact about customers, competitors, the market or the business carries its evidence id, `[E7]`,
or the mark `[assumption]`. The ids live in `research/evidence.json`:

```json
[{"id": "E7", "kind": "quoted", "claim": "Beginners fear falling in more than cold water",
  "source": "https://…", "date": "2026-03-02"},
 {"id": "E8", "kind": "assumption", "claim": "Couples book together", "test": "Ask in the next 5 calls"}]
```

`kind` is `measured` (a number from a system), `observed` (you saw it), `quoted` (someone's words),
`reported` (the client says so) or `assumption`. `source` is a URL or a file in the package; notes of a
conversation count. A persona nobody interviewed is a hypothesis and says so in its title. Never write a
quote no one said. `python3 $BS/package.py evidence <package>` finds what is missing.

## 3. Someone to ask, or nobody

With a person there: ask once, everything together, and only what would change the result. Without one
(subagent, scheduled run), don't stop: take the most cautious reading, mark it `[assumption]` and go on.
At a gate with nobody to decide, record it as `assumed`; that lets the draft continue and is not an
approval: `brand-delivery` stops there. Before anything is published, registered or sent to print, a person approves it.

## 4. One owner per topic

If a topic belongs to another skill, give it one line and point to its file. Two versions of the same
answer are worse than none.

| Topic | Owner | File |
|---|---|---|
| Scope, dates, who decides, rounds | `brand-project` | `project.md` |
| Facts and their sources | `brand-research` | `research.md`, `research/evidence.json` |
| Who it is for | `target-audience` | `audience.md` |
| What others look and sound like | `competitor-branding` | `competitors.md` |
| Category, territory, statement | `brand-positioning` | `positioning.md` |
| Idea, values, character, experience, brief | `brand-strategy` | `strategy.md`, `brief.md` |
| How several brands relate | `brand-architecture` | `architecture.md` |
| The name | `naming` | `naming.md` |
| How it sounds | `brand-voice` | `voice.md` |
| What it claims, taglines | `brand-messaging` | `messaging.md` |
| Which visual direction, and why | `brand-concepts` | `concepts.md` |
| The mark | `brand-logo` | `logo.md` |
| Colour, type, image, motion, sound | `brand-identity` | `identity.md`, `identity/design.json` |
| The brand on real pieces | `brand-applications` | `applications.md` |
| The rules | `brand-guidelines` | `guidelines.md`, `identity/manual.pdf` |
| Registration, rights, licences | `brand-legal` | `legal.md` (name), `rights.md` (logo, rights), `licenses.json` |
| The folder the client gets | `brand-delivery` | `delivery.md`, `delivery/` |

## 5. Whoever made it does not grade it

Quality is judged by a fresh reader: a subagent or a new session that gets only the brief and the
finished piece, not your reasoning and not which option you prefer. Ask it to list what is wrong
before giving any score. If your agent cannot open a fresh context, write "not judged independently" in
the file. How to run it for visual work: [critique.md](critique.md).

## 6. Save

Write your file, then run:

```bash
python3 $BS/package.py save <package> <artifact> --date YYYY-MM-DD
```

It checks that the file exists and that what it depends on came first, and turns on the flag in
`brand.yaml`. If you truly must go out of order, `--skip "why"` leaves the reason in `decisions.md`.
`package.py status <package>` says what is done, what is next and which gates are open.

The four gates (`brief`, `concept`, `identity`, `delivery`) are recorded with `package.py decide`: who,
when, what and why. "They liked it" without a name is not a decision.

## 7. Show the thing

Open with the result or the choice to make, then the reason. Show images as images. Long files stay in
the package; the person gets the path and what is needed from them.
