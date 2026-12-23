#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["python-pptx>=1.0", "python-docx>=1.1"]
# ///
"""office.py - templates people without design tools can edit: a deck (.pptx) and a letter (.docx).

  uv run office.py design.json --kit DIR -o DIR [--size a4|letter]

Colours and fonts go into the theme, so new slides and charts come out on brand. Needs the PNG logos
of `logo.py kit`. Fonts are not embedded: install them, or Office shows the fallback.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import bs_color as col
import bs_design
try:
    from docx import Document
    from docx.shared import Mm, Pt, RGBColor
    from pptx import Presentation
    from pptx.chart.data import CategoryChartData
    from pptx.dml.color import RGBColor as PRGB
    from pptx.enum.chart import XL_CHART_TYPE
    from pptx.enum.text import MSO_ANCHOR
    from pptx.util import Emu, Inches
    from pptx.util import Pt as PPt
except ImportError as e:  # --help still answers; main() says what is missing
    MISSING = e.name
else:
    MISSING = ""


HINTS = {
    "en": {"title": "Write here what this slide proves", "left": "First idea\nWhat it is and why it matters, in two lines.", "right": "Second idea\nWhat changes compared with the first.",
           "chart": "Write here what the chart shows", "series": "Sample figures", "item": "Item", "letter": ["Dear …,", "First paragraph: why you are writing.", "Second paragraph: what you ask for, and by when."]},
    "es": {"title": "Escribe aquí lo que demuestra esta lámina", "left": "Primera idea\nQué es y por qué importa, en dos líneas.", "right": "Segunda idea\nQué cambia frente a la primera.",
           "chart": "Escribe aquí lo que muestra el gráfico", "series": "Datos de ejemplo", "item": "Dato", "letter": ["Hola, …:", "Primer párrafo: por qué escribes.", "Segundo párrafo: qué pides y para cuándo."]},
}  # fmt: skip


def hints(d: dict) -> dict:
    """What a person should write in each gap, in the brand's language."""
    return HINTS.get(d.get("lang", "en")[:2], HINTS["en"])


def themed(xml: bytes, d: dict) -> bytes:
    """Office reads chart and shape defaults from the theme part: put the brand there."""
    c, k = d["colors"], d.get("dark") or d["colors"]
    import palette

    slots = {"dk1": c["ink"], "lt1": c["background"], "dk2": k["background"], "lt2": c["surface"], "hlink": c["primary"], "folHlink": c["ink"]}
    slots |= {f"accent{i}": h for i, h in enumerate(d.get("charts") or palette.charts(d), 1)}
    t = xml.decode("utf-8")
    for name, h in slots.items():
        t = re.sub(rf"<a:{name}>.*?</a:{name}>", f'<a:{name}><a:srgbClr val="{h[1:].upper()}"/></a:{name}>', t, flags=re.S)
    for slot, role in (("majorFont", "heading"), ("minorFont", "body")):
        t = re.sub(rf'(<a:{slot}>\s*<a:latin typeface=")[^"]*', lambda m, r=role: m[1] + d["fonts"][r]["family"], t)
    return t.encode("utf-8")


def deck(d: dict, kit: dict, folder: Path, out: Path) -> Path:
    c, k, fonts = d["colors"], d.get("dark") or d["colors"], d["fonts"]
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    for part in prs.part.package.iter_parts():
        if str(part.partname).startswith("/ppt/theme/"):
            part._blob = themed(part.blob, d)
    pick = {r["on"]: r["version"] for r in kit["pairs"] if r.get("preferred")}
    where = {r["bg"]: r["on"] for r in kit["pairs"]}

    def slide(bg, blocks):
        s = prs.slides.add_slide(prs.slide_layouts[6])
        s.background.fill.solid()
        s.background.fill.fore_color.rgb = PRGB.from_string(bg[1:].upper())
        fg = col.best_text(bg, c["background"], c["ink"])
        for text, x, y, w, h, size, role in blocks:
            tf = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
            tf.word_wrap, tf.vertical_anchor = True, MSO_ANCHOR.TOP
            for i, line in enumerate(text.split("\n")):
                p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                r = p.add_run()
                r.text, r.font.size, r.font.name = line, PPt(size), fonts[role]["family"]
                r.font.bold, r.font.color.rgb = int(fonts[role]["weight"]) >= 600, PRGB.from_string(fg[1:].upper())
        layout = "horizontal" if "horizontal" in kit["layouts"] else "primary"
        png = folder / f"{kit['slug']}-{layout}-{pick.get(where.get(bg, ''), 'ink')}.png"
        if png.exists():
            pic = s.shapes.add_picture(str(png), Inches(0.7), Inches(6.62), height=Inches(0.42))
            pic.name = f"{d['name']} logo"
        return s

    t, hint = d["copy"], hints(d)
    slide(c["primary"], [(t["headline"], 0.7, 1.3, 10.5, 3, 54, "heading"), (d["tagline"], 0.7, 4.6, 9, 1, 22, "body")])
    slide(c["background"], [("1", 0.7, 0.8, 3, 2, 96, "heading"), (d["name"], 0.7, 3.0, 11, 1.5, 44, "heading")])
    slide(c["background"], [(t["headline"], 0.7, 0.7, 11.5, 1.4, 32, "heading"), (t["body"] or d["tagline"], 0.7, 2.4, 7, 3.5, 20, "body")])
    slide(c["surface"], [(hint["title"], 0.7, 0.7, 11.5, 1.4, 32, "heading"), (hint["left"], 0.7, 2.4, 5.4, 3.5, 20, "body"), (hint["right"], 6.9, 2.4, 5.4, 3.5, 20, "body")])
    s = slide(c["background"], [(hint["chart"], 0.7, 0.7, 11.5, 1.4, 32, "heading")])
    data = CategoryChartData()
    data.categories = [f"{hint['item']} {i}" for i in range(1, 5)]
    data.add_series(hint["series"], (3, 5, 4, 8))  # sample figures: edit them in the file
    ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.7), Inches(2.2), Inches(11.5), Inches(4.2), data).chart
    ch.has_legend = ch.has_title = ch.value_axis.visible = ch.value_axis.has_major_gridlines = False
    plot = ch.plots[0]
    plot.gap_width, plot.has_data_labels = 60, True
    ch.font.size, ch.font.name = PPt(16), fonts["body"]["family"]
    ch.font.color.rgb = PRGB.from_string(c["ink"][1:].upper())
    plot.series[0].format.fill.solid()
    plot.series[0].format.fill.fore_color.rgb = PRGB.from_string(c["primary"][1:].upper())
    slide(k["background"], [(d["tagline"] or d["name"], 0.7, 2.2, 11, 2.5, 48, "heading"), (t["url"], 0.7, 5.2, 9, 1, 20, "body")])
    f = out / f"{kit['slug']}-deck.pptx"
    prs.save(str(f))
    return f


def letter(d: dict, kit: dict, folder: Path, out: Path, size: str) -> Path:
    doc, t = Document(), d["copy"]
    s = doc.sections[0]
    s.page_width, s.page_height = (Mm(210), Mm(297)) if size == "a4" else (Mm(215.9), Mm(279.4))
    s.left_margin = s.right_margin = s.bottom_margin = Mm(20)
    s.top_margin = Mm(45)
    st = doc.styles["Normal"]
    st.font.name, st.font.size, st.font.color.rgb = d["fonts"]["body"]["family"], Pt(10.5), RGBColor.from_string(d["colors"]["ink"][1:].upper())
    layout = "horizontal" if "horizontal" in kit["layouts"] else "primary"
    png = next((p for w in ("color", "ink", "black") if (p := folder / f"{kit['slug']}-{layout}-{w}.png").exists()), None)
    if png:
        s.header.paragraphs[0].add_run().add_picture(str(png), height=Emu(Mm(12)))
    s.footer.paragraphs[0].text = "  ·  ".join(x for x in (t["address"], t["phone"], t["email"], t["url"]) if x)
    s.footer.paragraphs[0].runs[0].font.size = Pt(8)
    for line in hints(d)["letter"]:
        doc.add_paragraph(line)
    doc.add_paragraph(f"\n{t['person']}\n{t['role']}")
    f = out / f"{kit['slug']}-letter.docx"
    doc.save(str(f))
    return f


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("design")
    ap.add_argument("--kit", required=True, type=Path)
    ap.add_argument("-o", "--out", default="templates", type=Path)
    ap.add_argument("--size", choices=["a4", "letter"], default="a4")
    a = ap.parse_args()
    if MISSING:
        raise SystemExit(f"{MISSING} is not installed: run it with `uv run office.py …`, or `pip install python-pptx python-docx`")
    d = bs_design.load(a.design)
    kit = json.loads((a.kit / "kit.json").read_text(encoding="utf-8"))
    a.out.mkdir(parents=True, exist_ok=True)
    print(deck(d, kit, a.kit, a.out))
    print(letter(d, kit, a.kit, a.out, a.size))
    print("install to see them right: " + ", ".join(dict.fromkeys(d["fonts"][r]["family"] for r in ("heading", "body"))))
    bs_design.stamp(d, *a.out.glob(f"{kit['slug']}-*"))


if __name__ == "__main__":
    main()
