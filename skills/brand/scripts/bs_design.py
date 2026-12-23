"""design.json: the one file that holds a visual direction. Every script reads it through `load`.

A concept under evaluation is `concepts/<slug>/design.json`; the chosen one becomes
`identity/design.json`. Paths inside the file are relative to it. Example: ../examples/quilla/identity/design.json
"""

from __future__ import annotations

import base64
import json
from pathlib import Path

import bs_color as col
import bs_svg as svg

ROLES = ("background", "surface", "ink", "primary", "accent")
MIME = {".woff2": "font/woff2", ".woff": "font/woff", ".ttf": "font/ttf", ".otf": "font/otf"}


def load(path: str | Path) -> dict:
    p = Path(path)
    d = json.loads(p.read_text(encoding="utf-8"))
    bad = [k for k in ("name", "colors", "fonts") if not d.get(k)]
    if bad:
        raise SystemExit(f"{p}: missing {', '.join(bad)}")
    d["_dir"] = p.resolve().parent
    for mode in ("colors", "dark"):
        if not d.get(mode):
            continue
        lost = [r for r in ROLES if r not in d[mode]]
        if lost:
            raise SystemExit(f"{p}: {mode} needs {', '.join(lost)}")
        try:
            d[mode] = {k: col.norm(v) for k, v in d[mode].items()}
        except ValueError as e:
            raise SystemExit(f"{p}: {mode}: {e}") from None
    for role in ("heading", "body"):
        f = d["fonts"].get(role) or d["fonts"].get("heading")
        if not f or not f.get("family"):
            raise SystemExit(f"{p}: fonts.{role}.family is missing")
        d["fonts"][role] = {"weight": 700 if role == "heading" else 400, "fallback": "sans-serif", **f}
    d.setdefault("tagline", "")
    d.setdefault("radius", 8)
    d["copy"] = {
        "headline": d["tagline"] or d["name"], "body": "", "cta": "", "person": "Name Surname", "role": "Role",
        "email": "name@example.com", "phone": "", "url": "example.com", "address": "", **d.get("copy", {}),
    }  # fmt: skip
    return d


def logo(d: dict) -> svg.Drawing | None:
    if not d.get("logo"):
        return None
    f = d["_dir"] / d["logo"]
    if not f.exists():
        raise SystemExit(f"logo not found: {f}")
    return svg.read(f.read_text(encoding="utf-8"))


def ink_mix(d: dict):
    """CMYK for a screen colour: the value agreed with the printer when declared, else the estimate."""
    table = {}
    for mode in ("colors", "dark"):
        for role, h in (d.get(mode) or {}).items():
            mix = d.get("print", {}).get(role, {}).get("cmyk") if mode == "colors" else None
            if mix:
                table[h] = tuple(mix)
    return lambda h: table.get(h) or col.cmyk(h)


def font_css(d: dict) -> str:
    """Brand fonts embedded, so a rendered file looks the same on a machine without them."""
    out = []
    for role in ("heading", "body"):
        f = d["fonts"][role]
        file = d["_dir"] / f["file"] if f.get("file") else None
        if file and file.exists():
            data = base64.b64encode(file.read_bytes()).decode()
            mime = MIME.get(file.suffix.lower(), "font/ttf")
            out.append(
                f"@font-face{{font-family:'{f['family']}';src:url(data:{mime};base64,{data});font-weight:{f.get('range', '100 900')}}}"
            )
    return "".join(dict.fromkeys(out))
