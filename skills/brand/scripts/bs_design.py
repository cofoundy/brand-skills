"""design.json: the one file that holds a visual direction. Every script reads it through `load`.

A concept under evaluation is `concepts/<slug>/design.json`; the chosen one becomes
`identity/design.json`. Paths inside the file are relative to it. Example: ../examples/quilla/identity/design.json
"""

from __future__ import annotations

import base64
import hashlib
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
    d["_dir"], d["_file"] = p.resolve().parent, p.resolve()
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


CORE = ("name", "colors", "dark", "print", "logo_layout", "icon_background")


def fingerprint(d: dict, core: bool = False) -> str:
    """What a file was made from: the design and its logo. `core` = only what changes the mark and its colours."""
    raw = json.loads(d["_file"].read_text(encoding="utf-8"))
    raw = {k: raw.get(k) for k in CORE} if core else {k: v for k, v in raw.items() if k not in ("idea", "concept", "rejects")}
    f = d["_dir"] / d["logo"] if d.get("logo") else None
    return hashlib.sha256(json.dumps(raw, sort_keys=True).encode() + (f.read_bytes() if f and f.exists() else b"")).hexdigest()[:16]


def stamp(d: dict, *outs: Path, core: bool = False) -> None:
    """Note in identity/made.json what each generated file or folder came from, so delivery can refuse old ones."""
    root = d["_dir"].parent
    mine = [str(o.resolve().relative_to(root)) for o in map(Path, outs) if root in o.resolve().parents]
    if d["_dir"].name != "identity" or not mine:
        return
    f = d["_dir"] / "made.json"
    made = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    made.update({m: {"core": core, "from": fingerprint(d, core)} for m in mine})
    f.write_text(json.dumps(made, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def stale(d: dict) -> list[str]:
    f = d["_dir"] / "made.json"
    made = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    return [o for o, m in made.items() if (d["_dir"].parent / o).exists() and m["from"] != fingerprint(d, m["core"])]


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
