#!/usr/bin/env python3
"""logo.py - from one drawn vector to a complete, checked logo kit. Standard library only.

  logo.py check design.json                    is the drawing fit to ship? exit 1 if not
  logo.py kit   design.json -o DIR             every layout x colourway in SVG, PDF, EPS, PNG + icons + kit.json
  logo.py sheet design.json -o proof.html      size ladder, one-ink, negative, blur and circle-crop proof
  logo.py similar logo.svg --against DIR       screen the silhouette against other logos (SVG)

The source SVG holds filled shapes only, painted in the palette of design.json, in groups:
  <g id="symbol">   the mark        <g id="wordmark">   the name, in curves
  <g id="submark">  optional small-size version (required when there is no symbol)
"""

from __future__ import annotations

import argparse
import html
import json
import math
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import bs_color as col
import bs_design
import bs_render
import bs_svg as svg

MIN_RATIO = 3.0  # WCAG 1.4.11, graphics
ICONS = {"favicon-16.png": 16, "favicon-32.png": 32, "favicon-48.png": 48, "apple-touch-icon.png": 180,
         "icon-192.png": 192, "icon-512.png": 512}  # fmt: skip
USE = {
    "primary": "First choice wherever it fits.",
    "horizontal": "Wide, short spaces: site header, email signature, vehicle side.",
    "stacked": "Square or narrow spaces: poster corner, packaging front, merchandise.",
    "wordmark": "Where the symbol already appears nearby, or on a single line of partners.",
    "symbol": "Only where the name is already present: large on a wall, a bag, a pattern.",
    "submark": "Small sizes: app icon, avatar, favicon, stamp, embroidery.",
}


def slugify(s: str) -> str:
    import unicodedata

    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "brand"


def parts(dr: svg.Drawing) -> tuple[list, list, list]:
    sym, word, sub = (dr.group(g) for g in ("symbol", "wordmark", "submark"))
    return sym, word, sub or sym


def check(d: dict, dr: svg.Drawing) -> tuple[list[str], list[str]]:
    fails, notes = list(dr.issues), []
    sym, word, small = parts(dr)
    if not dr.shapes:
        return [*fails, "nothing drawn"], notes
    if not word:
        fails.append('no <g id="wordmark">: the name must be in the file, in curves')
    if not small:
        fails.append('no <g id="symbol"> and no <g id="submark">: draw the version that works at 16 px')
    if any(not s.group for s in dr.shapes):
        fails.append("shapes outside the symbol, wordmark or submark groups")
    known = set(d["colors"].values())
    for c in sorted({s.fill for s in dr.shapes} - known):
        fails.append(f"fill {c} is not in the palette of design.json")
    if any(s.fill == d["colors"]["background"] for s in dr.shapes):
        fails.append("a shape is painted in the background colour: cut a real hole, or it shows as a patch on other colours")
    if any(not z for s in dr.shapes for _, _, z in s.subpaths):
        notes.append("open contour: closed automatically when filled, close it in the source")
    if small:
        x0, y0, x1, y1 = svg.bbox(small)
        side = max(x1 - x0, y1 - y0)
        thin = 0
        for s in small:
            for sp in s.subpaths:
                a, b, c, e = svg.bbox([svg.Shape([sp], s.fill)])
                thin += min(c - a, e - b) < side / 16
        if thin:
            notes.append(f"{thin} detail(s) of the small version are under 1 px at 16 px: draw a simpler #submark")
        if dr.group("submark"):
            a, b = svg.bbox(small), svg.bbox([*sym, *word] or small)
            if (sym or word) and a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                fails.append("#submark sits on top of the logo: move it to one side, so the file looks right when somebody opens it")
        if len({s.fill for s in small}) > 3:
            notes.append("more than 3 colours in the small version")
    if not fails and not next(r for r in pairs(d, dr) if r["bg"] == d["colors"]["background"] and r["version"] == "color")["approved"]:
        notes.append("the full-colour version is under 3:1 on the brand background, so the kit will not approve it there")
    nodes = sum(len(c) for s in dr.shapes for _, c, _ in s.subpaths)
    per = nodes / max(1, sum(len(s.subpaths) for s in dr.shapes))
    if per > 60:
        notes.append(f"{per:.0f} nodes per contour: looks auto-traced; redraw with fewer curves")
    return fails, notes


def layouts(dr: svg.Drawing, drawn: str) -> dict[str, tuple[list, float, float]]:
    """name -> (shapes at origin, width, height). `drawn` names the arrangement of the source file."""
    sym, word, small = parts(dr)
    main = [s for s in dr.shapes if s.group != "submark"]
    size = lambda shapes: (lambda b: (b[2] - b[0], b[3] - b[1]))(svg.bbox(shapes))  # noqa: E731
    out = {"primary": (svg.place(main, 0, 0), *size(main))}
    if sym and word:
        (sw, sh), (ww, wh) = size(sym), size(word)
        if drawn != "horizontal":
            k = 1.7 * wh / sh
            h, gap = sh * k, 0.32 * sh * k
            s = svg.place(sym, 0, 0, k) + svg.place(word, sw * k + gap, (h - wh) / 2)
            out["horizontal"] = (s, sw * k + gap + ww, max(h, wh))
        if drawn != "stacked":
            k = max(2.2 * wh, 0.34 * ww) / sh
            w = max(ww, sw * k)
            gap = 0.55 * wh
            s = svg.place(sym, (w - sw * k) / 2, 0, k) + svg.place(word, (w - ww) / 2, sh * k + gap)
            out["stacked"] = (s, w, sh * k + gap + wh)
        out["wordmark"] = (svg.place(word, 0, 0), ww, wh)
    if sym:
        out["symbol"] = (svg.place(sym, 0, 0), *size(sym))
    if dr.group("submark"):
        out["submark"] = (svg.place(small, 0, 0), *size(small))
    return out


def colorways(d: dict) -> dict[str, dict]:
    c, k = d["colors"], d.get("dark") or {}
    roles = {v: r for r, v in reversed(list(c.items()))}
    flat = lambda h: {v: h for v in c.values()}  # noqa: E731
    ways = {"color": {v: v for v in c.values()}, "ink": flat(c["ink"]), "white": flat("#ffffff"), "black": flat("#000000")}
    if k:
        ways["reversed"] = {v: k[roles[v]] for v in c.values()}
    return ways


def backgrounds(d: dict) -> dict[str, str]:
    c, k = d["colors"], d.get("dark") or {}
    b = {"white": "#ffffff", "background": c["background"], "surface": c["surface"], "primary": c["primary"],
         "accent": c["accent"], "ink": c["ink"], "dark background": k.get("background"), "black": "#000000"}  # fmt: skip
    seen: dict[str, str] = {}
    return {n: seen.setdefault(h, h) for n, h in b.items() if h and h not in seen}


def pairs(d: dict, dr: svg.Drawing) -> list[dict]:
    """The closed list: which version of the logo may sit on which brand colour."""
    used = {s.fill for s in dr.shapes}
    rows = []
    for bg_name, bg in backgrounds(d).items():
        for way, m in colorways(d).items():
            r = min(col.contrast(m.get(u, u), bg) for u in used)
            rows.append({"on": bg_name, "bg": bg, "version": way, "ratio": round(r, 2), "approved": r >= MIN_RATIO})
    for name in {r["on"] for r in rows}:
        ok = [r for r in rows if r["on"] == name and r["approved"]]
        order = ["color", "reversed", "ink", "white", "black"]
        if ok:
            min(ok, key=lambda r: order.index(r["version"]))["preferred"] = True
    return rows


def tile(shapes, side: float, bg: str, fill: float = 0.70) -> str:
    """The small mark centred on a square, scaled so a circular crop never touches it."""
    k = fill * side / 2 / svg.radius(shapes)
    x0, y0, x1, y1 = svg.bbox(shapes)
    s = svg.place(shapes, (side - (x1 - x0) * k) / 2, (side - (y1 - y0) * k) / 2, k)
    return svg.to_svg(s, side, side, bg)


def kit(d: dict, dr: svg.Drawing, out: Path) -> int:
    fails, notes = check(d, dr)
    if fails:
        print("\n".join(f"FAIL {f}" for f in fails))
        return 1
    out.mkdir(parents=True, exist_ok=True)
    slug, ink, skipped = slugify(d["name"]), bs_design.ink_mix(d), []
    lay, ways, table = layouts(dr, d.get("logo_layout", "")), colorways(d), pairs(d, dr)
    usable = {r["version"] for r in table if r["approved"]}
    files = []

    jobs: list[tuple[str, str, int]] = []

    def png(text: str, name: str, width: int):
        jobs.append((text, name, width))

    def draw(job):
        try:
            bs_render.svg_to_png(job[0], out / job[1], job[2])
            files.append(job[1])
        except bs_render.NoRenderer as e:
            skipped.append(str(e))

    for lname, (shapes, w, h) in lay.items():
        pad = 0.02 * max(w, h)
        for way in ways:
            if way not in usable:
                continue
            s = svg.recolor(svg.place(shapes, pad, pad), ways[way])
            W, H, stem = w + 2 * pad, h + 2 * pad, f"{slug}-{lname}-{way}"
            text = svg.to_svg(s, W, H, title=d["name"])
            (out / f"{stem}.svg").write_text(text, encoding="utf-8")
            (out / f"{stem}.pdf").write_bytes(svg.to_pdf(s, W, H, ink=ink))
            (out / f"{stem}.eps").write_bytes(svg.to_eps(s, W, H, ink=ink, title=stem))
            files.extend(f"{stem}.{e}" for e in ("svg", "pdf", "eps"))
            png(text, f"{stem}.png", 2000 if W >= H else round(2000 * W / H))
    small = parts(dr)[2]
    best = {r["on"]: r["version"] for r in table if r.get("preferred")}
    bg_name = d.get("icon_background", "background")
    bg = backgrounds(d).get(bg_name) or d["colors"]["background"]
    way = best.get(bg_name) or next(iter(best.values()))
    icon = tile(svg.recolor(small, ways[way]), 512, bg)
    (out / "icon.svg").write_text(icon, encoding="utf-8")
    files.append("icon.svg")
    # The browser tab: no tile, fills the square, switches with the reader's theme.
    x0, y0, x1, y1 = svg.bbox(small)
    k = 60 / max(x1 - x0, y1 - y0)
    fav = svg.place(small, (64 - (x1 - x0) * k) / 2, (64 - (y1 - y0) * k) / 2, k)
    dark = ways.get("reversed") or ways["white"]
    cls = {f: f"c{i}" for i, f in enumerate(dict.fromkeys(s.fill for s in fav))}
    rules = "".join(f".{c}{{fill:{ways['color'][f]}}}" for f, c in cls.items())
    night = "".join(f".{c}{{fill:{dark[f]}}}" for f, c in cls.items())
    body = "".join(f'<path class="{cls[s.fill]}" d="{s.d()}"{" fill-rule=" + chr(34) + "evenodd" + chr(34) if s.evenodd else ""}/>' for s in fav)
    (out / "favicon.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><style>{rules}'
        f"@media(prefers-color-scheme:dark){{{night}}}</style>{body}</svg>\n"
    )
    files.append("favicon.svg")
    for name, px in ICONS.items():
        png(svg.to_svg(svg.recolor(fav, ways["color"]), 64, 64) if px <= 48 else icon, name, px)
    png(icon, "avatar-1024.png", 1024)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(draw, jobs))
    unit = (lambda b: (b[3] - b[1]) / 4)(svg.bbox(small))
    data = {
        "name": d["name"], "slug": slug, "layouts": {n: {"use": USE[n], "ratio": round(w / h, 3)} for n, (_, w, h) in lay.items()},
        "clear_space": "1/4 of the symbol height on every side", "unit": round(unit, 3),
        "min_size": {"screen_px": d.get("min_px", 24), "print_mm": d.get("min_mm", 8), "of": "height of the symbol"},
        "pairs": table, "icon_background": bg_name, "files": sorted(files), "skipped": sorted(set(skipped)), "notes": notes,
    }  # fmt: skip
    (out / "kit.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    bs_design.stamp(d, out, core=True)
    print(f"{len(files)} files -> {out}")
    print("\n".join([f"note {n}" for n in notes] + [f"skipped: {s}" for s in sorted(set(skipped))]))
    return 0


def sheet(d: dict, dr: svg.Drawing) -> str:
    c, ways = d["colors"], colorways(d)
    small, lay = parts(dr)[2], layouts(dr, d.get("logo_layout", ""))
    dark = (d.get("dark") or {}).get("background", "#111111")
    main, w, h = lay["primary"]
    draw = lambda shapes, w, h, way: svg.to_svg(svg.recolor(shapes, ways[way]), w, h)  # noqa: E731
    sx = svg.bbox(small)
    icon = draw(svg.place(small, 0, 0), sx[2] - sx[0], sx[3] - sx[1], "color")
    box = lambda label, inner, bg="#fff", style="": (  # noqa: E731
        f'<figure><div class="b" style="background:{bg};{style}">{inner}</div><figcaption>{label}</figcaption></figure>'
    )
    ladder = "".join(f'<span style="width:{p}px">{icon}</span>' for p in (16, 24, 32, 48, 64, 96, 160))
    night = "reversed" if "reversed" in ways else "white"
    cells = [
        box("16, 24, 32, 48, 64, 96, 160 px: is it still the same mark?", ladder, style="gap:24px;align-items:end;padding:32px"),
        box("Full colour", f'<span style="width:60%">{draw(main, w, h, "color")}</span>', c["background"]),
        box("On dark", f'<span style="width:60%">{draw(main, w, h, night)}</span>', dark),
        box("One ink", f'<span style="width:60%">{draw(main, w, h, "black")}</span>'),
        box("Blurred: does the silhouette survive?", f'<span style="width:40%;filter:blur(6px)">{icon}</span>'),
        box("Mirrored: does the balance hold?", f'<span style="width:40%;transform:scaleX(-1)">{icon}</span>'),
        box("Circle crop", f'<span style="width:45%;border-radius:50%;overflow:hidden">{tile(small, 200, c["background"])}</span>', "#ddd"),
    ]
    cells += [box(f"Layout: {n}", f'<span style="width:{min(55, 27 * a / b):.0f}%">{draw(s, a, b, "color")}</span>', c["background"]) for n, (s, a, b) in lay.items()]
    return (
        f'<!doctype html><meta charset="utf-8"><title>{html.escape(d["name"])} logo proof</title><style>'
        "body{font:14px system-ui;margin:32px;background:#f3f3f3;color:#222}main{display:grid;gap:20px;"
        "grid-template-columns:repeat(auto-fit,minmax(380px,1fr))}figure{margin:0}figure:first-child{grid-column:1/-1}"
        ".b{min-height:240px;display:flex;align-items:center;justify-content:center;border:1px solid #ddd}"
        "svg{display:block;width:100%;height:auto}figcaption{padding:8px 0;color:#555}</style>"
        f"<h1>{html.escape(d['name'])}: logo proof</h1><main>{''.join(cells)}</main>\n"
    )


def mask(shapes, n: int = 48) -> set[tuple[int, int]]:
    """Silhouette on an n x n grid (scan-line fill of the flattened outline), centred and scaled to fit."""
    x0, y0, x1, y1 = svg.bbox(shapes)
    side = max(x1 - x0, y1 - y0)
    ox, oy = x0 - (side - (x1 - x0)) / 2, y0 - (side - (y1 - y0)) / 2
    on: set[tuple[int, int]] = set()
    for s in shapes:
        edges = []
        for start, curves, _ in s.subpaths:
            pts, cur = [start], start
            for a, b, c in curves:
                for i in range(1, 9):
                    t = i / 8
                    k = ((1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t**3)
                    pts.append(tuple(sum(q * p[ax] for q, p in zip(k, (cur, a, b, c))) for ax in (0, 1)))
                cur = c
            pts.append(start)
            edges += list(zip(pts, pts[1:]))
        for row in range(n):
            y = oy + (row + 0.5) * side / n
            hits = sorted(
                (p[0] + (y - p[1]) * (q[0] - p[0]) / (q[1] - p[1]), 1 if q[1] > p[1] else -1)
                for p, q in edges
                if (p[1] <= y) != (q[1] <= y)
            )
            wind = 0
            for (xa, dirn), (xb, _) in zip(hits, hits[1:]):
                wind = wind ^ 1 if s.evenodd else wind + dirn
                if wind:
                    a, b = ((v - ox) * n / side - 0.5 for v in (xa, xb))
                    on |= {(row, j) for j in range(max(0, math.ceil(a)), min(n, math.floor(b) + 1))}
    return on


def similar(a: Path, folder: Path) -> list[tuple[float, str]]:
    def small(p: Path):
        dr = svg.read(p.read_text(encoding="utf-8"))
        return parts(dr)[2] or dr.shapes

    me, rows = mask(small(a)), []
    for f in sorted(folder.glob("*.svg")):
        if f.resolve() == a.resolve():
            continue
        try:
            other = mask(small(f))
        except ValueError:
            print(f"note {f.name}: nothing drawn, skipped")
            continue
        rows.append((len(me & other) / max(1, len(me | other)), f.name))
    return sorted(rows, reverse=True)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "kit", "sheet", "similar"])
    ap.add_argument("source")
    ap.add_argument("-o", "--out")
    ap.add_argument("--against")
    a = ap.parse_args(argv)
    if a.cmd == "similar":
        rows = similar(Path(a.source), Path(a.against or "."))
        print("\n".join(f"{s:.0%}  {n}{'   LOOK AT THIS ONE' if s >= 0.75 else ''}" for s, n in rows) or "FAIL no SVG to compare in that folder: nothing was checked")
        if not rows:
            return 1
        print("A screen for silhouettes, not a legal clearance. Run an image search and the registry too.")
        return 1 if rows and rows[0][0] >= 0.75 else 0
    d = bs_design.load(a.source)
    dr = bs_design.logo(d)
    if dr is None:
        raise SystemExit("design.json has no `logo`")
    if a.cmd == "check":
        fails, notes = check(d, dr)
        print("\n".join([f"FAIL {f}" for f in fails] + [f"note {n}" for n in notes]) or "ok")
        return 1 if fails else 0
    if a.cmd == "kit":
        return kit(d, dr, Path(a.out or "logo-kit"))
    out = Path(a.out or "logo-proof.html")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(sheet(d, dr), encoding="utf-8")
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
