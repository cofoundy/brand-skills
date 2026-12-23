#!/usr/bin/env python3
"""sound.py - a sonic logo from a written motif. Standard library only.

  sound.py motif.json -o sonic-logo.wav

motif.json: {"timbre": "pure|soft|bell|wood", "tail": 0.6,
             "notes": [{"note": "G4", "at": 0.0, "for": 0.25, "gain": 0.8}, {"note": "C5", "at": 0.22, "for": 0.7}]}
Writes a 48 kHz 16-bit file that peaks at -3 dBFS. It is a sketch to agree on the melody, and good
enough for a product sound; a film or radio spot deserves a sound designer.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import struct
import sys
import wave
from pathlib import Path

RATE = 48000
STEP = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
# (partial, level, decay speed): what makes a struck bar, a bell or a plain tone
TIMBRE = {
    "pure": [(1, 1, 1)],
    "soft": [(1, 1, 1), (2, 0.35, 1.6), (3, 0.12, 2.4)],
    "bell": [(1, 1, 0.8), (2.76, 0.5, 1.4), (5.4, 0.25, 2.4), (8.93, 0.1, 4)],
    "wood": [(1, 1, 3), (3.98, 0.4, 7), (9.2, 0.12, 14)],
}


def hz(note: str) -> float:
    m = re.fullmatch(r"([A-G])([#b]?)(\d)", note)
    if not m:
        raise SystemExit(f"note {note!r}: write it like C5, F#4 or Bb3")
    semis = STEP[m[1]] + {"#": 1, "b": -1, "": 0}[m[2]] + 12 * (int(m[3]) + 1)
    return 440 * 2 ** ((semis - 69) / 12)


def render(m: dict) -> list[float]:
    if m.get("timbre", "soft") not in TIMBRE:
        raise SystemExit(f"timbre: one of {', '.join(TIMBRE)}")
    tail = float(m.get("tail", 0.6))
    end = max(n["at"] + n["for"] for n in m["notes"]) + tail
    if not 0.3 <= end <= 4:
        raise SystemExit(f"{end:.1f} s: a sonic logo lasts between 0.3 and 4 seconds")
    buf = [0.0] * math.ceil(end * RATE)
    for n in m["notes"]:
        f, start, span = hz(n["note"]), int(n["at"] * RATE), n["for"] + tail
        for p, level, speed in TIMBRE[m.get("timbre", "soft")]:
            if f * p > 16000:
                continue
            w = 2 * math.pi * f * p / RATE
            fall = speed * 3 / span / RATE
            for i in range(min(int(span * RATE), len(buf) - start)):
                attack = min(1.0, i / (0.006 * RATE))
                release = min(1.0, (span * RATE - i) / (0.05 * RATE))
                buf[start + i] += n.get("gain", 0.8) * level * attack * release * math.exp(-fall * i) * math.sin(w * i)
    peak = max(map(abs, buf)) or 1
    return [v / peak * 10 ** (-3 / 20) for v in buf]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("motif")
    ap.add_argument("-o", "--out", default="sonic-logo.wav")
    a = ap.parse_args(argv)
    buf = render(json.loads(Path(a.motif).read_text()))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with wave.open(a.out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(struct.pack(f"<{len(buf)}h", *(round(v * 32767) for v in buf)))
    print(f"{a.out}: {len(buf) / RATE:.2f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
