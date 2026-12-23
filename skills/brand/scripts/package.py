#!/usr/bin/env python3
"""package.py - keep a brand package honest: saved, in order, sourced, approved. Standard library only.

  package.py status  PKG [--date YYYY-MM-DD]        what exists, what is next, what is overdue
  package.py save    PKG ARTIFACT --date YYYY-MM-DD [--skip "why"]
        run after writing the artifact: checks the file and its prerequisites, flips the flag in brand.yaml
  package.py decide  PKG GATE --by NAME --date YYYY-MM-DD --what "..." [--why "..."] [--status approved|changes|assumed]
        gates: brief, concept, identity, delivery. `assumed` = no human was there; it is not an approval
  package.py evidence PKG                           every claim has a source and a date, or says it is an assumption
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

# artifact -> (file, artifacts that must exist first, gate that must be approved first)
ARTIFACTS: dict[str, tuple[str, list[str], str | None]] = {
    "context": ("context.md", [], None),
    "project": ("project.md", [], None),
    "research": ("research.md", ["context"], None),
    "audience": ("audience.md", ["context"], None),
    "competitors": ("competitors.md", ["context"], None),
    "positioning": ("positioning.md", ["audience", "competitors"], None),
    "strategy": ("strategy.md", ["positioning"], None),
    "brief": ("brief.md", ["strategy"], None),
    "architecture": ("architecture.md", ["positioning"], None),
    "naming": ("naming.md", ["positioning"], None),
    "voice": ("voice.md", ["strategy"], None),
    "messaging": ("messaging.md", ["positioning", "voice"], None),
    "story": ("story.md", ["strategy"], None),
    "concepts": ("concepts.md", ["brief"], "brief"),
    "logo": ("logo.md", ["concepts"], "concept"),
    "identity": ("identity.md", ["concepts", "logo"], "concept"),
    "applications": ("applications.md", ["identity"], None),
    "guidelines": ("guidelines.md", ["identity", "voice"], "identity"),
    "legal": ("legal.md", [], None),
    "delivery": ("delivery.md", ["guidelines", "legal"], "delivery"),
    "launch": ("launch.md", ["guidelines"], None),
    "measurement": ("measurement.md", ["strategy"], None),
    "audit": ("audit.md", [], None),
    "rebrand": ("rebrand.md", ["audit"], None),
    "mod": ("mod.json", [], None),
}
GATES = ("brief", "concept", "identity", "delivery")
KINDS = ("measured", "observed", "quoted", "reported", "assumption")


def day(s: str) -> str:
    try:
        return date.fromisoformat(s).isoformat()
    except ValueError:
        raise argparse.ArgumentTypeError(f"{s!r} is not YYYY-MM-DD") from None


def exists(pkg: Path, name: str) -> bool:
    f = pkg / ARTIFACTS[name][0]
    return f.exists() and len(f.read_text(encoding="utf-8").strip()) > 40


def decisions(pkg: Path) -> list[dict]:
    f = pkg / "decisions.md"
    rows = []
    for line in f.read_text(encoding="utf-8").splitlines() if f.exists() else []:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 6 and re.fullmatch(r"\d{4}-\d\d-\d\d", cells[0]):
            rows.append(dict(zip(("date", "gate", "status", "by", "what", "why"), cells)))
    return rows


def gate(pkg: Path, name: str) -> str | None:
    """Latest word on a gate: a later `changes` reopens it."""
    said = [r["status"] for r in decisions(pkg) if r["gate"] == name]
    return said[-1] if said else None


def log(pkg: Path, **row) -> None:
    f = pkg / "decisions.md"
    if not f.exists():
        f.write_text("# Decisions\n\n| Date | Gate | Status | By | What | Why |\n|---|---|---|---|---|---|\n", encoding="utf-8")
    clean = [str(row[k] or "-").replace("|", "/").replace("\n", " ") for k in ("date", "gate", "status", "by", "what", "why")]
    with f.open("a", encoding="utf-8") as fh:
        fh.write(f"| {' | '.join(clean)} |\n")


def flag(pkg: Path, name: str, when: str) -> None:
    f = pkg / "brand.yaml"
    t = f.read_text(encoding="utf-8")
    if re.search(rf"^  {name}:.*$", t, re.M):
        t = re.sub(rf"^  {name}:.*$", f"  {name}: true", t, flags=re.M)
    elif re.search(r"^artifacts:.*$", t, re.M):
        t = re.sub(r"^artifacts:.*$", f"artifacts:\n  {name}: true", t, count=1, flags=re.M)
    else:
        t = t.rstrip() + f"\nartifacts:\n  {name}: true\n"
    t = re.sub(r"^updated:.*$", f"updated: {when}", t, flags=re.M)
    f.write_text(t, encoding="utf-8")


def blockers(pkg: Path, name: str) -> list[str]:
    _, needs, g = ARTIFACTS[name]
    out = [f"{ARTIFACTS[n][0]} comes first" for n in needs if not exists(pkg, n)]
    if g and gate(pkg, g) not in ("approved", "assumed"):
        out.append(f"the {g} gate is {gate(pkg, g) or 'not decided'} in decisions.md")
    return out


def evidence(pkg: Path) -> tuple[list[str], dict]:
    f, fails, rows = pkg / "research" / "evidence.json", [], []
    if f.exists():
        rows = json.loads(f.read_text(encoding="utf-8"))
    ids: set[str] = set()
    for i, r in enumerate(rows):
        who = r.get("id") or f"row {i + 1}"
        if not r.get("id") or r["id"] in ids:
            fails.append(f"{who}: id missing or repeated")
        ids.add(r.get("id", ""))
        if r.get("kind") not in KINDS:
            fails.append(f"{who}: kind must be one of {', '.join(KINDS)}")
        if not r.get("claim"):
            fails.append(f"{who}: no claim")
        if r.get("kind") == "assumption":
            if not r.get("test"):
                fails.append(f"{who}: an assumption needs `test`, how you would find out")
            continue
        src = r.get("source", "")
        if not src:
            fails.append(f"{who}: no source")
        elif not re.match(r"https?://", src) and not (pkg / src).exists():
            fails.append(f"{who}: source {src} is not a URL nor a file in the package")
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", r.get("date", "")):
            fails.append(f"{who}: no date (YYYY-MM-DD)")
    for name in ("audience.md", "competitors.md", "positioning.md", "research.md", "strategy.md"):
        p = pkg / name
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines() if p.exists() else [], 1):
            cited = re.findall(r"\bE\d+\b", line)
            fails += [f"{name}:{n}: cites {c}, which is not in evidence.json" for c in cited if c not in ids]
            # A sentence in quotation marks is somebody's words: say whose, or say it was invented.
            if re.search(r"[\"“«][^\"”»]{25,}[\"”»]", line) and not cited and "assumption" not in line.lower() and "supuesto" not in line.lower():
                fails.append(f"{name}:{n}: a quote with no [E..] and not marked [assumption]")
    count = {k: sum(r.get("kind") == k for r in rows) for k in KINDS}
    return fails, count


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("status")
    s.add_argument("pkg", type=Path)
    s.add_argument("--date", type=day)
    s = sub.add_parser("save")
    s.add_argument("pkg", type=Path)
    s.add_argument("artifact", choices=list(ARTIFACTS))
    s.add_argument("--date", type=day, required=True)
    s.add_argument("--skip", help="save out of order, and say why (it is written in decisions.md)")
    s = sub.add_parser("decide")
    s.add_argument("pkg", type=Path)
    s.add_argument("gate", choices=GATES)
    s.add_argument("--by", required=True)
    s.add_argument("--date", type=day, required=True)
    s.add_argument("--what", required=True)
    s.add_argument("--why", default="")
    s.add_argument("--status", choices=["approved", "changes", "assumed"], default="approved")
    s = sub.add_parser("evidence")
    s.add_argument("pkg", type=Path)
    a = ap.parse_args(argv)
    if not (a.pkg / "brand.yaml").exists():
        raise SystemExit(f"no brand.yaml in {a.pkg}: run brand-init")
    if a.cmd == "save":
        if not exists(a.pkg, a.artifact):
            print(f"FAIL {ARTIFACTS[a.artifact][0]} is missing or empty in {a.pkg}")
            return 1
        stop = blockers(a.pkg, a.artifact)
        if stop and not a.skip:
            print("\n".join(f"FAIL {a.artifact}: {b}" for b in stop))
            print('To go on anyway: --skip "the reason"')
            return 1
        if stop:
            log(a.pkg, date=a.date, gate="order", status="skipped", by="-", what=f"{a.artifact} saved early: {'; '.join(stop)}", why=a.skip)
        flag(a.pkg, a.artifact, a.date)
        print(f"saved {ARTIFACTS[a.artifact][0]}")
        return 0
    if a.cmd == "decide":
        log(a.pkg, date=a.date, gate=a.gate, status=a.status, by=a.by, what=a.what, why=a.why)
        n = sum(r["gate"] == a.gate and r["status"] == "changes" for r in decisions(a.pkg))
        print(f"{a.gate}: {a.status}" + (f" (round {n} of changes)" if a.status == "changes" else ""))
        return 0
    if a.cmd == "evidence":
        fails, count = evidence(a.pkg)
        print("  ".join(f"{k} {v}" for k, v in count.items()))
        print("\n".join(f"FAIL {f}" for f in fails) or "ok")
        return 1 if fails else 0
    done = [n for n in ARTIFACTS if exists(a.pkg, n)]
    print("done:   " + (", ".join(done) or "nothing yet"))
    print("ready:  " + (", ".join(n for n in ARTIFACTS if n not in done and not blockers(a.pkg, n)) or "nothing"))
    for g in GATES:
        print(f"gate {g}: {gate(a.pkg, g) or 'not decided'}")
    _, count = evidence(a.pkg)
    if sum(count.values()):
        print(f"evidence: {sum(count.values()) - count['assumption']} sourced, {count['assumption']} assumptions")
    m = a.pkg / "measurement.md"
    due = re.search(r"next review[^\d\n]*(\d{4}-\d\d-\d\d)", m.read_text(encoding="utf-8"), re.I) if m.exists() else None
    if due and a.date and due[1] < a.date:
        print(f"OVERDUE brand review: {due[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
