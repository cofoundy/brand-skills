"""The tools, run on the fictional brand in skills/brand/examples/quilla."""

import contextlib
import io
import json
import re
import shutil
import sys
import tempfile
import unittest
import xml.dom.minidom
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills/brand/scripts"))
import bs_color as col  # noqa: E402
import bs_design  # noqa: E402
import bs_svg as svg  # noqa: E402
import delivery  # noqa: E402
import logo  # noqa: E402
import manual  # noqa: E402
import mockups  # noqa: E402
import moodboard  # noqa: E402
import motion  # noqa: E402
import package  # noqa: E402
import palette  # noqa: E402
import pattern  # noqa: E402
import positioning_map  # noqa: E402
import scenes  # noqa: E402
import sound  # noqa: E402
import survey  # noqa: E402

QUILLA = ROOT / "skills/brand/examples/quilla"
DESIGN = str(QUILLA / "identity/design.json")
DIRECTION = QUILLA / "identity/direction.json"


def run(tool, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = tool.main([str(a) for a in args])
    return code or 0, out.getvalue()


class Base(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.tmp = Path(td.name)

    def design(self, **changes) -> Path:
        d = json.loads(Path(DESIGN).read_text(encoding="utf-8"))
        d["logo"] = str(QUILLA / "logo/logo.svg")
        for k, v in changes.items():
            d[k] = {**d[k], **v} if isinstance(v, dict) and isinstance(d.get(k), dict) else v
        f = self.tmp / "design.json"
        f.write_text(json.dumps(d), encoding="utf-8")
        return f


class Help(Base):
    def test_uv_scripts_answer_help_without_their_packages(self):
        import subprocess

        for name in ("wordmark", "office"):
            cmd = [sys.executable, "-S", str(ROOT / f"skills/brand/scripts/{name}.py")]
            self.assertEqual(subprocess.run([*cmd, "--help"], capture_output=True).returncode, 0, name)
            args = ["--font", "x", "--text", "x"] if name == "wordmark" else ["x", "--kit", "x"]
            self.assertIn("uv run", subprocess.run([*cmd, *args], capture_output=True, text=True).stderr)


class Color(Base):
    def test_contrast_matches_wcag(self):
        self.assertAlmostEqual(col.contrast("#000000", "#ffffff"), 21, places=2)
        self.assertAlmostEqual(col.contrast("#777777", "#ffffff"), 4.48, places=2)

    def test_check_says_it_read_the_rivals(self):
        f = self.tmp / "rivals.json"
        for data, code, said in (({"Far": ["#7a1fa2"]}, 0, "1 colours of 1 rivals compared"), ({"Near": ["#0b6e60"]}, 0, "competitor Near"), ({}, 1, "nothing was compared")):
            f.write_text(json.dumps(data), encoding="utf-8")
            got, out = run(palette, "check", DESIGN, "--competitors", f)
            self.assertEqual(got, code, out)
            self.assertIn(said, out)

    def test_oklch_round_trip(self):
        for h in ("#0b6e69", "#e2562a", "#fbf7f0", "#10302f"):
            self.assertLess(col.distance(h, col.from_oklch(*col.oklch(h))), 0.01)

    def test_neon_is_flagged_for_print(self):
        self.assertGreater(col.print_shift("#39ff14"), 0.06)
        self.assertLess(col.print_shift("#0b6e69"), 0.06)

    def test_palette_passes_and_a_weak_one_fails(self):
        self.assertEqual(run(palette, "check", DESIGN)[0], 0)
        self.assertEqual(run(palette, "check", self.design(colors={"ink": "#b9b4aa"}))[0], 1)

    def test_rival_with_the_same_colour_is_reported(self):
        f = self.tmp / "c.json"
        f.write_text('{"Rival": ["#0c6f6a"]}', encoding="utf-8")
        self.assertIn("Rival", run(palette, "check", DESIGN, "--competitors", f)[1])

    def test_tokens(self):
        run(palette, "tokens", DESIGN, "-o", self.tmp)
        json.loads((self.tmp / "tokens.json").read_text(encoding="utf-8"))
        self.assertIn("prefers-color-scheme: dark", (self.tmp / "tokens.css").read_text(encoding="utf-8"))


class Logo(Base):
    def test_example_passes(self):
        self.assertEqual(run(logo, "check", DESIGN)[0], 0)

    def test_live_text_and_foreign_colour_fail(self):
        for bad in ('<text x="0" y="9">Quilla</text>', '<path fill="#ff00ff" d="M0 0H9V9Z"/>'):
            f = self.tmp / "l.svg"
            f.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 90 30"><g id="symbol"><path fill="#0b6e69" d="M0 0H30V30H0Z"/>{bad}</g></svg>', encoding="utf-8")
            self.assertEqual(run(logo, "check", self.design(logo=str(f)))[0], 1, bad)

    def test_kit_allows_only_legible_pairs(self):
        code, _ = run(logo, "kit", DESIGN, "-o", self.tmp / "kit")
        self.assertEqual(code, 0)
        kit = json.loads((self.tmp / "kit/kit.json").read_text(encoding="utf-8"))
        self.assertTrue(all(r["ratio"] >= logo.MIN_RATIO for r in kit["pairs"] if r["approved"]))
        self.assertEqual(len({r["on"] for r in kit["pairs"]}), sum(bool(r.get("preferred")) for r in kit["pairs"]))
        for ext in ("svg", "pdf", "eps"):
            self.assertTrue(list((self.tmp / "kit").glob(f"*-primary-color.{ext}")), ext)
        for f in (self.tmp / "kit").glob("*.svg"):
            xml.dom.minidom.parse(str(f))

    def test_copy_is_similar_and_a_square_is_not(self):
        src = QUILLA / "logo/logo.svg"
        d = self.tmp / "rivals"
        d.mkdir()
        shutil.copy(src, d / "copy.svg")
        self.assertEqual(run(logo, "similar", src, "--against", d)[0], 1)
        (d / "copy.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 9"><path d="M0 0H9V1H0Z"/></svg>', encoding="utf-8")
        self.assertEqual(run(logo, "similar", src, "--against", d)[0], 0)

    def test_transforms_and_shapes(self):
        dr = svg.read('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><g id="symbol" transform="translate(10 20) scale(2)"><rect width="10" height="5"/><circle cx="20" cy="5" r="5"/></g></svg>')
        self.assertEqual([round(v, 1) for v in svg.bbox(dr.shapes)], [10, 20, 60, 40])


class Map(Base):
    def make(self, pts):
        f = self.tmp / "m.json"
        f.write_text(json.dumps({"x": {"low": "a", "high": "b"}, "y": {"low": "c", "high": "d"},
                                 "brands": [{"name": n, "x": x, "y": y, "basis": "E1", "kind": k} for n, x, y, k in pts]}), encoding="utf-8")  # fmt: skip
        return run(positioning_map, f, "-o", self.tmp / "m.svg")

    def test_map_that_separates_passes(self):
        code, out = self.make([("A", 0.1, 0.8, "rival"), ("B", 0.85, 0.75, "rival"), ("C", 0.2, 0.15, "rival"), ("D", 0.6, 0.3, "rival"), ("Us", 0.9, 0.1, "goal")])
        self.assertEqual(code, 0, out)

    def test_axis_that_says_nothing_fails(self):
        self.assertEqual(self.make([("A", 0.9, 0.8, "rival"), ("B", 0.88, 0.2, "rival"), ("C", 0.92, 0.5, "rival"), ("D", 0.9, 0.35, "rival"), ("Us", 0.5, 0.5, "goal")])[0], 1)


class Making(Base):
    def test_all_scenes_are_valid_svg(self):
        k = scenes.Kit(bs_design.load(DESIGN))
        for n in scenes.SCENES:
            with self.subTest(n):
                xml.dom.minidom.parseString(scenes.render(k, n).encode())

    def test_board_shows_the_same_scenes_for_each_concept(self):
        b = self.design(concept="Other", colors={"primary": "#5b2a86"})
        run(scenes, "board", DESIGN, b, "--scenes", "web,card", "-o", self.tmp / "b.html")
        self.assertEqual((self.tmp / "b.html").read_text(encoding="utf-8").count("<figure>"), 4)

    def test_ids_do_not_collide_in_one_page(self):
        run(scenes, "board", DESIGN, self.design(concept="B"), "--scenes", "all", "-o", self.tmp / "b.html")
        ids = re.findall(r'(?:clipPath|pattern) id="([hp]\d+)"', (self.tmp / "b.html").read_text(encoding="utf-8"))
        self.assertEqual(len(ids), len(set(ids)))

    def test_a_submark_over_the_logo_is_caught(self):
        d = bs_design.load(DESIGN)
        text = (QUILLA / "logo/logo.svg").read_text(encoding="utf-8")
        for x, bad in ((0, True), (5000, False)):
            sub = f'<g id="submark"><path fill="{d["colors"]["primary"]}" d="M{x} 0H{x + 40}V40H{x}Z"/></g></svg>'
            fails, _ = logo.check(d, svg.read(text.replace("</svg>", sub)))
            self.assertEqual(any("on top" in f for f in fails), bad, fails)

    def test_every_scene_has_a_spanish_title(self):
        self.assertEqual({v[3] for v in scenes.SCENES.values()} - set(scenes.ES), set())

    def test_a_section_can_be_one_sentence(self):
        run(logo, "kit", DESIGN, "-o", self.tmp / "kit")
        kit = json.loads((self.tmp / "kit/kit.json").read_text(encoding="utf-8"))
        copy = {"lang": "es", "texture": "Una sola frase", "motion": "Otra frase", "pattern": {"text": "Con objeto"}}
        page = manual.build(bs_design.load(DESIGN), kit, copy, None)[0]
        for s in ("Una sola frase", "Otra frase", "Con objeto"):
            self.assertIn(s, page)

    def test_hostile_text_stays_text(self):
        f = self.design(copy={"headline": "<script>alert(1)</script> & co"})
        run(scenes, "board", f, "--scenes", "web", "-o", self.tmp / "b.html")
        self.assertNotIn("<script>", (self.tmp / "b.html").read_text(encoding="utf-8"))

    def test_manual_has_every_drawn_section_in_both_languages(self):
        run(logo, "kit", DESIGN, "-o", self.tmp / "kit")
        for lang, never in (("es", "Nunca"), ("en", "Never")):
            copy = json.loads((QUILLA / "identity/manual.json").read_text(encoding="utf-8"))
            copy["lang"] = lang
            (self.tmp / "c.json").write_text(json.dumps(copy), encoding="utf-8")
            code, out = run(manual, DESIGN, "--kit", self.tmp / "kit", "--copy", self.tmp / "c.json", "-o", self.tmp / "m.html")
            page = (self.tmp / "m.html").read_text(encoding="utf-8")
            self.assertEqual(code, 0)
            self.assertIn(f"<h2>{never}</h2>", page)
            self.assertGreaterEqual(page.count("<section"), 18)
        self.assertEqual(set(manual.T["en"]), set(manual.T["es"]))

    def test_pattern_motion_sound(self):
        self.assertEqual(run(pattern, "tile", DESIGN, "-o", self.tmp)[0], 0)
        self.assertEqual(run(motion, DESIGN, "-o", self.tmp)[0], 0)
        self.assertIn("prefers-reduced-motion", (self.tmp / "logo-reveal.svg").read_text(encoding="utf-8"))
        (self.tmp / "m.json").write_text('{"timbre": "bell", "notes": [{"note": "G4", "at": 0, "for": 0.2}]}', encoding="utf-8")
        run(sound, self.tmp / "m.json", "-o", self.tmp / "s.wav")
        self.assertEqual((self.tmp / "s.wav").read_bytes()[:4], b"RIFF")

    def test_icon_set_with_mixed_strokes_fails(self):
        d = self.tmp / "icons"
        d.mkdir()
        icon = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#111" stroke-width="{}" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12H20"/></svg>'
        for n, w in (("a", 2), ("b", 2), ("c", 2)):
            (d / f"{n}.svg").write_text(icon.format(w), encoding="utf-8")
        self.assertEqual(run(pattern, "icons", d)[0], 0)
        (d / "c.svg").write_text(icon.format(1), encoding="utf-8")
        self.assertEqual(run(pattern, "icons", d)[0], 1)

    def test_moodboards_need_two_stories(self):
        self.assertTrue(any("not a choice" in f for f in moodboard.audit([{"name": "A"}], self.tmp)))


class Survey(Base):
    def test_a_tie_has_no_winner(self):
        self.assertIsNone(survey.choice([{"choice": c} for c in "AAAAAABBBB"], "choice")[0])
        self.assertEqual(survey.choice([{"choice": c} for c in "A" * 40 + "B" * 12], "choice")[0], "A")

    def test_wave(self):
        make = lambda k, n: [{"aware": "1" if i < k else "0"} for i in range(n)]  # noqa: E731
        self.assertEqual(survey.wave(make(10, 100), make(13, 100))[0][-1], "no proof of change")
        self.assertEqual(survey.wave(make(10, 100), make(40, 100))[0][-1], "moved")


class Mockups(Base):
    def setUp(self):
        super().setUp()
        self.designs = []
        for slug, primary in (("a", "#0b6e69"), ("b", "#7a2e1f")):
            shutil.copytree(QUILLA, self.tmp / slug)
            (self.tmp / slug / "identity").rename(self.tmp / slug / slug)
            f = self.tmp / slug / slug / "design.json"
            d = json.loads(f.read_text(encoding="utf-8"))
            d["colors"]["primary"] = primary
            f.write_text(json.dumps(d), encoding="utf-8")
            self.designs.append(f)
        self.dir = self.tmp / "mockups"
        self.plan()

    def plan(self, direction=None):
        code, out = run(mockups, "plan", *self.designs, "--direction", direction or DIRECTION, "--pieces", "kayak,poster", "-o", self.dir)
        self.assertEqual(code, 0, out)
        return out

    def shoot(self):
        for s in mockups.read(self.dir)["shots"]:
            (self.dir / (s["id"] + ".jpg")).write_bytes(s["id"].encode())

    def approve(self, *ids):
        for i in ids or [s["id"] for s in mockups.read(self.dir)["shots"]]:
            self.assertEqual(run(mockups, "review", self.dir, "--photo", i, "--by", "Inés", "--date", "2026-01-02", "--verdict", "ok")[0], 0)

    def test_only_the_brand_changes_between_concepts(self):
        a, _, b, _ = mockups.read(self.dir)["shots"]
        head = lambda s: s["prompt"].splitlines()[:4]  # noqa: E731
        self.assertEqual(head(a), head(b))
        self.assertEqual((a["same_scene_as"], b["same_scene_as"]), (None, "a/kayak"))
        self.assertIn("#7a2e1f", b["prompt"])

    def test_without_a_key_the_prompts_are_ready(self):
        from unittest import mock

        with mock.patch.dict("os.environ", {"OPENAI_API_KEY": "", "GEMINI_API_KEY": ""}):
            code, out = run(mockups, "make", self.dir)
        self.assertEqual(code, 2)
        self.assertIn("a/kayak.prompt.txt", out)
        self.assertIn("the photo of a/kayak", out)

    def test_make_shoots_the_first_concept_first_and_redoes_with_the_note(self):
        from unittest import mock

        for s in mockups.read(self.dir)["shots"]:  # CI may have no renderer
            for r in s["references"]:
                (self.dir / r).write_bytes(b"png")
        calls = []

        def fake(key, model, text, refs, aspect):
            calls.append((text, [r.name for r in refs]))
            return b"photo %d" % len(calls)

        with mock.patch.object(mockups, "openai", fake), mock.patch.dict("os.environ", {"OPENAI_API_KEY": "k"}):
            self.assertEqual(run(mockups, "make", self.dir, "--max", "3")[0], 1)
            self.assertEqual(calls, [])
            code, out = run(mockups, "make", self.dir)
            self.assertEqual(code, 0, out)
            self.assertEqual(sorted(r[-1] for _, r in calls[2:]), ["kayak.jpg", "poster.jpg"])
            self.assertEqual(run(mockups, "review", self.dir, "--photo", "a/kayak", "--by", "Inés", "--date", "2026-01-02", "--verdict", "redo")[0], 1)
            run(mockups, "review", self.dir, "--photo", "a/kayak", "--by", "Inés", "--date", "2026-01-02", "--verdict", "redo", "--note", "the tail is missing")
            run(mockups, "make", self.dir)
        self.assertEqual(len(calls), 5)
        self.assertIn("the tail is missing", calls[-1][0])
        self.assertTrue((self.dir / "rejected/a-kayak-1.jpg").exists())

    def test_nothing_is_presented_before_its_review(self):
        self.shoot()
        self.approve("a/kayak", "a/poster", "b/kayak")
        out = self.tmp / "p.html"
        code, said = run(mockups, "board", self.dir, "-o", out)
        self.assertEqual((code, "b/poster: not reviewed" in said, out.exists()), (1, True, False))
        self.approve("b/poster")
        self.assertEqual(run(mockups, "board", self.dir, "-o", out)[0], 0)
        page = out.read_text(encoding="utf-8")
        self.assertEqual(page.count("Imagen simulada"), 8)
        self.assertNotIn("internal-check", page)
        self.assertIn("internal-check", Path(run(mockups, "review", self.dir)[1].splitlines()[0]).read_text(encoding="utf-8"))

    def test_a_review_expires_with_the_photo_or_the_logo(self):
        self.shoot()
        self.approve()
        (self.dir / "a/kayak.jpg").write_bytes(b"other")
        f = self.tmp / "b/logo/logo.svg"
        f.write_text(f.read_text(encoding="utf-8").replace("#e2562a", "#e2562b"), encoding="utf-8")
        late = " ".join(mockups.pending(self.dir))
        self.assertIn("a/kayak: not reviewed", late)
        self.assertIn("b/poster: the logo or the colours changed", late)

    def test_a_new_brief_keeps_the_old_photos_aside_and_says_so(self):
        self.shoot()
        self.assertNotIn("moved", self.plan())
        way = {**json.loads(DIRECTION.read_text(encoding="utf-8")), "light": "hard noon sun"}
        (self.tmp / "other.json").write_text(json.dumps(way), encoding="utf-8")
        self.assertIn("4 photo(s) moved", self.plan(self.tmp / "other.json"))
        self.assertTrue((self.dir / "rejected/b-poster-1.jpg").exists())


class Package(Base):
    def setUp(self):
        super().setUp()
        self.pkg = self.tmp / "brand"
        self.pkg.mkdir()
        (self.pkg / "brand.yaml").write_text("name: Quilla\nupdated: 2026-01-01\nartifacts:\n  context: false\n", encoding="utf-8")

    def write(self, name, text="Enough words to count as a real file, not a placeholder."):
        f = self.pkg / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")

    def test_save_turns_the_flag_on(self):
        self.assertEqual(run(package, "save", self.pkg, "context", "--date", "2026-01-02")[0], 1)
        self.write("context.md")
        self.assertEqual(run(package, "save", self.pkg, "context", "--date", "2026-01-02")[0], 0)
        self.assertIn("  context: true", (self.pkg / "brand.yaml").read_text(encoding="utf-8"))

    def test_no_logo_before_the_concept(self):
        self.write("logo.md")
        code, out = run(package, "save", self.pkg, "logo", "--date", "2026-01-02")
        self.assertEqual(code, 1)
        self.assertIn("concepts.md comes first", out)
        self.assertEqual(run(package, "save", self.pkg, "logo", "--date", "2026-01-02", "--skip", "only a favicon")[0], 0)
        self.assertIn("only a favicon", (self.pkg / "decisions.md").read_text(encoding="utf-8"))

    def test_gate_needs_something_to_decide(self):
        code, out = run(package, "decide", self.pkg, "concept", "--by", "Inés", "--date", "2026-01-02", "--what", "x")
        self.assertEqual((code, "concepts.md" in out), (1, True))

    def test_name_waits_for_the_brief(self):
        self.write("naming.md")
        self.assertIn("brief.md comes first", run(package, "save", self.pkg, "naming", "--date", "2026-01-02")[1])

    def test_adopted_concept_makes_a_kit_and_an_old_kit_is_refused(self):
        shutil.copytree(QUILLA, self.pkg / "concepts/quilla")
        shutil.move(self.pkg / "concepts/quilla/identity", self.pkg / "concepts/a")
        shutil.move(self.pkg / "concepts/quilla/logo", self.pkg / "concepts/logo")
        self.write("concepts.md")
        self.assertEqual(run(package, "adopt", self.pkg, "concepts/a")[0], 1)
        run(package, "decide", self.pkg, "concept", "--by", "Inés", "--date", "2026-01-02", "--what", "a")
        code, out = run(package, "adopt", self.pkg, "concepts/a")
        self.assertEqual(code, 0, out)
        design = self.pkg / "identity/design.json"
        design.unlink()
        (self.pkg / "logo/logo.svg").write_text("<svg/>", encoding="utf-8")
        self.assertIn("already another file", run(package, "adopt", self.pkg, "concepts/a")[1])
        (self.pkg / "logo/logo.svg").unlink()
        self.assertEqual(run(package, "adopt", self.pkg, "concepts/a")[0], 0)
        self.assertEqual(run(logo, "kit", design, "-o", self.pkg / "logo/kit")[0], 0)
        f = self.pkg / "logo/logo.svg"
        f.write_text(f.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        self.assertIn("logo/kit was made before", run(delivery, "build", self.pkg, "--date", "2026-01-05", "-o", self.pkg / "delivery/v1.0")[1])

    def test_the_documented_route_from_an_empty_package(self):
        """The commands as the skills write them, in order, from inside the package, creating no folder by hand."""
        import os

        home = os.getcwd()
        self.addCleanup(os.chdir, home)
        os.chdir(self.pkg)

        def ok(tool, *args):
            code, out = run(tool, *args)
            self.assertEqual(code, 0, f"{args}: {out}")

        def saved(*names):
            for n in names:
                self.write(package.ARTIFACTS[n][0])
                ok(package, "save", ".", n, "--date", "2026-01-02")

        def decided(gate):
            ok(package, "decide", ".", gate, "--by", "Inés", "--date", "2026-01-02", "--what", "yes")

        def photographed(design, folder, board):
            ok(mockups, "plan", design, "--direction", DIRECTION, "--pieces", "kayak,drybag", "-o", folder)
            for s in mockups.read(Path(folder))["shots"]:
                Path(folder, s["id"] + ".jpg").write_bytes(b"photo of " + s["id"].encode())
                ok(mockups, "review", folder, "--photo", s["id"], "--by", "Inés", "--date", "2026-01-02", "--verdict", "ok")
            ok(mockups, "board", folder, "-o", board)

        saved("context", "audience", "competitors", "positioning", "strategy", "brief")
        decided("brief")
        saved("naming", "legal", "voice")
        self.write("concepts/a/logo.svg", (QUILLA / "logo/logo.svg").read_text(encoding="utf-8"))
        d = json.loads((QUILLA / "identity/design.json").read_text(encoding="utf-8"))
        self.write("concepts/a/design.json", json.dumps({**d, "logo": "logo.svg"}))
        ok(scenes, "board", "concepts/a/design.json", "-o", "concepts/board.html")
        self.write("concepts.md")
        self.assertIn("presentation.html does not exist yet", run(package, "save", ".", "concepts", "--date", "2026-01-02")[1])
        photographed("concepts/a/design.json", "concepts/mockups", "concepts/presentation.html")
        saved("concepts")
        decided("concept")
        ok(package, "adopt", ".", "concepts/a")
        design = "identity/design.json"
        ok(logo, "check", design)
        ok(logo, "sheet", design, "-o", "logo/proof.html")
        ok(logo, "kit", design, "-o", "logo/kit")
        saved("logo")
        ok(palette, "scales", design)
        ok(palette, "scales", design, "-o", "identity/palette.json")
        ok(palette, "tokens", design, "--palette", "identity/palette.json", "-o", "identity/tokens")
        ok(pattern, "tile", design, "-o", "identity/pattern")
        ok(motion, design, "-o", "identity/motion")
        self.write("motif.json", json.dumps({"notes": [{"note": "G4", "at": 0, "for": 0.2}]}))
        ok(sound, "motif.json", "-o", "identity/sound/logo.wav")
        self.write("identity.md")
        self.assertIn("board.html does not exist yet", run(package, "save", ".", "identity", "--date", "2026-01-02")[1])
        ok(scenes, "board", design, "--scenes", "web,card", "-o", "identity/board.html")
        saved("identity")
        decided("identity")
        photographed(design, "applications/mockups", "applications/showcase.html")
        self.assertNotIn(d["idea"], Path("applications/showcase.html").read_text(encoding="utf-8"))
        ok(scenes, "signature", design, "--image", "https://example.com/logo.png", "-o", "applications/templates/signature.html")
        ok(scenes, "export", design, "--scenes", "card", "-o", "applications/svg")
        ok(manual, design, "--kit", "logo/kit", "--mockups", "applications/mockups", "-o", "identity/manual.html")
        self.write("licenses.json", json.dumps([{"asset": "Bricolage Grotesque", "kind": "font", "license": "SIL OFL 1.1", "source": "https://example.com",
                                                 "holder": "open", "allows": ["logo", "web"]}]))  # fmt: skip
        saved("applications", "guidelines", "rights")
        self.write("logo/master.svg", "<svg xmlns='http://www.w3.org/2000/svg'><text>Quilla</text></svg>")
        Path("logo/kit/x.png").write_bytes(b"png")  # CI may have no renderer
        decided("delivery")
        build = ("build", ".", "--version", "1.0", "--date", "2026-01-05", "-o", "delivery/v1.0")
        ok(package, "decide", ".", "identity", "--by", "Inés", "--date", "2026-01-03", "--what", "wait", "--status", "changes")
        self.assertIn("identity gate", run(delivery, *build)[1])
        decided("identity")
        old = Path(design).read_text(encoding="utf-8")
        Path(design).write_text(old.replace(d["colors"]["surface"], "#e8ddcc"), encoding="utf-8")
        ok(logo, "kit", design, "-o", "logo/kit")
        out = run(delivery, *build)[1]
        for stale in ("tokens.css", "manual.html", "palette.json", "pattern-tile.svg", "signature.html", "-card.svg", "motion"):
            self.assertRegex(out, rf"FAIL \S*{re.escape(stale)} was made before")
        self.assertNotIn("logo/kit was", out)
        Path(design).write_text(old, encoding="utf-8")
        ok(logo, "kit", design, "-o", "logo/kit")
        ok(scenes, "board", design, "--scenes", "web,card", "-o", "applications/showcase.html")
        self.assertIn("internal check", run(delivery, *build[:-1], "delivery/v1.1")[1])
        ok(mockups, "board", "applications/mockups", "-o", "applications/showcase.html")
        photo = Path("applications/mockups/identity/kayak.jpg")
        photo.write_bytes(b"another photo")
        self.assertIn("simulated photo identity/kayak: not reviewed", run(delivery, *build[:-1], "delivery/v1.2")[1])
        photo.write_bytes(b"photo of identity/kayak")
        ok(delivery, *build)
        self.assertTrue(Path("delivery/v1.0/07-photos/simulated/simulated-kayak.jpg").exists())
        self.assertIn("not a photograph of a real product", "".join(p.read_text(encoding="utf-8") for p in Path("delivery/v1.0").rglob("*icen*") if p.is_file()))

    def test_brand_sh_accents_and_language(self):
        import subprocess

        for loc in ("C", "en_US.UTF-8"):
            out = self.tmp / loc
            subprocess.run(["bash", str(ROOT / "skills/brand-init/scripts/brand.sh"), "init", "--name", "Panadería Ñandú", "--lang", "es", "--out", str(out)],
                           check=True, capture_output=True, env={"PATH": "/usr/bin:/bin", "LC_ALL": loc})  # fmt: skip
            text = (out / "brand.yaml").read_text(encoding="utf-8")
            self.assertIn("slug: panaderia-nandu\n", text)
            self.assertIn("languages: [es]", text)

    def test_brand_sh_set_treats_the_value_as_text(self):
        import subprocess

        def sh(*a):
            return subprocess.run(["bash", str(ROOT / "skills/brand-init/scripts/brand.sh"), *a], capture_output=True, text=True)

        out, ran = self.tmp / "set", self.tmp / "ran"
        self.assertEqual(sh("init", "--name", "Quilla", "--out", str(out)).returncode, 0)
        # The first value ran a command through GNU sed's `e` flag; the second has sed's special characters.
        for value in (f"; touch {ran}; true |e;#", r"Boats & paddles | \1 \n $(id) `id`"):
            self.assertEqual(sh("set", "--package", str(out), "--key", "one_liner", "--value", value).returncode, 0)
            self.assertIn(f"one_liner: {value}\n", (out / "brand.yaml").read_text(encoding="utf-8"))
        self.assertFalse(ran.exists())
        before = (out / "brand.yaml").read_text(encoding="utf-8")
        for key, value in (("one_liner", "a\nslug: other"), ("x|e;#", "y")):
            self.assertEqual(sh("set", "--package", str(out), "--key", key, "--value", value).returncode, 1)
        self.assertEqual((out / "brand.yaml").read_text(encoding="utf-8"), before)

    def test_the_words_without_the_work_are_not_saved(self):
        self.write("rights.md")
        self.assertIn("licenses.json does not exist yet", run(package, "save", self.pkg, "rights", "--date", "2026-01-02")[1])

    def test_changes_reopen_a_gate(self):
        self.write("brief.md")
        for status in ("approved", "changes"):
            run(package, "decide", self.pkg, "brief", "--by", "Inés", "--date", "2026-01-02", "--what", "x", "--status", status)
        self.assertEqual(package.gate(self.pkg, "brief"), "changes")

    def test_invented_quote_is_caught(self):
        self.write("audience.md", '"I always dreamed of paddling at dawn with my family"\n')
        self.assertEqual(run(package, "evidence", self.pkg)[0], 1)
        self.write("audience.md", '"I always dreamed of paddling at dawn with my family" [E1]\n')
        self.write("research/evidence.json", json.dumps([{"id": "E1", "kind": "quoted", "claim": "c", "source": "https://example.com", "date": "2026-01-01"}]))
        self.assertEqual(run(package, "evidence", self.pkg)[0], 0)

    def test_overdue_review(self):
        self.write("measurement.md", "Next review: 2026-02-01 — owner: brand lead. Indicators below.")
        self.assertIn("OVERDUE", run(package, "status", self.pkg, "--date", "2026-03-01")[1])
        self.assertNotIn("OVERDUE", run(package, "status", self.pkg, "--date", "2026-01-15")[1])

    def ready(self):
        self.write("guidelines.md")
        self.write("rights.md")
        self.write("identity.md")
        shutil.copytree(QUILLA / "identity", self.pkg / "identity")
        shutil.copytree(QUILLA / "logo", self.pkg / "logo")
        run(logo, "kit", self.pkg / "identity/design.json", "-o", self.pkg / "logo/kit")
        self.write("logo/master.svg", "<svg xmlns='http://www.w3.org/2000/svg'><text>Quilla</text></svg>")
        self.write("identity/manual.html", "<!doctype html><html lang='en'><p>Quilla</p></html>")
        self.write("licenses.json", json.dumps([{"asset": "Bricolage Grotesque", "kind": "font", "license": "SIL OFL 1.1", "source": "https://example.com",
                                                 "holder": "open", "allows": ["logo", "web"]}]))  # fmt: skip
        self.write("strategy.md", "secret plans of the client, never to be handed over by mistake")
        (self.pkg / "logo/kit/x.png").write_bytes(b"png")  # CI may have no renderer

    def test_delivery_waits_for_the_gate_and_leaks_nothing(self):
        self.ready()
        args = ("build", self.pkg, "--version", "1.0", "--date", "2026-01-05", "-o", self.pkg / "delivery/v1.0")
        code, out = run(delivery, *args)
        self.assertEqual(code, 1)
        self.assertIn("delivery gate", out)
        run(package, "decide", self.pkg, "identity", "--by", "Inés", "--date", "2026-01-05", "--what", "ok")
        run(package, "decide", self.pkg, "delivery", "--by", "Inés", "--date", "2026-01-05", "--what", "paid")
        code, out = run(delivery, *args)
        self.assertEqual(code, 0, out)
        names = [p.name for p in (self.pkg / "delivery/v1.0").rglob("*")]
        self.assertNotIn("strategy.md", names)
        d = json.loads((self.pkg / "delivery/v1.0/09-editable-sources/design.json").read_text(encoding="utf-8"))
        self.assertNotIn("idea", d)
        (self.pkg / "delivery/v1.0/Contract Final.pdf").write_bytes(b"x")
        self.assertEqual(run(delivery, "check", self.pkg / "delivery/v1.0")[0], 1)

    def test_second_version_says_what_changed(self):
        self.ready()
        run(package, "decide", self.pkg, "identity", "--by", "Inés", "--date", "2026-01-05", "--what", "ok")
        run(package, "decide", self.pkg, "delivery", "--by", "Inés", "--date", "2026-01-05", "--what", "paid")
        run(delivery, "build", self.pkg, "--version", "1.0", "--date", "2026-01-05", "-o", self.pkg / "delivery/v1.0")
        self.write("identity/manual.html", "<!doctype html><html lang='en'><p>Quilla, second edition</p></html>")
        run(delivery, "build", self.pkg, "--version", "1.1", "--date", "2026-02-05", "-o", self.pkg / "delivery/v1.1")
        m = json.loads((self.pkg / "delivery/v1.1/manifest.json").read_text(encoding="utf-8"))
        self.assertEqual((m["since"], m["changed"]), ("1.0", ["08-manual/manual.html"]))


if __name__ == "__main__":
    unittest.main()
