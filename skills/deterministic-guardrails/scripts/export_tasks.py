"""Export an explicitly selected set of guardrail recommendations as Markdown."""

import argparse
import json
import sys
from pathlib import Path

from render_report import code, cost_lines, enabled_checks, id_order, tooling_lines, validate_plan


def task(plan, row, by_id, enabled):
    dependencies = [
        f"- {key} · {by_id[key]['action']} ({by_id[key]['kind']})"
        for key in sorted(row["requires"], key=id_order)
    ]
    setup = []
    if row["id"] in enabled:
        setup = ["## Tooling decision", "", *tooling_lines(row, enabled[row["id"]]), "",
                 "Confirm the proposed tool still fits this package. Use disposable probes to verify "
                 "the selected setup without implementing the dependent checks.", ""]
    return "\n".join([
        f"# {row['id']} · {row['action']}", "",
        f"**{row['kind']} · {row['gap']} · {row['priority']} priority**", "",
        f"**Scope** — {plan['scope']}", "",
        f"**Rule** — {row['rule']} ({row['source']})", "",
        f"**Confidence** — {row['confidence']} · {row['evidence']}", "",
        f"**Why** — {row['why']}", "",
        f"**Limits at planning time** — {plan['limits']}", "",
        *setup,
        "## Cost advice", "",
        *cost_lines(row), "",
        "These estimates are advisory. Implement the selected "
        + ("setup" if setup else "check") + " even when its cost is high or unknown.", "",
        "## Prerequisites", "",
        *(dependencies or ["None"]), "",
        "## Implementation", "",
        "Recheck the current code, instructions and prerequisites. Skip work already covered.",
        "This task does not authorize other recommendations or unapproved prerequisites.", "",
        f"- [ ] {row['action']}",
        f"- [ ] Verify at the intended delivery point — {row['where']}", "",
        "## Acceptance criteria", "",
        f"- [ ] Must fail — {row['reject']}",
        f"- [ ] Must pass — {row['allow']}",
        f"- [ ] Run the proposed verification after inspecting it — {code(row['command'])}",
        "- [ ] Repeat the check and report observed results, remaining violations and unverified claims.",
        "",
    ])


def export(plan, directory, ids):
    actions = validate_plan(plan)
    by_id = {row["id"]: row for row in actions}
    enabled = enabled_checks(actions)
    selected = set(by_id) if ids is None else set(ids)
    if not selected:
        raise ValueError("No actionable recommendations to export")
    if selected - by_id.keys():
        raise ValueError("Unknown IDs: " + ", ".join(sorted(selected - by_id.keys())))

    root = Path.cwd().resolve()
    folder = directory.resolve()
    if folder != root and root not in folder.parents:
        raise ValueError("Choose a task directory inside the target project")
    files = []
    for key in sorted(selected, key=id_order):
        path = folder / f"{key}.md"
        content = task(plan, by_id[key], by_id, enabled).encode("utf-8")
        if path.is_symlink() or (path.exists() and
                                 (not path.is_file() or path.read_bytes() != content)):
            raise ValueError(f"Existing task conflicts with {path.relative_to(root)}. "
                             "Choose a separate directory or exclude that ID.")
        files.append((path, content))

    folder.mkdir(parents=True, exist_ok=True)
    print("## Markdown tasks\n")
    for path, content in files:
        status = "Unchanged"
        if not path.exists():
            with path.open("xb") as target:
                target.write(content)
            status = "Created"
        print(f"- **{status}** — {code(str(path.relative_to(root)))}")
    print("\nNo checks were implemented by this export.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--all", action="store_true", help="Export all actionable recommendations")
    group.add_argument("--ids", nargs="+", help="Export only these plan IDs")
    parser.add_argument("--directory", type=Path, default=Path("tasks/deterministic-guardrails"))
    args = parser.parse_args()
    try:
        export(json.load(sys.stdin), args.directory, args.ids)
    except (ValueError, OSError) as exc:
        parser.exit(1, f"Could not export tasks: {exc}\n")


if __name__ == "__main__":
    main()
