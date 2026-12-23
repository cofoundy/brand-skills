"""The repo keeps its promises: links resolve, every skill saves something, the order has no loops."""

import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
sys.path.insert(0, str(SKILLS / "brand" / "scripts"))
import package  # noqa: E402

NAMES = {p.parent.name for p in SKILLS.glob("*/SKILL.md")}
TEXT = {n: (SKILLS / n / "SKILL.md").read_text(encoding="utf-8") for n in NAMES}
DOCS = [p for p in ROOT.rglob("*.md") if ".git" not in p.parts and "examples" not in p.parts]


class Repo(unittest.TestCase):
    def test_relative_links_resolve(self):
        broken = []
        for f in DOCS:
            text = re.sub(r"```.*?```|`[^`\n]*`(?!\])", "", f.read_text(encoding="utf-8"), flags=re.S)
            for link in re.findall(r"\]\(([^)\s#]+)", text):
                if not re.match(r"[a-z]+:", link) and not (f.parent / link).exists():
                    broken.append(f"{f.relative_to(ROOT)} -> {link}")
        self.assertEqual(broken, [])

    def test_shared_links_stay_inside_skills(self):
        """`npx skills` copies only what is inside skills/, so a skill can't point above it."""
        out = [
            f"{f.relative_to(ROOT)} -> {link}"
            for f in SKILLS.rglob("*.md")
            if "examples" not in f.parts and f.name != "INDEX.md"
            for link in re.findall(r"\]\(([^)\s#]+)", f.read_text(encoding="utf-8"))
            if not re.match(r"[a-z]+:", link) and SKILLS not in (f.parent / link).resolve().parents
        ]
        self.assertEqual(out, [])

    def test_named_skills_exist(self):
        ghosts = []
        for f in SKILLS.rglob("*.md"):
            if "examples" in f.parts:
                continue
            for name in re.findall(r"[`*/]((?:brand-[a-z]+)|naming|rebranding|target-audience|competitor-branding)[`*]", f.read_text(encoding="utf-8")):
                if name not in NAMES and name not in ("brand-skills", "brand-kit"):
                    ghosts.append(f"{f.relative_to(ROOT)}: {name}")
        self.assertEqual(ghosts, [])

    def test_scripts_named_in_docs_exist(self):
        lost = [f"{f.relative_to(ROOT)}: {s}" for f in SKILLS.rglob("*.md") for s in re.findall(r"\$BS/([a-z_]+\.py)", f.read_text(encoding="utf-8"))
                if not (SKILLS / "brand" / "scripts" / s).exists()]  # fmt: skip
        self.assertEqual(lost, [])

    def test_every_skill_declares_and_saves_its_artifact(self):
        written = set()
        for name in NAMES - {"brand", "brand-init"}:
            with self.subTest(name):
                line = re.search(r"\*\*Writes:\*\* (.+)", TEXT[name])
                self.assertTrue(line, "no **Writes:** line")
                files = set(re.findall(r"`([^`]+)`", line[1]))
                mine = {a for a, (f, _, _) in package.ARTIFACTS.items() if f in files}
                self.assertTrue(mine, f"{files} is not in package.ARTIFACTS")
                for a in mine:
                    self.assertRegex(TEXT[name], rf"package\.py save <package> {a}\b|same with `{a}`")
                written |= mine
        self.assertEqual(set(package.ARTIFACTS) - written, set(), "artifact nobody writes")

    def test_order_has_no_loops_and_router_follows_it(self):
        done: list[str] = []
        left = dict(package.ARTIFACTS)
        while left:
            ready = [a for a, (_, needs, _) in left.items() if all(n in done for n in needs)]
            self.assertTrue(ready, f"loop among {sorted(left)}")
            done += ready
            for a in ready:
                del left[a]
        table = TEXT["brand"].split("## The whole brand")[1].split("Existing brand")[0]
        owner = {}
        for n in NAMES - {"brand", "brand-init"}:
            files = re.findall(r"`([^`]+)`", re.search(r"\*\*Writes:\*\* (.+)", TEXT[n])[1])
            owner |= {a: n for a, (f, _, _) in package.ARTIFACTS.items() if f in files}
        late = {"audit", "rebrand", "mod"}
        for a, (_, needs, _) in package.ARTIFACTS.items():
            for need in needs:
                if a in late or owner[a] == owner[need]:
                    continue
                self.assertLess(table.index(f"`{owner[need]}`"), table.rindex(f"`{owner[a]}`"), f"{a} is routed before {need}")

    def test_brand_sh_creates_every_flag(self):
        sh = (SKILLS / "brand-init/scripts/brand.sh").read_text(encoding="utf-8")
        flags = re.search(r"for a in (.+?); do", sh, re.S)[1].replace("\\", " ").split()
        self.assertEqual(set(flags), set(package.ARTIFACTS))

    def test_every_skill_has_evals(self):
        for name in NAMES:
            with self.subTest(name):
                data = json.loads((SKILLS / name / "evals/evals.json").read_text(encoding="utf-8"))
                self.assertEqual(data["skill_name"], name)
                self.assertGreaterEqual(len(data["evals"]), 2)
                self.assertTrue(all(e["assertions"] for e in data["evals"]))

    def test_coverage_is_complete(self):
        text = (ROOT / "docs/agency-coverage.md").read_text(encoding="utf-8")
        self.assertEqual([int(n) for n in re.findall(r"^\| (\d+) \|", text, re.M)], list(range(1, 94)))

    def test_counts_and_versions_agree(self):
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(market["metadata"]["version"], plugin["version"])
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for text in (readme, market["plugins"][0]["description"]):
            self.assertIn(f"{len(NAMES)} ", text)
        for n in NAMES:
            self.assertIn(f"| **{n}** |", readme)

    def test_no_leftovers(self):
        for f in SKILLS.rglob("*.md"):
            self.assertNotRegex(f.read_text(encoding="utf-8"), r"\bTier 1\b|Indian|can't render visuals", str(f))


if __name__ == "__main__":
    unittest.main()
