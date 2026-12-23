"""Exercise the examples shipped to agents, including the actual stdin interface."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from evals.skill import render
from tools.package import ROOT, SKILL_DIR


GUIDE = (SKILL_DIR / "references/reports.md").read_text(encoding="utf-8")
EXAMPLES = re.findall(r"~~~json\n(.*?)\n~~~", GUIDE, flags=re.DOTALL)


def run_report(data, *flags):
    return subprocess.run(
        [sys.executable, "-B", str(SKILL_DIR / "scripts/render_report.py"), *flags],
        input=json.dumps(data), text=True, capture_output=True, cwd=ROOT / "evals"
    )


class ReportTest(unittest.TestCase):
    def setUp(self):
        self.plan, self.proof = map(json.loads, EXAMPLES)
        self.action = self.plan["recommendations"][0]
        self.result = self.proof["results"][0]

    def test_examples_render_the_same_sections_and_fields_as_the_manual_layout(self):
        layouts = re.findall(r"~~~markdown\n(.*?)\n~~~", GUIDE, flags=re.DOTALL)
        self.assertEqual(len(layouts), 2)
        for data, layout in zip((self.plan, self.proof), layouts):
            output = run_report(data)
            self.assertEqual(output.returncode, 0, output.stderr)
            self.assertEqual(output.stdout, render(data) + "\n")
            if data is self.plan:
                coverage = {"coverage." + k: v for k, v in data["coverage"][0].items()}
                cost = {"cost." + k: v for k, v in self.action["cost"].items()}
                values = {**data, **data["inventory"][0], **coverage, **self.action, **cost,
                          "actionable count": "1", "enforced count": "1", "manual count": "0",
                          "uncertain count": "0",
                          "IDs or None": "None", "check IDs": self.action["id"]}
            else:
                values = {**data, **self.result, **self.result["runs"][0]}
            expected = re.sub(r"\[([^\]]+)\]", lambda match: values[match[1]], layout)
            self.assertEqual([line for line in output.stdout.splitlines() if line], expected.splitlines())

    def test_order_is_stable_across_equivalent_inputs(self):
        self.plan["inventory"].append(dict(self.plan["inventory"][0], area="billing"))
        self.plan["coverage"].append(dict(self.plan["coverage"][0], status="Manual"))
        actions = self.plan["recommendations"]
        actions.extend([
            dict(self.action, id="G100", requires=["G09", "G01"]),
            dict(self.action, id="G09", priority="Low"),
            dict(self.action, id="G05", effort="Large"),
        ])
        before = render(self.plan)
        self.assertEqual(re.findall(r"^#### (G\d+)", before, re.M), ["G01", "G05", "G100", "G09"])
        actions[1]["requires"].reverse()
        for key in ("inventory", "coverage", "recommendations"):
            self.plan[key].reverse()
        self.assertEqual(render(self.plan), before)

    def test_cost_never_changes_selection_or_ranking(self):
        self.plan["recommendations"].append(dict(self.action, id="G02", kind="Check"))
        before = render(self.plan)
        self.action.update(effort="Large", cost={
            "runtime": "Estimated 30 minutes per CI run",
            "maintenance": "Dedicated infrastructure and fixture upkeep",
            "advice": "Reuse prebuilt fixtures without reducing coverage."
        })
        after = render(self.plan)
        for report in (before, after):
            self.assertEqual(re.findall(r"^#### (G\d+)", report, re.M), ["G01", "G02"])
            self.assertIn("only (G01, G02)", report)
        self.assertIn("Estimated 30 minutes", after)
        self.assertIn(self.action["cost"]["advice"], after)

    def test_large_plan_shows_every_id_and_expands_without_changing_the_menu(self):
        self.plan["coverage"].extend(dict(self.plan["coverage"][0], status=status)
                                     for status in ("Manual", "Uncertain"))
        actions = self.plan["recommendations"]
        actions.extend(dict(self.action, id=f"G0{i}", effort="Large", requires=["G01"])
                       for i in range(2, 6))
        self.assertIn("#### G05", render(self.plan))
        actions.append(dict(self.action, id="G06", confidence="Low", kind="Policy"))
        compact = run_report(self.plan).stdout
        self.assertEqual(compact, run_report(self.plan, "--summary").stdout)
        self.assertIn("**Actionable** 6 · **Enforced** 1 · **Manual** 1 · **Uncertain** 1", compact)
        self.assertEqual(re.findall(r"^\| (G\d+) \|", compact, re.M), [r["id"] for r in actions])
        self.assertIn("| Large | G01 |", compact)
        self.assertIn("| Policy | High | Low |", compact)
        self.assertEqual(compact.count(self.action["cost"]["advice"]), 6)
        full = run_report(self.plan, "--full").stdout
        self.assertEqual(full.count("**Cost advice**"), 6)
        self.assertEqual(full.split("### What would")[1], compact.split("### What would")[1])
        self.assertIn("only (G01, G02, G03, G04, G05)", compact)

    def test_incomplete_cost_and_unsupported_confidence_are_reported(self):
        for patch in ({"confidence": "Certain"}, {"evidence": " "}, {"cost": "Unknown"},
                      {"cost": {}}, {"cost": dict(self.action["cost"], advice="")}):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                render(dict(self.plan, recommendations=[dict(self.action, **patch)]))

    def test_no_selection_for_uncertain_or_satisfied_findings(self):
        self.plan["recommendations"] = []
        self.plan["coverage"].append(dict(self.plan["coverage"][0], status="Uncertain",
                                          detail="Which contract applies?"))
        report = render(self.plan)
        self.assertIn("Which contract applies?", report)
        self.assertIn("**Actionable** 0", report)
        self.assertIn("No actionable gaps identified.", report)
        self.assertNotIn("What would you like to do?", report)
        self.assertNotIn("G01", report)

    def test_bulk_choice_excludes_policy_dependencies_and_product_changes(self):
        actions = self.plan["recommendations"]
        actions.extend(dict(self.action, id=f"G0{i}", kind=kind)
                       for i, kind in enumerate(("Policy", "Check", "Dependency", "Product"), 2))
        menu = render(self.plan).split("### What would you like to do?")[1]
        self.assertIn("only (G01, G03)", menu)
        self.assertIn("4. **Custom input**", menu)
        self.plan["recommendations"] = [actions[1]]
        menu = render(self.plan).split("### What would you like to do?")[1]
        self.assertNotIn("Implement all checks", menu)
        self.assertIn("2. **Create Markdown tasks**", menu)
        self.assertIn("3. **Choose specific changes**", menu)

    def test_rejects_bad_fields_before_printing_any_report(self):
        for update in ({"gap": "Manual"}, {"priority": "Urgent"}, {"why": " "},
                       {"action": "first\nsecond"}, {"requires": "G01"}, {"id": "G1"}):
            with self.subTest(update=update):
                with self.assertRaises(ValueError):
                    render(dict(self.plan, recommendations=[dict(self.action, **update)]))
        del self.action["allow"]
        output = run_report(self.plan)
        self.assertNotEqual(output.returncode, 0)
        self.assertIn("allow", output.stderr)
        self.assertEqual(output.stdout, "")

    def test_prerequisites_must_resolve_without_cycles_or_duplicate_ids(self):
        for other_id, deps in (("G01", []), ("G02", ["G04"]), ("G02", ["G01", "G01"]),
                               ("G02", ["G02"]), ("G02", ["G01"])):
            with self.subTest(other_id=other_id, deps=deps):
                rows = [dict(self.action, requires=["G02"]),
                        dict(self.action, id=other_id, requires=deps)]
                with self.assertRaises(ValueError):
                    render(dict(self.plan, recommendations=rows))

    def test_blocked_and_already_covered_results_preserve_ids_and_nonexecution(self):
        self.proof["results"] = [
            dict(self.result, id=key, status=status, runs=[], change="No edits",
                 violation="Not run", valid="Not run", repeat="Not run", integration="Unknown")
            for key, status in (("G100", "Blocked"), ("G09", "Already covered"))
        ]
        report = render(self.proof)
        self.assertLess(report.index("G09 · Already covered"), report.index("G100 · Blocked"))
        self.assertEqual(report.count("**Run** — Not run"), 2)
        self.assertNotIn("Applied", report)
        self.assertNotIn("make verify", report)
        self.proof["results"].append(self.proof["results"][0])
        with self.assertRaises(ValueError):
            render(self.proof)

    def test_proof_keeps_observed_order_and_markdown_delimiters(self):
        self.plan["inventory"][0]["ran"] = "check | filter"
        self.assertIn(r"check \| filter", render(self.plan))
        self.result["runs"] = [
            {"command": "verify `sample`", "observed": "Fault caught"},
            {"command": "verify", "observed": "Restored input passed"},
        ]
        report = render(self.proof)
        self.assertIn("`` verify `sample` ``", report)
        self.assertLess(report.index("Fault caught"), report.index("Restored input passed"))
        del self.result["repeat"]
        with self.assertRaises(ValueError):
            render(self.proof)


class TaskExportTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.tasks = self.root / "tasks" / "deterministic-guardrails"
        self.plan = json.loads(EXAMPLES[0])
        self.check = self.plan["recommendations"][0]
        self.check["requires"] = ["G02"]
        self.check["command"] = "touch should-not-exist"
        self.plan["recommendations"].append(
            dict(self.check, id="G02", kind="Dependency", action="Add the test library", requires=[])
        )

    def export(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(SKILL_DIR / "scripts/export_tasks.py"), *args],
            input=json.dumps(self.plan), text=True, capture_output=True, cwd=self.root
        )

    def test_all_exports_only_actionable_work_and_reuses_identical_files(self):
        output = self.export("--all")
        self.assertEqual(output.returncode, 0, output.stderr)
        self.assertEqual(sorted(p.name for p in self.root.rglob("*") if p.is_file()),
                         ["G01.md", "G02.md"])
        task = self.tasks / "G01.md"
        content = task.read_text()
        for field in ("action", "source", "why", "rule", "command", "where", "reject", "allow"):
            self.assertIn(self.check[field], content)
        self.assertIn("G02 · Add the test library", content)
        self.assertNotIn(self.plan["coverage"][0]["rule"], content)
        before = task.stat().st_mtime_ns
        repeated = self.export("--all")
        self.assertEqual(repeated.returncode, 0, repeated.stderr)
        self.assertEqual(repeated.stdout.count("Unchanged"), 2)
        self.assertEqual(task.stat().st_mtime_ns, before)

    def test_explicit_subset_keeps_unselected_prerequisite_out_of_export(self):
        output = self.export("--ids", "G01", "--directory", "docs/backlog")
        self.assertEqual(output.returncode, 0, output.stderr)
        task = self.root / "docs/backlog/G01.md"
        self.assertEqual(list(self.root.rglob("*.md")), [task])
        self.assertIn("G02 · Add the test library", task.read_text())

    def test_every_kind_exports_cost_advice_even_for_high_or_unknown_cost(self):
        kinds = ["Check", "Wiring", "Policy", "Product", "Dependency"]
        rows = [dict(self.check, id=f"G0{i}", kind=kind, effort="Large", requires=[],
                     cost={"runtime": "Unknown" if i % 2 else "Estimated 1 hour",
                           "maintenance": "High fixture upkeep", "advice": f"Measure {kind} overhead."})
                for i, kind in enumerate(kinds, 1)]
        self.plan["recommendations"] = rows
        output = self.export("--all")
        self.assertEqual(output.returncode, 0, output.stderr)
        for row in rows:
            text = (self.tasks / (row["id"] + ".md")).read_text(encoding="utf-8")
            self.assertIn(row["evidence"], text)
            advice = text.split("## Cost advice")[1].split("## Prerequisites")[0]
            self.assertIn("Large", advice)
            for value in row["cost"].values():
                self.assertIn(value, advice)
            self.assertNotIn("- [ ]", advice)

    def test_old_plans_remain_selectable_and_exportable(self):
        for row in self.plan["recommendations"]:
            for key in ("confidence", "evidence", "cost"):
                del row[key]
        self.assertIn("only (G01)", render(self.plan))
        output = self.export("--all")
        self.assertEqual(output.returncode, 0, output.stderr)
        text = (self.tasks / "G01.md").read_text(encoding="utf-8")
        self.assertIn("Unknown in the original plan", text)
        self.assertIn("Measure the existing command", text)

    def test_collision_preserves_edits_and_skips_whole_batch(self):
        self.tasks.mkdir(parents=True)
        edited = self.tasks / "G02.md"
        edited.write_text("Local notes")
        output = self.export("--all")
        self.assertNotEqual(output.returncode, 0)
        self.assertIn("G02.md", output.stderr)
        self.assertEqual(edited.read_text(), "Local notes")
        self.assertFalse((self.tasks / "G01.md").exists())

    def test_export_requires_a_valid_plan_selection_and_local_destination(self):
        for args in ((), ("--ids", "G01", "G99"), ("--all", "--directory", "../outside")):
            with self.subTest(args=args):
                self.assertNotEqual(self.export(*args).returncode, 0)
        self.plan["recommendations"] = []
        self.assertNotEqual(self.export("--all").returncode, 0)
        self.assertEqual(list(self.root.iterdir()), [])
