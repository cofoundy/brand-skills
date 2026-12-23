---
name: brand
description: Use when the user wants to create, name, research, define, design, audit, launch or rebrand a brand — naming, strategy, creative brief, moodboards, logo, colors, visual identity, mockups, voice, messaging, brand book, trademark, client delivery, brand metrics, or a branded Claude Code spinner.
metadata:
  version: 2.0.0
---

# Brand

The single entry point to Brand Skills. The other 25 skills are hidden from the agent's skill list
(`disable-model-invocation: true`) so they cost no context until needed; this skill routes to them.

## How to run a brand skill

Read `../<skill>/SKILL.md` (a sibling of this skill's directory) and follow it as if it had been
invoked. In that file, `${CLAUDE_SKILL_DIR}` means its own directory and `$BS` means `scripts/` in **this** one.
When a skill hands off to another by name ("run `brand-context`"), load that one the same way — never
through the Skill tool. The user can still call any of them directly as `/<skill>`.

What they all share (loading the package, evidence, gates, who owns what, saving) is in
[references/contract.md](references/contract.md): read it once per session.

## The whole brand, in order

Research decides strategy, strategy decides design. A logo made before the brief gets drawn twice.
`python3 scripts/package.py status <package>` says what is done and what can be done now.

| Stage | Skills | Gate |
|---|---|---|
| 0. Agree | `brand-project` (only with a client) | |
| 1. Understand | `brand-init` → `brand-context` → `brand-research` · `target-audience` · `competitor-branding` | |
| 2. Decide | `brand-positioning` → `brand-strategy` (ends in the brief) → `brand-architecture` (only with more than one brand) | **brief** |
| 3. Name and words | `naming` → `brand-legal` (name) → `brand-voice` → `brand-messaging` · `brand-story` | |
| 4. Direction | `brand-concepts` | **concept** |
| 5. Design | `package.py adopt` → `brand-logo` → `brand-identity` → `brand-applications` | **identity** |
| 6. Hand over | `brand-guidelines` → `brand-legal` (logo, rights, licences) → `brand-delivery` | **delivery** |
| 7. Live | `brand-launch` → `brand-measurement` | |

Existing brand → `brand-audit` first; if the change is deep, `rebranding` and then stages 1 to 7.

**Size it.** A side project doesn't need seven stages: `brand-context`, `brand-positioning`, a one-page brief, `naming`,
one concept and the logo kit. Say what you skipped (`--skip "why"`) and which risk stays open. What is never skipped: knowing who
it is for, checking the name, and looking at the logo at 16 pixels.

**A single task** goes straight to its skill, with what there is; missing pieces are marked as assumptions, and don't
force the person through the whole process.

## Routing

| Need | Skill |
|------|-------|
| New brand, no `brand.yaml` yet | `brand-init` |
| Client project: scope, workshop, rounds, presenting, "I don't like it" | `brand-project` |
| Capture or update brand DNA | `brand-context` |
| Interviews, surveys, reviews, trends, touchpoint inventory | `brand-research` |
| Who it is for, personas, customer language | `target-audience` |
| How competitors brand themselves, with captures | `competitor-branding` |
| Competitive map and positioning statement | `brand-positioning` |
| Central idea, values, archetype, experience, creative brief | `brand-strategy` |
| Standalone vs sub-brand vs house of brands | `brand-architecture` |
| Name a product, brand, app or bot | `naming` |
| Check whether an existing name is free (trademark in one or several countries, domains, handles) | `naming` in `validar` mode |
| Trademark filing, logo similarity, rights, font and image licences | `brand-legal` |
| Tone, voice, vocabulary, writing rules | `brand-voice` |
| Taglines, value prop, key messages | `brand-messaging` |
| Origin and founder story | `brand-story` |
| Moodboards, visual directions, choosing between options | `brand-concepts` |
| Draw, check or export a logo; favicon, app icon, print files | `brand-logo` |
| Colour, type, pattern, icons, photography, motion, sound | `brand-identity` |
| Mockups, stationery, social, slides, packaging, signage, print | `brand-applications` |
| The brand book | `brand-guidelines` |
| Final files for the client, new version | `brand-delivery` |
| Launch, train the team, approvals, partner logos | `brand-launch` |
| Indicators, baseline, three-month review | `brand-measurement` |
| Brand health check | `brand-audit` |
| Reposition and relaunch an existing brand | `rebranding` |
| The brand inside Claude Code (spinner) | `brand-mod` |

## Tools

`scripts/` holds the shared tools, for this skill and its siblings. They need Python 3.9+ (3.10+ the two that use `uv`) and nothing else. Some outputs
ask for one more program, and say so instead of failing halfway: PNG, which a client delivery requires (`rsvg-convert`, `resvg`,
Inkscape or `pip install resvg-py`), PDF of pages and captures (Chromium browser), video (`ffmpeg`), CMYK of printed pieces (Ghostscript), Office templates and
wordmark (`uv` or `pip`). A complete fictional example: [examples/quilla/](examples/quilla/).
