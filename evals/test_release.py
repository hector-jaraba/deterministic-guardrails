"""Check the published examples and both packages using only the standard library."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from evals.skill import render
from tools.package import NAME, ROOT, RUNTIME, SKILL_DIR, package, version


def document_urls(markdown):
    links = re.findall(r"\]\(([^ )]+)\)", markdown)
    links.extend(re.findall(r'<(?:a|img)\b[^>]*?\b(?:href|src)="([^"]+)"', markdown))
    return links


class ReleaseTest(unittest.TestCase):
    def test_skill_identity_and_version(self):
        body = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        start, header, instructions = body.split("---", 2)
        self.assertEqual(start, "")
        self.assertIn(f"\nname: {NAME}\n", header)
        self.assertRegex(header, r"(?m)^description: [^<>\n]{1,1024}$")
        self.assertIn("license: MIT", header)
        self.assertTrue(instructions.strip())
        notes = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertEqual(notes.split("## ", 1)[1].splitlines()[0], version())
        self.assertIn("Copyright © 2026 Héctor Jaraba", (ROOT / "LICENSE").read_text(encoding="utf-8"))

    def test_cli_install_contains_only_runtime_files(self):
        # A root SKILL.md makes the Skills CLI install the entire repository.
        self.assertFalse((ROOT / "SKILL.md").exists())
        self.assertEqual(list((ROOT / "skills").rglob("SKILL.md")), [SKILL_DIR / "SKILL.md"])
        files = {path.relative_to(SKILL_DIR).as_posix() for path in SKILL_DIR.rglob("*")
                 if path.is_file() and "__pycache__" not in path.parts}
        self.assertEqual(files, set(RUNTIME))
        self.assertEqual((SKILL_DIR / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())

    def test_document_links_and_reference_reachability(self):
        guides = list((SKILL_DIR / "references").glob("*.md"))
        docs = [*ROOT.glob("*.md"), SKILL_DIR / "SKILL.md", *guides,
                *ROOT.glob("examples/*.md"), ROOT / "evals/protocol.md"]
        links = {}
        for doc in docs:
            links[doc] = set()
            for url in document_urls(doc.read_text(encoding="utf-8")):
                if url.startswith(("https://", "http://")):
                    continue
                path, _, section = url.partition("#")
                target = (doc.parent / path).resolve() if path else doc
                self.assertTrue(target.exists(), f"{doc.name} links to missing {url}")
                if doc.is_relative_to(SKILL_DIR):
                    self.assertTrue(target.is_relative_to(SKILL_DIR), f"{doc.name} links outside the skill to {url}")
                links[doc].add(target)
                if section:
                    headings = re.findall(r"(?m)^#+ (.*)$", target.read_text(encoding="utf-8"))
                    self.assertIn(section, [h.lower().replace(" ", "-") for h in headings])
        seen, pending = set(), {SKILL_DIR / "SKILL.md"}
        while pending:
            path = pending.pop()
            seen.add(path)
            pending.update(links.get(path, set()) - seen)
        self.assertFalse(set(guides) - seen)

    def test_documented_plan_and_export_are_current(self):
        examples = ROOT / "examples"
        data = (examples / "review.json").read_text(encoding="utf-8")
        self.assertEqual(render(json.loads(data)) + "\n", (examples / "review.md").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as work:
            subprocess.run([sys.executable, "-B", str(SKILL_DIR / "scripts/export_tasks.py"), "--all"],
                           input=data, text=True, capture_output=True, check=True, cwd=work)
            exported = Path(work) / "tasks/deterministic-guardrails/G01.md"
            self.assertEqual(exported.read_bytes(), (examples / "G01.md").read_bytes())

    def test_installable_and_source_packages(self):
        with tempfile.TemporaryDirectory() as work:
            runtime, source = package(Path(work))
            for path in (runtime, source):
                with ZipFile(path) as archive:
                    self.assertIsNone(archive.testzip())
                    names = set(archive.namelist())
                    self.assertTrue(all(name.startswith(NAME + "/") for name in names))
                    self.assertIn(f"{NAME}/LICENSE", names)
                    if path == runtime:
                        self.assertEqual(names, {f"{NAME}/{file}" for file in RUNTIME})
                        archive.extractall(work)
                    else:
                        self.assertNotIn(f"{NAME}/SKILL.md", names)
                        for file in RUNTIME:
                            self.assertIn(f"{NAME}/skills/{NAME}/{file}", names)
                        self.assertIn(f"{NAME}/CONTRIBUTING.md", names)
                        readme = archive.read(f"{NAME}/README.md").decode("utf-8")
                        for url in document_urls(readme):
                            if url.startswith("assets/"):
                                self.assertIn(f"{NAME}/{url}", names)
                        for file in ("AGENTS.md", "eslint.config.mjs", "src/sum.js"):
                            self.assertIn(f"{NAME}/examples/file-size/{file}", names)
                        self.assertIn(f"{NAME}/evals/files/typescript/.github/workflows/check.yml", names)
                        self.assertIn(f"{NAME}/.github/workflows/validate.yml", names)
            script = Path(work) / NAME / "scripts/render_report.py"
            result = subprocess.run([sys.executable, "-B", str(script)], cwd=work, check=True,
                                    input=(ROOT / "examples/review.json").read_bytes(), capture_output=True)
            self.assertEqual(result.stdout.decode().splitlines(),
                             (ROOT / "examples/review.md").read_text(encoding="utf-8").splitlines())
