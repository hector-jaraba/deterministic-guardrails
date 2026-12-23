"""Validate one guardrail report from stdin and print Markdown. Never run its commands."""

import argparse
import json
import re
import sys
from collections import Counter


PRIORITY = ("High", "Medium", "Low")
CONFIDENCE = ("High", "Medium", "Low")
EFFORT = ("Small", "Medium", "Large")
COVERAGE = ("Enforced", "Manual", "Uncertain")
GAPS = ("Partial", "Inactive", "Missing")
CHECK_KINDS = ("Check", "Wiring")
KINDS = CHECK_KINDS + ("Infrastructure", "Dependency", "Product", "Policy")
OUTCOMES = ("Applied", "Already covered", "Blocked")


def fields(row, path, names, lists=(), objects=()):
    if not isinstance(row, dict):
        raise ValueError(f"{path} must be an object")
    expected = set(names.split()) | set(lists) | set(objects)
    if set(row) != expected:
        raise ValueError(f"{path} missing {sorted(expected - row.keys())}, "
                         f"unexpected {sorted(row.keys() - expected)}")
    for key, value in row.items():
        if key in objects:
            if not isinstance(value, dict):
                raise ValueError(f"{path}.{key} must be an object")
        elif key in lists:
            if not isinstance(value, list):
                raise ValueError(f"{path}.{key} must be a list")
        elif not isinstance(value, str) or not value.strip() or value.splitlines() != [value]:
            raise ValueError(f"{path}.{key} must be nonempty single-line text")


def choice(row, path, key, options):
    if row[key] not in options:
        raise ValueError(f"{path}.{key} must be one of {', '.join(options)}")


def id_order(value):
    if not isinstance(value, str) or not re.fullmatch(r"[GI](?:0[1-9]|[1-9][0-9]+)", value):
        raise ValueError(f"Invalid ID {value!r}. Use G01 for checks or I01 for infrastructure")
    return (value[0] != "I", int(value[1:]))


def validate_ids(rows):
    graph = {}
    for row in rows:
        key = row["id"]
        id_order(key)
        if key in graph:
            raise ValueError(f"Duplicate ID {key}")
        graph[key] = row.get("requires", [])
        for dep in graph[key]:
            id_order(dep)
        if len(set(graph[key])) != len(graph[key]):
            raise ValueError(f"Duplicate prerequisite for {key}")
    for key, deps in graph.items():
        for dep in deps:
            if dep not in graph:
                raise ValueError(f"{key} requires unknown ID {dep}")
    while graph:
        ready = {key for key, deps in graph.items() if graph.keys().isdisjoint(deps)}
        if not ready:
            raise ValueError("Circular prerequisites")
        for key in ready:
            del graph[key]


def enabled_checks(actions):
    """Derive affected checks from prerequisites, including shared setup chains."""
    enabled = {r["id"]: [] for r in actions if r["kind"] == "Infrastructure"}
    if not enabled:
        return enabled
    by_id = {r["id"]: r for r in actions}
    for row in sorted(actions, key=lambda r: id_order(r["id"])):
        if row["kind"] not in CHECK_KINDS:
            continue
        pending, seen = list(row["requires"]), set()
        while pending:
            key = pending.pop()
            if key in seen:
                continue
            seen.add(key)
            if key in enabled:
                enabled[key].append(row["id"])
            pending.extend(by_id[key]["requires"])
    return enabled


def code(command):
    fence = "`" * (1 + max(map(len, re.findall(r"`+", command)), default=0))
    return f"{fence} {command} {fence}" if "`" in command else f"{fence}{command}{fence}"


def table(headers, rows, empty):
    if not rows:
        return [empty]
    lines = [headers, ["---"] * len(headers), *rows]
    return ["| " + " | ".join(cell.replace("|", r"\|") for cell in row) + " |"
            for row in lines]


def upgrade_legacy_action(row):
    # A complete v0.1.0 action lacks all three fields. Never invent measurements.
    if not isinstance(row, dict) or {"confidence", "evidence", "cost"}.intersection(row):
        return row
    return dict(row, confidence="Low", evidence="Legacy plan. Recheck the cited source and coverage.",
                cost={"runtime": "Unknown in the original plan",
                      "maintenance": "Unknown in the original plan",
                      "advice": "Measure the existing command and compare it with the updated check."})


def validate_plan(data):
    fields(data, "plan", "phase scope limits tooling", ("inventory", "coverage", "recommendations"))
    choice(data, "plan", "phase", ("plan",))
    inventory, coverage = data["inventory"], data["coverage"]
    actions = [upgrade_legacy_action(row) for row in data["recommendations"]]
    for i, row in enumerate(inventory):
        fields(row, f"inventory[{i}]", "area reuse inspected ran")
    for i, row in enumerate(coverage):
        path = f"coverage[{i}]"
        fields(row, path, "status rule source detail")
        choice(row, path, "status", COVERAGE)
    for i, row in enumerate(actions):
        path = f"recommendations[{i}]"
        setup = isinstance(row, dict) and row.get("kind") == "Infrastructure"
        fields(row, path, "id action kind gap priority effort confidence evidence "
               "rule source why reject allow command where", lists=("requires",),
               objects=("cost", "tooling") if setup else ("cost",))
        if row["id"].startswith("I") != setup:
            raise ValueError(f"{path} must use I IDs exclusively for Infrastructure")
        if setup:
            fields(row["tooling"], f"{path}.tooling", "capability recommended alternative")
        fields(row["cost"], f"{path}.cost", "runtime maintenance advice")
        for key, options in (("kind", KINDS), ("gap", GAPS), ("priority", PRIORITY),
                             ("effort", EFFORT), ("confidence", CONFIDENCE)):
            choice(row, path, key, options)
    validate_ids(actions)
    for key, checks in enabled_checks(actions).items():
        if not checks:
            raise ValueError(f"{key} must enable at least one Check or Wiring recommendation")
    return actions


def selection_menu(ranked):
    if not ranked:
        return []
    checks = [r["id"] for r in ranked if r["kind"] in CHECK_KINDS]
    setups = [r["id"] for r in ranked if r["kind"] == "Infrastructure"]
    lines = ["", "### What would you like to do?", ""]
    if checks:
        lines.append("1. **Implement all checks** — Apply checks and wiring only ("
                     + ", ".join(checks) + ").")
    target = "checks or tooling" if setups else ("checks" if checks else "changes")
    lines.extend([
        "2. **Create Markdown tasks** — Save one task per actionable finding without implementing it.",
        f"3. **Choose specific {target}** — Pick from the list or send the IDs directly.",
        "4. **Custom input** — Describe what you want in your own words.",
    ])
    if setups:
        lines.extend([
            "5. **Set up recommended tooling only** — " + ", ".join(setups) + ".",
            "6. **Set up tooling and implement checks** — " + ", ".join(setups + checks) + ".",
            "",
            "Select a setup ID to approve just that proposal, or ask for an alternative. "
            "Option 1 leaves checks that need unapproved tooling pending.",
        ])
    return lines


def prerequisites(row):
    return ", ".join(sorted(row["requires"], key=id_order)) or "None"


def tooling_lines(row, checks):
    tool = row["tooling"]
    return [
        f"- **Capability** — {tool['capability']}",
        f"- **Recommended** — {tool['recommended']}",
        f"- **Alternative** — {tool['alternative']}",
        f"- **Enables** — {', '.join(checks)}",
    ]


def executive_summary(coverage, ranked, compact):
    counts = Counter(row["status"] for row in coverage)
    lines = ["### Executive summary", "",
             f"**Actionable** {len(ranked)} · **Enforced** {counts['Enforced']} · "
             f"**Manual** {counts['Manual']} · **Uncertain** {counts['Uncertain']}"]
    if compact and ranked:
        rows = [(r["id"], r["action"], r["kind"], r["priority"], r["confidence"],
                 r["effort"], prerequisites(r), r["cost"]["advice"]) for r in ranked]
        columns = ["ID", "Action", "Kind", "Priority", "Confidence", "Effort", "Requires", "Cost advice"]
        lines.extend(["", *table(columns, rows, ""), "",
                      "Ask to show an ID or expand all for evidence, costs and verification steps."])
    return lines


def cost_lines(row):
    cost = row["cost"]
    return [
        f"- **Setup effort** — {row['effort']}",
        f"- **Runtime** — {cost['runtime']}",
        f"- **Maintenance** — {cost['maintenance']}",
        f"- **Recommendation** — {cost['advice']}",
    ]


def plan(data, compact=None):
    actions = validate_plan(data)
    if compact is None:
        compact = len(actions) > 5
    inventory, coverage = data["inventory"], data["coverage"]
    ranked = sorted(actions, key=lambda r: (PRIORITY.index(r["priority"]), id_order(r["id"])))
    enabled = enabled_checks(actions)
    areas = sorted((r["area"], r["reuse"], r["inspected"], r["ran"]) for r in inventory)
    findings = sorted(((r["status"], r["rule"], r["source"], r["detail"]) for r in coverage),
                      key=lambda r: (COVERAGE.index(r[0]), *r[1:]))
    lines = [
        "## Guardrail plan", "", f"**Scope** — {data['scope']}", "", f"**Limits** — {data['limits']}",
        "", *executive_summary(coverage, ranked, compact),
        "", "### Inventory", "",
        *table(["Area", "Stack and reuse", "Inspected", "Ran"], areas, "No inventory available."),
        "", "### Coverage", "",
        *table(["Status", "Rule", "Source", "Evidence or question"], findings,
               "No additional findings."),
    ]
    if enabled:
        lines.extend(["", "### Tooling decisions"])
        for row in ranked:
            if row["id"] in enabled:
                lines.extend(["", f"#### {row['id']} · {row['action']}", "",
                              *tooling_lines(row, enabled[row["id"]])])
                if compact:
                    lines.extend([f"- **Confidence** — {row['confidence']} · {row['evidence']}",
                                  f"- **Why** — {row['why']}"])
                else:
                    lines.extend(["", *recommendation_body(row)])
    if not compact or not ranked:
        checks = [row for row in ranked if row["id"] not in enabled]
        lines.extend(["", "### Recommendations", *recommendation_details(checks)])
    lines.extend(["", "### Tooling and adoption", "", data["tooling"]])
    lines.extend(selection_menu(ranked))
    return lines


def recommendation_details(ranked):
    if not ranked:
        return ["", "No actionable gaps identified."]
    lines = []
    for r in ranked:
        lines.extend(["", f"#### {r['id']} · {r['action']}", "", *recommendation_body(r)])
    return lines


def recommendation_body(r):
    return [
        f"**{r['kind']} · {r['gap']} · {r['priority']} priority**", "",
        f"- **Rule** — {r['rule']} ({r['source']})",
        f"- **Confidence** — {r['confidence']} · {r['evidence']}",
        f"- **Why** — {r['why']}",
        f"- **Must fail** — {r['reject']}",
        f"- **Must pass** — {r['allow']}",
        f"- **Proposed verification** — {code(r['command'])} · {r['where']}",
        f"- **Requires** — {prerequisites(r)}",
        "", "**Cost advice**", "", *cost_lines(r),
    ]


def implementation(data):
    fields(data, "implementation", "phase remaining", ("results",))
    if not data["results"]:
        raise ValueError("Include one result per selected ID")
    for i, row in enumerate(data["results"]):
        path = f"results[{i}]"
        fields(row, path, "id status change violation valid repeat integration", ("runs",))
        choice(row, path, "status", OUTCOMES)
        for j, run in enumerate(row["runs"]):
            fields(run, f"{path}.runs[{j}]", "command observed")
    validate_ids(data["results"])
    lines = ["## Implementation results"]
    for r in sorted(data["results"], key=lambda row: id_order(row["id"])):
        lines.extend(["", f"### {r['id']} · {r['status']}", "", f"- **Change** — {r['change']}"])
        if not r["runs"]:
            lines.append("- **Run** — Not run")
        for run in r["runs"]:
            lines.append(f"- **Run** — {code(run['command'])} · {run['observed']}")
        lines.extend([
            f"- **Violation** — {r['violation']}",
            f"- **Valid case** — {r['valid']}",
            f"- **Repeat** — {r['repeat']}",
            f"- **Integration** — {r['integration']}",
        ])
    return [*lines, "", "### Remaining work", "", data["remaining"]]


def render(data, compact=None):
    phase = data.get("phase") if isinstance(data, dict) else None
    if phase == "plan":
        return "\n".join(plan(data, compact))
    if phase == "implementation":
        if compact:
            raise ValueError("--summary is available only for plans")
        return "\n".join(implementation(data))
    raise ValueError("phase must be plan or implementation")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--summary", dest="compact", action="store_const", const=True,
                      help="List all plan IDs in a compact table (default above five actions)")
    mode.add_argument("--full", dest="compact", action="store_const", const=False,
                      help="Include details for every ID even in a large plan")
    args = parser.parse_args()
    try:
        print(render(json.load(sys.stdin), compact=args.compact))
    except ValueError as error:
        sys.exit(f"Invalid report: {error}")
