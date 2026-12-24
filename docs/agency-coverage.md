# What an agency does, and where it lives here

The 93 gaps found on 2026-12-23 when comparing Brand Skills with the process of professional branding studios, and
where each one is covered now. **auto**: a tool does it or stops you. **guided**: the agent does it following a method; the
quality depends on judgement. **person**: everything is prepared, but someone has to talk, sign, photograph,
pay or approve.


## A. Defects in what already existed

| # | Point | How | Where | Note |
|---|---|---|---|---|
| 1 | Name and identity came before strategy | auto | [brand](../skills/brand/SKILL.md), [brand/scripts/package.py](../skills/brand/scripts/package.py) | Stage order in the router; `save` refuses an artifact whose prerequisites are missing |
| 2 | Few skills said to save their result | auto | [brand/references/contract.md](../skills/brand/references/contract.md), [brand/scripts/package.py](../skills/brand/scripts/package.py) | Every skill declares **Writes**; tests check it against `ARTIFACTS` |
| 3 | Audience and competitors had no file | auto | [brand/references/brand-package-spec.md](../skills/brand/references/brand-package-spec.md) | `audience.md`, `competitors.md` |
| 4 | Links to skills that did not exist | auto | [tests/test_repo.py](../tests/test_repo.py) | CI fails on a reference to a missing skill or file |
| 5 | Strategy assumed India | auto | [brand-strategy](../skills/brand-strategy/SKILL.md) | Removed; country and currency come from the brand |
| 6 | Spanish guide not loaded; naming had none | auto | [naming/languages/es.md](../skills/naming/languages/es.md), [brand/references/localization-es-latam.md](../skills/brand/references/localization-es-latam.md) | Loaded by the contract when the brand is in Spanish |
| 7 | Archetype promised, not done | guided | [brand-strategy/references/archetypes.md](../skills/brand-strategy/references/archetypes.md) |  |
| 8 | Guesses not marked | guided | [brand/references/contract.md](../skills/brand/references/contract.md), [brand/scripts/package.py](../skills/brand/scripts/package.py) | `package.py evidence` catches quotes, percentages and ids with no source; other claims depend on the agent |
| 9 | Topics repeated across skills | guided | [brand/references/contract.md](../skills/brand/references/contract.md) | One owner per topic |
| 10 | Only naming worked with nobody to ask | guided | [brand/references/contract.md](../skills/brand/references/contract.md) | Assumptions marked; gates recorded as `assumed` |
| 11 | Work graded by its author | guided | [brand/references/critique.md](../skills/brand/references/critique.md), [brand-audit](../skills/brand-audit/SKILL.md) | Fresh judge; "not judged independently" when there is none |
| 12 | Three of 17 skills had evals | auto | [tests/test_repo.py](../tests/test_repo.py) | All have them, and CI requires it |
| 13 | Could not draw the positioning map | auto | [brand/scripts/positioning_map.py](../skills/brand/scripts/positioning_map.py) |  |

## B. Research

| # | Point | How | Where | Note |
|---|---|---|---|---|
| 14 | Business data | guided | [brand-research](../skills/brand-research/SKILL.md) | Needs access to the owner's numbers |
| 15 | Owner and team interviews | person | [brand-research/references/interviews.md](../skills/brand-research/references/interviews.md), [brand-project/references/workshop.md](../skills/brand-project/references/workshop.md) | Guides ready; a person has the conversation |
| 16 | Customers and people who did not buy | person | [brand-research/references/interviews.md](../skills/brand-research/references/interviews.md), [brand-research/references/surveys.md](../skills/brand-research/references/surveys.md) | Same |
| 17 | Baseline perception and recall | person | [brand-research/references/surveys.md](../skills/brand-research/references/surveys.md), [brand/scripts/survey.py](../skills/brand/scripts/survey.py) | Reading the answers is automatic |
| 18 | Real language from reviews | guided | [brand-research](../skills/brand-research/SKILL.md) | Literal phrase, URL and date |
| 19 | Category and culture trends | guided | [brand-research](../skills/brand-research/SKILL.md) |  |
| 20 | Competitor captures with URL and date | auto | [brand/scripts/capture.py](../skills/brand/scripts/capture.py) | Sites that block automated browsers are captured by hand |
| 21 | Rivals of the client's size apart from aspirational | guided | [competitor-branding](../skills/competitor-branding/SKILL.md) |  |
| 22 | Rule for changing an axis | auto | [brand/scripts/positioning_map.py](../skills/brand/scripts/positioning_map.py), [brand-positioning](../skills/brand-positioning/SKILL.md) | Exit 1 when the axis does not separate |
| 23 | Touchpoint inventory | guided | [brand-research](../skills/brand-research/SKILL.md) |  |

## C. Strategy

| # | Point | How | Where | Note |
|---|---|---|---|---|
| 24 | Central idea | guided | [brand-strategy](../skills/brand-strategy/SKILL.md) |  |
| 25 | Unspoken truth | guided | [brand-strategy](../skills/brand-strategy/SKILL.md), [brand-research/references/interviews.md](../skills/brand-research/references/interviews.md) |  |
| 26 | Written design challenges | guided | [brand-strategy](../skills/brand-strategy/SKILL.md) | Section 7 of the brief |
| 27 | Customer journey with friction | guided | [brand-strategy](../skills/brand-strategy/SKILL.md) |  |
| 28 | Behaviour and service principles | guided | [brand-strategy](../skills/brand-strategy/SKILL.md) |  |
| 29 | One-word values | guided | [brand-strategy](../skills/brand-strategy/SKILL.md) | With behaviour and cost |
| 30 | Employer brand | guided | [brand-strategy](../skills/brand-strategy/SKILL.md) |  |
| 31 | Creative brief approved before design | auto | [brand-strategy](../skills/brand-strategy/SKILL.md), [brand/scripts/package.py](../skills/brand/scripts/package.py) | Brief gate |

## D. Visual creation

| # | Point | How | Where | Note |
|---|---|---|---|---|
| 32 | From words to images | guided | [brand-concepts](../skills/brand-concepts/SKILL.md) |  |
| 33 | Moodboards before colour | auto | [brand/scripts/moodboard.py](../skills/brand/scripts/moodboard.py) | Audits variety, source and reason |
| 34 | Several directions, best of each | guided | [brand-concepts](../skills/brand-concepts/SKILL.md) |  |
| 35 | Whole comparable concepts | auto | [brand/scripts/mockups.py](../skills/brand/scripts/mockups.py) | Same place, light and framing for all. The photographs need an image generator or a camera |
| 36 | Criteria for the type of logo | guided | [brand-logo](../skills/brand-logo/SKILL.md) |  |
| 37 | Drawn logo | guided | [brand-logo](../skills/brand-logo/SKILL.md), [brand/scripts/wordmark.py](../skills/brand/scripts/wordmark.py) | Tools check construction; taste needs a designer when two rounds end in "none" |
| 38 | Versions with a job each | auto | [brand/scripts/logo.py](../skills/brand/scripts/logo.py) | Each layout in its own file; the small version too, if it was drawn |
| 39 | Construction by type | guided | [brand-logo/references/construction.md](../skills/brand-logo/references/construction.md) |  |
| 40 | Measured palette | auto | [brand/scripts/palette.py](../skills/brand/scripts/palette.py) | Contrast, colour blindness, dark mode |
| 41 | Colour against local culture | guided | [brand/references/color-and-culture.md](../skills/brand/references/color-and-culture.md) |  |
| 42 | Colours that are really different | auto | [brand/scripts/palette.py](../skills/brand/scripts/palette.py) |  |
| 43 | Type tested with real text | guided | [brand-identity](../skills/brand-identity/SKILL.md), [brand-concepts](../skills/brand-concepts/SKILL.md) |  |
| 44 | Type without stereotype | guided | [brand/references/color-and-culture.md](../skills/brand/references/color-and-culture.md) |  |
| 45 | Grid and composition | guided | [brand-identity](../skills/brand-identity/SKILL.md), [brand/scripts/manual.py](../skills/brand/scripts/manual.py) |  |
| 46 | Pattern from the logo | auto | [brand/scripts/pattern.py](../skills/brand/scripts/pattern.py) |  |
| 47 | Icons with the logo's stroke | guided | [brand-identity](../skills/brand-identity/SKILL.md), [brand/scripts/pattern.py](../skills/brand/scripts/pattern.py) | Consistency is measured |
| 48 | Photo or illustration, decided | guided | [brand-identity](../skills/brand-identity/SKILL.md) |  |
| 49 | Textures and materials | guided | [brand-identity](../skills/brand-identity/SKILL.md) |  |
| 50 | Photo direction with shot list | person | [brand-identity](../skills/brand-identity/SKILL.md) | List ready; someone takes the photos |
| 51 | Motion | auto | [brand/scripts/motion.py](../skills/brand/scripts/motion.py) |  |
| 52 | Sound | auto | [brand/scripts/sound.py](../skills/brand/scripts/sound.py) | Sketch; radio and film deserve a composer |
| 53 | Chart style | auto | [brand/scripts/palette.py](../skills/brand/scripts/palette.py) |  |
| 54 | Independent critique | guided | [brand/references/critique.md](../skills/brand/references/critique.md) |  |
| 55 | Test with people | person | [brand/references/critique.md](../skills/brand/references/critique.md), [brand/scripts/survey.py](../skills/brand/scripts/survey.py) | Script ready; people answer |

## E. Applications

| # | Point | How | Where | Note |
|---|---|---|---|---|
| 56 | Web and app | guided | [brand-applications](../skills/brand-applications/SKILL.md), [brand/scripts/scenes.py](../skills/brand/scripts/scenes.py) | Direction, tokens and screens; building the site is another project |
| 57 | Social and circle-safe avatar | auto | [brand/scripts/scenes.py](../skills/brand/scripts/scenes.py), [brand/scripts/logo.py](../skills/brand/scripts/logo.py) |  |
| 58 | Stationery, mail, signature | auto | [brand/scripts/scenes.py](../skills/brand/scripts/scenes.py), [brand/scripts/office.py](../skills/brand/scripts/office.py) | Letter in .docx, card and letterhead in PDF, signature in HTML with live text |
| 59 | Presentations | auto | [brand/scripts/office.py](../skills/brand/scripts/office.py) | Editable .pptx: cover, section, text, two columns, chart, closing |
| 60 | Ads, posters, billboards | auto | [brand/scripts/scenes.py](../skills/brand/scripts/scenes.py) |  |
| 61 | Packaging | guided | [brand-applications](../skills/brand-applications/SKILL.md), [brand/scripts/scenes.py](../skills/brand/scripts/scenes.py) | Final art needs the supplier's die line |
| 62 | Signage and spaces | guided | [brand-applications](../skills/brand-applications/SKILL.md), [brand/scripts/scenes.py](../skills/brand/scripts/scenes.py) |  |
| 63 | Vehicles, uniforms, merch, events | auto | [brand/scripts/scenes.py](../skills/brand/scripts/scenes.py) |  |
| 64 | Video | guided | [brand/scripts/motion.py](../skills/brand/scripts/motion.py), [brand/scripts/scenes.py](../skills/brand/scripts/scenes.py) | The tool makes the logo animation; lower third and subtitles follow the method |
| 65 | Mockups equal across options | auto | [brand/scripts/mockups.py](../skills/brand/scripts/mockups.py), [brand/scripts/scenes.py](../skills/brand/scripts/scenes.py) | Photographs with an optional OpenAI or Gemini key, or by pasting the prompts; somebody compares each logo with the original |
| 66 | Showcase apart from the manual | auto | [brand-applications](../skills/brand-applications/SKILL.md), [brand/scripts/mockups.py](../skills/brand/scripts/mockups.py) |  |

## F. Manual and delivery

| # | Point | How | Where | Note |
|---|---|---|---|---|
| 67 | Drawn manual | auto | [brand/scripts/manual.py](../skills/brand/scripts/manual.py) |  |
| 68 | Closed table of logo on colour | auto | [brand/scripts/logo.py](../skills/brand/scripts/logo.py) | Measured contrast, in `kit.json` |
| 69 | Final file package | auto | [brand/scripts/delivery.py](../skills/brand/scripts/delivery.py) |  |
| 70 | Print files and proofs | person | [brand/scripts/scenes.py](../skills/brand/scripts/scenes.py), [brand-applications](../skills/brand-applications/SKILL.md) | EPS, PDF, bleed and CMYK are automatic; Pantone is chosen from a physical swatch |
| 71 | Editable master | guided | [brand-logo](../skills/brand-logo/SKILL.md), [brand/scripts/delivery.py](../skills/brand/scripts/delivery.py) | `build` refuses without it |
| 72 | Tokens for code | auto | [brand/scripts/palette.py](../skills/brand/scripts/palette.py) | CSS, W3C JSON, Tailwind |
| 73 | Editable templates | auto | [brand/scripts/office.py](../skills/brand/scripts/office.py) |  |
| 74 | Client package apart from internal work | auto | [brand/scripts/delivery.py](../skills/brand/scripts/delivery.py) | Copies only what is on its list |
| 75 | Versioned asset library | auto | [brand/scripts/delivery.py](../skills/brand/scripts/delivery.py) | Manifest with hashes and changes |
| 76 | Final check | auto | [brand/scripts/delivery.py](../skills/brand/scripts/delivery.py), [brand-delivery](../skills/brand-delivery/SKILL.md) | Spelling needs hunspell or aspell |

## G. Legal

| # | Point | How | Where | Note |
|---|---|---|---|---|
| 77 | Trademark registration | person | [brand-legal](../skills/brand-legal/SKILL.md) | File prepared; the owner or a lawyer files and pays |
| 78 | Similar logo search | guided | [brand-legal](../skills/brand-legal/SKILL.md), [brand/scripts/logo.py](../skills/brand/scripts/logo.py) |  |
| 79 | Assignment of rights | person | [brand-legal/references/assignment.md](../skills/brand-legal/references/assignment.md) | Text ready; a lawyer reviews and the parties sign |
| 80 | Licences | auto | [brand-legal](../skills/brand-legal/SKILL.md), [brand/scripts/delivery.py](../skills/brand/scripts/delivery.py) | `build` refuses if a font or photo is missing |

## H. Working with the client

| # | Point | How | Where | Note |
|---|---|---|---|---|
| 81 | Scope, deliverables, calendar | guided | [brand-project](../skills/brand-project/SKILL.md) |  |
| 82 | Brand workshop | person | [brand-project/references/workshop.md](../skills/brand-project/references/workshop.md) |  |
| 83 | Decision points and who signs | auto | [brand/scripts/package.py](../skills/brand/scripts/package.py), [brand-project](../skills/brand-project/SKILL.md) |  |
| 84 | Presentation of the why | guided | [brand-project/references/conversations.md](../skills/brand-project/references/conversations.md) |  |
| 85 | "I don't like it" and "like X" | guided | [brand-project/references/conversations.md](../skills/brand-project/references/conversations.md) |  |
| 86 | Limited, recorded rounds | guided | [brand/scripts/package.py](../skills/brand/scripts/package.py), [brand-project](../skills/brand-project/SKILL.md) | `decide` counts rounds and warns past the agreed number |
| 87 | Delivery tied to balance | auto | [brand/scripts/delivery.py](../skills/brand/scripts/delivery.py), [brand-delivery](../skills/brand-delivery/SKILL.md) | Does not build without the delivery gate |

## I. Launch and life

| # | Point | How | Where | Note |
|---|---|---|---|---|
| 88 | Launch of a new brand | guided | [brand-launch](../skills/brand-launch/SKILL.md) |  |
| 89 | Team training | guided | [brand-launch](../skills/brand-launch/SKILL.md) |  |
| 90 | Approvals and exceptions | guided | [brand-launch](../skills/brand-launch/SKILL.md) |  |
| 91 | Use with other brands | guided | [brand-launch](../skills/brand-launch/SKILL.md), [brand/scripts/scenes.py](../skills/brand/scripts/scenes.py) | Rules in the skill; one scene shows them |
| 92 | Measurement | guided | [brand-measurement](../skills/brand-measurement/SKILL.md), [brand/scripts/survey.py](../skills/brand/scripts/survey.py) |  |
| 93 | Review at three months and yearly | auto | [brand-measurement](../skills/brand-measurement/SKILL.md), [brand/scripts/package.py](../skills/brand/scripts/package.py) | `status` claims an overdue review |
