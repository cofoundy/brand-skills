#!/usr/bin/env python3
"""delivery.py - assemble and check the package the client receives. Standard library only.

  delivery.py build PKG --version 1.0 --date YYYY-MM-DD -o DIR     copies only what is on the list below
  delivery.py check DIR [--online]                                 names, files, links, licences, leaks

`build` refuses while the `delivery` gate in decisions.md is not approved: for client work that approval
is the final payment. Strategy, research, contracts and rejected concepts never leave: nothing outside
PLAN is copied. Licences live in PKG/licenses.json:
  [{"asset": "Font name or file", "kind": "font|photo|icon|illustration|sound|image", "license": "OFL 1.1",
    "source": "https://...", "holder": "who holds it", "allows": ["logo", "web", "print"], "alternative": "free option"}]
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

import bs_design
import mockups
import package

# folder in the delivery -> what goes in it (globs inside the package)
PLAN = {
    "01-logo": ["logo/kit/*"],
    "02-color": ["identity/tokens/*", "identity/palette.json"],
    "03-graphics": ["identity/pattern/*", "identity/icons/*", "identity/illustration/*", "identity/texture/*"],
    "04-motion-and-sound": ["identity/motion/*", "identity/sound/*.wav"],
    "05-templates": ["applications/templates/*", "applications/svg/*"],
    "06-print": ["applications/print/*.pdf"],
    "07-photos": ["identity/photos/*"],
    "08-manual": ["identity/manual.pdf", "identity/manual.html", "applications/showcase.html", "applications/showcase.pdf"],
    "09-editable-sources": ["logo/logo.svg", "logo/master.*", "identity/design.json"],
}
LEAK = re.compile(r"brief|contract|invoice|proposal|evidence|decision|audit|strategy|research|interview|contrato|factura|propuesta|entrevista|rejected|descartad", re.I)
NAME = re.compile(r"[a-z0-9]+([._@-][a-z0-9]+)*")


def sha(f: Path) -> str:
    return hashlib.sha256(f.read_bytes()).hexdigest()


def licences(pkg: Path, d: dict) -> list[str]:
    f = pkg / "licenses.json"
    if not f.exists():
        return ["no licenses.json: say who owns every font, photo and icon"]
    rows, fails = json.loads(f.read_text(encoding="utf-8")), []
    for r in rows:
        lost = [k for k in ("asset", "kind", "license", "source", "holder", "allows") if not r.get(k)]
        if lost:
            fails.append(f"licence of {r.get('asset', '?')}: missing {', '.join(lost)}")
        if r.get("kind") == "font" and "logo" not in r.get("allows", []) and r.get("asset") == d["fonts"]["heading"]["family"]:
            fails.append(f"{r['asset']}: nobody checked that the licence allows using it in a logo")
        if r.get("kind") == "font" and re.search(r"commercial|paid|desktop|pago", r.get("license", ""), re.I) and not r.get("alternative"):
            fails.append(f"{r['asset']}: a paid font needs a free alternative for people without a seat")
    listed = {r.get("asset") for r in rows}
    need = {d["fonts"][x]["family"] for x in ("heading", "body")} | {Path(x).name for x in d.get("photos", [])}
    fails += [f"no licence listed for {x}" for x in sorted(need - listed)]
    return fails


def build(pkg: Path, version: str, when: str, out: Path) -> int:
    design = pkg / "identity" / "design.json"
    fails = [] if design.exists() else ["identity/design.json is missing"]
    if package.gate(pkg, "delivery") != "approved":
        fails.append("the delivery gate is not approved in decisions.md (client work: after the final payment)")
    if design.exists():
        fails += licences(pkg, bs_design.load(design))
    if not list((pkg / "logo").glob("master.*")):
        fails.append("no logo/master.*: keep the version with live text and its font recipe, or nobody can fix a letter later")
    if design.exists():
        old = bs_design.stale(bs_design.load(design))
        fails += [f"{o} was made before the last change to the design or the logo: generate it again" for o in old]
    shown = pkg / "applications" / "mockups"
    if (shown / "mockups.json").exists():
        fails += [f"simulated photo {x}" for x in mockups.pending(shown)]
    if package.gate(pkg, "identity") != "approved":
        fails.append("the identity gate is not approved in decisions.md")
    for need in ("logo/kit/kit.json", "identity/manual.html"):
        if not (pkg / need).exists():
            fails.append(f"{need} is missing")
    if out.exists() and any(out.iterdir()):
        fails.append(f"{out} is not empty: give each version its own folder")
    if fails:
        print("\n".join(f"FAIL {f}" for f in fails))
        return 1
    files = []
    for folder, globs in PLAN.items():
        for src in sorted({f for g in globs for f in pkg.glob(g) if f.is_file()}):
            ext = src.suffix[1:].lower()
            sub = out / folder / (ext if folder == "01-logo" and ext in ("svg", "pdf", "eps", "png") else "")
            if src.name == "kit.json":
                sub = out / folder
            sub.mkdir(parents=True, exist_ok=True)
            dst = sub / src.name
            if src.name == "design.json":
                # The delivered copy points at delivered files and drops the working notes of the concept.
                raw = json.loads(src.read_text(encoding="utf-8"))
                for key in ("idea", "concept", "rejects"):
                    raw.pop(key, None)
                raw["logo"] = "logo.svg"
                for r in raw["fonts"].values():
                    r.pop("file", None)
                raw["photos"] = [f"../07-photos/{Path(x).name}" for x in raw.get("photos", [])]
                dst.write_text(json.dumps(raw, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            else:
                shutil.copy2(src, dst)
            files.append(dst)
    rows = json.loads((pkg / "licenses.json").read_text(encoding="utf-8"))
    for s in mockups.read(shown)["shots"] if (shown / "mockups.json").exists() else []:
        # The name and the licence list travel with the file: nobody can mistake it for a photo of the real thing.
        src = mockups.photo_of(shown, s)
        dst = out / "07-photos" / "simulated" / f"simulated-{s['piece']}{src.suffix}"
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        files.append(dst)
        rows.append({"asset": dst.name, "kind": "image", "license": "AI-generated simulation: not a photograph of a real product or place", "source": s.get("made_with", "image generator"),
                     "holder": "see the terms of the generator", "allows": ["presentation"]})  # fmt: skip
    free = {r["asset"] for r in rows if r["kind"] == "font" and "redistribute" in r["allows"]}
    for f in bs_design.load(design)["fonts"].values():
        src = design.parent / f.get("file", "")
        dst = out / "10-fonts" / src.name.lower()
        if f.get("file") and f["family"] in free and dst not in files:
            dst.parent.mkdir(exist_ok=True)
            shutil.copy2(src, dst)
            files.append(dst)
    with (out / "licenses.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["asset", "kind", "license", "source", "holder", "allows", "alternative"])
        w.writerows([[r["asset"], r["kind"], r["license"], r["source"], r["holder"], "; ".join(r["allows"]), r.get("alternative", "")] for r in rows])
    files.append(out / "licenses.csv")
    man = {"version": version, "date": when, "files": {str(f.relative_to(out)): sha(f) for f in files}}
    old = sorted((p for p in out.resolve().parent.glob("*/manifest.json") if p.parent != out.resolve()), key=lambda p: p.stat().st_mtime)
    if old:
        prev = json.loads(old[-1].read_text(encoding="utf-8"))
        man["since"] = prev["version"]
        man["added"] = sorted(set(man["files"]) - set(prev["files"]))
        man["removed"] = sorted(set(prev["files"]) - set(man["files"]))
        man["changed"] = sorted(f for f, h in man["files"].items() if prev["files"].get(f, h) != h)
    (out / "manifest.json").write_text(json.dumps(man, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(files)} files, version {version} -> {out}")
    return check(out, False)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found, self.text, self.mute = [], [], 0

    def handle_starttag(self, tag, attrs):
        self.mute += tag in ("style", "script")
        self.found += [v for k, v in attrs if k in ("href", "src") and v and not v.startswith(("data:", "#", "mailto:", "tel:"))]

    def handle_endtag(self, tag):
        self.mute -= tag in ("style", "script")

    def handle_data(self, data):
        if not self.mute:
            self.text.append(data)


def spell(text: str, lang: str) -> list[str] | None:
    tool = shutil.which("hunspell") or shutil.which("aspell")
    if not tool:
        return None
    cmd = [tool, "-l", "-d", {"es": "es_ES", "en": "en_US"}.get(lang, lang)] if "hunspell" in tool else [tool, "list", f"--lang={lang}"]
    r = subprocess.run(cmd, input=text, capture_output=True, text=True)
    return sorted(set(r.stdout.split())) if r.returncode == 0 else None


def check(out: Path, online: bool) -> int:
    fails, notes = [], []
    f = out / "manifest.json"
    if not f.exists():
        print("FAIL no manifest.json: build the package with `delivery.py build`")
        return 1
    man = json.loads(f.read_text(encoding="utf-8"))
    real = {str(p.relative_to(out)): p for p in out.rglob("*") if p.is_file() and p.name not in ("manifest.json", ".DS_Store", "readme.md")}
    fails += [f"listed but missing: {n}" for n in man["files"] if n not in real]
    fails += [f"not in the manifest: {n}" for n in real if n not in man["files"]]
    fails += [f"changed after the build: {n}" for n, h in man["files"].items() if n in real and sha(real[n]) != h]
    for n, p in real.items():
        if not NAME.fullmatch(p.name):
            fails.append(f"name with spaces, capitals or odd characters: {n}")
        if LEAK.search(n):
            fails.append(f"looks like an internal file: {n}")
        if not p.stat().st_size:
            fails.append(f"empty file: {n}")
    have = {p.suffix for p in real.values()}
    fails += [f"no {x} file at all" for x in (".svg", ".pdf", ".eps") if x not in have]
    if ".png" not in have:
        fails.append("no .png file at all, and clients need them: `pip install resvg-py` (or rsvg-convert, resvg, Inkscape), then `logo.py kit` and build again")
    for n, p in real.items():
        if p.suffix != ".html":
            continue
        if "internal-check" in p.read_text(encoding="utf-8"):
            fails.append(f"{n}: internal check with flat drawings; the client gets the photographs (mockups.py board)")
        doc = Links()
        doc.feed(p.read_text(encoding="utf-8"))
        for link in dict.fromkeys(doc.found):
            if link.startswith("http"):
                if online:
                    try:
                        req = urllib.request.Request(link, headers={"User-Agent": "Mozilla/5.0 link-check"})
                        urllib.request.urlopen(req, timeout=15).close()
                    except Exception as x:  # noqa: BLE001 - any failure is a dead link for the reader
                        fails.append(f"{n}: dead link {link} ({x})")
            elif not (p.parent / link).exists():
                fails.append(f"{n}: broken link {link}")
        lang = (re.search(r'<html lang="(\w\w)', p.read_text(encoding="utf-8")) or [None, "en"])[1]
        odd = spell(" ".join(doc.text), lang)
        if odd is None:
            notes.append(f"{n}: no spell checker for {lang!r} here; read it aloud once")
        elif odd:
            notes.append(f"{n}: check these words: {', '.join(odd[:30])}")
        if re.search(r"lorem ipsum(?! dolor sit amet consectetur adipiscing elit sed do<)|<<|\bTODO\b|\[brand\]", " ".join(doc.text), re.I) and "manual" not in n:
            fails.append(f"{n}: placeholder text")
    if not (out / "readme.md").exists():
        notes.append("write readme.md: what each folder is for, in the client's language")
    print("\n".join([f"FAIL {x}" for x in fails] + [f"note {x}" for x in notes]) or "ok")
    return 1 if fails else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["build", "check"])
    ap.add_argument("path", type=Path)
    ap.add_argument("--version", default="1.0")
    ap.add_argument("--date", type=package.day)
    ap.add_argument("--online", action="store_true")
    ap.add_argument("-o", "--out", type=Path)
    a = ap.parse_args(argv)
    if a.cmd == "check":
        return check(a.path, a.online)
    if not a.date or not a.out:
        ap.error("build needs --date and -o")
    return build(a.path, a.version, a.date, a.out)


if __name__ == "__main__":
    sys.exit(main())
