#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["fonttools[woff]>=4.50"]
# ///
"""wordmark.py - set a name in a real typeface and return it as editable curves.

  uv run wordmark.py --font Font.ttf --text "Acme" [--axes wght=700,opsz=72] [--track -10]
                     [--kern '{"1": -20}'] [--color "#111111"] [--letters] -o wordmark.svg

`--kern` moves the letter at each index, in font units, before drawing it: spacing is set by eye, pair
by pair. `--letters` gives each letter its own <path>, ready to be cut or redrawn. Check that the font
licence allows use in a logo. Without uv: `pip install fonttools`, then run it with python3.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

try:
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
except ImportError as e:  # --help still answers; main() says what is missing
    MISSING = e.name
else:
    MISSING = ""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--font", required=True)
    ap.add_argument("--text", required=True)
    ap.add_argument("--axes", default="")
    ap.add_argument("--track", type=float, default=0)
    ap.add_argument("--kern", default="{}")
    ap.add_argument("--color", default="#111111")
    ap.add_argument("--letters", action="store_true")
    ap.add_argument("-o", "--out", default="wordmark.svg")
    a = ap.parse_args()
    if MISSING:
        raise SystemExit(f"{MISSING} is not installed: run it with `uv run wordmark.py …`, or `pip install 'fonttools[woff]'`")
    font = TTFont(a.font)
    if "fvar" in font:
        want = {k: float(v) for k, v in (p.split("=") for p in a.axes.split(",") if p)}
        font = instantiateVariableFont(font, {x.axisTag: want.get(x.axisTag, x.defaultValue) for x in font["fvar"].axes})
    glyphs, cmap, kern = font.getGlyphSet(), font.getBestCmap(), {int(k): v for k, v in json.loads(a.kern).items()}
    lost = [c for c in a.text if ord(c) not in cmap]
    if lost:
        raise SystemExit(f"the font has no glyph for: {' '.join(lost)}")
    x, placed, box = 0.0, [], BoundsPen(glyphs)
    for i, ch in enumerate(a.text):
        x += kern.get(i, 0)
        name = cmap[ord(ch)]
        if ch != " ":
            placed.append((name, x))
            glyphs[name].draw(TransformPen(box, (1, 0, 0, 1, x, 0)))
        x += glyphs[name].width + a.track
    x0, y0, x1, y1 = box.bounds
    out = []
    for name, dx in placed:
        pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        glyphs[name].draw(TransformPen(pen, (1, 0, 0, -1, dx - x0, y1)))
        out.append(pen.getCommands())
    ds = out if a.letters else ["".join(out)]
    body = "".join(f'<path d="{d}" fill="{a.color}"/>' for d in ds)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {x1 - x0:g} {y1 - y0:g}"><g id="wordmark">{body}</g></svg>\n',
        encoding="utf-8",
    )
    print(f"{a.out}: {x1 - x0:g} x {y1 - y0:g}")


if __name__ == "__main__":
    main()
