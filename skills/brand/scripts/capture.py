#!/usr/bin/env python3
"""capture.py - photograph what competitors show today, with URL and date. Needs a Chromium browser.

  capture.py rivals.json --package PKG --date YYYY-MM-DD

rivals.json: [{"name": "Acme", "url": "https://...", "kind": "rival|aspirational|other-category", "size": "similar|bigger|giant"}]
Writes research/captures/<name>-{desktop,mobile}.png and adds one `observed` row per brand to
research/evidence.json. Open every image: a cookie wall or a bot check is not a homepage.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import bs_render
from logo import slugify


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rivals")
    ap.add_argument("--package", required=True, type=Path)
    ap.add_argument("--date", required=True)
    a = ap.parse_args(argv)
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", a.date):
        ap.error("--date is YYYY-MM-DD")
    if not bs_render.chrome():
        print("no Chromium browser: open each site, save the screenshot in research/captures/ and add the row by hand")
        return 1
    rivals = json.loads(Path(a.rivals).read_text(encoding="utf-8"))
    bad = [r.get("name", "?") for r in rivals if not re.match(r"https?://", r.get("url", ""))]
    if bad:
        raise SystemExit(f"no http(s) URL: {', '.join(bad)}")
    folder = a.package / "research" / "captures"
    folder.mkdir(parents=True, exist_ok=True)

    def shot(job):
        r, (view, w, h) = job
        out = folder / f"{slugify(r['name'])}-{view}.png"
        try:
            bs_render.html_to_png(r["url"], out, w, h, 8000)
            return r["name"], view, out, ""
        except (bs_render.NoRenderer, OSError, TimeoutError) as e:
            return r["name"], view, None, str(e)[-120:]
        except Exception as e:  # noqa: BLE001 - one slow site must not lose the others
            return r["name"], view, None, type(e).__name__

    jobs = [(r, v) for r in rivals for v in (("desktop", 1440, 900), ("mobile", 500, 900))]
    with ThreadPoolExecutor(3) as pool:
        done = list(pool.map(shot, jobs))
    ledger = a.package / "research" / "evidence.json"
    rows = json.loads(ledger.read_text(encoding="utf-8")) if ledger.exists() else []
    n = max([int(x["id"][1:]) for x in rows if re.fullmatch(r"E\d+", x.get("id", ""))] or [0])
    failed = 0
    for r in rivals:
        files = [p for name, _, p, _ in done if name == r["name"] and p]
        if not files:
            failed += 1
            print(f"FAIL {r['name']}: {next(e for name, _, _, e in done if name == r['name'])}")
            continue
        n += 1
        rows.append({"id": f"E{n}", "kind": "observed", "claim": f"Home page of {r['name']} ({r.get('kind', 'rival')}, {r.get('size', 'size unknown')})",
                     "source": r["url"], "date": a.date, "files": [str(p.relative_to(a.package)) for p in files]})  # fmt: skip
        print(f"E{n}  {r['name']}: {len(files)} captures")
    ledger.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
