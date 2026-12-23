"""Vector geometry for logos: read a flat SVG, measure it, recolour it, write SVG, PDF and EPS.

Standard library only. A logo that ships is made of filled shapes, so anything that is not one
(live text, strokes, gradients, images, masks) is reported in `Drawing.issues`, not guessed at.
"""

from __future__ import annotations

import math
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

import bs_color as col

NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
CMD = re.compile(r"([MmLlHhVvCcSsQqTtAaZz])([^MmLlHhVvCcSsQqTtAaZz]*)")
NAMED = {"black": "#000000", "white": "#ffffff"}
GROUPS = {"symbol": "symbol", "icon": "symbol", "wordmark": "wordmark", "submark": "submark"}
IDENTITY = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


@dataclass
class Shape:
    subpaths: list  # each: [start, [(p1, p2, p3), ...], closed]; lines are cubics
    fill: str
    group: str = ""
    evenodd: bool = False

    def map(self, f) -> Shape:
        subs = [[f(s), [tuple(f(p) for p in c) for c in cs], z] for s, cs, z in self.subpaths]
        return Shape(subs, self.fill, self.group, self.evenodd)

    def d(self, nd: int = 3) -> str:
        n = lambda v: f"{round(v, nd):g}"  # noqa: E731
        out = []
        for start, curves, closed in self.subpaths:
            out.append(f"M{n(start[0])} {n(start[1])}")
            cur = start
            for a, b, c in curves:
                if _straight(cur, a, b, c):
                    out.append(f"L{n(c[0])} {n(c[1])}")
                else:
                    out.append("C" + " ".join(f"{n(p[0])} {n(p[1])}" for p in (a, b, c)))
                cur = c
            if closed:
                out.append("Z")
        return "".join(out)


@dataclass
class Drawing:
    shapes: list
    issues: list = field(default_factory=list)
    viewbox: tuple = (0, 0, 0, 0)

    def group(self, name: str) -> list:
        return [s for s in self.shapes if s.group == name]


def _straight(p0, a, b, c) -> bool:
    ln = math.dist(p0, c)
    if ln < 1e-9:
        return math.dist(p0, a) < 1e-9 and math.dist(p0, b) < 1e-9
    off = lambda p: abs((c[0] - p0[0]) * (p0[1] - p[1]) - (p0[0] - p[0]) * (c[1] - p0[1])) / ln  # noqa: E731
    dot = lambda p: (p[0] - p0[0]) * (c[0] - p0[0]) + (p[1] - p0[1]) * (c[1] - p0[1])  # noqa: E731
    return all(off(p) < 1e-4 and -1e-6 <= dot(p) <= ln * ln + 1e-6 for p in (a, b))


def _line(p, q):
    t = lambda k: (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k)  # noqa: E731
    return (t(1 / 3), t(2 / 3), q)


def _arc(p0, rx, ry, rot, large, sweep, p1):
    """SVG elliptical arc -> cubics (SVG 1.1, appendix F.6)."""
    if p0 == p1:
        return []
    rx, ry = abs(rx), abs(ry)
    if rx == 0 or ry == 0:
        return [_line(p0, p1)]
    ph = math.radians(rot)
    c, s = math.cos(ph), math.sin(ph)
    dx, dy = (p0[0] - p1[0]) / 2, (p0[1] - p1[1]) / 2
    x, y = c * dx + s * dy, -s * dx + c * dy
    lam = (x / rx) ** 2 + (y / ry) ** 2
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    den = (rx * y) ** 2 + (ry * x) ** 2
    k = math.sqrt(max(0.0, (rx * ry) ** 2 / den - 1)) * (-1 if large == sweep else 1)
    cxp, cyp = k * rx * y / ry, -k * ry * x / rx
    cx = c * cxp - s * cyp + (p0[0] + p1[0]) / 2
    cy = s * cxp + c * cyp + (p0[1] + p1[1]) / 2
    t0 = math.atan2((y - cyp) / ry, (x - cxp) / rx)
    dt = math.atan2((-y - cyp) / ry, (-x - cxp) / rx) - t0
    if sweep and dt < 0:
        dt += 2 * math.pi
    elif not sweep and dt > 0:
        dt -= 2 * math.pi
    n = max(1, math.ceil(abs(dt) / (math.pi / 2) - 1e-9))
    h = dt / n
    a = 4 / 3 * math.tan(h / 4)
    pt = lambda u, v: (cx + c * rx * u - s * ry * v, cy + s * rx * u + c * ry * v)  # noqa: E731
    out = []
    for i in range(n):
        u, v = t0 + i * h, t0 + (i + 1) * h
        out.append(
            (
                pt(math.cos(u) - a * math.sin(u), math.sin(u) + a * math.cos(u)),
                pt(math.cos(v) + a * math.sin(v), math.sin(v) - a * math.cos(v)),
                pt(math.cos(v), math.sin(v)),
            )
        )
    return out


def _arc_args(text: str) -> list[float]:
    """Arc flags may be glued to the next number ('a5 5 0 0110 0')."""
    out, i = [], 0
    text = text.strip()
    while i < len(text):
        if text[i] in " ,\t\n\r":
            i += 1
            continue
        if len(out) % 7 in (3, 4):
            if text[i] not in "01":
                raise ValueError(f"bad arc flag in {text!r}")
            out.append(float(text[i]))
            i += 1
            continue
        m = NUM.match(text, i)
        if not m:
            raise ValueError(f"bad arc in {text!r}")
        out.append(float(m.group()))
        i = m.end()
    return out


def parse_path(d: str) -> list:
    subs: list = []
    cur = start = (0.0, 0.0)
    ctrl, prev = None, ""

    def add(curve):
        nonlocal cur
        if not subs or subs[-1][2]:
            subs.append([cur, [], False])
        subs[-1][1].append(curve)
        cur = curve[2]

    for op, args in CMD.findall(d):
        up, rel = op.upper(), op.islower()
        v = _arc_args(args) if up == "A" else [float(x) for x in NUM.findall(args)]
        if up == "Z":
            if subs:
                subs[-1][2] = True
            cur, prev, ctrl = start, "Z", None
            continue
        size = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7}[up]
        if not v or len(v) % size:
            raise ValueError(f"bad path segment {op}{args!r}")
        for i in range(0, len(v), size):
            s = v[i : i + size]
            ox, oy = cur if rel else (0.0, 0.0)
            pts = [(s[j] + ox, s[j + 1] + oy) for j in range(0, size - size % 2, 2)] if up not in "HVA" else []
            if up == "M" and i == 0:
                cur = start = pts[0]
                subs.append([cur, [], False])
            elif up in "ML":
                add(_line(cur, pts[0]))
            elif up == "H":
                add(_line(cur, (s[0] + ox, cur[1])))
            elif up == "V":
                add(_line(cur, (cur[0], s[0] + oy)))
            elif up in "CS":
                if up == "S":
                    first = (2 * cur[0] - ctrl[0], 2 * cur[1] - ctrl[1]) if prev in "CS" and ctrl else cur
                    pts = [first, *pts]
                ctrl = pts[1]
                add(tuple(pts))
            elif up in "QT":
                if up == "T":
                    q = (2 * cur[0] - ctrl[0], 2 * cur[1] - ctrl[1]) if prev in "QT" and ctrl else cur
                    pts = [q, *pts]
                q, e = pts
                ctrl = q
                mix = lambda p: (p[0] + 2 / 3 * (q[0] - p[0]), p[1] + 2 / 3 * (q[1] - p[1]))  # noqa: E731, B023
                add((mix(cur), mix(e), e))
            elif up == "A":
                for c in _arc(cur, s[0], s[1], s[2], bool(s[3]), bool(s[4]), (s[5] + ox, s[6] + oy)):
                    add(c)
            prev = up
            if up not in "CSQT":
                ctrl = None
    return [s for s in subs if s[1]]


def _mul(a, b):
    return (
        a[0] * b[0] + a[2] * b[1],
        a[1] * b[0] + a[3] * b[1],
        a[0] * b[2] + a[2] * b[3],
        a[1] * b[2] + a[3] * b[3],
        a[0] * b[4] + a[2] * b[5] + a[4],
        a[1] * b[4] + a[3] * b[5] + a[5],
    )


def _transform(text: str):
    m = IDENTITY
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", text or ""):
        v = [float(x) for x in NUM.findall(args)]
        if name == "matrix":
            t = tuple(v)
        elif name == "translate":
            t = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0)
        elif name == "scale":
            t = (v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0)
        elif name == "rotate":
            c, s = math.cos(math.radians(v[0])), math.sin(math.radians(v[0]))
            t = (c, s, -s, c, 0, 0)
            if len(v) == 3:
                t = _mul(_mul((1, 0, 0, 1, v[1], v[2]), t), (1, 0, 0, 1, -v[1], -v[2]))
        elif name in ("skewX", "skewY"):
            k = math.tan(math.radians(v[0]))
            t = (1, 0, k, 1, 0, 0) if name == "skewX" else (1, k, 0, 1, 0, 0)
        else:
            continue
        m = _mul(m, t)
    return m


def _primitive(tag: str, e) -> str | None:
    g = lambda k, dflt=0.0: float(NUM.match(e.get(k, "") or str(dflt)).group())  # noqa: E731
    if tag == "path":
        return e.get("d", "")
    if tag == "rect":
        x, y, w, h = g("x"), g("y"), g("width"), g("height")
        rx = g("rx", e.get("ry", 0) or 0)
        ry = g("ry", rx)
        rx, ry = min(rx, w / 2), min(ry, h / 2)
        if rx <= 0 or ry <= 0:
            return f"M{x} {y}H{x + w}V{y + h}H{x}Z"
        a = f"A{rx} {ry} 0 0 1 "
        return (
            f"M{x + rx} {y}H{x + w - rx}{a}{x + w} {y + ry}V{y + h - ry}{a}{x + w - rx} {y + h}"
            f"H{x + rx}{a}{x} {y + h - ry}V{y + ry}{a}{x + rx} {y}Z"
        )
    if tag in ("circle", "ellipse"):
        cx, cy = g("cx"), g("cy")
        rx, ry = (g("r"), g("r")) if tag == "circle" else (g("rx"), g("ry"))
        return f"M{cx - rx} {cy}A{rx} {ry} 0 1 1 {cx + rx} {cy}A{rx} {ry} 0 1 1 {cx - rx} {cy}Z"
    if tag == "polygon":
        v = NUM.findall(e.get("points", ""))
        return "M" + "L".join(f"{v[i]} {v[i + 1]}" for i in range(0, len(v) - 1, 2)) + "Z"
    return None


def read(text: str) -> Drawing:
    root = ET.fromstring(text)
    vb = tuple(float(x) for x in NUM.findall(root.get("viewBox", "")))
    out = Drawing([], [], vb if len(vb) == 4 else (0, 0, 0, 0))
    if len(vb) != 4:
        out.issues.append("no viewBox")
    skip = {"title", "desc", "metadata", "defs", "style"}

    def walk(e, m, fill, rule, group):
        tag = e.tag.rsplit("}", 1)[-1] if isinstance(e.tag, str) else "comment"
        if tag == "comment" or tag in skip:
            if tag == "defs" and len(e):
                out.issues.append("has <defs> (gradients, masks or symbols): flatten it")
            if tag == "style":
                out.issues.append("has a <style> block: put each fill on its own shape")
            return
        css = dict(p.split(":", 1) for p in e.get("style", "").replace(" ", "").split(";") if ":" in p)
        at = lambda k: css.get(k) or e.get(k)  # noqa: E731
        if at("display") == "none":
            return
        fill, rule = at("fill") or fill, at("fill-rule") or rule
        if (at("stroke") or "none") != "none":
            out.issues.append(f"<{tag}> has a stroke: expand it to a filled outline")
        for k in ("opacity", "fill-opacity"):
            if at(k) and float(at(k)) < 1:
                out.issues.append(f"<{tag}> uses {k}: use a solid colour")
        for k in ("filter", "mask", "clip-path"):
            if at(k):
                out.issues.append(f"<{tag}> uses {k}: cut the real shape")
        m = _mul(m, _transform(e.get("transform", "")))
        group = GROUPS.get(e.get("id", ""), group)
        if tag in ("text", "image", "use", "foreignObject"):
            out.issues.append(f"<{tag}> is not a drawn shape" + (": convert the name to curves" if tag == "text" else ""))
            return
        d = _primitive(tag, e)
        if d and fill != "none":
            if fill.startswith("url("):
                out.issues.append(f"<{tag}> uses a gradient or pattern fill")
                fill = "#000000"
            f = (lambda p, m=m: (m[0] * p[0] + m[2] * p[1] + m[4], m[1] * p[0] + m[3] * p[1] + m[5]))  # noqa: E731
            try:
                color = col.norm(NAMED.get(fill, fill))
            except ValueError:
                out.issues.append(f"<{tag}> fill {fill!r} is not a hex colour")
                color = "#000000"
            out.shapes.append(Shape(parse_path(d), color, group, rule == "evenodd").map(f))
        for child in e:
            walk(child, m, fill, rule, group)

    walk(root, IDENTITY, "#000000", "nonzero", "")
    out.issues = list(dict.fromkeys(out.issues))
    return out


def bbox(shapes) -> tuple[float, float, float, float]:
    xs, ys = [], []
    for sh in shapes:
        for start, curves, _ in sh.subpaths:
            cur = start
            xs.append(start[0])
            ys.append(start[1])
            for a, b, c in curves:
                for ax, acc in ((0, xs), (1, ys)):
                    acc.append(c[ax])
                    acc.extend(_extrema(cur[ax], a[ax], b[ax], c[ax]))
                cur = c
    if not xs:
        raise ValueError("nothing drawn")
    return min(xs), min(ys), max(xs), max(ys)


def _extrema(p0, p1, p2, p3):
    a, b, c = -p0 + 3 * p1 - 3 * p2 + p3, 2 * (p0 - 2 * p1 + p2), p1 - p0
    if abs(a) < 1e-12:
        ts = [-c / b] if abs(b) > 1e-12 else []
    else:
        disc = b * b - 4 * a * c
        ts = [(-b + s * math.sqrt(disc)) / (2 * a) for s in (1, -1)] if disc >= 0 else []
    at = lambda t: (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t**3 * p3  # noqa: E731
    return [at(t) for t in ts if 0 < t < 1]


def radius(shapes) -> float:
    """Radius of the circle centred on the bounding box that contains every point (sampled)."""
    x0, y0, x1, y1 = bbox(shapes)
    c, r = ((x0 + x1) / 2, (y0 + y1) / 2), 0.0
    for sh in shapes:
        for start, curves, _ in sh.subpaths:
            cur = start
            for a, b, e in curves:
                for i in range(1, 13):
                    t = i / 12
                    w = ((1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t**3)
                    p = tuple(sum(k * q[ax] for k, q in zip(w, (cur, a, b, e))) for ax in (0, 1))
                    r = max(r, math.dist(c, p))
                cur = e
    return r


def place(shapes, x: float, y: float, k: float = 1.0) -> list:
    """Scale by k and move so the bounding box starts at (x, y)."""
    x0, y0, _, _ = bbox(shapes)
    return [s.map(lambda p: ((p[0] - x0) * k + x, (p[1] - y0) * k + y)) for s in shapes]


def recolor(shapes, mapping) -> list:
    pick = mapping if callable(mapping) else lambda c: mapping.get(c, c)
    return [Shape(s.subpaths, pick(s.fill), s.group, s.evenodd) for s in shapes]


def paths(shapes) -> str:
    return "".join(
        f'<path d="{s.d()}" fill="{s.fill}"' + (' fill-rule="evenodd"' if s.evenodd else "") + "/>" for s in shapes
    )


def to_svg(shapes, w: float, h: float, bg: str | None = None, title: str = "") -> str:
    esc = title.replace("&", "&amp;").replace("<", "&lt;")
    head = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" role="img">'
    head += f"<title>{esc}</title>" if title else ""
    body = f'<rect width="{w:g}" height="{h:g}" fill="{bg}"/>' if bg else ""
    for g in dict.fromkeys(s.group for s in shapes):
        inner = paths([s for s in shapes if s.group == g])
        body += f'<g id="{g}">{inner}</g>' if g else inner
    return head + body + "</svg>\n"


def _ops(shapes, h: float, k: float, ink, eps: bool) -> str:
    n = lambda v: f"{v:.3f}".rstrip("0").rstrip(".") or "0"  # noqa: E731
    pt = lambda p: f"{n(p[0] * k)} {n((h - p[1]) * k)}"  # noqa: E731
    mv, ln, cv, cl = ("moveto", "lineto", "curveto", "closepath") if eps else ("m", "l", "c", "h")
    out = []
    for s in shapes:
        out.append(" ".join(n(v / 100) for v in ink(s.fill)) + (" setcmykcolor newpath" if eps else " k"))
        for start, curves, closed in s.subpaths:
            out.append(f"{pt(start)} {mv}")
            cur = start
            for a, b, c in curves:
                out.append(f"{pt(c)} {ln}" if _straight(cur, a, b, c) else f"{pt(a)} {pt(b)} {pt(c)} {cv}")
                cur = c
            if closed:
                out.append(cl)
        out.append(("eofill" if s.evenodd else "fill") if eps else ("f*" if s.evenodd else "f"))
    return "\n".join(out)


def to_eps(shapes, w: float, h: float, width_pt: float = 360, ink=col.cmyk, title: str = "logo") -> bytes:
    k = width_pt / w
    safe = re.sub(r"[^\x20-\x7e]", "?", title)
    return (
        f"%!PS-Adobe-3.0 EPSF-3.0\n%%BoundingBox: 0 0 {math.ceil(w * k)} {math.ceil(h * k)}\n"
        f"%%HiResBoundingBox: 0 0 {w * k:.3f} {h * k:.3f}\n%%Title: {safe}\n%%LanguageLevel: 2\n"
        f"%%DocumentProcessColors: Cyan Magenta Yellow Black\n%%EndComments\n"
        f"{_ops(shapes, h, k, ink, True)}\nshowpage\n%%EOF\n"
    ).encode("ascii")


def to_pdf(shapes, w: float, h: float, width_pt: float = 360, ink=col.cmyk) -> bytes:
    """One-page vector PDF in DeviceCMYK."""
    k = width_pt / w
    body = _ops(shapes, h, k, ink, False).encode("ascii")
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {w * k:.3f} {h * k:.3f}] /Resources << >> /Contents 4 0 R >>".encode(),
        b"<< /Length %d >>\nstream\n" % len(body) + body + b"\nendstream",
    ]
    out, at = bytearray(b"%PDF-1.4\n"), []
    for i, o in enumerate(objs, 1):
        at.append(len(out))
        out += b"%d 0 obj\n" % i + o + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 5\n0000000000 65535 f \n" + b"".join(b"%010d 00000 n \n" % a for a in at)
    out += b"trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % xref
    return bytes(out)
