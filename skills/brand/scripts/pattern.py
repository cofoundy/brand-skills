#!/usr/bin/env python3
"""pattern.py - brand pattern and icon set, both derived from the logo. Standard library only.

  pattern.py tile  design.json -o DIR [--layout grid|brick|turn|scatter] [--gap 0.6] [--on primary]
  pattern.py icons DIR [--design design.json]        does the icon set look drawn by one hand? exit 1 if not

`tile` writes pattern-tile.svg (repeats with no seam: the gap at the border is half the inner gap) and
pattern-preview.svg. It uses <g id="submark"> or <g id="symbol">.
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import bs_color as col
import bs_design
import bs_svg as svg
from logo import parts


def tile(shapes, layout: str, gap: float) -> tuple[list, float, float]:
    x0, y0, x1, y1 = svg.bbox(shapes)
    side = max(x1 - x0, y1 - y0)
    cell = side * (1 + gap)
    unit = svg.place(shapes, -(x1 - x0) / 2, -(y1 - y0) / 2)

    def put(cx, cy, turn=0, k=1.0):
        rot = {0: lambda p: p, 1: lambda p: (-p[1], p[0]), 2: lambda p: (-p[0], -p[1]), 3: lambda p: (p[1], -p[0])}[turn % 4]
        return [s.map(lambda p: (rot(p)[0] * k + cx, rot(p)[1] * k + cy)) for s in unit]

    h = cell / 2
    if layout == "brick":  # the half-dropped column wraps around the tile edge
        return put(h, h) + put(3 * h, 0) + put(3 * h, 2 * h), 2 * cell, cell
    if layout == "turn":
        return put(h, h) + put(3 * h, h, 1) + put(3 * h, 3 * h, 2) + put(h, 3 * h, 3), 2 * cell, 2 * cell
    if layout == "scatter":
        spots = [(h, h, 0, 1.0), (3 * h, h, 1, 0.55), (5 * h, h, 2, 0.8), (h, 3 * h, 3, 0.55), (3 * h, 3 * h, 0, 0.9),
                 (5 * h, 3 * h, 1, 0.55), (h, 5 * h, 2, 0.8), (3 * h, 5 * h, 3, 0.55), (5 * h, 5 * h, 0, 1.0)]  # fmt: skip
        return [s for a in spots for s in put(*a)], 3 * cell, 3 * cell
    return put(h, h), cell, cell


def quiet(d: dict, on: str) -> tuple[str, dict]:
    """One tone over its ground, close enough to stay behind text."""
    bg = d["colors"].get(on) or (d.get("dark") or d["colors"])["background"]
    L, C, h = col.oklch(bg)
    tone = col.from_oklch(L - 0.07 if L > 0.55 else L + 0.08, C, h)
    return bg, {v: tone for v in d["colors"].values()}


def as_pattern(shapes, w: float, h: float, bg: str, W: float, H: float, k: float, pid: str = "p") -> str:
    return (
        f'<defs><pattern id="{pid}" width="{w:g}" height="{h:g}" patternUnits="userSpaceOnUse" patternTransform="scale({k:g})">'
        f'{svg.paths(shapes)}</pattern></defs><rect width="{W:g}" height="{H:g}" fill="{bg}"/><rect width="{W:g}" height="{H:g}" fill="url(#{pid})"/>'
    )


def icons(folder: Path, d: dict | None) -> list[str]:
    fails, seen = [], {"viewBox": Counter(), "stroke-width": Counter(), "stroke-linecap": Counter(), "stroke-linejoin": Counter()}
    files = sorted(folder.glob("*.svg"))
    if not files:
        return [f"no SVG in {folder}"]
    allowed = set(d["colors"].values()) | set((d.get("dark") or {}).values()) if d else set()
    for f in files:
        root = ET.fromstring(f.read_text(encoding="utf-8"))
        seen["viewBox"][root.get("viewBox")] += 1
        for k in ("stroke-width", "stroke-linecap", "stroke-linejoin"):
            for v in {e.get(k) for e in root.iter() if e.get(k)} or {None}:
                seen[k][v] += 1
        text = f.read_text(encoding="utf-8")
        if re.search(r"<(text|image|filter|linearGradient|radialGradient)\b", text):
            fails.append(f"{f.name}: text, image, filter or gradient")
        extra = {col.norm(h) for h in re.findall(r"#[0-9a-fA-F]{6}\b", text)} - allowed
        if d and extra:
            fails.append(f"{f.name}: colours outside the palette {sorted(extra)}; use currentColor")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*\.svg", f.name):
            fails.append(f"{f.name}: name icons by what they mean, in lower-case-with-dashes")
    for k, c in seen.items():
        if len(c) > 1:
            fails.append(f"mixed {k}: {dict(c)}")
    return fails


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["tile", "icons"])
    ap.add_argument("source")
    ap.add_argument("-o", "--out", default=".")
    ap.add_argument("--layout", default="brick", choices=["grid", "brick", "turn", "scatter"])
    ap.add_argument("--gap", type=float, default=0.6)
    ap.add_argument("--on", default="primary")
    ap.add_argument("--design")
    a = ap.parse_args(argv)
    if a.cmd == "icons":
        fails = icons(Path(a.source), bs_design.load(a.design) if a.design else None)
        print("\n".join(f"FAIL {f}" for f in fails) or "ok: one viewBox, one stroke, palette colours only")
        return 1 if fails else 0
    d = bs_design.load(a.source)
    dr = bs_design.logo(d)
    small = parts(dr)[2] if dr else None
    if not small:
        raise SystemExit("needs a logo with <g id='symbol'> or <g id='submark'>")
    bg, tone = quiet(d, a.on)
    shapes, w, h = tile(svg.recolor(small, tone), a.layout, a.gap)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "pattern-tile.svg").write_text(svg.to_svg(shapes, w, h, bg), encoding="utf-8")
    k = 1200 / (w * (3 if a.layout in ("turn", "scatter") else 5))
    body = as_pattern(shapes, w, h, bg, 1200, 800, k)
    bs_design.stamp(d, out / "pattern-tile.svg", out / "pattern-preview.svg", core=True)
    (out / "pattern-preview.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 800">{body}</svg>\n', encoding="utf-8")
    print(f"pattern-tile.svg, pattern-preview.svg -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
