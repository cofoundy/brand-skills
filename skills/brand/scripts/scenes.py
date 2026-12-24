#!/usr/bin/env python3
"""scenes.py - INTERNAL check of the system on flat pieces, and editable or print files. Not for presenting.

  scenes.py board a/design.json [b/design.json ...] [--scenes web,card,sign] -o board.html [--png]
  scenes.py export design.json [--scenes ...] -o DIR        one editable SVG per piece (live text, brand font)
  scenes.py print  design.json [--pieces card,letterhead,poster] [--size 85x55] [--cmyk] -o DIR
                                                            PDF at real size, 3 mm bleed, crop marks
  scenes.py signature design.json --image https://…/logo.png -o signature.html     mail signature
  scenes.py list

Scenes default to `touchpoints` in design.json. They are flat drawings on purpose: same scene for every concept,
to judge the system and not the lighting. What a client sees is made with `mockups.py`.
"""

from __future__ import annotations

import argparse
import base64
import html
import mimetypes
import shutil
import subprocess
import sys
from pathlib import Path

import bs_color as col
import bs_design
import bs_render
import bs_svg as svg
import logo as lg
import palette
import pattern

SCENES: dict = {}
INTERNAL = '<meta name="audience" content="internal-check">'  # delivery refuses any page that carries it
STARTER = ["web", "app", "card", "post", "poster", "sign"]


def scene(w: int, h: int, label: str):
    def deco(f):
        SCENES[f.__name__.rstrip("_")] = (f, w, h, label)
        return f

    return deco


class Kit:
    """What a scene needs to draw: colours, the right logo version for any ground, text and photos."""

    def __init__(self, d: dict):
        self.d, self.c, self.k, self.t = d, d["colors"], d.get("dark") or d["colors"], d["copy"]
        self.dr = bs_design.logo(d)
        self.ways = lg.colorways(d)
        self.lay = lg.layouts(self.dr, d.get("logo_layout", "")) if self.dr else {}
        self.small = lg.parts(self.dr)[2] if self.dr else []
        self.used = {s.fill for s in self.dr.shapes} if self.dr else set()
        self.n = 0
        self.bleed = 0.0

    def on(self, bg: str) -> str:
        return col.best_text(bg, self.c["background"], self.c["ink"])

    def way(self, bg: str) -> dict:
        ok = lambda m: min(col.contrast(m.get(u, u), bg) for u in self.used) >= lg.MIN_RATIO  # noqa: E731
        for n in ("color", "reversed", "ink", "white", "black"):
            if n in self.ways and ok(self.ways[n]):
                return self.ways[n]
        return self.ways["black"]

    def logo(self, x, y, w, h, bg, layout="horizontal", align="start") -> str:
        """The logo inside a box: `start` hugs the left edge, `mid` centres it."""
        if not self.lay:
            return self.text(x + (w / 2 if align == "mid" else 0), y + h * 0.75, self.d["name"], h * 0.7, self.on(bg), "heading", align)
        small = self.lay.get("submark") if layout == "symbol" else None
        s, lw, lh = small or self.lay.get(layout) or self.lay["primary"]
        k = min(w / lw, h / lh)
        ox = (w - lw * k) / 2 if align == "mid" else 0
        return svg.paths(svg.recolor(svg.place(s, x + ox, y + (h - lh * k) / 2, k), self.way(bg)))

    def huge(self, x, y, w, h, bg, k=1.7, dx=0.25, dy=0.1) -> str:
        """The symbol cropped very large in one quiet tone: the brand's own graphic instead of stock."""
        if not self.small:
            return ""
        self.n += 1
        b = self.bleed
        _, tone = pattern.quiet({**self.d, "colors": {**self.c, "x": bg}}, "x")
        x0, y0, x1, y1 = svg.bbox(self.small)
        z = k * h / (y1 - y0)
        s = svg.recolor(svg.place(self.small, x + w * dx, y + h * dy - (z * (y1 - y0) - h) / 2, z), tone)
        return f'<clipPath id="h{self.n}"><rect x="{x - b}" y="{y - b}" width="{w + 2 * b}" height="{h + 2 * b}"/></clipPath><g clip-path="url(#h{self.n})">{svg.paths(s)}</g>'

    def pattern(self, x, y, w, h, bg, cells=6) -> str:
        if not self.small:
            return box(x, y, w, h, bg)
        self.n += 1
        _, tone = pattern.quiet({**self.d, "colors": {**self.c, "x": bg}}, "x")
        s, pw, ph = pattern.tile(svg.recolor(self.small, tone), "brick", 0.6)
        k = w / cells / (pw / 2)
        body = svg.paths(s)
        return (
            f'<pattern id="p{self.n}" width="{pw:g}" height="{ph:g}" patternUnits="userSpaceOnUse" patternTransform="translate({x} {y}) scale({k:g})">'
            f'{body}</pattern>{box(x, y, w, h, bg)}<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#p{self.n})"/>'
        )

    def photo(self, x, y, w, h, i=0) -> str:
        shots = self.d.get("photos") or []
        if shots:
            f = self.d["_dir"] / shots[i % len(shots)]
            data = base64.b64encode(f.read_bytes()).decode()
            mime = mimetypes.guess_type(f.name)[0] or "image/jpeg"
            return f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" href="data:{mime};base64,{data}"/>'
        bg = self.c["primary"]
        return box(x, y, w, h, bg) + self.huge(x, y, w, h, bg)

    def text(self, x, y, s, size, fill, role="body", align="start", width=0.0, lead=1.16, bold=False) -> str:
        """Text block; with `width` it wraps (estimated at half an em per character)."""
        f = self.d["fonts"][role]
        lines, per = [str(s)], width / (size * 0.53) if width else 0
        if per:
            lines, line = [], ""
            for w in str(s).split():
                if line and len(line) + 1 + len(w) > per:
                    lines.append(line)
                    line = w
                else:
                    line = f"{line} {w}".strip()
            lines.append(line)
        if role == "body" and lead < 1.4:
            lead = 1.45
        an = {"start": "start", "mid": "middle", "end": "end"}[align]
        sp = "".join(f'<tspan x="{x}" dy="{0 if i == 0 else size * lead:.1f}">{html.escape(ln)}</tspan>' for i, ln in enumerate(lines))
        fam = html.escape(f"'{f['family']}', {f['fallback']}", quote=True)
        track = -0.015 * size if role == "heading" and size > 40 else 0
        return (
            f'<text x="{x}" y="{y}" font-family="{fam}" font-weight="{700 if bold else f["weight"]}" font-size="{size:g}" '
            f'letter-spacing="{track:.2f}" fill="{fill}" text-anchor="{an}">{sp}</text>'
        )

    def lines(self, s, size, width) -> int:
        n, line = 1, 0
        for w in str(s).split():
            if line and line + 1 + len(w) > width / (size * 0.53):
                n, line = n + 1, len(w)
            else:
                line += len(w) + (1 if line else 0)
        return n

    def fit(self, s, width, height, top, low=18) -> float:
        """Largest size at which the headline fits its box."""
        size = float(top)
        while size > low:
            longest = max(len(w) for w in str(s).split() or [""]) * size * 0.56
            if longest <= width and self.lines(s, size, width) * size * 1.12 <= height:
                break
            size *= 0.94
        return round(size, 1)

    def button(self, x, y, h, label, bg, fg, right=False) -> str:
        """`right` hangs the button from its right edge, so a long label never leaves the margin."""
        w = len(label) * h * 0.21 + h * 1.0
        x = x - w if right else x
        r = min(self.d["radius"] * h / 48, h / 2)
        return box(x, y, w, h, bg, r) + self.text(x + w / 2, y + h * 0.63, label, h * 0.36, fg, align="mid", bold=True)


def box(x, y, w, h, fill, r=0.0, extra="") -> str:
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r:g}" fill="{fill}" {extra}/>'


def shade(cx, cy, rx, ry=14) -> str:
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#000" fill-opacity=".13"/>'


WALL, FLOOR = "#e4e4e1", "#cfcfca"


@scene(1440, 900, "Website")
def web(k):
    c, t = k.c, k.t
    s = k.fit(t["headline"], 620, 330, 76)
    n = k.lines(t["headline"], s, 620)
    y = 300 + s * 0.4
    end = y + (n - 1) * s * 1.08
    out = box(0, 0, 1440, 900, c["background"]) + k.logo(80, 48, 260, 56, c["background"])
    out += "".join(box(800 + i * 110, 71, 76, 10, c["ink"], 5, 'opacity=".22"') for i in range(2)) + k.button(1360, 50, 52, t["cta"] or "Start", c["primary"], k.on(c["primary"]), right=True)
    out += k.text(80, y, t["headline"], s, c["ink"], "heading", width=620, lead=1.08)
    out += k.text(80, end + 64, t["body"], 22, c["ink"], width=540)
    out += k.button(80, end + 64 + k.lines(t["body"], 22, 540) * 32 + 16, 64, t["cta"] or "Start", c["primary"], k.on(c["primary"]))
    return out + k.photo(780, 160, 660, 740)


@scene(900, 900, "App and home screen")
def app(k):
    c, d = k.c, k.k
    out = box(0, 0, 900, 900, c["surface"])
    for x, bg in ((90, d["background"]), (490, c["background"])):
        out += box(x, 80, 320, 740, "#111", 46) + box(x + 10, 90, 300, 720, bg, 38)
    ib = lg.backgrounds(k.d).get(k.d.get("icon_background", "background"), c["background"])
    for i in range(12):
        x, y = 124 + (i % 4) * 66, 190 + (i // 4) * 92
        if i == 5 and k.small:
            r = svg.radius(k.small)
            z = 17.5 / r
            b = svg.bbox(k.small)
            out += box(x, y, 52, 52, ib, 12) + svg.paths(svg.recolor(svg.place(k.small, x + 26 - (b[2] - b[0]) * z / 2, y + 26 - (b[3] - b[1]) * z / 2, z), k.way(ib)))
            out += k.text(x + 26, y + 70, k.d["name"], 11, d["ink"], align="mid")
        else:
            out += box(x, y, 52, 52, d["surface"], 12)
    out += k.logo(516, 128, 130, 34, c["background"]) + k.photo(516, 186, 268, 210)
    s = k.fit(k.t["headline"], 268, 120, 27)
    out += k.text(516, 438, k.t["headline"], s, c["ink"], "heading", width=268, lead=1.1)
    out += box(516, 580, 268, 62, c["surface"], k.d["radius"]) + box(536, 604, 120, 12, c["ink"], 6, 'opacity=".5"')
    out += box(516, 654, 268, 62, c["surface"], k.d["radius"]) + box(536, 678, 90, 12, c["ink"], 6, 'opacity=".5"')
    return out + box(516, 734, 268, 52, c["primary"], min(k.d["radius"], 26)) + k.text(650, 766, k.t["cta"] or "Start", 17, k.on(c["primary"]), align="mid", bold=True)


def card_front(k, w, h):
    bg = k.c["primary"]
    return bg, k.huge(0, 0, w, h, bg, 1.5, 0.45, 0.05) + k.logo(w * 0.09, h * 0.14, w * 0.42, h * 0.2, bg)


def card_back(k, w, h):
    c, t, u = k.c, k.t, h / 100
    rows = [x for x in (t["phone"], t["email"], t["url"], t["address"]) if x]
    out = k.text(w * 0.09, 24 * u, t["person"], 10 * u, c["ink"], "heading") + k.text(w * 0.09, 33 * u, t["role"], 5.6 * u, c["ink"])
    out += "".join(k.text(w * 0.09, (90 - 8 * (len(rows) - 1 - i)) * u, r, 5.4 * u, c["ink"]) for i, r in enumerate(rows))
    return c["background"], out + k.logo(w * 0.79, 74 * u, w * 0.12, 16 * u, c["background"], "symbol", "mid")


@scene(1200, 760, "Business card")
def card(k):
    out = box(0, 0, 1200, 760, WALL)
    for f, x, y in ((card_front, 90, 90), (card_back, 470, 250)):
        bg, art = f(k, 640, 414)
        out += box(x + 8, y + 12, 640, 414, "#000", 4, 'opacity=".12"') + f'<g transform="translate({x} {y})">{box(0, 0, 640, 414, bg, 4)}{art}</g>'
    return out


def letter(k, w, h):
    c, t, u = k.c, k.t, w / 210
    out = k.logo(20 * u, 16 * u, 56 * u, 13 * u, c["background"])
    out += "".join(box(20 * u, (62 + i * 6.5) * u, (118 if i in (5, 11) else 170) * u, 1.3 * u, c["ink"], 0.6 * u, 'opacity=".16"') for i in range(18) if i not in (6,))
    foot = "  ·  ".join(x for x in (t["address"], t["phone"], t["url"]) if x)
    return c["background"], out + k.text(20 * u, h - 14 * u, foot, 3.1 * u, c["ink"]) + box(-k.bleed, h - 5 * u, w + 2 * k.bleed, 5 * u + k.bleed, c["primary"])


@scene(1000, 1200, "Letterhead")
def letterhead(k):
    bg, art = letter(k, 760, 1075)
    return box(0, 0, 1000, 1200, WALL) + box(128, 74, 760, 1075, "#000", 0, 'opacity=".1"') + f'<g transform="translate(120 62)">{box(0, 0, 760, 1075, bg)}{art}</g>'


@scene(1000, 560, "Email signature")
def signature(k):
    t, ink = k.t, k.c["ink"]
    out = box(0, 0, 1000, 560, "#fff") + "".join(box(70, 70 + i * 30, (760, 820, 420)[i], 12, "#d9d9d9", 6) for i in range(3))
    out += k.logo(70, 260, 180, 90, "#ffffff", "stacked" if "stacked" in k.lay else "primary") + box(290, 250, 3, 130, k.c["primary"])
    return out + k.text(324, 282, t["person"], 27, ink, "heading") + k.text(324, 314, t["role"], 18, ink) + k.text(324, 350, "  ·  ".join(x for x in (t["phone"], t["email"]) if x), 17, ink) + k.text(324, 378, t["url"], 17, k.c["primary"], bold=True)


@scene(1080, 1080, "Social post")
def post(k):
    c = k.c
    s = k.fit(k.t["headline"], 900, 330, 104)
    n = k.lines(k.t["headline"], s, 900)
    return k.photo(0, 0, 1080, 560) + box(0, 560, 1080, 520, c["background"]) + k.text(80, 650 + s * 0.45, k.t["headline"], s, c["ink"], "heading", width=900, lead=1.06) + (
        k.logo(80, 968, 240, 56, c["background"]) + k.text(1000, 1006, k.t["url"], 25, c["ink"], align="end") if n else ""
    )


@scene(1080, 1920, "Story")
def story(k):
    c, bg = k.c, k.c["primary"]
    s = k.fit(k.t["headline"], 880, 620, 132)
    out = box(0, 0, 1080, 1920, bg) + k.huge(0, 760, 1080, 1160, bg, 1.0, 0.05, 0.12) + k.logo(100, 260, 330, 84, bg)
    return out + k.text(100, 500 + s * 0.6, k.t["headline"], s, k.on(bg), "heading", width=880, lead=1.04) + k.button(100, 1470, 116, k.t["cta"] or k.t["url"], c["background"], c["ink"])


@scene(1200, 620, "Profile and cover")
def profile(k):
    c = k.c
    ib = lg.backgrounds(k.d).get(k.d.get("icon_background", "background"), c["background"])
    out = box(0, 0, 1200, 620, "#fff") + k.pattern(0, 0, 1200, 330, c["primary"], 9) + f'<circle cx="190" cy="350" r="122" fill="#fff"/><circle cx="190" cy="350" r="112" fill="{ib}"/>'
    if k.small:
        z = 78 / svg.radius(k.small)
        b = svg.bbox(k.small)
        out += svg.paths(svg.recolor(svg.place(k.small, 190 - (b[2] - b[0]) * z / 2, 350 - (b[3] - b[1]) * z / 2, z), k.way(ib)))
    return out + k.text(340, 410, k.d["name"], 42, "#111", "heading") + k.text(340, 452, k.d["tagline"], 22, "#555") + "".join(box(340, 500 + i * 26, 620 - i * 180, 11, "#dcdcdc", 5) for i in range(2))


@scene(1600, 900, "Presentation")
def slide(k):
    c, bg = k.c, k.k["background"]
    s = k.fit(k.t["headline"], 820, 420, 96)
    out = box(0, 0, 1600, 900, bg) + k.huge(960, 0, 640, 900, bg, 1.15, 0.0, 0.0) + k.logo(100, 84, 260, 60, bg)
    return out + k.text(100, 400, k.t["headline"], s, k.on(bg), "heading", width=820, lead=1.06) + k.text(100, 806, k.t["url"], 24, k.on(bg)) + box(0, 888, 1600, 12, c["accent"])


def poster_art(k, w, h):
    bg, u = k.c["primary"], w / 1000
    s = k.fit(k.t["headline"], 840 * u, 500 * u, 150 * u)
    return bg, k.huge(0, h * 0.42, w, h * 0.58, bg, 1.0, 0.1, 0.12) + k.text(80 * u, 110 * u + s * 0.8, k.t["headline"], s, k.on(bg), "heading", width=840 * u, lead=1.02) + (
        k.logo(80 * u, h - 150 * u, 330 * u, 76 * u, bg) + k.text(w - 80 * u, h - 96 * u, k.t["url"], 30 * u, k.on(bg), align="end")
    )


@scene(1100, 1300, "Poster")
def poster(k):
    bg, art = poster_art(k, 780, 1103)
    return box(0, 0, 1100, 1300, WALL) + box(170, 102, 780, 1103, "#000", 0, 'opacity=".14"') + f'<g transform="translate(160 88)">{box(0, 0, 780, 1103, bg)}{art}</g>'


@scene(1600, 900, "Billboard")
def billboard(k):
    bg = k.c["accent"] if col.contrast(k.on(k.c["accent"]), k.c["accent"]) >= 4.5 else k.c["primary"]
    s = k.fit(k.t["headline"], 800, 270, 120)
    n = k.lines(k.t["headline"], s, 800)
    out = box(0, 0, 1600, 900, "#dfe7ec") + box(0, 800, 1600, 100, "#b9c1c4") + box(430, 560, 26, 260, "#6d7478") + box(1144, 560, 26, 260, "#6d7478")
    out += box(130, 110, 1340, 470, "#4d5458") + box(142, 122, 1316, 446, bg) + k.huge(960, 122, 498, 446, bg, 1.1, 0.12, 0)
    return out + k.text(210, 345 - (n - 1) * s * 0.52 + s * 0.2, k.t["headline"], s, k.on(bg), "heading", width=800, lead=1.04) + k.logo(210, 470, 260, 58, bg)


@scene(1400, 900, "Shop front")
def sign(k):
    c, bg = k.c, k.c["primary"]
    out = box(0, 0, 1400, 900, "#d8d4cc") + box(0, 820, 1400, 80, "#b4b0a8") + box(150, 150, 1100, 160, bg) + k.logo(200, 178, 1000, 104, bg, align="mid")
    out += box(150, 330, 700, 490, "#33393b") + box(166, 346, 668, 458, "#c9d5d6") + box(880, 330, 370, 490, "#33393b") + box(900, 350, 330, 470, "#c9d5d6") + box(1196, 560, 8, 90, "#33393b")
    out += k.logo(360, 470, 280, 210, "#c9d5d6", "stacked", "mid")
    bs = c["background"]
    out += box(1250, 380, 60, 8, "#33393b") + f'<circle cx="1322" cy="450" r="66" fill="{bs}"/>' + k.logo(1284, 412, 76, 76, bs, "symbol", "mid")
    return out


@scene(1200, 900, "Packaging")
def package(k):
    a, b = k.c["primary"], k.c["background"]
    out = box(0, 0, 1200, 900, WALL) + shade(640, 790, 430, 34)
    out += f'<g transform="translate(300 250) skewY(14)">{k.pattern(0, 0, 250, 460, a, 3)}{box(0, 0, 250, 460, "#000", 0, "opacity=" + chr(34) + ".16" + chr(34))}</g>'
    out += f'<g transform="translate(550 312.3) skewY(-8)">{box(0, 0, 420, 460, b)}{k.logo(70, 100, 280, 190, b, "stacked", "mid")}{k.text(210, 372, k.d["tagline"], 22, k.c["ink"], align="mid", width=330)}{box(0, 442, 420, 18, k.c["accent"])}</g>'
    return out + f'<path d="M300 250L720 191L970 253.3L550 312.3Z" fill="{col.from_oklch(min(1, col.oklch(a)[0] + 0.07), *col.oklch(a)[1:])}"/>'


@scene(900, 1100, "Label or pouch")
def label(k):
    a, b = k.k["background"], k.c["background"]
    out = box(0, 0, 900, 1100, WALL) + shade(450, 985, 250, 26)
    out += f'<path d="M230 150H670L690 960Q450 1000 210 960Z" fill="{a}"/><path d="M230 150H670V200H230Z" fill="#000" fill-opacity=".18"/>'
    out += box(290, 330, 320, 460, b, k.d["radius"]) + k.logo(330, 370, 240, 190, b, "stacked", "mid") + box(330, 600, 240, 3, k.c["accent"])
    return out + k.text(450, 650, k.d["tagline"], 24, k.c["ink"], align="mid", width=250) + k.text(450, 760, k.d.get("net_weight", ""), 20, k.c["ink"], align="mid", bold=True)


@scene(900, 1000, "Tote bag")
def tote(k):
    b = k.c["surface"]
    out = box(0, 0, 900, 1000, "#d5d9d8") + shade(450, 925, 270)
    out += f'<path d="M330 330V200Q330 90 450 90T570 200V330" fill="none" stroke="{b}" stroke-width="26"/><path d="M200 310H700L724 920H176Z" fill="{b}"/>'
    return out + k.logo(270, 440, 360, 330, b, "stacked", "mid")


@scene(1000, 1000, "Uniform")
def shirt(k):
    a = k.k["background"]
    out = box(0, 0, 1000, 1000, WALL) + f'<path d="M370 150L190 220L90 440L220 500L270 410V880H730V410L780 500L910 440L810 220L630 150Q500 250 370 150Z" fill="{a}"/>'
    out += '<path d="M370 150Q500 250 630 150L600 138Q500 212 400 138Z" fill="#000" fill-opacity=".3"/>'
    return out + k.logo(560, 330, 130, 80, a, "symbol", "mid")


@scene(1400, 800, "Vehicle")
def van(k):
    b, a = k.c["background"], k.c["primary"]
    body = "M150 610V250Q150 190 210 190H940Q990 190 1020 230L1130 390L1230 430Q1270 446 1270 490V610Z"
    out = box(0, 0, 1400, 800, "#dfe4e6") + box(0, 650, 1400, 150, "#c3c9cb") + shade(710, 676, 590, 20)
    out += f'<clipPath id="vb"><path d="{body}"/></clipPath><path d="{body}" fill="{b}"/><g clip-path="url(#vb)">{box(150, 480, 1200, 140, a)}</g>'
    out += '<path d="M900 230H935Q965 230 985 258L1070 390H900Z" fill="#2c3437"/>' + k.logo(220, 250, 560, 170, b)
    out += k.text(720, 562, k.t["url"], 38, k.on(a), align="mid", bold=True)
    return out + "".join(f'<circle cx="{x}" cy="620" r="70" fill="#22282a"/><circle cx="{x}" cy="620" r="32" fill="#aeb6b8"/>' for x in (380, 1060))


@scene(900, 1100, "Delivery bag on a door")
def doorbag(k):
    door, bag = k.k["surface"], k.c["surface"]
    out = box(0, 0, 900, 1100, WALL) + box(120, 40, 660, 1060, door, 6)
    out += box(180, 100, 540, 250, "#000", 4, 'opacity=".14"') + box(180, 860, 540, 180, "#000", 4, 'opacity=".14"')
    out += '<path d="M330 560Q330 430 450 430Q570 430 570 560" fill="none" stroke="#0004" stroke-width="16"/>'
    out += f'<path d="M340 550Q345 438 450 438Q555 438 560 550" fill="none" stroke="{bag}" stroke-width="14"/>'
    out += '<circle cx="450" cy="424" r="26" fill="#c9ccd1"/><circle cx="450" cy="424" r="13" fill="#8b9096"/>'
    out += '<path d="M286 552H630L644 982H272Z" fill="#000" opacity=".16"/>' + f'<path d="M280 540H620L634 970H266Z" fill="{bag}"/><path d="M280 540H620L621 566H279Z" fill="#000" opacity=".08"/>'
    return out + k.logo(330, 620, 240, 210, bag, "stacked", "mid") + k.text(450, 905, k.d["tagline"], 24, k.c["ink"], align="mid", width=320)


@scene(1200, 900, "Delivery scooter")
def scooter(k):
    c, dark = k.c, "#22282b"
    out = box(0, 0, 1200, 900, "#dfe4e6") + box(0, 720, 1200, 180, "#c3c8cc") + shade(610, 768, 430, 24)
    out += "".join(f'<circle cx="{x}" cy="690" r="78" fill="{dark}"/><circle cx="{x}" cy="690" r="36" fill="#aab1b3"/>' for x in (330, 900))
    out += f'<path d="M330 690L300 560H560L600 640H730L820 380H868L905 690H845L820 560L770 700H470Z" fill="{c["primary"]}"/>'
    out += f'<path d="M330 560Q330 508 390 508H560Q590 508 590 560Z" fill="{dark}"/><path d="M838 392L790 330H870" fill="none" stroke="{dark}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>'
    out += f'<circle cx="868" cy="432" r="24" fill="{c["background"]}"/>' + box(170, 192, 330, 320, c["background"], 14) + box(170, 192, 330, 34, c["primary"], 14)
    return out + k.logo(210, 262, 250, 200, c["background"], "stacked", "mid")


@scene(1300, 1000, "Event")
def event(k):
    a, b = k.c["primary"], k.c["background"]
    out = box(0, 0, 1300, 1000, WALL) + box(0, 860, 1300, 140, FLOOR) + shade(380, 912, 260)
    s = k.fit(k.t["headline"], 330, 250, 62)
    out += box(170, 90, 420, 810, a) + k.huge(170, 480, 420, 420, a, 1.0, 0.1, 0.1) + k.logo(214, 140, 250, 70, a) + k.text(214, 300, k.t["headline"], s, k.on(a), "heading", width=330, lead=1.05)
    out += f'<path d="M800 0L930 330M1060 0L930 330" stroke="{a}" stroke-width="20" fill="none"/>' + box(764, 330, 332, 460, "#000", 16, 'opacity=".1"') + box(760, 322, 332, 460, b, 16)
    out += box(760, 322, 332, 130, k.k["background"], 16) + box(760, 420, 332, 32, k.k["background"]) + k.logo(800, 350, 252, 72, k.k["background"], align="mid")
    return out + k.text(926, 580, k.t["person"], 38, k.c["ink"], "heading", "mid") + k.text(926, 624, k.t["role"], 23, k.c["ink"], align="mid") + box(866, 690, 120, 8, k.c["accent"], 4)


@scene(1200, 900, "Wayfinding")
def wayfinding(k):
    a, fg = k.k["background"], k.k["ink"]
    out = box(0, 0, 1200, 900, WALL) + box(0, 800, 1200, 100, FLOOR) + shade(600, 842, 330) + box(300, 90, 600, 750, a) + k.logo(360, 140, 260, 64, a)
    turn = {"right": 0, "left": 180, "up": -90}
    for i, (name, way) in enumerate((k.d.get("places") or [["1", "right"], ["2", "left"], ["3", "up"]])[:4]):
        y = 330 + i * 120
        out += box(360, y - 72, 480, 2, fg, 0, 'opacity=".3"') + k.text(360, y, name, 44, fg, "heading")
        out += f'<g transform="translate(810 {y - 16}) rotate({turn.get(way, 0)})"><path d="M-22 0H18M2 -17L19 0L2 17" fill="none" stroke="{k.k["accent"]}" stroke-width="7"/></g>'
    return out


@scene(1600, 900, "Video: lower third and end card")
def video(k):
    a, b = k.c["primary"], k.c["background"]
    out = box(0, 0, 1600, 900, "#1a1d1e")
    out += f'<g transform="translate(40 225)">{k.photo(0, 0, 740, 416)}{box(40, 300, 400, 84, b)}{box(40, 300, 8, 84, k.c["accent"])}{k.text(68, 336, k.t["person"], 25, k.c["ink"], "heading")}{k.text(68, 366, k.t["role"], 17, k.c["ink"])}</g>'
    return out + f'<g transform="translate(820 225)">{box(0, 0, 740, 416, a)}{k.logo(170, 120, 400, 120, a, align="mid")}{k.text(370, 312, k.t["url"], 25, k.on(a), align="mid")}</g>'


@scene(1200, 800, "Charts")
def chart(k):
    c = k.c
    cols = k.d.get("charts") or palette.charts(k.d)
    vals = [0.42, 0.55, 0.51, 0.68, 0.74, 0.93]
    out = box(0, 0, 1200, 800, c["background"]) + k.text(80, 110, k.d.get("chart_title") or k.d["tagline"] or k.d["name"], 38, c["ink"], "heading")
    for i, v in enumerate(vals):
        h = 380 * v
        top = i == len(vals) - 1
        out += box(80 + i * 104, 620 - h, 72, h, cols[0] if top else c["ink"], min(6, k.d["radius"]), "" if top else 'opacity=".22"')
    out += k.text(80 + 5 * 104 + 36, 620 - 380 * 0.93 - 16, "93", 28, c["ink"], "heading", "mid") + box(80, 620, 592, 2, c["ink"])
    for i, h in enumerate(cols):
        y = 270 + i * 58
        out += box(800, y, 300 - i * 38, 30, h, min(4, k.d["radius"])) + k.text(1118 - i * 38, y + 22, str(30 - i * 4), 20, c["ink"])
    return out


@scene(1200, 520, "With a partner")
def cobrand(k):
    b, ink = k.c["background"], k.c["ink"]
    out = box(0, 0, 1200, 520, b) + k.logo(110, 200, 400, 110, b, align="mid") + box(599, 190, 2, 130, ink, 0, 'opacity=".4"')
    out += box(720, 205, 340, 100, "none", 0, f'stroke="{ink}" stroke-width="2" stroke-dasharray="8 8"') + k.text(890, 263, k.d.get("partner_label") or ("Aliado" if k.d.get("lang", "en").startswith("es") else "Partner"), 26, ink, align="mid")
    return out


def render(k: Kit, name: str, standalone=False) -> str:
    f, w, h, _ = SCENES[name]
    k.n = hash(name) % 10000 * 100 + id(k) % 97 * 1000000
    body = f(k)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"' + (f' width="{w}" height="{h}"' if standalone else "") + f">{body}</svg>"


def pick(d: dict, arg: str | None) -> list[str]:
    names = arg.split(",") if arg else (d.get("touchpoints") or STARTER)
    if names == ["all"]:
        return list(SCENES)
    bad = [n for n in names if n not in SCENES]
    if bad:
        raise SystemExit(f"no scene for {', '.join(bad)}. There are: {', '.join(SCENES)}")
    return names


def email_signature(d: dict, image: str) -> str:
    """Live text in one table with inline styles: what mail programs keep. Readable with images blocked."""
    e, c, t = html.escape, d["colors"], d["copy"]
    face = "font-family:" + e(f"'{d['fonts']['body']['family']}',{d['fonts']['body']['fallback']}", quote=True)
    link = lambda href, text: f'<a href="{e(href, quote=True)}" style="color:{c["primary"]};text-decoration:none">{e(text)}</a>'  # noqa: E731
    phone = link("tel:" + "".join(x for x in t["phone"] if x in "+0123456789"), t["phone"]) if t["phone"] else ""
    last = "<br>".join(x for x in (phone, link("mailto:" + t["email"], t["email"]), link("https://" + t["url"].split("://")[-1], t["url"])) if x)
    return (
        f'<!doctype html><html lang="{e(d.get("lang", "en"))}"><meta charset="utf-8"><title>{e(d["name"])}</title><body>'
        f'<table role="presentation" cellpadding="0" cellspacing="0" style="{face};font-size:14px;line-height:20px;color:{c["ink"]}"><tr>'
        f'<td style="padding-right:16px;border-right:2px solid {c["primary"]}"><img src="{e(image, quote=True)}" width="96" alt="{e(d["name"], quote=True)}" style="display:block;border:0"></td>'
        f'<td style="padding-left:16px"><strong style="font-size:16px">{e(t["person"])}</strong><br>{e(t["role"])}<br>{last}</td></tr></table></body></html>\n'
    )


ES = {
    "Website": "Sitio web",
    "App and home screen": "App y pantalla de inicio",
    "Business card": "Tarjeta",
    "Letterhead": "Hoja membretada",
    "Email signature": "Firma de correo",
    "Social post": "Publicación",
    "Story": "Historia",
    "Profile and cover": "Perfil y portada",
    "Presentation": "Presentación",
    "Poster": "Afiche",
    "Billboard": "Valla",
    "Shop front": "Tienda",
    "Packaging": "Empaque",
    "Label or pouch": "Etiqueta o bolsa",
    "Tote bag": "Bolsa de tela",
    "Uniform": "Uniforme",
    "Vehicle": "Vehículo",
    "Event": "Evento",
    "Wayfinding": "Señalética",
    "Video: lower third and end card": "Video: rótulo y cierre",
    "Charts": "Gráficos",
    "With a partner": "Junto a otra marca",
    "Delivery bag on a door": "Bolsa colgada en la puerta",
    "Delivery scooter": "Moto de reparto",
}


def title(name: str, lang: str) -> str:
    return ES[SCENES[name][3]] if lang.startswith("es") else SCENES[name][3]


def board(designs: list[dict], names: list[str]) -> str:
    kits = [Kit(d) for d in designs]
    e = html.escape
    heads = ""
    for i, d in enumerate(designs):
        chips = "".join(f'<i style="background:{d["colors"][r]}"></i>' for r in bs_design.ROLES)
        idea = d.get("idea", "") if len(designs) > 1 else ""  # one design = a showcase, and the client reads it
        heads += f"<header><h2>{chr(65 + i) + '. ' if len(designs) > 1 else ''}{e(d.get('concept') or d['name'])}</h2><p>{e(idea)}</p><div class=chips>{chips}</div></header>"
    lang = designs[0].get("lang", "en")
    rows = "".join(
        f"<h3>{e(title(n, lang))}</h3>" + "".join(f"<figure>{render(k, n)}</figure>" for k in kits) for n in names
    )
    fonts = "".join(dict.fromkeys(bs_design.font_css(d) for d in designs))
    return (
        f'<!doctype html><html lang="{e(designs[0].get("lang", "en"))}"><meta charset="utf-8">{INTERNAL}<meta name="viewport" content="width=device-width"><title>{e(designs[0]["name"])}: internal check</title><style>{fonts}'
        f"body{{margin:0;padding:40px;background:#f4f4f2;color:#1b1b1b;font:16px/1.5 system-ui,sans-serif}}main{{display:grid;gap:28px;grid-template-columns:repeat({len(designs)},minmax(0,1fr));max-width:{max(1100, 760 * len(designs))}px;margin:auto}}"
        "h2{margin:0;font-size:28px}h3{grid-column:1/-1;margin:28px 0 -12px;font-size:15px;color:#666;font-weight:600}header p{margin:6px 0 12px;max-width:52ch}"
        ".chips{display:flex;gap:6px}.chips i{width:44px;height:28px;border-radius:4px;border:1px solid #0002}figure{margin:0}figure svg{display:block;width:100%;height:auto}"
        f"@media(max-width:700px){{main{{grid-template-columns:1fr}}}}</style><p>Internal check of the system. Not for presenting: the client sees the photographs.</p><main>{heads}{rows}</main></html>\n"
    )


PIECES = {"card": ((85, 55), [card_front, card_back]), "letterhead": ((210, 297), [letter]), "poster": ((297, 420), [poster_art])}


def print_piece(d: dict, name: str, size: tuple[float, float] | None, out: Path, cmyk: bool) -> Path:
    (w, h), sides = PIECES[name]
    w, h = size or (w, h)
    bleed, mark, u = 3, 8, 10  # mm, mm, drawing units per mm
    m = bleed + mark
    k, pages = Kit(d), ""
    k.bleed = bleed * u
    for i, f in enumerate(sides):
        k.n = i * 1000
        bg, art = f(k, w * u, h * u)
        cuts = ""
        for x in (m, m + w):
            cuts += f'<path d="M{x * u} 0V{(mark - 1) * u}M{x * u} {(m + h + bleed + 1) * u}V{(h + 2 * m) * u}" stroke="#000" stroke-width="1"/>'
        for y in (m, m + h):
            cuts += f'<path d="M0 {y * u}H{(mark - 1) * u}M{(m + w + bleed + 1) * u} {y * u}H{(w + 2 * m) * u}" stroke="#000" stroke-width="1"/>'
        pages += (
            f'<svg xmlns="http://www.w3.org/2000/svg" style="width:{w + 2 * m}mm;height:{h + 2 * m}mm" viewBox="0 0 {(w + 2 * m) * u} {(h + 2 * m) * u}">'
            f'{box(mark * u, mark * u, (w + 2 * bleed) * u, (h + 2 * bleed) * u, bg)}<g transform="translate({m * u} {m * u})">{art}</g>{cuts}</svg>'
        )
    src = out / f"{name}-print.html"
    src.write_text(
        f'<!doctype html><meta charset="utf-8"><style>{bs_design.font_css(d)}@page{{size:{w + 2 * m}mm {h + 2 * m}mm;margin:0}}body{{margin:0}}svg{{display:block;break-after:page}}svg:last-child{{break-after:auto}}</style>{pages}',
        encoding="utf-8",
    )
    pdf = out / f"{name}-{w:g}x{h:g}mm-bleed3.pdf"
    bs_render.html_to_pdf(src, pdf)
    src.unlink()
    if cmyk:
        if not shutil.which("gs"):
            print("skipped CMYK: needs Ghostscript (gs)")
            return pdf
        done = pdf.with_name(pdf.stem + "-cmyk.pdf")
        subprocess.run(["gs", "-q", "-dNOPAUSE", "-dBATCH", "-dSAFER", "-sDEVICE=pdfwrite", "-sColorConversionStrategy=CMYK", "-dProcessColorModel=/DeviceCMYK",
                        "-dEmbedAllFonts=true", f"-sOutputFile={done}", str(pdf)], check=True)  # fmt: skip
        return done
    return pdf


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["board", "export", "print", "list", "signature"])
    ap.add_argument("designs", nargs="*")
    ap.add_argument("--scenes")
    ap.add_argument("--image", help="signature: public https address of the logo PNG; mail programs do not show SVG or attached files")
    ap.add_argument("--pieces", default="card,letterhead,poster")
    ap.add_argument("--size", help="trim size in mm, e.g. 89x51; with one piece")
    ap.add_argument("--cmyk", action="store_true")
    ap.add_argument("--png", action="store_true")
    ap.add_argument("-o", "--out")
    a = ap.parse_args(argv)
    if a.cmd == "list":
        print("\n".join(f"{n:12} {v[3]}" for n, v in SCENES.items()))
        return 0
    if not a.designs:
        ap.error("needs at least one design.json")
    ds = [bs_design.load(p) for p in a.designs]
    if a.cmd == "signature":
        if not (a.image or "").startswith("https://"):
            ap.error("signature needs --image https://… (the logo PNG, already online)")
        out = Path(a.out or "signature.html")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(email_signature(ds[0], a.image), encoding="utf-8")
        bs_design.stamp(ds[0], out)
        print(out)
        return 0
    names = pick(ds[0], a.scenes)
    if a.cmd == "board":
        out = Path(a.out or "board.html")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(board(ds, names), encoding="utf-8")
        bs_design.stamp(ds[0], out)
        print(out)
        if a.png:
            wide = max(1180, 760 * len(ds) + 80)
            col_w = (wide - 80 - 28 * (len(ds) - 1)) / len(ds)
            tall = 260 + sum(col_w * SCENES[n][2] / SCENES[n][1] + 110 for n in names)
            try:
                bs_render.html_to_png(out, out.with_suffix(".png"), wide, round(tall))
                print(out.with_suffix(".png"))
            except bs_render.NoRenderer as e:
                print(f"skipped PNG: {e}")
        return 0
    out = Path(a.out or "applications")
    out.mkdir(parents=True, exist_ok=True)
    if a.cmd == "export":
        k = Kit(ds[0])
        for n in names:
            (out / f"{lg.slugify(ds[0]['name'])}-{n}.svg").write_text(render(k, n, True), encoding="utf-8")
            bs_design.stamp(ds[0], out / f"{lg.slugify(ds[0]['name'])}-{n}.svg")
        print(f"{len(names)} SVG -> {out}")
        return 0
    size = tuple(float(v) for v in a.size.split("x")) if a.size else None
    pieces = a.pieces.split(",")
    if size and len(pieces) > 1:
        ap.error("--size goes with a single piece")
    for p in pieces:
        try:
            made = print_piece(ds[0], p, size, out, a.cmyk)
            bs_design.stamp(ds[0], made)
            print(made)
        except bs_render.NoRenderer as e:
            print(f"FAIL {p}: {e}")
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
