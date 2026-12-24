<p align="center">
  <img src="./assets/logo.png" alt="brand skills" width="460" />
</p>

# Brand Skills — Branding, Naming & Brand Identity for AI Agents

**The open brand-genesis engine: from research to final files, without leaving your AI agent.** Strategy, name,
logo, visual system, mockups, brand book, launch. 26 open-source [Agent Skills](https://agentskills.io) for founders, indie hackers, and
agencies building AI-native — in Claude Code, Cursor, Windsurf, and 70+ agents.

<sub>Built by <a href="https://cofoundy.dev/?utm_source=github&utm_medium=readme&utm_campaign=brand-skills">Cofoundy</a>, the agency that open-sources its own tools.</sub>

```bash
npx skills add cofoundy/brand-skills
```

[![License: MIT](https://img.shields.io/badge/license-MIT-black.svg)](./LICENSE)
[![Agent Skills](https://img.shields.io/badge/agent%20skills-26-black.svg)](#skills)
[![Stars](https://badgen.net/github/stars/cofoundy/brand-skills?color=black)](https://github.com/cofoundy/brand-skills/stargazers)
[![Install](https://img.shields.io/badge/npx%20skills%20add-cofoundy%2Fbrand--skills-black.svg?logo=npm&logoColor=white)](https://github.com/cofoundy/brand-skills)
<!-- Re-add once skills.sh indexes the repo (post-install telemetry):
[![skills.sh](https://skills.sh/b/cofoundy/brand-skills)](https://skills.sh/cofoundy/brand-skills) -->


---

<p align="center">
  <img src="./assets/example-quilla.jpg" alt="Simulated photographs of a fictional kayak school: its symbol on a kayak, its sign painted on a boathouse and its dry bag" width="860" />
</p>
<p align="center"><sub>Quilla, a fictional kayak school. These are AI-generated simulations, not real products: made by <code>mockups.py</code> from <a href="./skills/brand/examples/quilla/identity/design.json">one <code>design.json</code></a>, one SVG and <a href="./skills/brand/examples/quilla/identity/direction.json">an art direction</a>, and compared with the original logo one by one.</sub></p>

## What you get

Describe your product in a sentence. Your agent runs the skills and hands back a complete, coherent brand:

- **A name that isn't AI slop** — metaphor-driven, prior-art + domain checked, not a thesaurus mashup.
- **A strategy that decides things** — research with sources, a positioning map that gets rejected when its axes say
  nothing, a central idea, and a one-page brief you approve before anything is drawn.
- **Directions you can compare** — two or three whole brands on the *same* pieces, criticised by a fresh judge first.
- **Files that work** — logo in SVG, PDF, EPS and PNG with the list of colours it may sit on, palette checked for contrast
  and colour blindness, design tokens, pattern, icons, logo animation, slides, letterhead, print PDFs with bleed.
- **A drawn brand book** — clear space, misuse and applications drawn with *your* logo.
- **A client-ready package** — versioned, licensed, and without your internal notes in it.
- **Saved, not lost** — every brand is a reusable `brand.yaml` package, not a chat you'll never find again.

**What it won't fake.** Talking to customers, signing a rights assignment, filing a trademark, choosing a Pantone from a
real swatch and taking photographs need a person: the skills prepare each one and tell you. And the tools check that a logo
is well *built*; they don't have taste. All 93 things we compared against professional studios, and how each one is covered:
[docs/agency-coverage.md](./docs/agency-coverage.md).

## Why it's different

Most "AI branding" hands you a logo with a tagline glued on. **A logo isn't a brand.** Brand Skills
finds the *story* first, then carries it through every decision — so naming, voice, and messaging
line up instead of fighting each other.

Built and dogfooded by [Cofoundy](https://cofoundy.dev) on our own products. MIT-licensed — the whole
pipeline is yours to read, fork, and ship.

## Install

### A — `npx skills` (recommended; works in 70+ agents)

Cross-agent install via the [open Agent Skills CLI](https://github.com/vercel-labs/skills) — Claude
Code, Cursor, Codex, OpenCode, and more:

```bash
npx skills add cofoundy/brand-skills           # all skills
npx skills add cofoundy/brand-skills -s naming # one skill
npx skills add cofoundy/brand-skills -g        # install globally (user dir) instead of per-project
```

Installs to your agent's skills dir (e.g. `.claude/skills/…`, `.cursor/…`). Try one without
installing: `npx skills use cofoundy/brand-skills -s naming | claude`.

**Light on context.** In Claude Code the agent only sees one skill, `brand` (~50 tokens per
session); it routes to the other 25 when brand work comes up. They stay callable directly as
`/naming`, `/brand-voice`, etc. A single skill installed with `-s` is reachable only that way, so
install all of them if you want the agent to pick the right one on its own.

### B — Claude Code plugin

```bash
/plugin marketplace add cofoundy/brand-skills
/plugin install brand-skills@brand-skills
```

### C — Local (before/without a remote)

```bash
npx skills add ./path/to/brand-skills          # or:
/plugin marketplace add /abs/path/to/brand-skills
```

**Troubleshooting:** if skills don't trigger after install, reload your agent (Claude Code:
`/reload-plugins` or restart). Each skill is self-contained markdown — `cat .claude/skills/naming/SKILL.md`
to confirm it landed.

**Requirements.** The skills need nothing. The drawing tools use Python 3.9+ with no packages; some outputs ask for one free
program and tell you which: PNG, which a client delivery requires (`rsvg-convert`, `resvg`, Inkscape or `pip install resvg-py`), PDF pages and captures (Chrome, Chromium, Edge or Brave),
video (`ffmpeg`), CMYK of printed pieces (Ghostscript), Office templates (`uv` or `pip`).

## The pipeline

```
 0 Agree        brand-project (client work)
 1 Understand   brand-init → brand-context → brand-research · target-audience · competitor-branding
 2 Decide       brand-positioning → brand-strategy → brand-architecture           ◆ brief approved
 3 Name, words  naming → brand-legal → brand-voice → brand-messaging · brand-story
 4 Direction    brand-concepts                                                    ◆ concept chosen
 5 Design       brand-logo → brand-identity → brand-applications                  ◆ identity approved
 6 Hand over    brand-guidelines → brand-legal → brand-delivery                   ◆ delivery approved
 7 Live         brand-launch → brand-measurement
```

Saving out of order is refused: no name before the brief, no logo before the concept, unless you write down why. Need only one thing? Ask
for it; a favicon doesn't go through seven stages.

## Skills

| Skill | What it does |
|-------|--------------|
| **brand** | The entry point. The only skill your agent sees; it routes each request, and holds the shared tools. |
| **brand-init** | Scaffolds a structured brand **package** (`brand.yaml` + folder) and registers it in a portfolio. |
| **brand-project** | Client work: scope, workshop, who decides, rounds, presenting the why, "I don't like it". |
| **brand-context** | The brand DNA in short answers, read by every other skill. |
| **brand-research** | Interviews, surveys, reviews, trends, baseline and touchpoint inventory, with sources. |
| **target-audience** | Who it is for, personas from evidence, their literal language. |
| **competitor-branding** | How rivals present themselves today, with dated captures → gaps. |
| **brand-positioning** | Category, a drawn and tested map, territory, statement. |
| **brand-strategy** | Central idea, one-word values, archetype, customer experience, creative brief. |
| **brand-architecture** | Standalone vs sub-brand vs branded house vs house of brands. |
| **naming** | Metaphor-driven naming. 30–50 candidates → filtered → availability checked → finalists. Also validates an existing name in several countries. |
| **brand-legal** | Trademark file, similar logos, assignment of rights, licences. Prepares; doesn't replace a lawyer. |
| **brand-voice** | Tone, voice qualities, vocabulary, writing rules. |
| **brand-messaging** | Message hierarchy, value prop, taglines. |
| **brand-story** | Origin and founder story (long / short / one line). |
| **brand-concepts** | From words to moodboards to whole comparable directions; critique, test, choice. |
| **brand-logo** | Type of logo, vector construction, checks, versions and the full kit. |
| **brand-identity** | Colour, type, grid, pattern, icons, photo, texture, motion, sound, charts. |
| **brand-applications** | Photographed mockups with a logo fidelity review, 24 base scenes, print files with bleed, editable slides and letters. |
| **brand-guidelines** | The brand book, drawn from the real files. |
| **brand-delivery** | Final package: built, checked, versioned. |
| **brand-launch** | Reveal, switch-over, training, approvals, co-branding. |
| **brand-measurement** | Few indicators, baseline, honest reading, three-month review. |
| **brand-audit** | Brand health across 6 dimensions, scored by a fresh judge. |
| **rebranding** | Audit → reposition → relaunch an existing brand. |
| **brand-mod** | Your brand inside Claude Code: a branded spinner for the terminal and desktop app, previewed in HTML before it ships. Claude Code only. |

> **Scope:** creating a brand, delivering it and looking after it. Not campaigns, ads or growth: a brand should exist before
> it's marketed.

## Your brand inside Claude Code

<p align="center">
  <img src="./skills/brand-mod/examples/cofoundy/mod/cofoundy-spinner/media/terminal.gif" alt="A branded Claude Code spinner in the terminal" width="760" />
</p>
<p align="center">
  <img src="./skills/brand-mod/examples/cofoundy/mod/cofoundy-spinner/media/desktop-light.gif" alt="The same brand in the Claude desktop app, light theme" width="49%" />
  <img src="./skills/brand-mod/examples/cofoundy/mod/cofoundy-spinner/media/desktop-dark.gif" alt="The same brand in the Claude desktop app, dark theme" width="49%" />
</p>

**`brand-mod`** turns a finished brand into a Claude Code mod: while Claude works, the terminal and
the desktop app show your colors, your words and your logo. It previews everything in HTML first,
so nothing ships until you approve it. Great for screen recordings and demos.
[See the skill →](./skills/brand-mod/)

## Brand packages & registry (the persistence layer)

Unlike chat-only brand tools, Brand Skills writes a **brand package** — a versioned, queryable folder:

```
brand/
  brand.yaml          # manifest: name, one-liner, status, archetype, which artifacts exist
  context.md  positioning.md  strategy.md  brief.md  naming.md  voice.md  …
  decisions.md        # who approved what, when and why
  research/           # evidence.json: every claim with its source and date, or marked as an assumption
  concepts/  logo/  identity/  applications/  delivery/v1.0/
```

Managing several brands? A `brands/registry.yaml` indexes them so any agent can answer "what brands
do we have / where / what's the one-liner" in one query. The registry is a **SSOT file, not agent
memory** — git-tracked and shareable. Full spec: [`brand-package-spec.md`](./skills/brand/references/brand-package-spec.md).

## Spanish / LATAM localization

First-class **Spanish / LATAM** support: a [guide for naming in Spanish](./skills/naming/languages/es.md), cultural-connotation
screening across major markets, a brand book that draws itself in Spanish, and regional conventions. See
[`localization-es-latam.md`](./skills/brand/references/localization-es-latam.md).

## Credits

Built on two excellent MIT-licensed projects, absorbed and extended here (see [`NOTICE`](./NOTICE)):

- Naming engine adapted from [**glacierphonk/naming**](https://github.com/glacierphonk/naming).
- Brand-genesis skills adapted from [**arnabbagxd/Brand-building-skills**](https://github.com/arnabbagxd/Brand-building-skills).

## License

[MIT](./LICENSE) © Cofoundy SAC. Upstream copyrights preserved in [`NOTICE`](./NOTICE).

---

<sub>Keywords: brand skills · branding · brand strategy · brand naming · brand identity · brand
voice · brand positioning · brand guidelines · rebranding · agent skills · Claude Code · AI
branding · brand book generator.</sub>
