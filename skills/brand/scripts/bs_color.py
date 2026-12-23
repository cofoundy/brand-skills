"""Color maths shared by the brand scripts. Standard library only.

sRGB <-> OKLab/OKLCH (Björn Ottosson, 2020), WCAG 2.x contrast, and colour-vision simulation
(Machado, Oliveira & Fernandes, 2009, severity 1.0).
"""

from __future__ import annotations

import math
from functools import lru_cache

CVD = {
    "deuteranopia": (
        (0.367322, 0.860646, -0.227968),
        (0.280085, 0.672501, 0.047413),
        (-0.011820, 0.042940, 0.968881),
    ),
    "protanopia": (
        (0.152286, 1.052583, -0.204868),
        (0.114503, 0.786281, 0.099216),
        (-0.003882, -0.048116, 1.051998),
    ),
    "tritanopia": (
        (1.255528, -0.076749, -0.178779),
        (-0.078411, 0.930809, 0.147602),
        (0.004733, 0.691367, 0.303900),
    ),
}


def norm(h: str) -> str:
    """'#abc' or 'AABBCC' -> '#aabbcc'. Raises ValueError on anything else."""
    s = h.strip().lstrip("#").lower()
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6 or any(c not in "0123456789abcdef" for c in s):
        raise ValueError(f"not a hex colour: {h!r}")
    return "#" + s


def rgb(h: str) -> tuple[float, float, float]:
    h = norm(h)
    return tuple(int(h[i : i + 2], 16) / 255 for i in (1, 3, 5))  # type: ignore[return-value]


def to_hex(c) -> str:
    return "#" + "".join(f"{round(max(0.0, min(1.0, x)) * 255):02x}" for x in c)


def lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def gam(c: float) -> float:
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def oklab(h: str) -> tuple[float, float, float]:
    r, g, b = (lin(c) for c in rgb(h))
    lms = (
        0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b,
        0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b,
        0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b,
    )
    x, y, z = (math.copysign(abs(v) ** (1 / 3), v) for v in lms)
    return (
        0.2104542553 * x + 0.7936177850 * y - 0.0040720468 * z,
        1.9779984951 * x - 2.4285922050 * y + 0.4505937099 * z,
        0.0259040371 * x + 0.7827717662 * y - 0.8086757660 * z,
    )


def oklch(h: str) -> tuple[float, float, float]:
    L, a, b = oklab(h)
    return L, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360


def from_oklch(L: float, C: float, hue: float) -> str:
    """Out-of-gamut colours lose chroma until they fit sRGB; lightness and hue are kept."""
    while True:
        a, b = C * math.cos(math.radians(hue)), C * math.sin(math.radians(hue))
        x = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
        y = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
        z = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
        out = (
            4.0767416621 * x - 3.3077115913 * y + 0.2309699292 * z,
            -1.2684380046 * x + 2.6097574011 * y - 0.3413193965 * z,
            -0.0041960863 * x - 0.7034186147 * y + 1.7076147010 * z,
        )
        if C <= 0 or all(-1e-4 <= v <= 1.0001 for v in out):
            return to_hex(gam(v) for v in out)
        C = max(0.0, C - 0.002)


def luminance(h: str) -> float:
    r, g, b = (lin(c) for c in rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def distance(a: str, b: str) -> float:
    return math.dist(oklab(a), oklab(b))


def simulate(h: str, kind: str) -> str:
    c = [lin(x) for x in rgb(h)]
    return to_hex(gam(sum(m * v for m, v in zip(row, c))) for row in CVD[kind])


# Solid-ink colours of coated offset printing, as sRGB (published SWOP approximations). Tints are mixed
# with the Demichel weights in Yule-Nielsen space (n=2), the usual model for halftone dots.
_INKS = {
    "": (255, 255, 255), "c": (0, 174, 239), "m": (236, 0, 140), "y": (255, 242, 0),
    "cm": (46, 49, 146), "cy": (0, 166, 81), "my": (237, 28, 36), "cmy": (54, 54, 57),
}  # fmt: skip
_BLACK = (35, 31, 32)


def print_preview(c: float, m: float, y: float, k: float) -> str:
    """Approximate screen colour of a CMYK mix (0-100 each)."""
    c, m, y, k = (v / 100 for v in (c, m, y, k))
    out = []
    for i in range(3):
        total = 0.0
        for name, ink in _INKS.items():
            w = (c if "c" in name else 1 - c) * (m if "m" in name else 1 - m) * (y if "y" in name else 1 - y)
            for part, scale in ((1 - k, 1.0), (k, lin(_BLACK[i] / 255))):
                total += w * part * math.sqrt(lin(ink[i] / 255) * scale)
        out.append(gam(total * total))
    return to_hex(out)


@lru_cache(maxsize=512)
def cmyk(h: str) -> tuple[int, int, int, int]:
    """Closest ink mix for a screen colour. An estimate to brief the printer, never a proofed value."""
    r, g, b = rgb(h)
    if max(r, g, b) < 0.02:
        return 0, 0, 0, 100
    k0 = 1 - max(r, g, b)
    best = [round(100 * (1 - v - k0) / (1 - k0)) for v in (r, g, b)] + [round(60 * k0)]
    target = oklab(h)
    cost = lambda v: math.dist(oklab(print_preview(*v)), target) + 0.00002 * sum(v)  # noqa: E731
    score = cost(best)
    for step in (24, 12, 6, 3, 1):
        moved = True
        while moved:
            moved = False
            for i in range(4):
                for s in (step, -step):
                    v = [*best]
                    v[i] = max(0, min(100, v[i] + s))
                    if (n := cost(v)) < score - 1e-9:
                        best, score, moved = v, n, True
    return tuple(best)  # type: ignore[return-value]


def print_shift(h: str) -> float:
    """OKLab distance between the screen colour and its best print match; > 0.06 looks visibly duller."""
    return distance(h, print_preview(*cmyk(h)))


def best_text(bg: str, *candidates: str) -> str:
    return max(candidates or ("#ffffff", "#000000"), key=lambda c: contrast(c, bg))
