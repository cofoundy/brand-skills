#!/usr/bin/env python3
"""survey.py - read a small survey without fooling yourself. Standard library only.

  survey.py choice votes.csv [--column choice]      preference test: is there a winner, or a tie?
  survey.py wave   before.csv after.csv             0/1 columns (recall, preference...): did it move?

Shares carry a 95% Wilson interval. A winner or a change is declared only when the data supports it.
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
from collections import Counter
from pathlib import Path

Z = 1.96


def wilson(k: int, n: int) -> tuple[float, float]:
    p, z2 = k / n, Z * Z
    mid, half = (p + z2 / (2 * n)) / (1 + z2 / n), Z * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / (1 + z2 / n)
    return max(0.0, mid - half), min(1.0, mid + half)


def rows(path: str) -> list[dict]:
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def choice(data: list[dict], column: str) -> tuple[str | None, list[tuple]]:
    votes = Counter(r[column].strip() for r in data if (r.get(column) or "").strip())
    if not votes:
        raise SystemExit(f"no answers in column {column!r}")
    n = sum(votes.values())
    table = [(o, k, k / n, *wilson(k, n)) for o, k in votes.most_common()]
    if len(table) == 1:
        return (table[0][0] if n >= 10 else None), table
    a, b = table[0][1], table[1][1]
    # Paired test between the two leaders: could this gap come from a coin toss?
    tail = sum(math.comb(a + b, i) for i in range(a, a + b + 1)) / 2 ** (a + b)
    return (table[0][0] if min(1.0, 2 * tail) < 0.05 else None), table


def wave(old: list[dict], new: list[dict]) -> list[tuple]:
    out = []
    for c in old[0] if old else []:
        a = [r[c].strip() for r in old if (r.get(c) or "").strip() in ("0", "1")]
        b = [r[c].strip() for r in new if (r.get(c) or "").strip() in ("0", "1")]
        if len(a) < 2 or len(b) < 2 or len(a) < len(old) / 2:
            continue
        p, q = a.count("1") / len(a), b.count("1") / len(b)
        (l1, u1), (l2, u2) = wilson(a.count("1"), len(a)), wilson(b.count("1"), len(b))
        lo = q - p - math.sqrt((q - l2) ** 2 + (u1 - p) ** 2)
        hi = q - p + math.sqrt((u2 - q) ** 2 + (p - l1) ** 2)
        out.append((c, len(a), p, len(b), q, lo, hi, "moved" if lo > 0 or hi < 0 else "no proof of change"))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["choice", "wave"])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--column", default="choice")
    a = ap.parse_args(argv)
    if a.cmd == "choice":
        data = rows(a.files[0])
        win, table = choice(data, a.column)
        for o, k, p, lo, hi in table:
            print(f"{o:24} {k:4}  {p:5.0%}  (95%: {lo:.0%} to {hi:.0%})")
        n = sum(t[1] for t in table)
        print(f"winner: {win}" if win else "no winner: the gap could be chance. Decide on the brief, or ask more people.")
        if n < 30:
            print(f"{n} answers: treat this as a direction, not a measurement.")
        return 0
    if len(a.files) != 2:
        ap.error("wave needs two files")
    out = wave(rows(a.files[0]), rows(a.files[1]))
    if not out:
        raise SystemExit("no 0/1 column shared by both files")
    for c, n1, p, n2, q, lo, hi, verdict in out:
        print(f"{c:24} {p:5.0%} (n={n1}) -> {q:5.0%} (n={n2})  change {q - p:+.0%} (95%: {lo:+.0%} to {hi:+.0%})  {verdict}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
