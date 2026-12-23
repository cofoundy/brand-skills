# ADR 0002 — The whole agency process is public

**Status:** accepted · **Date:** 2026-12-23 · **Replaces:** the "logo design automation, branded asset rendering" part
of ADR 0001, decision 1

## Context

ADR 0001 kept visual creation and delivery in a private layer. In practice the public suite stopped at a text brief: it
could describe a logo but not check one, promise a brand book but not draw it. A comparison with how professional studios
work found 93 gaps ([agency-coverage.md](../agency-coverage.md)); more than half were in that private part, or were
nowhere.

## Decision

1. Everything an agency does to create, deliver and look after a brand lives here, including logo construction, visual
   system, applications, drawn manual and delivery.
2. The other half of ADR 0001 stands: **nothing here needs a private key or private infrastructure.** Tools use the Python standard
   library; the few that need a free local program say which one and leave the rest done.
3. Tools check and generate; they don't claim taste. What requires a person (interviews, signatures, photographs, printed
   proofs, filing a trademark) is prepared and said to be so.
4. Shared scripts and references live in `skills/brand/`, not at the root of the repo: `npx skills` copies only the
   folders inside `skills/`, and links to the root broke on install.

## Consequences

- Buying domains, filing trademarks and hosting remain out.
- An order between artifacts now exists and is enforced by `package.py`; adding a skill means adding its artifact, its place in
  the router and its evals, or CI fails.
- More surface to maintain: each script has tests on a fictional brand (`skills/brand/examples/quilla`).
