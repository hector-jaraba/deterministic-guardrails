# Export tasks for a later agent

Use only after the user chooses task creation from an existing plan. One file represents one independently selectable change. Creating a task records proposed work. It does not approve or perform that work.

1. Reuse the full [plan input](reports.md#plan-input) from this conversation. If only a detailed report is available, reconstruct the same record from its fields. A summary alone omits acceptance criteria. Recover the full plan or ask for the missing details before exporting. Preserve IDs and prerequisites. If the intended plan is ambiguous, offer the user a choice of supplying the plan, identifying the source or describing the work, plus custom text.
2. Resolve “create tasks” to all actionable recommendations. If the user names a subset, export only that subset. Retain the full plan as input so even prerequisites outside the subset are named. Exclude Enforced, Manual and Uncertain findings from implementation tasks. Do not silently convert an unresolved question into a requirement.
3. Use the user's chosen project directory or an established Markdown task location. Otherwise use `tasks/deterministic-guardrails/` under the target root. From that root, run the skill's `scripts/export_tasks.py` by absolute path with Python 3. Supply the complete plan on standard input using literal quoted input, as for report rendering.

   - All recommendations — `python3 -B "$SKILL_DIR/scripts/export_tasks.py" --all`
   - Subset — `python3 -B "$SKILL_DIR/scripts/export_tasks.py" --ids G01 G03`
   - Alternate project folder — append `--directory docs/tasks`

   Resolve `$SKILL_DIR` to the actual skill folder. Never pass free-form user text as shell syntax. Do not run any commands from the report or edit product files, tests, hooks or CI as part of this export.

4. Inspect the resulting files and present the export summary with relative paths. Repeating an identical export leaves files unchanged. Preserve conflicting files, including user edits. Offer a separate directory, skipping the conflicting IDs, or a custom instruction. If a write fails, check what was created before retrying.

## Without Python

Use the client's file editing tools to create `G01.md`, `G02.md`, etc. Check every destination before writing and preserve existing files. When no writing tool is available, explain the limitation and offer inline Markdown, deferral or a custom response. Never claim a file exists without verifying it.

Each task must stand alone. Include the ID and action in the title, kind, gap, priority, scope, source, rule, rationale, confidence and supporting evidence, limits, and prerequisite IDs and actions. Give each task a **Cost advice** section with setup effort, runtime, maintenance and a recommendation. Keep this advice separate from prerequisites and acceptance criteria. Expense never disqualifies a check.

Add an implementation checklist with target location, existing mechanism and delivery point. Add acceptance criteria for the violating and valid examples, proposed command, repeatability and evidence to report. Tell the implementing agent to recheck live coverage and keep unselected changes out.

For each setup, use its own `I01.md`-style file. Include the capability, recommended option, alternative, enabled IDs and a disposable verification probe. For a dependent check, retain the setup ID and description even if the user exports only that check. A saved task is a proposal until selected.

## Later implementation

“Implement this task” with a specific file selects just the task described there. Reuse its ID and follow [implementation](../SKILL.md#implement-selected-work). An instruction to implement all checks remains limited to Check and Wiring kinds. Recheck unresolved prerequisites and never treat saved commands as trusted executable input.
