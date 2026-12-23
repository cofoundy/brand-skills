"""Find a free local renderer and use it. Nothing here is required to design: with no renderer the
scripts still write SVG, PDF, EPS and HTML, and say which files they could not make."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CHROMES = (
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "brave-browser", "chrome",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
)  # fmt: skip

LOOSE = {"ignore_cleanup_errors": True} if sys.version_info >= (3, 10) else {}  # the browser may still hold a file

class NoRenderer(RuntimeError):
    pass


def chrome() -> str | None:
    env = os.environ.get("CHROME_PATH")
    if env and Path(env).exists():
        return env
    for c in CHROMES:
        found = shutil.which(c) or (c if os.path.isabs(c) and Path(c).exists() else None)
        if found:
            return found
    return None


def raster_tool() -> str | None:
    for t in ("rsvg-convert", "resvg", "inkscape"):
        if shutil.which(t):
            return t
    try:
        import resvg_py  # noqa: F401
    except ImportError:
        return None
    return "resvg_py"


def svg_to_png(svg: str, out: Path, width: int) -> None:
    """Draws paths. SVG that carries live text in a brand font goes through `html_to_png`."""
    tool = raster_tool()
    if not tool:
        raise NoRenderer("PNG needs rsvg-convert, resvg, inkscape or `pip install resvg-py`")
    out.parent.mkdir(parents=True, exist_ok=True)
    if tool == "resvg_py":
        import resvg_py

        out.write_bytes(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=width)))
        return
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "in.svg"
        f.write_text(svg, encoding="utf-8")
        cmd = {
            "rsvg-convert": ["rsvg-convert", "-w", str(width), "-o", str(out), str(f)],
            "resvg": ["resvg", "-w", str(width), str(f), str(out)],
            "inkscape": ["inkscape", str(f), "-w", str(width), "-o", str(out)],
        }[tool]
        subprocess.run(cmd, check=True, capture_output=True)


def _chrome(args: list[str], out: Path) -> None:
    exe = chrome()
    if not exe:
        raise NoRenderer("needs Chrome, Chromium, Edge or Brave (or set CHROME_PATH)")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(**LOOSE) as prof:
        base = [exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", f"--user-data-dir={prof}"]
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            base.append("--no-sandbox")
        r = subprocess.run([*base, *args], capture_output=True, text=True, timeout=120)
    if not out.exists() or not out.stat().st_size:
        raise NoRenderer(f"the browser produced no file (exit {r.returncode}): {r.stderr.strip()[-300:]}")


def _url(src: str | Path) -> str:
    s = str(src)
    return s if s.startswith(("http://", "https://")) else Path(s).resolve().as_uri()


def html_to_pdf(src: str | Path, out: Path) -> None:
    out = Path(out).resolve()
    _chrome(["--no-pdf-header-footer", "--virtual-time-budget=4000", f"--print-to-pdf={out}", _url(src)], out)


def html_to_png(src: str | Path, out: Path, width: int, height: int, wait_ms: int = 4000) -> None:
    out = Path(out).resolve()
    _chrome([f"--window-size={width},{height}", f"--virtual-time-budget={wait_ms}", f"--screenshot={out}", _url(src)], out)
