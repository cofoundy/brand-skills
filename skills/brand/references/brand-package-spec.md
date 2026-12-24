# Brand Package & Registry Spec

This is the persistence layer. A brand is not ephemeral chat output — it is a **structured,
versioned, queryable package** on disk, indexed by a **registry**. Think `package.json` +
`node_modules`, for a brand.

Every skill reads the package *first* and writes its output *into* it, so a brand
accumulates coherently across sessions instead of being regenerated from scratch each time.

---

## 1. The brand package

A brand lives in one folder:

```
<brand>/                 # ./brand/ (in-situ) · brands/<slug>/ (portfolio) · <product>/brand/ (in a product repo)
  brand.yaml             # ← manifest: the queryable HEAD (name, one-liner, status, artifacts)
  context.md             # brand DNA: the short answers everything else expands
  decisions.md           # who approved what, when and why (gates and rounds)
  project.md             # scope, dates, who decides (client work)
  research.md  audience.md  competitors.md  positioning.md
  strategy.md  brief.md  architecture.md
  naming.md  voice.md  messaging.md  story.md
  concepts.md  logo.md  identity.md  applications.md  guidelines.md
  legal.md  rights.md  licenses.json  delivery.md  launch.md  measurement.md  audit.md  rebrand.md
  mod.json               # brand-mod config → mod/<slug>-spinner/
  research/              # evidence.json, captures/, interviews/, surveys/, map.json, map.svg
  concepts/<slug>/       # one design.json + logo.svg per direction, direction.json, mockups/ (photos and their review),
                         # board.html (internal check) and presentation.html (what the client sees)
  logo/                  # logo.svg (curves), master.* (live text), kit/ (generated)
  identity/              # design.json, made.json (what each generated file came from), manual.json, manual.html/pdf, palette.json, tokens/,
                         # pattern/, icons/, motion/, sound/, photos/, fonts/
  applications/          # mockups/, showcase.html, svg/, print/, templates/
  delivery/v1.0/         # what the client receives: generated, never edited by hand
  assets/                # material the client handed over
```

The list of artifacts, the order between them and their gates live in one place:
`ARTIFACTS` in [`../scripts/package.py`](../scripts/package.py).

Skills create only the files they produce; the package grows over time. `brand.yaml` is always present.

### `brand.yaml` schema

```yaml
schema_version: 1
slug: cofoundy                 # kebab-case id (unique in a registry)
name: Cofoundy                 # display name
one_liner: One sentence on what it is.   # the recall headline
tagline: ""                    # market-facing line (optional until messaging runs)
archetype: ""                  # primary brand archetype (optional until strategy runs)
status: draft                  # draft | active | archived
stage: ""                      # pre-launch | early | growth | established
industry: ""
languages: [en]                # e.g. [es, en] for LATAM brands
links:
  domain: ""
  repo: ""
created: 2026-06-16            # YYYY-MM-DD (pass in; scripts never read the clock)
updated: 2026-06-16
version: 1
artifacts:                     # which package files exist; `package.py save` turns them on
  context: false
  naming: false                # …one line per artifact, all false at the start
```

---

## 2. The registry (the portfolio brain)

When you manage more than one brand, a registry indexes them so any agent can answer
"what brands exist / where do they live / what's the one-liner" without opening each package.

`brands/registry.yaml`:

```yaml
schema_version: 1
brands:
  - slug: cofoundy
    name: Cofoundy
    one_liner: One sentence on what it is.
    path: brands/cofoundy        # relative to the registry file
    status: active
    created: 2026-06-16
```

**The registry is a SSOT file, NOT agent memory.** Locations + one-liners are *data*: they belong in
this file (git-tracked, shareable across machines and teammates), never in an LLM's per-machine
auto-memory. A file is more "brain" than memory: durable, queryable, diffable.

---

## 3. How skills use it

Loading, evidence, gates and saving are the same for every skill: [contract.md](contract.md).

---

## 4. Tooling

`skills/brand-init/scripts/brand.sh` is dependency-free (pure bash, no YAML lib):

```bash
brand.sh init  --name "Cofoundy" [--slug cofoundy] [--one-liner "…"] [--out DIR] [--date YYYY-MM-DD] [--lang es,en] [--register brands/registry.yaml]
brand.sh list  [--registry brands/registry.yaml]      # slug · name · one-liner · path · status
brand.sh set   --package DIR --key one_liner --value "…"   # update a brand.yaml scalar
```

`skills/brand/scripts/package.py` (Python standard library) keeps it honest:

```bash
package.py status   PKG [--date YYYY-MM-DD]
package.py save     PKG ARTIFACT --date YYYY-MM-DD [--skip "why"]
package.py decide   PKG GATE --by NAME --date YYYY-MM-DD --what "…" [--why "…"] [--status approved|changes|assumed]
package.py adopt    PKG concepts/SLUG
package.py evidence PKG
```

`init` scaffolds the package + `brand.yaml` + `assets/` and (optionally) upserts the registry.
Nothing written to disk takes its date from the system clock: pass `--date` (keeps runs reproducible). Only `status` looks at
today, to warn about an overdue review.
