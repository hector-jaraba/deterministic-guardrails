"""Verify the relationship between tooling decisions and the checks they enable."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.render_report import render


ROOT = Path(__file__).resolve().parents[1]


class InfrastructureTest(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads((ROOT / "examples/review.json").read_text(encoding="utf-8"))
        self.check = self.plan["recommendations"][0]
        self.setup = dict(
            self.check, id="I01", action="Add a local test entry point",
            kind="Infrastructure", gap="Missing", command="project verify",
            tooling={"capability": "Test execution in the affected package",
                     "recommended": "Project runtime's built-in runner",
                     "alternative": "An external runner would need a second compilation step."},
        )
        self.check["requires"] = ["I01"]
        self.rows = self.plan["recommendations"]
        self.rows.append(self.setup)

    def test_setup_and_checks_require_distinct_selections(self):
        self.rows.append(dict(self.check, id="G02", kind="Policy", requires=[]))
        for compact in (True, False):
            report, menu = render(self.plan, compact).split("### What would you like to do?")
            for value in self.setup["tooling"].values():
                self.assertIn(value, report)
            self.assertIn("**Enables** — G01", report)
            options = [line for line in menu.splitlines() if line[:1].isdigit()]
            self.assertEqual(len(options), 6)
            self.assertNotIn("I01", options[0])
            self.assertIn("G01", options[0])
            self.assertIn("I01", options[4])
            self.assertNotIn("G01", options[4])
            self.assertIn("I01, G01", options[5])
            self.assertNotIn("G02", menu)
            self.assertIn("Custom input", menu)

    def test_arbitrary_project_choice_survives_without_a_catalog(self):
        self.setup["tooling"]["recommended"] = "Internal package-local verifier 7"
        self.assertIn("Internal package-local verifier 7", render(self.plan))
        self.assertNotIn("built-in runner", render(self.plan))

    def test_shared_and_transitive_setup_counts_each_check_once(self):
        self.rows.extend([
            dict(self.setup, id="I02", requires=["I01"]),
            dict(self.check, id="G02", requires=["I02", "I01"]),
            dict(self.check, id="G03", requires=["I02"]),
        ])
        report = render(self.plan)
        self.assertIn("**Enables** — G01, G02, G03", report)
        self.assertIn("**Enables** — G02, G03", report)
        self.rows.reverse()
        self.assertEqual(report, render(self.plan))

    def test_rejects_speculative_setup_and_inconsistent_links(self):
        for setup, check in (
            (self.setup, dict(self.check, requires=[])),
            (dict(self.setup, requires=["G01"]), self.check),
            (dict(self.setup, tooling={}), self.check),
            (dict(self.setup, id="G02"), dict(self.check, requires=["G02"])),
            (self.setup, dict(self.check, id="I02")),
        ):
            with self.subTest(setup=setup, check=check), self.assertRaises(ValueError):
                render(dict(self.plan, recommendations=[setup, check]))

    def test_export_only_selected_setup_and_report_its_result(self):
        with tempfile.TemporaryDirectory() as work:
            subprocess.run(
                [sys.executable, "-B", str(ROOT / "scripts/export_tasks.py"), "--ids", "I01"],
                cwd=work, input=json.dumps(self.plan), text=True, capture_output=True, check=True,
            )
            path = Path(work) / "tasks/deterministic-guardrails/I01.md"
            self.assertEqual(list(Path(work).rglob("*.md")), [path])
            text = path.read_text(encoding="utf-8")
            for detail in self.setup["tooling"].values():
                self.assertIn(detail, text)
            self.assertIn("**Enables** — G01", text)
            self.assertIn(self.setup["cost"]["advice"], text)
        result = dict(id="I01", status="Applied", change="Enabled the local runner",
                      runs=[dict(command="project verify", observed="Probe discovered")],
                      violation="Expected diagnostic", valid="Passed", repeat="Passed twice",
                      integration="Local only")
        proof = render(dict(phase="implementation", results=[result], remaining="G01 pending"))
        self.assertIn("### I01 · Applied", proof)
        self.assertNotIn("### G01", proof)
