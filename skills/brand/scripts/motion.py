#!/usr/bin/env python3
"""motion.py - the logo moving, and the motion rules behind it. Standard library only.

  motion.py design.json -o DIR [--style rise|assemble|wipe] [--ms 1200] [--on background] [--video]

Writes logo-reveal.svg (animated, plays once, still for readers who ask for reduced motion),
motion.json (durations and curves for the product team) and, with --video, logo-reveal.mp4 and .gif
(needs a PNG renderer and ffmpeg).
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import bs_design
import bs_render
import bs_svg as svg
from logo import backgrounds, colorways, layouts, pairs

TOKENS = {
    "duration": {"instant": 100, "quick": 180, "base": 280, "slow": 480, "brand": 1200},
    "easing": {"enter": [0.16, 1, 0.3, 1], "exit": [0.7, 0, 0.84, 0], "move": [0.65, 0, 0.35, 1]},
    "rules": [
        "Things enter with `enter`, leave with `exit` in two thirds of the time.",
        "One element leads; the rest follow within 80 ms steps.",
        "Nothing loops next to text people read. Nothing flashes more than 3 times per second.",
        "With prefers-reduced-motion, fade in 100 ms or show the final state.",
    ],
}


def ease(t: float) -> float:
    return 1 - (1 - max(0.0, min(1.0, t))) ** 4


def steps(shapes, style: str, ms: int) -> list[tuple[int, int]]:
    """(delay, duration) per shape: the symbol leads, the name follows."""
    n = len(shapes)
    gap = min(90, 0.35 * ms / max(1, n - 1)) if n > 1 else 0
    return [(round(i * gap), round(ms - gap * (n - 1))) for i in range(n)]


def offset(i: int, style: str, size: float) -> tuple[float, float]:
    if style == "assemble":
        return [(-1, 0), (0, -1), (1, 0), (0, 1)][i % 4][0] * size, [(-1, 0), (0, -1), (1, 0), (0, 1)][i % 4][1] * size
    return (0, size) if style == "rise" else (-size, 0)


def units(shapes) -> list[list]:
    """Symbol shapes move one by one; the name moves as a single piece."""
    sym = [[s] for s in shapes if s.group != "wordmark"]
    word = [s for s in shapes if s.group == "wordmark"]
    return sym + ([word] if word else [])


def animated(us, W, H, bg, style, ms, title) -> str:
    size = 0.12 * H
    css = ["@keyframes in{from{opacity:0;transform:translate(var(--x),var(--y))}to{opacity:1;transform:none}}"]
    body = []
    for i, ((delay, dur), u) in enumerate(zip(steps(us, style, ms), us)):
        x, y = offset(i, style, size)
        css.append(f".u{i}{{--x:{x:.1f}px;--y:{y:.1f}px;animation:in {dur}ms cubic-bezier(.16,1,.3,1) {delay}ms both}}")
        body.append(f'<g class="u{i}">{svg.paths(u)}</g>')
    css.append("@media(prefers-reduced-motion:reduce){g{animation:none!important}}")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:g} {H:g}" role="img"><title>{title}</title><style>{"".join(css)}</style>'
        f'<rect width="{W:g}" height="{H:g}" fill="{bg}"/>{"".join(body)}</svg>\n'
    )


def frame(us, W, H, bg, style, ms, t) -> str:
    body = []
    for i, ((delay, dur), u) in enumerate(zip(steps(us, style, ms), us)):
        k = ease((t - delay) / dur)
        x, y = (v * (1 - k) for v in offset(i, style, 0.12 * H))
        body.append(f'<g transform="translate({x:.2f} {y:.2f})" opacity="{k:.3f}">{svg.paths(u)}</g>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:g} {H:g}"><rect width="{W:g}" height="{H:g}" fill="{bg}"/>{"".join(body)}</svg>'


def video(us, W, H, bg, style, ms, out: Path) -> None:
    if not shutil.which("ffmpeg"):
        raise bs_render.NoRenderer("video needs ffmpeg")
    fps, hold = 30, 800
    with tempfile.TemporaryDirectory() as td:
        n = round((ms + hold) * fps / 1000)
        shot = lambda i: bs_render.svg_to_png(  # noqa: E731
            frame(us, W, H, bg, style, ms, i * 1000 / fps), Path(td) / f"{i:04d}.png", 1920
        )
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(shot, range(n)))
        src = ["ffmpeg", "-y", "-v", "error", "-framerate", str(fps), "-i", f"{td}/%04d.png"]
        subprocess.run([*src, "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out / "logo-reveal.mp4")], check=True)
        pal = "fps=20,scale=720:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse"
        subprocess.run([*src, "-vf", pal, "-loop", "-1", str(out / "logo-reveal.gif")], check=True)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("design")
    ap.add_argument("-o", "--out", default="motion")
    ap.add_argument("--style", default="rise", choices=["rise", "assemble", "wipe"])
    ap.add_argument("--ms", type=int, default=1200)
    ap.add_argument("--on", default="background")
    ap.add_argument("--video", action="store_true")
    a = ap.parse_args(argv)
    if not 300 <= a.ms <= 3000:
        raise SystemExit("--ms goes from 300 to 3000: shorter is not seen, longer makes people wait")
    d = bs_design.load(a.design)
    dr = bs_design.logo(d)
    if dr is None:
        raise SystemExit("design.json has no `logo`")
    lay = layouts(dr, d.get("logo_layout", ""))
    shapes, w, h = lay.get("horizontal") or lay["primary"]
    way = next((r["version"] for r in pairs(d, dr) if r["on"] == a.on and r.get("preferred")), None)
    if not way:
        raise SystemExit(f"no approved logo version on {a.on!r}")
    W, H = 1920, 1080
    k = min(0.5 * W / w, 0.36 * H / h)
    us = units(svg.recolor(svg.place(shapes, (W - w * k) / 2, (H - h * k) / 2, k), colorways(d)[way]))
    out, bg = Path(a.out), backgrounds(d)[a.on]
    out.mkdir(parents=True, exist_ok=True)
    (out / "logo-reveal.svg").write_text(animated(us, W, H, bg, a.style, a.ms, svg.re.sub(r"[<&]", "", d["name"])), encoding="utf-8")
    TOKENS["duration"]["brand"] = a.ms
    bs_design.stamp(d, out, core=True)
    (out / "motion.json").write_text(json.dumps({**TOKENS, "logo_reveal": a.style}, indent=2) + "\n")
    print(f"logo-reveal.svg, motion.json -> {out}")
    if a.video:
        try:
            video(us, W, H, bg, a.style, a.ms, out)
            print("logo-reveal.mp4, logo-reveal.gif")
        except bs_render.NoRenderer as e:
            print(f"skipped: {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
