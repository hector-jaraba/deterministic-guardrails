---
name: deterministic-guardrails
license: MIT
metadata:
  version: "0.3.0"
  author: "Héctor Jaraba"
description: Turn repository guidance, fragile comments, PR feedback, regression diffs, bugs or acceptance criteria into deterministic engineering checks. Audit a codebase, recommend compatible tooling from repository evidence, export Markdown tasks or implement selected recommendations. Skip routine code review, general bug fixes and unrelated test writing.
---

# Deterministic guardrails

Find the least expensive reliable way to detect each real violation while allowing the closest legitimate case. The finished check must run without an AI judge and give an agent enough evidence to correct the failure.

**Cost is advisory for every recommendation.** Always include setup effort, runtime, upkeep and practical advice. Keep expensive and unmeasured checks visible, selectable, exportable and implementable. Cost alone never changes priority, suppresses a finding, weakens coverage or blocks selected work.

## Route the request

- **Targeted** — For a review, issue, task, diff, file or rule, trace the specified signals through the affected code, tests and shared tooling. Keep unrelated opportunities out.
- **Audit** — For a repository or directory, examine the full current tree in scope, package by package. Include history and external discussions only when supplied or requested.
- **Follow-up** — Resolve the user's choice against the most recent applicable plan, supplied report or task. Follow [user decisions](#user-decisions) for a number, ID, action label or free-text reply. Do not rerun discovery just to reconstruct an existing selection.

**Plan first in both discovery modes.** Even a request to convert or enforce a new signal starts with a proposal. Inspect and run safe, non-mutating diagnostics only. Do not edit files, export tasks, install tools, create a baseline, enable hooks or change CI during discovery. Return the plan in conversation and wait for selection.

## Build the plan

Read [report formats](references/reports.md) first. Fill the plan fields as you go. Present one report after discovery. Keep intermediate records in context.

1. **Inventory first.** Follow [discovery](references/discovery.md). Map the stack, actual local and CI commands, and effective file coverage. Recheck live evidence on every run. Use previous reports as leads. Keep working notes in context.
2. **Extract invariants.** Use [signals](references/signals.md) to separate durable requirements from suggested fixes. Record the source, scope, exceptions, violating example and nearest valid case. Merge duplicate signals and flag conflicts.
3. **Check existing protection.** Trace each invariant to executable evidence. Classify it as enforced, partial, inactive, missing, manual or uncertain. Distinguish a missing check from a gap in where it runs.
4. **Choose checks.** Use [selection](references/selection.md) to identify what must observe each violation, even when no suitable tool is installed. Rank by impact and recurrence. Give each action an evidence-based confidence level and cost advice.
5. **Resolve tooling.** Follow [infrastructure](references/infrastructure.md) to discover the best fit at run time. Never require the user to name a stack or use a maintained mapping of stacks to tools. Reuse working capabilities. Propose one separately selectable setup per shared gap and link the checks it enables. Use [rollout](references/rollout.md) for delivery and legacy adoption.
6. **Present the plan.** Use [report formats](references/reports.md) for the executive summary and findings. Keep the full plan in context for drill-down and export. Give dependencies, product changes and enforcement-policy changes their own IDs. Separate a check from any legacy exception. Keep judgments and unresolved questions out of the selection list. An observed implementation detail alone needs confirmation before enforcement.

## User decisions

Whenever user input is needed, offer concrete options and allow a custom answer in the user's own words. Prefer a native choice control with free text when supported for that decision. Show the report first and replace only its closing menu with the control. Use the rendered text menu otherwise. Avoid a duplicate custom option if the client supplies one. A displayed default or silence never selects anything.

Interpret a bare number only against the last menu shown. Accept a direct ID list, a clear description or a custom instruction immediately. Do not require a separate confirmation of an unambiguous choice.

1. **Implement all checks** — Select only Check and Wiring IDs. Leave Infrastructure, Dependency, Product and Policy items for explicit selection. Follow [implementation](#implement-selected-work).
2. **Create Markdown tasks** — Follow [task export](references/tasks.md) for all actionable recommendations or just the IDs specified. This selects file creation only.
3. **Choose specific checks or tooling** — If the user already supplied IDs, implement those. Otherwise present the available IDs with their actions, kinds and prerequisites. Offer multi-selection or a comma-separated reply, plus custom text. Wait for the selection. Never infer all from an empty choice.
4. **Custom input** — Accept natural language directly, including constraints, mixed requests, questions or stopping. For example, “Implement G01 and save G03 as a task” selects two distinct operations. “Show G03” or “Expand all” displays full details from the same plan and keeps the workflow read-only. If only “4” was given, invite the instruction with examples.
5. **Set up recommended tooling** — Only when offered, select the listed infrastructure IDs alone. Prove the setup works with disposable probes. Leave the checks for later.
6. **Set up tooling and implement checks** — Only when offered, select exactly the displayed Infrastructure, Check and Wiring IDs. Other kinds still require explicit selection.

An `I` ID authorizes only the described setup, including any explicitly named installation. Selecting a `G` ID never implies approval of an `I` ID. A request to compare or replace a tool revises the proposal first. Keep affected guardrails and their IDs when the user declines a tool or wishes to use existing capabilities only.

For other decisions, offer two or three relevant alternatives plus free text. Use letters for clarification options so they cannot be confused with the main menu. Ask only for the missing decision and continue independent work.

- Missing plan or unknown ID — Offer to paste the recommendation, point to a saved task or describe the intended check. Never guess an ID's meaning.
- Conflicting requirements — Offer the plausible outcomes and the option to defer, with each consequence stated. Clarification alone does not select implementation.
- Missing prerequisite — Name the affected IDs. Offer to include the specific prerequisite, skip dependent work or create tasks instead. Never silently expand a selection.

When nothing is actionable, omit the main menu. Ask a focused question with options only if the answer could resolve a real gap. End completed requests without another mandatory prompt.

## Implement selected work

1. Resolve the selection against the plan, inspect current changes and recheck the relevant rules, commands and scope. Process approved prerequisites before their dependents. Skip satisfied items. If the proposed solution has materially changed or a prerequisite is unapproved, explain the difference and continue with independent selections.
2. Implement only selected changes, following the host project's patterns. Keep existing protections and user changes intact. A failing regression test does not authorize a product fix.
3. Follow [verification](references/verification.md) to demonstrate detection, specificity, repeatability and actual execution. Use [rollout](references/rollout.md) for the agreed delivery points. Never silently weaken a rule to get a green run.
4. Render the implementation report from [report formats](references/reports.md). Account for every selected ID, even when blocked or already covered. Keep the target repository free of skill-specific state.
