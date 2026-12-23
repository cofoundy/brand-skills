#!/usr/bin/env python3
"""moodboard.py - boards that argue for a direction before anyone picks a colour. Standard library only.

  moodboard.py boards.json -o moodboards.html [--png]      exit 1 when a board is only decoration

boards.json: [{"name": "Tide table", "idea": "one sentence", "words": ["exact", "salt", "early"],
  "colors": ["#..."],
  "items": [{"file": "img/a.jpg", "source": "https://...", "gives": "light", "why": "..."},
            {"text": "a phrase set large", "gives": "type", "why": "..."}]}]
`gives` is what you take from the reference: photo, light, colour, type, composition, texture,
material, illustration or attitude. Boards are for deciding: other people's images are not published.
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import mimetypes
import sys
from pathlib import Path

import bs_color as col
import bs_render


def audit(boards: list[dict], root: Path) -> list[str]:
    fails, used = [], {}
    if len(boards) < 2:
        fails.append("one board is not a choice: make at least two that tell different stories")
    for b in boards:
        n, items = b.get("name", "?"), b.get("items", [])
        if not b.get("idea") or not b.get("words"):
            fails.append(f"{n}: say the idea and the words from the brief it comes from")
        if len(items) < 6:
            fails.append(f"{n}: {len(items)} items; six is the least that shows a world")
        if len({i.get("gives") for i in items}) < 3:
            fails.append(f"{n}: every item gives the same thing; mix light, type, texture, composition...")
        for i in items:
            tag = i.get("file") or i.get("text") or "?"
            if not i.get("why"):
                fails.append(f"{n}: {tag}: no `why`")
            if i.get("file"):
                if not (root / i["file"]).exists():
                    fails.append(f"{n}: {tag}: file not found")
                if not i.get("source"):
                    fails.append(f"{n}: {tag}: no source")
                if used.setdefault(i["file"], n) != n:
                    fails.append(f"{tag} is in two boards ({used[i['file']]}, {n}): then they are not different")
    return fails


def draw(boards: list[dict], root: Path) -> str:
    e = html.escape
    out = ""
    for b in boards:
        cells = ""
        for i in b.get("items", []):
            f = root / i["file"] if i.get("file") else None
            if f and f.exists():
                mime = mimetypes.guess_type(f.name)[0] or "image/jpeg"
                pic = f'<img alt="" src="data:{mime};base64,{base64.b64encode(f.read_bytes()).decode()}">'
            else:
                bg = (b.get("colors") or ["#222222"])[0]
                pic = f'<div class=t style="background:{bg};color:{col.best_text(bg)}">{e(i.get("text", ""))}</div>'
            src = f' <a href="{e(i["source"], quote=True)}">source</a>' if str(i.get("source", "")).startswith("http") else ""
            cells += f"<figure>{pic}<figcaption><b>{e(i.get('gives', ''))}</b> {e(i.get('why', ''))}{src}</figcaption></figure>"
        chips = "".join(f'<i style="background:{c}"></i>' for c in b.get("colors", []))
        out += f"<section><h2>{e(b.get('name', ''))}</h2><p>{e(b.get('idea', ''))}</p><p class=w>{e(' · '.join(b.get('words', [])))}</p><div class=c>{chips}</div><div class=g>{cells}</div></section>"
    return (
        '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Moodboards</title><style>'
        "body{margin:0;padding:48px;background:#f4f4f2;color:#1b1b1b;font:16px/1.5 system-ui,sans-serif}section{max-width:1400px;margin:0 auto 72px}h2{font-size:34px;margin:0}"
        "p{margin:4px 0;max-width:65ch}.w{color:#666}.c{display:flex;margin:16px 0}.c i{flex:1;height:36px;max-width:120px}.g{columns:3 300px;column-gap:16px}"
        "figure{margin:0 0 16px;break-inside:avoid}img{width:100%;display:block}.t{padding:64px 24px;font-size:52px;line-height:1.05;overflow-wrap:anywhere}figcaption{font-size:13px;color:#555;padding-top:6px}</style>"
        f"{out}<p>References for deciding a direction. Not licensed, not for publication.</p>\n"
    )


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("boards")
    ap.add_argument("-o", "--out", default="moodboards.html")
    ap.add_argument("--png", action="store_true")
    a = ap.parse_args(argv)
    src = Path(a.boards)
    boards = json.loads(src.read_text(encoding="utf-8"))
    fails = audit(boards, src.parent)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(draw(boards, src.parent), encoding="utf-8")
    print("\n".join(f"FAIL {f}" for f in fails) or f"ok -> {out}")
    if a.png:
        try:
            bs_render.html_to_png(out, out.with_suffix(".png"), 1500, 1200 * len(boards))
        except bs_render.NoRenderer as e:
            print(f"skipped PNG: {e}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
