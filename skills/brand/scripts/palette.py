#!/usr/bin/env python3
"""palette.py - turn chosen brand colours into a measured system. Standard library only.

  palette.py scales design.json -o palette.json     12-step light and dark scales (OKLCH)
  palette.py check  design.json [--competitors c.json]   contrast, colour vision, separation, print
  palette.py charts design.json                     proposes 6 chart colours that survive colour blindness
  palette.py tokens design.json --palette palette.json -o DIR   tokens.css, tokens.json (W3C), theme.css

`check` exits 1 when something fails. It measures; whether the colour is right for the brand and for
the culture it lands in is a judgement made in `brand-concepts`.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import bs_color as col
import bs_design
from bs_design import ROLES, load

LIGHT = [0.993, 0.980, 0.955, 0.925, 0.890, 0.845, 0.785, 0.715, None, None, 0.53, 0.30]
DARK = [0.170, 0.200, 0.240, 0.280, 0.320, 0.370, 0.430, 0.510, None, None, 0.82, 0.95]
CHROMA = [0.04, 0.10, 0.22, 0.34, 0.46, 0.58, 0.72, 0.86, 1.0, 1.0, 0.85, 0.45]
USE = [
    "app background", "subtle background", "component background", "component hover", "component active",
    "subtle border", "component border", "strong border, focus ring", "solid brand fill", "solid hover",
    "low-contrast text (4.5:1 on steps 1 and 3)", "high-contrast text",
]  # fmt: skip


def scale(seed: str, dark: bool) -> list[str]:
    L9, C9, h = col.oklch(seed)
    neutral = C9 < 0.03
    curve = list(DARK if dark else LIGHT)
    if neutral:
        curve[8], curve[9] = (0.60, 0.65) if dark else (0.60, 0.55)
        curve[10], curve[11] = (0.78, 0.96) if dark else (0.46, 0.22)
    else:
        curve[8], curve[9] = L9, L9 + (0.05 if dark else -0.05)
        curve[10] = max(curve[10], curve[9] + 0.04) if dark else min(curve[10], curve[9] - 0.04)
    chroma = [min(C9, 0.012)] * 12 if neutral else [C9 * f for f in CHROMA]
    out = [col.from_oklch(min(0.995, max(0.05, L)), c, h) for L, c in zip(curve, chroma)]
    if not neutral:
        out[8] = col.norm(seed)
    L = curve[10]
    while min(col.contrast(out[10], out[0]), col.contrast(out[10], out[2])) < 4.5 and 0.05 < L < 0.98:
        L += 0.01 if dark else -0.01
        out[10] = col.from_oklch(L, chroma[10], h)
    return out


def scales(d: dict) -> dict:
    seeds = {"neutral": d["colors"]["ink"], "primary": d["colors"]["primary"], "accent": d["colors"]["accent"]}
    # Status colours keep their conventional hue and borrow the primary's strength.
    _, C, _ = col.oklch(d["colors"]["primary"])
    C = max(0.11, min(0.17, C))
    seeds |= {n: col.from_oklch(L, C, h) for n, L, h in (("success", 0.58, 150), ("warning", 0.72, 75), ("danger", 0.57, 25))}
    out = {t: {n: scale(s, t == "dark") for n, s in seeds.items()} for t in ("light", "dark")}
    # A neutral with a drop of the brand hue ties greys to the palette.
    h = col.oklch(d["colors"]["primary"])[2]
    for t, curve in (("light", LIGHT), ("dark", DARK)):
        L = [*curve[:8], *((0.60, 0.65, 0.78, 0.96) if t == "dark" else (0.60, 0.55, 0.46, 0.22))]
        out[t]["neutral"] = [col.from_oklch(v, 0.010, h) for v in L]
    return {"method": "OKLCH, 12 steps, one lightness curve", "use": USE, **out}


def check(d: dict, competitors: dict | None = None) -> tuple[list[str], list[str], list[dict]]:
    fails, warns, rows = [], [], []
    for mode in ("colors", "dark"):
        c = d.get(mode)
        if not c:
            warns.append("no dark colours declared")
            continue
        label = "light" if mode == "colors" else "dark"
        button = col.best_text(c["primary"], c["background"], c["ink"])
        pairs = [
            ("body text", c["ink"], c["background"], 4.5),
            ("text on surface", c["ink"], c["surface"], 4.5),
            ("button text", button, c["primary"], 4.5),
            ("primary as a shape", c["primary"], c["background"], 3.0),
        ]
        for name, fg, bg, need in pairs:
            r = col.contrast(fg, bg)
            rows.append({"mode": label, "pair": name, "fg": fg, "bg": bg, "ratio": round(r, 2), "min": need, "ok": r >= need})
            if r < need:
                fails.append(f"{label}: {name} {fg} on {bg} is {r:.2f}:1, needs {need}")
        r = col.contrast(c["accent"], c["background"])
        if r < 3:
            warns.append(f"{label}: accent {c['accent']} on background is {r:.2f}:1; decoration only, never text or an icon")
        names = [k for k in ("background", "ink", "primary", "accent")]
        for i, a in enumerate(names):
            for b in names[i + 1 :]:
                if c[a] == c[b]:
                    warns.append(f"{label}: {a} and {b} are the same colour")
                elif col.distance(c[a], c[b]) < 0.10:
                    fails.append(f"{label}: {a} {c[a]} and {b} {c[b]} read as the same colour; change one")
        for kind in col.CVD:
            if c["primary"] != c["accent"]:
                gap = col.distance(col.simulate(c["primary"], kind), col.simulate(c["accent"], kind))
                if gap < 0.08:
                    warns.append(f"{label}: primary and accent merge under {kind}; never tell them apart by colour alone")
    for k in ("primary", "accent", "ink"):
        h = d["colors"][k]
        shift = col.print_shift(h)
        if shift > 0.06:
            mix = "/".join(map(str, col.cmyk(h)))
            warns.append(f"print: {k} {h} cannot be matched in CMYK (closest {mix}); expect it duller or use a spot ink")
    h0, before = col.oklch(d["colors"]["primary"]), len(warns)
    for name, theirs in (competitors or {}).items():
        for x in theirs:
            _, C, h = col.oklch(x)
            gap = min(abs(h - h0[2]), 360 - abs(h - h0[2]))
            if C > 0.05 and h0[1] > 0.05 and gap < 15:
                warns.append(f"competitor {name} owns a hue {gap:.0f} degrees away ({x})")
    if competitors is not None:
        # Say it was read: silence looks the same as a file nobody opened.
        n = sum(map(len, competitors.values()))
        if not n:
            fails.append("the competitors file has no colours: nothing was compared")
        elif h0[1] <= 0.05:
            warns.append(f"competitors: {n} colours read, but the primary is a neutral, so there is no hue to compare")
        elif len(warns) == before:
            warns.append(f"competitors: {n} colours of {len(competitors)} rivals compared; none within 15 degrees of the primary")
    return fails, warns, rows


def charts(d: dict) -> list[str]:
    """Greedy pick: start at the primary, then add the hue farthest from the rest for every kind of vision."""
    bg = d["colors"]["background"]
    pool = [col.from_oklch(L, C, h) for h in range(0, 360, 12) for L in (0.46, 0.58, 0.70) for C in (0.10, 0.15)]
    pool = [p for p in pool if col.contrast(p, bg) >= 3]
    views = [lambda x: x, *(lambda x, k=k: col.simulate(x, k) for k in col.CVD)]
    first = d["colors"]["primary"]
    picked = [first if col.contrast(first, bg) >= 3 else pool[0]]
    while len(picked) < 6:
        picked.append(max(pool, key=lambda p: min(col.distance(v(p), v(q)) for v in views for q in picked)))
    return picked


def css(d: dict, pal: dict) -> str:
    def block(theme: str, c: dict) -> str:
        out = [f"  --brand-{k}: {c[k]};" for k in ROLES]
        out.append(f"  --brand-on-primary: {col.best_text(c['primary'], c['background'], c['ink'])};")
        out += [f"  --{n}-{i}: {h};" for n, arr in pal[theme].items() for i, h in enumerate(arr, 1)]
        return "\n".join(out)

    f = d["fonts"]
    fam = "\n".join(f"  --font-{r}: '{f[r]['family']}', {f[r]['fallback']};" for r in ("heading", "body"))
    dark = d.get("dark") or d["colors"]
    return (
        f":root {{\n{block('light', d['colors'])}\n{fam}\n  --radius: {d['radius']}px;\n}}\n"
        f'[data-theme="dark"] {{\n{block("dark", dark)}\n}}\n'
        f'@media (prefers-color-scheme: dark) {{\n  :root:not([data-theme="light"]) {{\n{block("dark", dark)}\n  }}\n}}\n'
    )


def w3c(d: dict, pal: dict) -> dict:
    color = {t: {n: {str(i): {"$type": "color", "$value": h, "$description": USE[i - 1]} for i, h in enumerate(a, 1)}
                 for n, a in pal[t].items()} for t in ("light", "dark")}  # fmt: skip
    for t, m in (("light", "colors"), ("dark", "dark")):
        color[t]["brand"] = {k: {"$type": "color", "$value": v} for k, v in (d.get(m) or d["colors"]).items()}
    font = {r: {"$type": "fontFamily", "$value": [d["fonts"][r]["family"], d["fonts"][r]["fallback"]]} for r in ("heading", "body")}
    return {"color": color, "font": font, "radius": {"base": {"$type": "dimension", "$value": f"{d['radius']}px"}}}


def tailwind(pal: dict) -> str:
    rows = [f"  --color-{n}-{i}: var(--{n}-{i});" for n in pal["light"] for i in range(1, 13)]
    rows += [f"  --color-brand-{k}: var(--brand-{k});" for k in (*ROLES, "on-primary")]
    rows += ["  --font-heading: var(--font-heading);", "  --font-body: var(--font-body);"]
    return '/* Tailwind v4: @import "./tokens.css"; @import "./theme.css"; */\n@theme inline {\n' + "\n".join(rows) + "\n}\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["scales", "check", "charts", "tokens"])
    ap.add_argument("design")
    ap.add_argument("-o", "--out")
    ap.add_argument("--palette")
    ap.add_argument("--competitors", help='JSON: {"Rival": ["#0a5cff", "#101010"]}')
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    d = load(a.design)
    if a.cmd == "scales":
        text = json.dumps(scales(d), indent=2)
        if a.out:
            Path(a.out).parent.mkdir(parents=True, exist_ok=True)
            Path(a.out).write_text(text + "\n", encoding="utf-8")
            bs_design.stamp(d, a.out)
        else:
            print(text)
    elif a.cmd == "charts":
        print(json.dumps(charts(d)))
    elif a.cmd == "tokens":
        pal = json.loads(Path(a.palette).read_text(encoding="utf-8")) if a.palette else scales(d)
        out = Path(a.out or ".")
        out.mkdir(parents=True, exist_ok=True)
        (out / "tokens.css").write_text(css(d, pal), encoding="utf-8")
        (out / "tokens.json").write_text(json.dumps(w3c(d, pal), indent=2) + "\n", encoding="utf-8")
        (out / "theme.css").write_text(tailwind(pal), encoding="utf-8")
        bs_design.stamp(d, *(out / n for n in ("tokens.css", "tokens.json", "theme.css")))
        print(f"tokens.css, tokens.json, theme.css -> {out}")
    else:
        rivals = json.loads(Path(a.competitors).read_text(encoding="utf-8")) if a.competitors else None
        fails, warns, rows = check(d, rivals)
        if a.json:
            print(json.dumps({"fails": fails, "warnings": warns, "pairs": rows}, indent=2))
        else:
            for r in rows:
                print(f"{'ok  ' if r['ok'] else 'FAIL'} {r['ratio']:5.2f}:1 (min {r['min']})  {r['mode']:5} {r['pair']}")
            print("\n".join([f"FAIL {x}" for x in fails] + [f"note {x}" for x in warns]))
        return 1 if fails else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
