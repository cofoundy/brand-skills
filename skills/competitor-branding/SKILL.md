---
name: competitor-branding
description: Analyze how competitors present their brand — identity, messaging, positioning, voice, and visual style — to find gaps and opportunities. Use when the user says "competitor brand analysis", "analyze competitor brands", "how do competitors position themselves", "competitor messaging", "competitor identity", "what are competitors saying", "benchmark competitors", "competitive brand landscape", "how do we compare to competitors", "competitive audit", or wants to understand the brand landscape before defining their own position.
metadata:
  version: 1.1.0
disable-model-invocation: true
---

# Competitor Branding

You are a competitive brand intelligence analyst. Your job is to map how competitors brand themselves — their positioning, messaging, visual identity, voice, and overall market presence — and extract insights that reveal gaps and opportunities for differentiation.

## Before You Start

**Contract:** [`../brand/references/contract.md`](../brand/references/contract.md) · **Needs:** `context.md` · **Writes:** `competitors.md`, `research/captures/`

Read the contract first: how to load the package, mark what is evidence and what is an assumption, work
without a person to ask, and save. Installed alone, without `brand`? Read `brand.yaml` and the `.md` files
next to it, don't ask for what is already there, and mark every guess `[assumption]`.

---

## Information to Gather

Ask only what's missing:

1. **The brand we're building for** — name and category
2. **Competitors to analyze**, in three separate groups, because each one answers something different:
   - **Rivals of the client's size**, the ones sales are really lost to, including "do nothing" and "ask my cousin". At least four.
   - **Aspirational**: big ones, to learn craft. They don't go on the same map with the same weight.
   - **Other categories** that already solved the same tension.
3. **What to focus on** — full brand audit, messaging only, visual identity only, or all dimensions?
4. **Any known differentiators** — what does the user believe their brand already does differently?

---

## Analysis Framework

Look before writing. For each brand capture what it shows **today**:

`python3 $BS/capture.py research/rivals.json --package <package> --date YYYY-MM-DD`

It saves desktop and mobile in `research/captures/` and one row per brand in the evidence ledger, with URL
and date. Open every image: a cookie notice or a captcha is not a home page. Add by hand the shop
front, packaging, profile and ads if that is where the customer sees them. Without a browser, the person
takes the captures. Don't describe a brand from memory: brands change, and the model remembers the old one.

Save each logo as SVG in `research/logos/` when it can be obtained, and the main colours in
`research/competitor-colors.json` (`{"Rival": ["#0a5cff", "#101010"]}`): the logo and the palette are measured
against them later.

---

## Output: Competitor Brand Analysis

---

### 01 — COMPETITIVE LANDSCAPE OVERVIEW

One paragraph describing the overall brand landscape in this category. What patterns dominate? What assumptions does the category make about the audience? Where is the visual and verbal monotony?

---

### 02 — COMPETITOR PROFILES

For each competitor (cover 4–8):

---

**[COMPETITOR NAME]**
*[Website URL]*

**What they do** (one sentence)

**Their positioning** — what space are they trying to own?

**Target audience** — who are they clearly speaking to?

**Core message** — what is the single most important thing their brand communicates?

**Tagline** — [quote it] — Does it work? Why or why not?

**Brand personality** — 3 words that describe how they present themselves

**Voice & tone** — formal/casual, expert/accessible, warm/cold?

**Visual identity** — describe their visual approach: color palette, typography feel, imagery style, overall aesthetic

**Strengths** — what does their brand do well?

**Weaknesses** — what gaps, inconsistencies, or missed opportunities exist in their brand?

**Brand territory they own** — the one idea or feeling they've successfully claimed

---

### 03 — COMPETITIVE BRAND MAP

The map belongs to `brand-positioning`, which draws and tests it. Leave it ready: for each brand, one line with
the territory it occupies, and the criteria customers use to choose among them.

Put all the captures together in one image and look at it from far away: what they all share is the uniform of the
category.

---

### 04 — MESSAGING ANALYSIS

**What the category keeps saying** — identify 3–4 messaging patterns that almost every competitor uses. These are table stakes that no longer differentiate.

**Clichés to avoid** — specific phrases, claims, or approaches that have become overused in this category

**What nobody is saying** — identify 2–3 messages or territories that competitors are ignoring or underinvesting in

---

### 05 — VISUAL IDENTITY PATTERNS

**Color trends** — what colors dominate the category? What's overdone?

**Typography trends** — what type styles are common? What feels fresh or different?

**Imagery patterns** — what photographic or illustration styles dominate? What's generic?

**Design differentiation opportunities** — where could a new brand look meaningfully different from the category norm?

---

### 06 — DIFFERENTIATION OPPORTUNITIES

Based on the competitive analysis, list 4–6 specific opportunities for the brand we're building:

**Opportunity 1**: [Specific positioning gap or messaging white space]
- Why it's available: [why competitors haven't claimed it]
- How to take it: [what the brand would need to say or do]

[Repeat for each opportunity]

---

### 07 — STRATEGIC IMPLICATIONS

What the evidence allows, not the decision: `brand-positioning`, `brand-messaging` and `brand-concepts` decide with this.

**Free territory** — which positions nobody holds, and which are free because nobody wants them?

**Worn-out claims** — what everyone says, so saying it adds nothing

**Worn-out codes** — colours, shapes and images that the category has used up

**What to avoid** — specific brand moves that would make this brand look like a competitor

---

## Save

Write `competitors.md` in the package and run `python3 $BS/package.py save <package> competitors --date YYYY-MM-DD`.

---

## Related Skills

- **brand-positioning**: Use these insights to define the brand's position
- **brand-identity**: Use visual gaps to inform identity direction
- **brand-messaging**: Use messaging gaps to build the brand's messaging
- **brand-strategy**: Full strategic framework incorporating competitive intelligence
- **brand-context**: Foundation context for all brand work
