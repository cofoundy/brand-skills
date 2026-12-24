#!/usr/bin/env python3
"""mockups.py - what the client sees: the brand on photographed pieces. Standard library only.

  mockups.py plan  a/design.json [b/design.json ...] --direction direction.json [--pieces doorbag,poster] -o DIR
        one art-direction prompt and one set of references per piece; same scene, light and framing for every concept
  mockups.py make  DIR [--only a/poster] [--with openai|gemini] [--model NAME] [--max 8]
        makes the missing photos with OPENAI_API_KEY or GEMINI_API_KEY. With neither, says where to paste each prompt
  mockups.py review DIR                                            review.html: each photo next to the original logo
  mockups.py review DIR --photo a/poster --by NAME --date YYYY-MM-DD --verdict ok|redo [--note "what is wrong"]
  mockups.py board DIR -o presentation.html                        refuses while a photo has not passed the review

direction.json: {"world": "where all this happens, with its materials", "light": "...", "camera": "...",
                 "shots": {"poster": "replaces the default scene of that piece",
                           "kayak": {"title": "Kayak", "scene": "a piece only this brand has", "aspect": "wide|tall",
                                     "ground": "background|surface|primary|ink", "layout": "horizontal|primary|symbol", "headline": false}}}
Pieces default to `touchpoints` in design.json. `photos` there (the real shop, the real product) go along as
references of the place. A finished artwork at <concept>/art/<piece>.png is put on the piece as it is.
The references and prompts of `make` are sent to the image service whose key you use.

An image model REDRAWS the logo. That is why nothing is shown until somebody compared each photo with the SVG.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import html
import json
import mimetypes
import os
import re
import sys
import urllib.error
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import bs_design
import bs_render
import bs_svg as svg
import package
import scenes

# piece -> (aspect, colour the logo sits on, layout, does it carry the headline?, scene)
SHOTS = {
    "web": ("wide", "background", "horizontal", True, "a thin laptop open on a worn work table, seen at three quarters from slightly above; the page fills the screen: small logo top left, one very large headline, generous empty space"),
    "app": ("tall", "background", "horizontal", True, "a hand-held phone filling most of the frame, screen facing the camera, fingers cropped by the edge; one calm screen with the logo, the headline and a single button"),
    "card": ("wide", "background", "horizontal", False, "two business cards on a rough surface, one face up with the logo small and off-centre, the other face down in the solid primary colour; thick uncoated stock, visible paper grain and edge"),
    "letterhead": ("tall", "background", "horizontal", False, "one letterhead sheet and its envelope overlapping on a table, cropped by the frame; the sheet is blank except for the logo"),
    "poster": ("tall", "primary", "horizontal", True, "a single large poster pasted on an old street wall, slightly wrinkled by the glue, seen straight on with the pavement in frame; the headline takes most of the sheet and the logo sits small at the foot"),
    "billboard": ("wide", "primary", "horizontal", True, "a roadside billboard seen from the pavement below, sky taking half of the frame; headline very large, logo in one corner"),
    "sign": ("wide", "background", "horizontal", False, "the front of a small shop seen from across the street; the logo is painted by hand on the fascia, the shop window is dim"),
    "package": ("wide", "background", "primary", False, "one closed box of uncoated card standing on a plain surface, seen at eye level, the logo printed on its front and one side in the solid primary colour"),
    "label": ("tall", "background", "primary", False, "one stand-up paper pouch with a printed label, folded top, standing on a plain surface, seen at eye level"),
    "tote": ("tall", "background", "primary", False, "a heavy cotton tote bag hanging from a hook on a plain wall, softly creased, the logo screen-printed"),
    "shirt": ("tall", "primary", "horizontal", False, "a folded work apron in the primary colour, close up, the logo embroidered small on the chest; thread and weave visible"),
    "van": ("wide", "background", "horizontal", False, "a small delivery van parked in a quiet street, seen from the side at three quarters, the logo large on its panel, otherwise plain"),
    "doorbag": ("wide", "background", "horizontal", False, "a full paper bag hanging by its cord from the handle of a closed house door, softly creased, the logo printed on its front"),
    "scooter": ("wide", "primary", "symbol", False, "a parked delivery scooter seen from behind, its box in the solid primary colour with the symbol on the back"),
    "event": ("wide", "primary", "horizontal", True, "a small stage before the event starts, one tall banner with the headline, chairs in the foreground out of focus"),
    "wayfinding": ("tall", "primary", "symbol", False, "a metal sign fixed to a wall at the turn of a corridor, seen at an angle, the symbol cut into it"),
}  # fmt: skip
SIZES = {"wide": ("1536x1024", "3:2"), "tall": ("1024x1536", "2:3")}
WORDS = {
    "en": {"sim": "Simulated image", "same": "The same pieces, side by side", "title": "Brand directions", "one": "The brand in use"},
    "es": {"sim": "Imagen simulada", "same": "Las mismas piezas, lado a lado", "title": "Direcciones de marca", "one": "La marca en uso"},
}
MODELS = {"openai": ("OPENAI_API_KEY", "gpt-image-2"), "gemini": ("GEMINI_API_KEY", "gemini-3.1-flash-image-preview")}
CHECKLIST = "Same silhouette and same number of pieces? Same letters, spacing and weight? Same colours? Is the headline in the typeface of the brand? No invented words, marks or accents anywhere in the frame?"


def sha(f: Path) -> str:
    return hashlib.sha256(f.read_bytes()).hexdigest()


def title(shot: dict, lang: str) -> str:
    return shot.get("title") or (scenes.title(shot["piece"], lang) if shot["piece"] in scenes.SCENES else shot["piece"])


def words(lang: str) -> dict:
    return WORDS.get(lang[:2], WORDS["en"])


def read(folder: Path) -> dict:
    f = folder / "mockups.json"
    if not f.exists():
        raise SystemExit(f"no mockups.json in {folder}: run `mockups.py plan` first")
    return json.loads(f.read_text(encoding="utf-8"))


def write(folder: Path, data: dict) -> None:
    (folder / "mockups.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def logo_svg(k: scenes.Kit, bg: str, layout: str) -> str:
    s, w, h = (k.lay.get("submark") if layout == "symbol" else None) or k.lay.get(layout) or k.lay["primary"]
    m = 0.18 * max(w, h)
    return svg.to_svg(svg.recolor(svg.place(s, m, m), k.way(bg)), w + 2 * m, h + 2 * m, bg)


def photo_of(folder: Path, shot: dict) -> Path | None:
    """The photo, whoever made it: a generator here, or a person who saved it under the name of the shot."""
    return next((p for x in (".jpg", ".jpeg", ".png", ".webp") if (p := folder / (shot["id"] + x)).exists()), None)


def state(folder: Path, shot: dict) -> str:
    """ok only while the photo and the logo are the ones somebody compared."""
    f, r = photo_of(folder, shot), shot.get("review") or {}
    if not f:
        return "no photo"
    if not r or r["photo"] != sha(f):
        return "not reviewed"
    if r["logo"] != bs_design.fingerprint(bs_design.load(folder / shot["design"]), True):
        return "the logo or the colours changed after the review"
    return "ok" if r["verdict"] == "ok" else f"to redo: {r['note']}"


def spec(way: dict, piece: str) -> dict | None:
    """The scene of a piece: ours, ours with their words, or one that only this brand has."""
    own, base = way["shots"].get(piece), dict(zip(("aspect", "ground", "layout", "headline", "scene"), SHOTS.get(piece, ("wide", "background", "horizontal", False, ""))))
    base.update({"scene": own} if isinstance(own, str) else own or {})
    if base["aspect"] not in SIZES or base["ground"] not in bs_design.ROLES:
        raise SystemExit(f"{piece}: aspect is {' or '.join(SIZES)}; ground is one of {', '.join(bs_design.ROLES)}")
    return base if base["scene"] else None


def prompt(d: dict, way: dict, sp: dict, art: bool, places: int, twin: bool) -> str:
    ground, headline = sp["ground"], sp["headline"]
    c = d["colors"]
    refs = ["Reference 1 is the finished artwork of this piece: print it on the surface exactly as it is, following its folds and perspective."
            if art else "Reference 1 is the logo. Reproduce it EXACTLY: same shapes, same number of parts, same letters, same spacing, same colours. Do not redesign, complete or decorate it."]  # fmt: skip
    if headline and not art:
        refs.append(f"Reference 2 shows the headline in the typeface of the brand. The only other text allowed is that headline, in that typeface: “{d['copy']['headline']}”.")
    elif not art:
        refs.append("There is no other text anywhere in the picture.")
    if places:
        refs.append(f"The next {places} reference(s) are photographs of the real place or product: keep them recognisable.")
    if twin:
        refs.append("The last reference is this same photograph made for another brand. Keep its place, camera position, framing, light and object identical. "
                    "Replace only the brand on the piece: nothing of the other logo, colour or lettering may remain."
                    + (" Set the headline again from zero in the typeface of reference 2: the letters of the other photograph are wrong for this brand." if headline and not art else ""))
    return "\n".join([
        f"Photograph for a brand presentation: {sp['scene'].rstrip('.')}.",
        f"World: {way['world'].rstrip('.')}.",
        f"Light: {way['light'].rstrip('.')}.",
        f"Camera: {way['camera'].rstrip('.')}.",
        *refs,
        f"Colours of the brand, only on its own piece: {ground} {c[ground]} as the base; primary {c['primary']}, ink {c['ink']}, accent {c['accent']} used sparingly. The surroundings stay neutral.",
        "One subject, restrained composition, empty space. Real materials with wear, weight and contact shadows. It is a photograph: no illustration, no 3D render, no floating objects, no lens flare, no invented brands, no faces, no watermark.",
    ])  # fmt: skip


def plan(designs: list[Path], direction: Path, pieces: str | None, out: Path) -> int:
    way = {"light": "one natural source, soft and low, with a real shadow", "camera": "50 mm lens at eye level, shallow depth of field", "shots": {}, **json.loads(direction.read_text(encoding="utf-8"))}
    if len(way.get("world", "").split()) < 6:
        raise SystemExit("direction.json needs `world`: the place, its materials and its hour, in a sentence. Without it every brand gets the same stock photo")
    first = bs_design.load(designs[0])
    asked = pieces.split(",") if pieces else (first.get("touchpoints") or scenes.STARTER)
    lost = [n for n in asked if not spec(way, n)]
    names = [n for n in asked if spec(way, n)]
    if lost:
        print(f"not photographed: {', '.join(lost)}. There are: {', '.join(SHOTS)}; any other piece needs its scene in direction.json")
    if not names:
        return 1
    old = {s["id"]: s for s in read(out)["shots"]} if (out / "mockups.json").exists() else {}
    shots, seen, moved = [], set(), 0
    for f in designs:
        d, slug = bs_design.load(f), f.resolve().parent.name
        if not d.get("logo"):
            raise SystemExit(f"{f} has no `logo`")
        if slug in seen:
            raise SystemExit(f"two concepts are called {slug!r}: one folder per concept")
        seen.add(slug)
        k, face = scenes.Kit(d), d["fonts"]["heading"]
        if not (face.get("file") and (d["_dir"] / face["file"]).exists()):
            print(f"WARN {slug}: `fonts.heading.file` is missing. If {face['family']} is not installed here, the headline of the photos comes out in another typeface")
        for n in names:
            sp = spec(way, n)
            ground, headline = sp["ground"], sp["headline"]
            base, art = out / slug / n, d["_dir"] / "art" / f"{n}.png"
            base.parent.mkdir(parents=True, exist_ok=True)
            mark = base.with_name(f"{n}-logo.svg")
            mark.write_text(logo_svg(k, d["colors"][ground], sp["layout"]), encoding="utf-8")
            refs = [os.path.relpath(art, out)] if art.exists() else [f"{slug}/{n}-logo.png"]
            try:
                bs_render.svg_to_png(mark.read_text(encoding="utf-8"), base.with_name(f"{n}-logo.png"), 1400)
                if headline and not art.exists():
                    refs.append(type_sheet(d, ground, k, base.with_name(f"{n}-type")))
            except bs_render.NoRenderer as x:
                print(f"note {slug}/{n}: {x}. Export the references to PNG before making the photo")
            refs += [os.path.relpath(d["_dir"] / p, out) for p in d.get("photos", [])[:3]]
            # The first concept sets the scene and the others are shot over it: a prompt alone moves the camera.
            twin = f"{designs[0].resolve().parent.name}/{n}" if f != designs[0] else None
            shot = {"id": f"{slug}/{n}", "piece": n, "design": os.path.relpath(f.resolve(), out.resolve()), "aspect": SIZES[sp["aspect"]][1], "title": sp.get("title", ""),
                    "references": refs, "prompt": prompt(d, way, sp, art.exists(), len(d.get("photos", [])[:3]), bool(twin)), "same_scene_as": twin}  # fmt: skip
            was = old.get(shot["id"], {})
            shot.update({x: was[x] for x in ("made_with", "review") if x in was and was["prompt"] == shot["prompt"]})
            if was and was["prompt"] != shot["prompt"]:
                moved += retire(out, shot)
            base.with_suffix(".prompt.txt").write_text(shot["prompt"] + "\n", encoding="utf-8")
            shots.append(shot)
    write(out, {"generated": True, "note": "Simulated images. Never publish them as photographs of a real product or place.", "shots": shots})
    if moved:
        print(f"WARN the brief changed: {moved} photo(s) moved to {out}/rejected. `make` pays for them again; to keep one, put it back and review it")
    print(f"{len(shots)} shots ({len(designs)} x {len(names)}) -> {out}/mockups.json")
    return 0


def type_sheet(d: dict, ground: str, k: scenes.Kit, base: Path) -> str:
    f, bg = d["fonts"]["heading"], d["colors"][ground]
    page = base.with_suffix(".html")
    page.write_text(
        f"<!doctype html><meta charset=utf-8><style>{bs_design.font_css(d)}body{{margin:0;height:800px;display:grid;place-items:center;background:{bg};color:{k.on(bg)}}}"
        f"p{{margin:80px;font:{f['weight']} 130px/1.05 '{f['family']}',{f['fallback']};letter-spacing:-.02em;text-wrap:balance}}</style><p>{html.escape(d['copy']['headline'])}</p>", encoding="utf-8")  # fmt: skip
    try:
        bs_render.html_to_png(page, base.with_suffix(".png"), 1400, 800)
    finally:
        page.unlink()
    return f"{base.parent.name}/{base.name}.png"


def retire(folder: Path, shot: dict) -> bool:
    """A photo that no longer counts is kept aside, not lost and not shown."""
    f = photo_of(folder, shot)
    if f:
        n = 1
        while (to := folder / "rejected" / f"{shot['id'].replace('/', '-')}-{n}{f.suffix}").exists():
            n += 1
        to.parent.mkdir(exist_ok=True)
        f.replace(to)
    return bool(f)


def post(url: str, headers: dict, body: bytes) -> dict:
    try:
        with urllib.request.urlopen(urllib.request.Request(url, body, headers), timeout=300) as r:
            return json.load(r)
    except urllib.error.HTTPError as x:
        raise RuntimeError(f"HTTP {x.code}: {x.read().decode('utf-8', 'replace')[:300]}") from None


def openai(key: str, model: str, text: str, refs: list[Path], aspect: str) -> bytes:
    size = next(s for s, a in SIZES.values() if a == aspect)
    cut, body = uuid.uuid4().hex, b""
    for n, v in (("model", model), ("prompt", text), ("size", size), ("quality", "high"), ("output_format", "jpeg")):
        body += f'--{cut}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{v}\r\n'.encode()
    for i, f in enumerate(refs):
        kind = mimetypes.guess_type(f.name)[0] or "image/png"
        body += f'--{cut}\r\nContent-Disposition: form-data; name="image[]"; filename="ref{i}{f.suffix}"\r\nContent-Type: {kind}\r\n\r\n'.encode() + f.read_bytes() + b"\r\n"
    body += f"--{cut}--\r\n".encode()
    r = post("https://api.openai.com/v1/images/edits", {"Authorization": f"Bearer {key}", "Content-Type": f"multipart/form-data; boundary={cut}"}, body)
    return base64.b64decode(r["data"][0]["b64_json"])


def gemini(key: str, model: str, text: str, refs: list[Path], aspect: str) -> bytes:
    parts = [{"inlineData": {"mimeType": mimetypes.guess_type(f.name)[0] or "image/png", "data": base64.b64encode(f.read_bytes()).decode()}} for f in refs]
    body = {"contents": [{"parts": [*parts, {"text": text}]}], "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": aspect}}}
    r = post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", {"x-goog-api-key": key, "Content-Type": "application/json"}, json.dumps(body).encode())
    found = [p["inlineData"]["data"] for c in r.get("candidates", []) for p in c.get("content", {}).get("parts", []) if "inlineData" in p]
    if not found:
        raise RuntimeError("the answer has no image")
    return base64.b64decode(found[0])


def make(folder: Path, only: str | None, who: str | None, model: str | None, most: int) -> int:
    data = read(folder)
    todo = [s for s in data["shots"] if (not only or s["id"] in only.split(",")) and (state(folder, s) == "no photo" or state(folder, s).startswith("to redo"))]
    if not todo:
        print("nothing to make: every shot has a photo. To repeat one, review it with --verdict redo")
        return 0
    who = who or next((n for n, (env, _) in MODELS.items() if os.environ.get(env)), None)
    if not who or not os.environ.get(MODELS[who][0]):
        print("No OPENAI_API_KEY or GEMINI_API_KEY here, so no photo was made. The prompts are ready for any generator that accepts reference images:")
        for s in todo:
            twin = [f"the photo of {s['same_scene_as']}"] if s.get("same_scene_as") else []
            print(f"  {folder / s['id']}.prompt.txt  + {', '.join(s['references'] + twin)}  ({s['aspect']})  -> save it as {folder / s['id']}.jpg")
        return 2
    if len(todo) > most:
        print(f"FAIL {len(todo)} photos to make and each one costs money: choose with --only, or raise --max")
        return 1
    model = model or MODELS[who][1]

    def one(s: dict) -> str:
        refs, note = [folder / r for r in s["references"]], (s.get("review") or {}).get("note")
        if s.get("same_scene_as"):
            scene = photo_of(folder, {"id": s["same_scene_as"]})
            if not scene:
                return f"FAIL {s['id']}: make {s['same_scene_as']} first, it sets the scene"
            refs.append(scene)
        lost = [str(r) for r in refs if not r.exists()]
        if lost:
            return f"FAIL {s['id']}: missing reference {', '.join(lost)}"
        text = s["prompt"] + (f"\nCorrect this from the previous attempt: {note}" if note and s["review"]["verdict"] == "redo" else "")
        try:
            img = {"openai": openai, "gemini": gemini}[who](os.environ[MODELS[who][0]], model, text, refs, s["aspect"])
        except Exception as x:  # noqa: BLE001 - one failed photo must not lose the others
            return f"FAIL {s['id']}: {x}"
        retire(folder, s)
        s.pop("review", None)
        s["made_with"] = model
        f = folder / (s["id"] + (".png" if img[:4] == b"\x89PNG" else ".jpg"))
        f.write_bytes(img)
        return f"{f}"

    with ThreadPoolExecutor(4) as pool:
        said = [x for later in (False, True) for x in pool.map(one, [s for s in todo if bool(s.get("same_scene_as")) == later])]
    write(folder, data)
    print("\n".join(said))
    print("Now compare each one with the logo: mockups.py review")
    return 1 if any(x.startswith("FAIL") for x in said) else 0


def data_uri(f: Path) -> str:
    return f"data:{mimetypes.guess_type(f.name)[0] or 'image/jpeg'};base64,{base64.b64encode(f.read_bytes()).decode()}"


def review_sheet(folder: Path, data: dict) -> Path:
    e, rows = html.escape, ""
    for s in data["shots"]:
        f = photo_of(folder, s)
        if f:
            mark = (folder / f"{s['id']}-logo.svg").read_text(encoding="utf-8")
            rows += f'<section><div><h2>{e(s["id"])}</h2><p>{e(state(folder, s))}</p>{mark}<p>{CHECKLIST}</p></div><img src="{e(os.path.relpath(f, folder))}" alt=""></section>'
    out = folder / "review.html"
    out.write_text(
        f'<!doctype html><html lang="en"><meta charset="utf-8">{scenes.INTERNAL}<title>Fidelity review</title><style>body{{margin:32px;font:16px/1.5 system-ui;color:#1b1b1b}}'
        "section{display:grid;grid-template-columns:480px 1fr;gap:32px;margin:0 0 64px;align-items:start}section>div{position:sticky;top:24px}svg{width:100%;height:auto;border:1px solid #ddd}img{width:100%}h2{margin:0}</style>"
        f"<h1>Internal: is it still our logo?</h1>{rows}</html>\n", encoding="utf-8")  # fmt: skip
    return out


def review(folder: Path, photo: str | None, by: str | None, when: str | None, verdict: str | None, note: str) -> int:
    data = read(folder)
    if not photo:
        print(review_sheet(folder, data))
        for s in data["shots"]:
            print(f"{s['id']}: {state(folder, s)}")
        return 0 if all(state(folder, s) == "ok" for s in data["shots"]) else 1
    shot = next((s for s in data["shots"] if s["id"] == photo), None)
    f = shot and photo_of(folder, shot)
    if not f:
        print(f"FAIL there is no photo {photo}")
        return 1
    if not (by and when and verdict) or (verdict == "redo" and not note):
        print("FAIL a review says who compared it (--by), --date and --verdict; a `redo` also says what is wrong (--note)")
        return 1
    shot["review"] = {"verdict": verdict, "by": by, "date": when, "note": note, "photo": sha(f), "logo": bs_design.fingerprint(bs_design.load(folder / shot["design"]), True)}
    write(folder, data)
    print(f"{photo}: {verdict}")
    return 0


def pending(folder: Path) -> list[str]:
    return [f"{s['id']}: {x}" for s in read(folder)["shots"] if (x := state(folder, s)) != "ok"]


def board(folder: Path, out: Path) -> int:
    """The presentation. Each direction speaks with its own letter and colour; the photos do the work."""
    late = pending(folder)
    if late:
        print("\n".join(f"FAIL {x}" for x in late))
        print("Nothing is shown to a client before each photo was compared with the original logo: mockups.py review")
        return 1
    data, e = read(folder), html.escape
    groups: dict[str, list[dict]] = {}
    for s in data["shots"]:
        groups.setdefault(s["design"], []).append(s)
    ds = [bs_design.load(folder / f) for f in groups]
    t, many = words(ds[0].get("lang", "en")), len(ds) > 1
    body = css = ""

    def fig(s: dict, d: dict) -> str:
        name = title(s, d.get("lang", "en"))
        return f'<figure class="{"tall" if s["aspect"] == "2:3" else "wide"}"><img src="{data_uri(photo_of(folder, s))}" alt="{e(d["name"])}: {e(name)}"><figcaption>{e(name)}. {t["sim"]}</figcaption></figure>'

    for i, (d, shots) in enumerate(zip(ds, groups.values())):
        c, h, b, k = d["colors"], d["fonts"]["heading"], d["fonts"]["body"], scenes.Kit(d)
        # Two directions may use one family at different weights: the name of the face carries the number.
        face = re.sub(r"font-family:'([^']*)'", rf"font-family:'\1 {i}'", bs_design.font_css(d))
        s, w, hh = k.lay["primary"]
        mark = svg.to_svg(svg.recolor(s, k.way(c["primary"])), w, hh)
        css += (f"{face}.c{i}{{background:{c['background']};color:{c['ink']};font-family:'{b['family']} {i}','{b['family']}',{b['fallback']};font-weight:{b['weight']}}}"
                f".c{i} h2,.c{i} .say{{font-family:'{h['family']} {i}','{h['family']}',{h['fallback']};font-weight:{h['weight']}}}.c{i} header{{background:{c['primary']};color:{k.on(c['primary'])}}}")  # fmt: skip
        wide, tall = [x for x in shots if x["aspect"] == "3:2"], [x for x in shots if x["aspect"] == "2:3"]
        lead = wide.pop(0) if wide else tall.pop(0)
        rest = ""
        while wide or tall:
            if wide and tall:
                rest += f'<div class="row">{fig(tall.pop(0), d)}{fig(wide.pop(0), d)}</div>'
            else:
                pile = wide or tall
                pair = [pile.pop(0) for _ in range(min(2 if pile is tall else 1, len(pile)))]
                rest += f'<div class="{"even" if len(pair) > 1 else "full" if pile is wide else "alone"}">{"".join(fig(x, d) for x in pair)}</div>'
        idea = f'<div><h2>{"ABCDEF"[i % 6]}. {e(d.get("concept") or d["name"])}</h2><p>{e(d.get("idea", ""))}</p></div>' if many else f"<div><p>{e(d['tagline'])}</p></div>"
        body += f'<article class="c{i}"><header>{mark}{idea}</header><div class="full">{fig(lead, d)}</div><p class="say">{e(d["copy"]["headline"])}</p>{rest}</article>'
    if many:
        lines = ""
        for n in dict.fromkeys(s["piece"] for s in data["shots"]):
            lines += '<div class="same">' + "".join(fig(s, d) for d, shots in zip(ds, groups.values()) for s in shots if s["piece"] == n) + "</div>"
        body += f"<article class=versus><h2>{t['same']}</h2>{lines}</article>"
    page = (
        f'<!doctype html><html lang="{e(ds[0].get("lang", "en"))}"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{e(ds[0]["name"])}. {t["title"] if many else t["one"]}</title><style>{css}'
        "*{box-sizing:border-box}body{margin:0;font-size:20px;line-height:1.5}article{overflow:hidden}figure{margin:0;position:relative}img{display:block;width:100%;height:100%;object-fit:cover}"
        "figcaption{font-size:14px;padding:10px 0 0}.full figcaption{padding:10px 4vw 0}"
        "header{min-height:min(92vh,900px);padding:6vw 4vw 4vw;display:flex;flex-direction:column;justify-content:space-between;gap:80px}header svg{width:min(62vw,1000px);height:auto;max-height:50vh}"
        "header>div{display:grid;grid-template-columns:5fr 7fr;gap:4vw;align-items:baseline}header h2{font-size:clamp(24px,2.4vw,40px);margin:0;line-height:1.1}header p{margin:0;max-width:34ch;font-size:clamp(20px,2vw,32px);line-height:1.3}"
        ".say{margin:0;padding:11vw 4vw;font-size:clamp(44px,8.6vw,150px);line-height:.98;letter-spacing:-.025em;max-width:13ch;text-wrap:balance}"
        ".row{display:grid;grid-template-columns:4fr 9fr;gap:4vw;padding:0 0 8vw 4vw;align-items:end}.row:nth-of-type(odd){grid-template-columns:9fr 4fr;padding:0 4vw 8vw 0}.row:nth-of-type(odd) .tall{order:2}.row:nth-of-type(odd) .wide figcaption{padding-left:4vw}"
        ".even{display:grid;grid-template-columns:1fr 1fr;gap:4vw;padding:0 4vw 8vw}.even figure:last-child{margin-top:8vw}.alone{padding:0 4vw 8vw 50vw}.full{padding-bottom:4vw}"
        ".versus{padding:8vw 4vw;background:#fff;color:#1b1b1b;font-family:system-ui,sans-serif}.versus h2{font-size:clamp(28px,3vw,48px);margin:0 0 4vw;font-weight:600}"
        f".same{{display:grid;grid-template-columns:repeat({len(ds)},1fr);gap:2vw;margin-bottom:4vw}}"
        "@media(max-width:700px){header>div,.row,.row:nth-of-type(odd),.even{grid-template-columns:1fr}.row,.row:nth-of-type(odd),.alone{padding:0 4vw 12vw}.even figure:last-child{margin:0}}"
        f"</style>{body}</html>\n"
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    if len(ds) == 1:
        bs_design.stamp(ds[0], out)
    print(out)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["plan", "make", "review", "board"])
    ap.add_argument("paths", nargs="+", type=Path)
    ap.add_argument("--direction", type=Path)
    ap.add_argument("--pieces")
    ap.add_argument("--only")
    ap.add_argument("--with", dest="who", choices=list(MODELS))
    ap.add_argument("--model")
    ap.add_argument("--max", type=int, default=8)
    ap.add_argument("--photo")
    ap.add_argument("--by")
    ap.add_argument("--date", type=package.day)
    ap.add_argument("--verdict", choices=["ok", "redo"])
    ap.add_argument("--note", default="")
    ap.add_argument("-o", "--out", type=Path)
    a = ap.parse_args(argv)
    if a.cmd == "plan":
        if not a.direction or not a.out:
            ap.error("plan needs --direction and -o")
        return plan(a.paths, a.direction, a.pieces, a.out)
    folder = a.paths[0]
    if a.cmd == "make":
        return make(folder, a.only, a.who, a.model, a.max)
    if a.cmd == "review":
        return review(folder, a.photo, a.by, a.date, a.verdict, a.note)
    out = a.out or folder.parent / "presentation.html"
    return board(folder, out)


if __name__ == "__main__":
    sys.exit(main())
