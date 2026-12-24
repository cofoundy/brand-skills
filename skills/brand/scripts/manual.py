#!/usr/bin/env python3
"""manual.py - the brand manual, drawn. Standard library only; the PDF needs a Chromium browser.

  manual.py identity/design.json --kit logo/kit [--copy identity/manual.json] [--icons DIR]
            [--mockups applications/mockups] -o manual.html [--pdf]

`--mockups` adds the brand in use, with the reviewed photographs. Everything else visual (clear space, minimum size,
allowed grounds, misuse, palette, type, grid, pattern) is drawn from design.json and kit.json, so the manual cannot disagree with the files.
The words come from manual.json (see ../examples/quilla/identity/manual.json). Sections with no content are
left out and listed at the end of the run: decide whether the brand needs them.
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path

import bs_color as col
import bs_design
import bs_render
import bs_svg as svg
import logo as lg
import mockups
import palette
import scenes

T = {
    "en": {
        "manual": "Brand manual", "essence": "What we stand for", "voice": "How we sound", "say": "We say", "avoid": "We don't say",
        "logo": "The logo", "family": "One logo, several shapes", "space": "Room to breathe", "space_t": "Keep a quarter of the symbol's height free on every side.",
        "min": "Smallest size", "grounds": "Which version goes on which colour", "grounds_t": "These are the only approved pairs. If a ground is not here, use white or the brand background.",
        "never": "Never", "misuse": ["Stretch it", "Tilt it", "Recolour it", "Add effects", "Outline it", "Crowd it", "Put it on a busy ground", "Rearrange it"],
        "icon": "App icon and avatar", "icon_t": "Always the small version. It survives a circular crop.", "color": "Colour", "color_t": "The bar shows how much of each colour a piece carries.",
        "swatch": "confirm on a printed swatch", "est": "estimate", "read": "What can be read on what", "type": "Typography", "grid": "Layout", "grid_t": "Twelve columns. Margins of one column. Align the headline, the image and the logo to the same edges.",
        "pattern": "Pattern", "pattern_t": "Made from the logo. It stays quiet behind text and never carries the message.", "icons": "Icons", "photo": "Photography", "yes": "Yes", "no": "No", "shots": "Shots we need",
        "illustration": "Illustration", "texture": "Texture and materials", "motion": "Movement", "ease": {"enter": "Enter", "exit": "Leave", "move": "Move"}, "sound": "Sound", "charts": "Charts", "charts_t": "One message per chart, written in the title. Highlight one thing; the rest stays grey. Label values directly.",
        "use": "In use", "partner": "With other brands", "partner_t": "Same visual height. One symbol of space on each side of the line. Each logo keeps its own colours.",
        "people": "Approvals and help", "roles": {"heading": "Headlines", "body": "Text"},
        "layouts": {"primary": "Primary", "horizontal": "Horizontal", "stacked": "Stacked", "wordmark": "Name only", "symbol": "Symbol", "submark": "Small version"},
        "uses": lg.USE, "ver": {"color": "full colour", "reversed": "reversed", "ink": "brand ink", "white": "white", "black": "black"},
        "role": {"background": "Background", "surface": "Surface", "ink": "Ink", "primary": "Primary", "accent": "Accent", "white": "White", "black": "Black", "dark background": "Dark background"},
    },
    "es": {
        "manual": "Manual de marca", "essence": "Qué nos mueve", "voice": "Cómo hablamos", "say": "Decimos", "avoid": "No decimos",
        "logo": "El logo", "family": "Un logo, varias formas", "space": "Espacio para respirar", "space_t": "Deja libre un cuarto de la altura del símbolo por cada lado.",
        "min": "Tamaño mínimo", "grounds": "Qué versión va sobre cada color", "grounds_t": "Estos son los únicos pares aprobados. Si un fondo no está aquí, usa blanco o el fondo de la marca.",
        "never": "Nunca", "misuse": ["Lo estires", "Lo inclines", "Le cambies el color", "Le pongas efectos", "Lo contornees", "Lo aprietes", "Lo pongas sobre un fondo recargado", "Reordenes sus partes"],
        "icon": "Ícono de app y avatar", "icon_t": "Siempre la versión pequeña. Resiste el recorte circular.", "color": "Color", "color_t": "La barra muestra cuánto de cada color lleva una pieza.",
        "swatch": "confirmar con muestra impresa", "est": "estimado", "read": "Qué se lee sobre qué", "type": "Tipografía", "grid": "Composición", "grid_t": "Doce columnas. Márgenes de una columna. Alinea el titular, la imagen y el logo a los mismos bordes.",
        "pattern": "Patrón", "pattern_t": "Sale del logo. Se queda en silencio detrás del texto y nunca lleva el mensaje.", "icons": "Íconos", "photo": "Fotografía", "yes": "Sí", "no": "No", "shots": "Tomas que necesitamos",
        "illustration": "Ilustración", "texture": "Texturas y materiales", "motion": "Movimiento", "ease": {"enter": "Entrar", "exit": "Salir", "move": "Moverse"}, "sound": "Sonido", "charts": "Gráficos", "charts_t": "Un mensaje por gráfico, escrito en el título. Resalta una cosa; el resto va en gris. Pon el valor junto al dato.",
        "use": "En uso", "partner": "Junto a otras marcas", "partner_t": "Misma altura visual. Un símbolo de espacio a cada lado de la línea. Cada logo conserva sus colores.",
        "people": "Aprobaciones y ayuda", "roles": {"heading": "Titulares", "body": "Texto"},
        "layouts": {"primary": "Principal", "horizontal": "Horizontal", "stacked": "Apilado", "wordmark": "Solo el nombre", "symbol": "Símbolo", "submark": "Versión pequeña"},
        "uses": {"primary": "La primera opción donde quepa.", "horizontal": "Espacios anchos y bajos: cabecera web, firma de correo, lateral de un vehículo.",
                 "stacked": "Espacios cuadrados o angostos: esquina de un afiche, frente de un empaque, merchandising.", "wordmark": "Donde el símbolo ya aparece cerca, o en una fila de aliados.",
                 "symbol": "Solo donde el nombre ya está presente: grande en una pared, una bolsa, un patrón.", "submark": "Tamaños pequeños: ícono de app, avatar, favicon, sello, bordado."},
        "ver": {"color": "a todo color", "reversed": "invertida", "ink": "tinta de marca", "white": "blanca", "black": "negra"},
        "role": {"background": "Fondo", "surface": "Superficie", "ink": "Tinta", "primary": "Principal", "accent": "Acento", "white": "Blanco", "black": "Negro", "dark background": "Fondo oscuro"},
    },
}  # fmt: skip
e = html.escape


def drawing(k: scenes.Kit, layout: str, way: str, pad=0.0) -> str:
    s, w, h = k.lay.get(layout) or k.lay["primary"]
    p = pad * max(w, h)
    return svg.to_svg(svg.recolor(svg.place(s, p, p), k.ways[way]), w + 2 * p, h + 2 * p)


def clear_space(k: scenes.Kit, kit: dict) -> str:
    s, w, h = k.lay["primary"]
    small = [x for x in s if x.group == "symbol"] or s
    b = svg.bbox(small)
    u = (b[3] - b[1]) / 4
    c = k.c
    line = f'fill="none" stroke="{c["accent"]}" stroke-width="{h / 160:g}" stroke-dasharray="{h / 40:g}"'
    marks = "".join(f'<rect x="{x}" y="{y}" width="{u}" height="{u}" fill="{c["accent"]}" fill-opacity=".28"/>'
                    for x, y in ((0, u + h / 2 - u / 2), (u + w, u + h / 2 - u / 2), (u + w / 2 - u / 2, 0), (u + w / 2 - u / 2, u + h)))  # fmt: skip
    body = svg.paths(svg.recolor(svg.place(s, u, u), k.way(c["background"])))
    return f'<svg viewBox="{-u / 4} {-u / 4} {w + 2.5 * u} {h + 2.5 * u}">{marks}<rect width="{w + 2 * u}" height="{h + 2 * u}" {line}/><rect x="{u}" y="{u}" width="{w}" height="{h}" {line}/>{body}</svg>'


def misuse(k: scenes.Kit, words: list[str]) -> str:
    bg, way = k.c["background"], next(n for n, m in k.ways.items() if m == k.way(k.c["background"]))
    ok = drawing(k, "primary", way, 0.04)
    s, w, h = k.lay["primary"]
    wrong = svg.to_svg(svg.recolor(s, dict(zip(k.c.values(), ("#7c3aed", "#ec4899", "#22c55e", "#eab308", "#ef4444")))), w, h)
    line = "".join(f'<path d="{x.d()}" fill="none" stroke="{k.c["ink"]}" stroke-width="{h / 60:g}"/>' for x in s)
    outline = f'<svg viewBox="{-0.04 * w} {-0.04 * w} {1.08 * w} {h + 0.08 * w}">{line}</svg>'
    sym, word = [x for x in s if x.group == "symbol"], [x for x in s if x.group == "wordmark"]
    if sym and word:
        a, b = svg.bbox(sym), svg.bbox(word)
        z = 0.5 * (b[3] - b[1]) / (a[3] - a[1])
        moved = svg.place(word, 0, 0) + svg.place(sym, (b[2] - b[0]) * 1.02, -(b[3] - b[1]) * 0.4, z)
        q = svg.bbox(moved)
        odd = svg.to_svg(svg.recolor(svg.place(moved, 0, 0), k.ways[way]), q[2] - q[0], q[3] - q[1])
    else:
        odd = f'<div style="transform:scaleX(-1)">{ok}</div>'
    stripes = f"repeating-linear-gradient(45deg,{k.c['accent']} 0 14px,{k.c['ink']} 14px 28px,{k.c['surface']} 28px 42px)"
    lorem = '<p style="position:absolute;margin:0;font-size:22px;line-height:1.05;left:14px;right:14px;top:32%">Lorem ipsum dolor sit amet consectetur adipiscing elit sed do</p>'
    cells = [(f'<div style="transform:scale(1.25,.6)">{ok}</div>', bg), (f'<div style="transform:rotate(-14deg)">{ok}</div>', bg), (wrong, bg),
             (f'<div style="filter:drop-shadow(8px 10px 5px #0009)">{ok}</div>', bg), (outline, bg), (ok + lorem, bg), (ok, stripes), (odd, bg)]  # fmt: skip
    if len(sym) + len(word) == 0:
        cells, words = cells[:-1], words[:-1]
    return "".join(f'<figure><div class="no" style="background:{b}"><div>{x}</div></div><figcaption>{e(n)}</figcaption></figure>' for (x, b), n in zip(cells, words))


def curve(name: str, p: list[float], color: str) -> str:
    x1, y1, x2, y2 = p
    return f'<figure><svg viewBox="-5 -25 110 140" style="max-width:220px"><path d="M0 100H100M0 100V0" stroke="#0003" fill="none"/><path d="M0 100C{x1 * 100} {100 - y1 * 100} {x2 * 100} {100 - y2 * 100} 100 0" fill="none" stroke="{color}" stroke-width="3"/></svg><figcaption>{e(name)} <code>{x1}, {y1}, {x2}, {y2}</code></figcaption></figure>'


def build(d: dict, kit: dict, copy: dict, icons: Path | None, used: Path | None = None) -> tuple[str, list[str]]:
    lang = copy.get("lang") or d.get("lang", "en")
    t = {**T.get(lang[:2], T["en"]), **copy.get("labels", {})}
    k, c, f, pages, missing = scenes.Kit(d), d["colors"], d["fonts"], [], []
    dark = d.get("dark") or c

    def page(title, body, bg=None, cls=""):
        bg = bg or c["background"]
        n = f'<h2>{e(title)}</h2>' if title else ""
        pages.append(f'<section class="{cls}" style="background:{bg};color:{k.on(bg)}">{n}{body}<footer><span>{e(d["name"])}</span><span>{len(pages) + 1}</span></footer></section>')

    as_obj = lambda x: {"text": x} if isinstance(x, str) else x  # noqa: E731 - a section can be one sentence
    words_of = lambda key, default: as_obj(copy.get(key) or default).get("text", default)  # noqa: E731

    def need(key, title, make, **kw):
        if copy.get(key):
            page(title, make(as_obj(copy[key])), **kw)
        else:
            missing.append(key)

    li = lambda xs: "<ul>" + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul>"  # noqa: E731
    p = lambda s, cls="": f'<p class="{cls}">{e(s)}</p>'  # noqa: E731
    page("", f'<div class="cover">{k_logo(k, c["primary"])}<div><h1>{e(t["manual"])}</h1><p>{e(copy.get("version", ""))}</p></div></div>', c["primary"])
    need("essence", t["essence"], lambda x: f'<div class="two fill"><p class="big">{e(x.get("idea", ""))}</p><div>{p(x.get("text", ""))}<div class="vals">'
         + "".join(f'<div><h3>{e(v["name"])}</h3>{p(v.get("means", ""))}</div>' for v in x.get("values", [])) + "</div></div></div>", bg=dark["background"])  # fmt: skip
    need("voice", t["voice"], lambda x: f'<p class="big">{e(x.get("essence", ""))}</p><div class="three"><div>' + "".join(f'<h3>{e(q["name"])}</h3>{p(q.get("means", ""))}' for q in x.get("qualities", []))
         + f'</div><div><h3>{e(t["say"])}</h3>{li(x.get("say", []))}</div><div><h3>{e(t["avoid"])}</h3>{li(x.get("avoid", []))}</div></div>')  # fmt: skip
    pref = {r["on"]: r for r in kit["pairs"] if r.get("preferred")}
    main = pref.get("background", {}).get("version", "ink")
    page(t["logo"], f'<div class="hero">{drawing(k, "primary", main)}</div>')
    page(t["family"], '<div class="fam' + (" many" if len(kit["layouts"]) > 4 else "") + '">' + "".join(
        f'<figure><div>{drawing(k, n, main, 0.02)}</div><figcaption><b>{e(t["layouts"][n])}</b> {e(t["uses"][n])}</figcaption></figure>' for n in kit["layouts"]) + "</div>")  # fmt: skip
    m = kit["min_size"]
    mini = f'<div class="mini"><div style="height:{m["screen_px"]}px">{drawing(k, "primary", main)}</div><p><b>{e(t["min"])}</b> {m["screen_px"]} px · {m["print_mm"]} mm</p></div>'
    page(t["space"], f'{p(t["space_t"])}<div class="space">{clear_space(k, kit)}</div>{mini}')
    grounds = "".join(
        f'<figure><div style="background:{r["bg"]}">{drawing(k, "primary", r["version"])}</div><figcaption><b>{e(t["role"].get(r["on"], r["on"]))}</b> {e(t["ver"][r["version"]])}, {r["ratio"]:.1f}:1</figcaption></figure>'
        for r in pref.values()
    )
    page(t["grounds"], f'{p(t["grounds_t"])}<div class="grid4">{grounds}</div>')
    page(t["never"], f'<div class="grid4">{misuse(k, t["misuse"])}</div>')
    if k.small:
        ib = lg.backgrounds(d).get(kit.get("icon_background", ""), c["background"])
        icon = lg.tile(svg.recolor(k.small, k.way(ib)), 200, ib)
        page(t["icon"], f'{p(t["icon_t"])}<div class="icons"><div style="width:300px;border-radius:66px;overflow:hidden;border:1px solid #0002">{icon}</div><div style="width:300px;border-radius:50%;overflow:hidden;border:1px solid #0002">{icon}</div>'
             + "".join(f'<div style="width:{s}px">{icon}</div>' for s in (96, 48, 32, 16)) + "</div>")  # fmt: skip
    share = d.get("proportion") or {"background": 50, "surface": 15, "ink": 12, "primary": 18, "accent": 5}
    mix, declared = bs_design.ink_mix(d), d.get("print", {})
    sw = ""
    for r in bs_design.ROLES:
        h, pr = c[r], declared.get(r, {})
        rgb = ", ".join(str(round(v * 255)) for v in col.rgb(h))
        note = "" if pr.get("cmyk") else f' ({t["est"]})'
        pan = pr.get("pantone") or t["swatch"]
        name = d.get("color_names", {}).get(r) or t["role"][r]
        sw += f'<div style="background:{h};color:{k.on(h)}"><h3>{e(name)}</h3><p>{h.upper()}<br>RGB {rgb}<br>CMYK {", ".join(map(str, mix(h)))}{e(note)}<br>Pantone: {e(pan)}</p></div>'
    bar = "".join(f'<i style="flex:{share.get(r, 0)};background:{c[r]}"></i>' for r in bs_design.ROLES)
    page(t["color"], f'<div class="sw">{sw}</div><div class="bar">{bar}</div>{p(t["color_t"])}')
    _, _, rows = palette.check(d)
    table = "".join(f'<figure><div style="background:{r["bg"]};color:{r["fg"]}">Aa</div><figcaption>{r["fg"]} / {r["bg"]}<br><b>{r["ratio"]:.1f}:1</b></figcaption></figure>' for r in rows if r["ok"])
    page(t["read"], f'<div class="grid4 aa">{table}</div>')
    spec = ""
    for r in ("heading", "body"):
        ff = f"font-family:'{e(f[r]['family'])}',{f[r]['fallback']};font-weight:{f[r]['weight']}"
        spec += f'<div style="{ff}"><p>{e(t["roles"][r])}: {e(f[r]["family"])} {f[r]["weight"]}</p><p style="font-size:120px;line-height:1">Aa</p><p style="font-size:26px;line-height:1.35">ABCDEFGHIJKLMNÑOPQRSTUVWXYZ<br>abcdefghijklmnñopqrstuvwxyz<br>áéíóúüç 0123456789 ¿?¡!&amp;@%</p></div>'
    head, text = d["copy"]["headline"], d["copy"]["body"] or d["tagline"]
    page(t["type"], f'<div class="two">{spec}</div>')
    page(t["type"], f'<div class="scale"><small>72 / 1.05</small><p style="font:{f["heading"]["weight"]} 72px/1.05 \'{e(f["heading"]["family"])}\'">{e(head)}</p><small>40 / 1.15</small><p style="font:{f["heading"]["weight"]} 40px/1.15 \'{e(f["heading"]["family"])}\'">{e(head)}</p><small>20 / 1.5</small><p style="font-size:20px;max-width:62ch">{e(text)}</p><small>14 / 1.4</small><p style="font-size:14px">{e(d["copy"]["url"])}</p></div>')
    cols = "".join(f'<rect x="{60 + i * 90}" y="0" width="70" height="560" fill="{c["accent"]}" fill-opacity=".13"/>' for i in range(12))
    k.n = 700
    size = k.fit(head, 420, 200, 56)
    demo = f'<svg viewBox="0 0 1200 560" style="max-height:600px">{scenes.box(0, 0, 1200, 560, c["surface"])}{k.photo(600, 0, 520, 560)}{k.logo(60, 48, 200, 44, c["surface"])}{k.text(60, 250, head, size, c["ink"], "heading", width=420, lead=1.06)}{cols}</svg>'
    page(t["grid"], p(words_of("layout", t["grid_t"])) + demo)
    if k.small:
        page(t["pattern"], p(words_of("pattern", t["pattern_t"])) + f'<svg viewBox="0 0 1200 480">{k.pattern(0, 0, 590, 480, c["primary"], 6)}{k.pattern(610, 0, 590, 480, c["surface"], 6)}</svg>')
    svgs = sorted(icons.glob("*.svg")) if icons else []
    if svgs:
        page(t["icons"], p(words_of("icons", "")) + f'<div class="ic" style="--n:{min(8, max(4, len(svgs[:24])))}">' + "".join(f'<figure><div>{x.read_text(encoding="utf-8")}</div><figcaption>{e(x.stem.replace("-", " "))}</figcaption></figure>' for x in svgs[:24]) + "</div>")
    else:
        missing.append("icons (folder)")

    def photo(x):
        shots = "".join(f'<svg viewBox="0 0 400 270">{k.photo(0, 0, 400, 270, i)}</svg>' for i in range(min(3, len(d.get("photos") or []))))
        return f'{p(x.get("text", ""), "lead")}<div class="grid4 ph">{shots}</div><div class="three"><div><h3>{e(t["yes"])}</h3>{li(x.get("yes", []))}</div><div><h3>{e(t["no"])}</h3>{li(x.get("no", []))}</div><div><h3>{e(t["shots"])}</h3>{li(x.get("shots", []))}</div></div>'

    need("photo", t["photo"], photo)
    for key in ("illustration", "texture"):
        need(key, t[key], lambda x: f'{p(x.get("text", ""), "lead")}<div class="two"><div><h3>{e(t["yes"])}</h3>{li(x.get("yes", []))}</div><div><h3>{e(t["no"])}</h3>{li(x.get("no", []))}</div></div>')
    need("motion", t["motion"], lambda x: p(x.get("text", ""), "lead") + '<div class="three">' + "".join(curve(t["ease"].get(n, n), v, c["primary"]) for n, v in x.get("easing", {}).items()) + "</div>" + li(x.get("rules", [])))
    need("sound", t["sound"], lambda x: p(x.get("text", ""), "lead") + li(x.get("rules", [])))
    one = lambda n: f"<div>{scenes.render(k, n)}</div>"  # noqa: E731
    page(t["charts"], p(words_of("charts", t["charts_t"])) + f'<div class="fit">{one("chart")}</div>')
    shots = mockups.read(used)["shots"] if used else []
    for s in shots:
        name = f'{mockups.title(s, lang)}. {mockups.words(lang)["sim"]}'
        page("", f'<img src="{mockups.data_uri(mockups.photo_of(used, s))}" alt="{e(name)}"><p>{e(name)}</p>', cls="shot " + ("tall" if s["aspect"] == "2:3" else "wide"))
    if not shots:
        missing.append("the brand in use (--mockups)")
    page(t["partner"], p(words_of("partner", t["partner_t"])) + f'<div class="fit">{one("cobrand")}</div>')
    need("people", t["people"], lambda x: '<div class="three">' + "".join(f'<div><h3>{e(q["what"])}</h3>{p(q["who"])}{p(q.get("how", ""))}</div>' for q in x) + "</div>", bg=dark["background"])
    css = f"""{bs_design.font_css(d)}
@page{{size:1600px 900px;margin:0}}*{{box-sizing:border-box}}body{{margin:0;background:#888;font-family:'{f["body"]["family"]}',{f["body"]["fallback"]};font-weight:{f["body"]["weight"]};font-size:20px;line-height:1.5}}
section{{width:1600px;height:900px;padding:72px 96px 84px;margin:0 auto;position:relative;overflow:hidden;break-after:page;display:flex;flex-direction:column;gap:24px}}section:last-child{{break-after:auto}}
h1,h2,h3,.big{{font-family:'{f["heading"]["family"]}',{f["heading"]["fallback"]};font-weight:{f["heading"]["weight"]};line-height:1.1;margin:0;text-wrap:balance}}h1{{font-size:72px}}h2{{font-size:46px;letter-spacing:-.015em}}h3{{font-size:28px;margin-bottom:8px}}p{{margin:0;max-width:70ch}}.big{{font-size:84px;line-height:1.02;letter-spacing:-.02em;max-width:17ch}}.lead{{font-size:44px;line-height:1.2;max-width:30ch;text-wrap:balance}}
footer{{position:absolute;left:96px;right:96px;bottom:32px;display:flex;justify-content:space-between;font-size:14px;opacity:.7}}ul{{margin:0;padding-left:1.1em}}li{{margin:6px 0}}figure{{margin:0}}figcaption{{font-size:18px;line-height:1.4;padding-top:10px}}svg{{display:block;width:100%;height:auto}}small{{opacity:.7;font-size:14px}}
.cover{{flex:1;display:flex;flex-direction:column;justify-content:space-between}}.cover svg{{width:auto;height:150px;align-self:flex-start}}.two,.three{{display:grid;grid-template-columns:1fr 1fr;gap:64px}}.fill{{flex:1;align-items:end;font-size:24px;padding-bottom:28px}}.three{{grid-template-columns:repeat(3,1fr);font-size:23px;margin-top:auto;padding-bottom:28px}}h3:not(:first-child){{margin-top:24px}}.vals{{display:grid;grid-template-columns:1fr 1fr;gap:28px;margin-top:36px}}
.hero{{flex:1;display:grid;place-items:center}}.hero svg{{width:auto;height:300px;max-width:1100px}}.fam{{flex:1;display:grid;grid-template-columns:repeat(2,1fr);gap:28px 64px;align-content:space-evenly}}.fam.many{{grid-template-columns:repeat(3,1fr)}}.fam figure>div{{height:230px;display:flex;align-items:center}}.fam svg{{width:auto;height:auto;max-width:min(100%,520px);max-height:220px}}
.space{{flex:1;display:grid;place-items:center;min-height:0}}.space svg{{width:auto;height:430px;max-width:1300px}}.mini{{display:flex;gap:32px;align-items:center}}.mini svg{{height:100%;width:auto}}
.grid4{{display:grid;grid-template-columns:repeat(4,1fr);gap:24px}}.grid4 figure>div{{height:220px;display:grid;place-items:center;border:1px solid #0001;overflow:hidden;position:relative}}.grid4 figure>div>svg{{width:62%;max-height:150px}}.no>div{{width:62%}}.no::after{{content:"";position:absolute;inset:0;background:linear-gradient(to top right,transparent calc(50% - 1.5px),#d1242f calc(50% - 1.5px),#d1242f calc(50% + 1.5px),transparent calc(50% + 1.5px))}}.aa figure>div{{font:{f["heading"]["weight"]} 80px/1 '{f["heading"]["family"]}'}}.ph:empty{{display:none}}.ph{{grid-template-columns:repeat(3,1fr)}}
.icons{{flex:1;display:flex;align-items:center;gap:48px}}.sw{{flex:1;display:grid;grid-template-columns:repeat(5,1fr);gap:0;border:1px solid #0002}}.sw>div{{padding:28px;display:flex;flex-direction:column;justify-content:flex-end;font-size:16px}}.bar{{display:flex;height:64px;border:1px solid #0002}}.scale{{display:grid;grid-template-columns:110px 1fr;gap:26px 24px;align-items:baseline}}
.ic{{flex:1;display:grid;grid-template-columns:repeat(var(--n),1fr);gap:32px;align-content:center}}.ic figure>div{{width:min(100%,220px)}}.shot{{padding:0;display:block}}.shot img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}.shot.tall img{{left:auto;width:600px}}.shot p{{position:absolute;left:96px;bottom:72px;font-size:16px}}.shot.wide p,.shot.wide footer{{color:#fff;opacity:1;text-shadow:0 0 12px #000c}}.shot.tall footer{{right:696px}}.fit{{flex:1;min-height:0;display:grid;place-items:center}}.fit svg{{width:auto;height:560px;max-width:100%}}"""
    doc = f'<!doctype html><html lang="{e(lang)}"><meta charset="utf-8"><title>{e(d["name"])} · {e(t["manual"])}</title><style>{css}</style>{"".join(pages)}</html>\n'
    return doc, missing


def k_logo(k: scenes.Kit, bg: str) -> str:
    s, w, h = k.lay["primary"]
    return svg.to_svg(svg.recolor(s, k.way(bg)), w, h)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("design")
    ap.add_argument("--kit", required=True, type=Path)
    ap.add_argument("--copy")
    ap.add_argument("--icons", type=Path)
    ap.add_argument("--mockups", type=Path)
    ap.add_argument("-o", "--out", default="manual.html")
    ap.add_argument("--pdf", action="store_true")
    a = ap.parse_args(argv)
    d = bs_design.load(a.design)
    if not d.get("logo"):
        raise SystemExit("design.json has no `logo`")
    kit = json.loads((a.kit / "kit.json").read_text(encoding="utf-8"))
    copy = json.loads(Path(a.copy).read_text(encoding="utf-8")) if a.copy else {}
    late = mockups.pending(a.mockups) if a.mockups else []
    if late:
        print("\n".join(f"FAIL {x}" for x in late))
        return 1
    doc, missing = build(d, kit, copy, a.icons, a.mockups)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    bs_design.stamp(d, out, out.with_suffix(".pdf"))
    print(f"{out}: {doc.count('<section')} pages")
    if missing:
        print(f"left out, no content: {', '.join(missing)}")
    if a.pdf:
        try:
            bs_render.html_to_pdf(out, out.with_suffix(".pdf"))
            print(out.with_suffix(".pdf"))
        except bs_render.NoRenderer as x:
            print(f"skipped PDF: {x}. Open the HTML and print it to PDF.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
