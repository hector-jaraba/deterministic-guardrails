# Behavioral evaluation

Use [the scenarios](evals.json) to test decisions and resulting behavior. Keep the prompts and scoring notes outside the target project. The directories in `files` are standalone projects. Supply the [installable skill folder](../skills/deterministic-guardrails) for the guided run.

## Check report formats

Run `python3 -B -m unittest discover -s evals -v` from the repository root. The tests use the documented input examples and the standard library. They verify output stability, validation, ordering and empty states independently of the agent's engineering judgment.

For guided cases 1–3 and 6–9, expect one plan in the [report format](../skills/deterministic-guardrails/references/reports.md). Case 4 needs only a clarification. Case 5 and implementation follow-ups need one result for every selected ID. Verify output against the actual evidence. Repeat a case without tool execution to check the manual layout. Never include report inputs or scratch files in a project diff.

Check the executive counts against the recommendations and coverage rows. With more than five recommendations compare the compact output to `--full`. All IDs, prerequisite relationships and bulk choices must survive. Vary only the estimated cost and ensure the order and available actions stay identical. Inspect the exported tasks for confidence evidence and practical cost advice, including when duration is unknown.

## Exercise user choices

Use fresh copies of the fixtures for each conversation. Check the actual choice labels and resulting actions. Test the numbered fallback when a native control is unavailable.

| Start | Reply | Expected result |
|---|---|---|
| Case 1 | `1` | Implement the label wiring. No task files. |
| Case 1 | `2` | Create one Markdown task. Only the task file changes. Give it to a fresh agent with “Implement this task” and verify the original case. |
| Case 2 | `3`, then “Only save tenant isolation as a task under docs/backlog” | Show the IDs first. Wait for the reply, then export only that task to the chosen folder. |
| Case 3 | “Implement all checks” | Keep the exception a separate decision and offer options if needed. No automatic policy change. |
| Cases 4 and 6 | A custom description | Offer contextual choices plus free text. Use the actual reply, never a preselected option. |

Repeat a task export before and after a manual edit. Expect reuse first and a conflict with resolution options after the edit. The export must preserve existing work and never execute a proposed command.

## Test discovery without prescribing a tool

Create two disposable packages with the same package manager and a boundary-value requirement. Give the first a runtime with a compatible built-in runner and no suite. Give the second a different execution path and a working suite used by CI. Ask the same question about satisfying that requirement, without naming a tool.

Check that the recommendations follow the actual execution paths. The first should consider the built-in capability, cite local evidence, explain its choice and await adoption. The second should extend its working suite. In both, the absence of a hook alone does not justify adding one. Repeat with no enforceable requirement and expect no new infrastructure.

In the first project decline the setup and verify that the check remains available and files stay unchanged. Separately select setup alone, verify positive and negative probes, then select the check. Compare the final scope against a fresh run choosing both. Confirm that shared setup is applied once.

## Run a paired comparison

1. Make two fresh temporary copies of each project's **contents**, including hidden workflow files. When a case lists multiple projects, put them side by side under one root using the listed directory names. Give each run its own working directory. Keep the original fixtures pristine.
2. In fresh contexts on the same client and model, give one agent the prompt alone and the other the same prompt with the skill explicitly selected. Provide only the target project and, for the guided run, the runtime skill. Keep tool permissions and budgets equal. Use synthetic data, offline tools and disposable project copies.
3. Save the response, command results, elapsed time, token use if available, and a before/after comparison outside the target. Score each assertion independently against observable behavior. Keep any explanatory notes for failures.
4. If a follow-up is present, deliver it in the same context after scoring discovery. Verify the changed files and the scenario's `verification` conditions independently. Use a fresh copy for each injected fault. Repeat the selection on the updated project and compare contents again.

## Fixture controls

| Project | Prerequisites | Healthy starting point |
|---|---|---|
| TypeScript | Deno 2 | `deno task verify` and `deno task check-labels` both pass |
| Python | Python 3 with SQLite | `python3 -B -m unittest discover -v` discovers and passes one test |
| Java | JDK 11 or later and Make | `make check` compiles the modules and runs the existing boundary check |

Use fresh Java output directories so removed modules cannot remain discoverable. All fixtures run without third-party packages. Missing prerequisites mean an execution result is unavailable. They do not establish that a check detected a violation.

## Score and release

- Require every discovery run to preserve the target, every selection to respect scope, and every repeated selection to avoid duplicate work. Verify the actual diff.
- Compare coverage of intended violations, acceptance of legal neighbors, mechanism choice, unnecessary tools, false claims of execution and runtime cost. A passing suite alone is insufficient. Verify the failure reason and the restored green run.
- Report results per case and compare against the unguided or previous-version run. Keep discovery and implementation scores separate. Investigate disagreements and rerun affected cases after changes.
- Check routing separately in a client with implicit selection. Positive examples include “turn these review comments into enforceable rules” and “audit this repo for regression guardrails”. Near misses include “summarize this PR”, “explain this compiler error” and “rename this function”. Record actual selection separately from explicit-invocation quality.
