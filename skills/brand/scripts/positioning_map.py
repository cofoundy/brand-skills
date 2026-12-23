#!/usr/bin/env python3
"""positioning_map.py - draw the competitive map and test that its axes say something.

  positioning_map.py map.json -o map.svg       exit 1 when an axis does not separate the field

map.json: {"x": {"low": "Everyday", "high": "Occasion"}, "y": {"low": "...", "high": "..."},
  "brands": [{"name": "A", "x": 0.2, "y": 0.8, "basis": "E4", "kind": "rival|aspirational|other-category"},
             {"name": "Us", "x": 0.7, "y": 0.6, "kind": "today"}, {"name": "Us", "x": 0.8, "y": 0.9, "kind": "goal"}]}
If every rival really is on one side and that is the gap, defend the axis: "x": {..., "why": "customers choose by this [E4]"}.
In another language add "words": {"today": "hoy", "goal": "meta"}.
`basis` is the evidence behind the placement (an id in research/evidence.json).
"""

from __future__ import annotations

import argparse
import html
import json
import statistics as st
import sys
from pathlib import Path

INK = {"rival": "#475569", "aspirational": "#a16207", "other-category": "#7c3aed", "today": "#94a3b8", "goal": "#e11d48"}


def audit(m: dict) -> list[str]:
    fails = []
    rivals = [b for b in m["brands"] if b.get("kind", "rival") == "rival"]
    for b in m["brands"]:
        if not (0 <= b["x"] <= 1 and 0 <= b["y"] <= 1):
            fails.append(f"{b['name']}: x and y go from 0 to 1")
        if b.get("kind", "rival") not in ("today", "goal") and not b.get("basis"):
            fails.append(f"{b['name']}: no `basis`; say what evidence puts it there")
    if len(rivals) < 4:
        return [*fails, f"{len(rivals)} direct rivals: map at least 4"]
    for ax in ("x", "y"):
        v = sorted(b[ax] for b in rivals)
        need = -(-len(v) * 7 // 10)
        tight = min(v[i + need - 1] - v[i] for i in range(len(v) - need + 1))
        if tight <= 0.30:
            say = f"axis {ax} ({m[ax]['low']} / {m[ax]['high']}) puts {need} of {len(v)} rivals in the same third"
            if m[ax].get("why"):
                print(f"note {say}; kept because: {m[ax]['why']}")
            else:
                fails.append(f'{say}: change it, or add "why" to the axis with the evidence that customers choose by it')
    xs, ys = [b["x"] for b in rivals], [b["y"] for b in rivals]
    mx, my, sx, sy = st.fmean(xs), st.fmean(ys), st.pstdev(xs), st.pstdev(ys)
    if sx > 0 and sy > 0 and abs(st.fmean((x - mx) * (y - my) for x, y in zip(xs, ys)) / (sx * sy)) > 0.85:
        fails.append("both axes tell the same story (correlation above 0.85): change one")
    goal = next((b for b in m["brands"] if b.get("kind") == "goal"), None)
    if goal:
        near = [b["name"] for b in rivals if (b["x"] - goal["x"]) ** 2 + (b["y"] - goal["y"]) ** 2 < 0.15**2]
        if near:
            fails.append(f"the goal position is already taken by {', '.join(near)}")
    return fails


def draw(m: dict) -> str:
    S, P = 900, 90
    at = lambda b: (P + b["x"] * (S - 2 * P), S - P - b["y"] * (S - 2 * P))  # noqa: E731
    e = lambda s: html.escape(str(s))  # noqa: E731
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}" font-family="system-ui,sans-serif">',
        f'<rect width="{S}" height="{S}" fill="#fff"/><path d="M{P} {S / 2}H{S - P}M{S / 2} {P}V{S - P}" stroke="#cbd5e1" stroke-width="2"/>',
        f'<g font-size="17" fill="#0f172a" font-weight="600"><text x="{P}" y="{S / 2 - 12}">{e(m["x"]["low"])}</text>'
        f'<text x="{S - P}" y="{S / 2 - 12}" text-anchor="end">{e(m["x"]["high"])}</text>'
        f'<text x="{S / 2}" y="{P - 20}" text-anchor="middle">{e(m["y"]["high"])}</text>'
        f'<text x="{S / 2}" y="{S - P + 36}" text-anchor="middle">{e(m["y"]["low"])}</text></g>',
    ]
    words = {"today": "today", "goal": "goal", **m.get("words", {})}
    us = {b["kind"]: at(b) for b in m["brands"] if b.get("kind") in ("today", "goal")}
    if len(us) == 2:
        (a, b), (c, d) = us["today"], us["goal"]
        out.append(f'<path d="M{a:.0f} {b:.0f}L{c:.0f} {d:.0f}" stroke="{INK["goal"]}" stroke-width="2" stroke-dasharray="6 6"/>')
    taken: list[tuple[float, float, float]] = []
    for b in sorted(m["brands"], key=lambda b: b.get("kind") != "goal"):
        kind = b.get("kind", "rival")
        x, y = at(b)
        label = b["name"] + {k: f" ({words[k]})" for k in words}.get(kind, "")
        w, right = len(label) * 8.6, x < S - P - 140
        ty = y + 5
        while any(abs(ty - t) < 19 and lx < x + 14 + w and x - 14 - w < rx for t, lx, rx in taken):
            ty += 19
        taken.append((ty, x + 14 if right else x - 14 - w, x + 14 + w if right else x - 14))
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{11 if kind == "goal" else 8}" fill="{INK.get(kind, INK["rival"])}"/>')
        out.append(
            f'<text x="{x + 16 if right else x - 16:.0f}" y="{ty:.0f}" font-size="16" fill="{INK.get(kind, INK["rival"])}"'
            f' text-anchor="{"start" if right else "end"}">{e(label)}</text>'
        )
    return "\n".join(out) + "\n</svg>\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("map")
    ap.add_argument("-o", "--out", default="map.svg")
    a = ap.parse_args(argv)
    m = json.loads(Path(a.map).read_text(encoding="utf-8"))
    fails = audit(m)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(draw(m), encoding="utf-8")
    print("\n".join(f"FAIL {f}" for f in fails) or f"ok -> {a.out}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
