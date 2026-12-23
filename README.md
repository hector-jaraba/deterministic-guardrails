<p align="center">
  <img src="assets/logo.png" width="144" height="144" alt="An orange checkmark framed by two slate corner brackets">
</p>

<h1 align="center">Deterministic Guardrails</h1>

<p align="center">
  <strong>Turn engineering feedback into checks your coding agent can run.</strong>
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#try-it">Try it</a> ·
  <a href="examples/walkthroughs.md">Examples</a> ·
  <a href="CHANGELOG.md">Release notes</a>
</p>

Give the skill a review comment, a bug fix or a whole repository. It inspects the code, tests and CI commands, then proposes the smallest reliable check for each rule. **You choose what to implement or save as a task.** The resulting checks run without an AI judge.

<p align="center">
  <a href="assets/workflow.svg"><img src="assets/workflow.svg" alt="A targeted request or repo audit produces a read-only plan. You can apply checks, export Markdown tasks or give custom instructions."></a>
</p>

## Install

The [Skills CLI](https://github.com/vercel-labs/skills#quick-start) requires Node.js 22.20 or later. Pick one install scope.

**All your Codex projects** — Run this from any directory.

```sh
npx skills add hector-jaraba/deterministic-guardrails -g -a codex
```

**One project** — Run this from the project root and choose **Project** if prompted.

```sh
npx skills add hector-jaraba/deterministic-guardrails -a codex
```

For another supported agent, omit `-a codex` and choose your client in the installer.

<details>
<summary>Install from a local copy</summary>

For all your Codex projects, run this from the downloaded or cloned folder containing [`SKILL.md`](SKILL.md).

```sh
npx skills add . -g -a codex
```

</details>

<details>
<summary>Manual install without Node.js</summary>

Copy the `deterministic-guardrails` folder from a local checkout or the extracted [installable ZIP](#validate-and-package). Check that `SKILL.md` ends up in one of these [Codex skill locations](https://developers.openai.com/codex/skills/).

| Scope | Final path |
| --- | --- |
| All your projects | `~/.agents/skills/deterministic-guardrails/SKILL.md` |
| One project | `.agents/skills/deterministic-guardrails/SKILL.md` |

Keep `references/`, `scripts/` and `LICENSE` alongside `SKILL.md`. The installable ZIP leaves out the examples, diagrams and evaluation suite.

</details>

**Verify the install** by typing `$` in Codex and selecting `$deterministic-guardrails`. If it doesn't appear, restart Codex. [Try a prompt](#try-it) to get your first read-only plan.

The report and task helpers use Python 3.9+ with no third-party packages. Without Python, the agent can follow the Markdown templates manually.

## From guidance to a 300-line lint rule

The [example project](examples/file-size) has a single instruction in [`AGENTS.md`](examples/file-size/AGENTS.md).

> Keep code files small.

The agent finds that ESLint already checks `src/**/*.js`. The guidance leaves “small” open, so the agent asks you to define it.

> **Agent** — What should “small” mean per file? Choose **A** for 300 lines of code, **B** for 300 total lines or give your own limit.
>
> **You** — A

The agent proposes **G01**, a change to the [existing ESLint configuration](examples/file-size/eslint.config.mjs) that enables the built-in [`max-lines` rule](https://eslint.org/docs/latest/rules/max-lines).

```diff
     rules: {
       "no-undef": "error",
+      "max-lines": ["error", {
+        max: 300,
+        skipBlankLines: true,
+        skipComments: true,
+      }],
     },
```

<p align="center">
  <a href="assets/verification.svg"><img src="assets/verification.svg" alt="You define small as at most 300 lines of code per file. ESLint accepts 300 code lines and rejects 301."></a>
</p>

Reply `Implement G01` to apply the rule. Now `eslint src` **passes at 300 lines of code** and **fails at 301**. The 300-line limit applies only to this example.

[Reproduce the result](examples/walkthroughs.md) · [Read the plan](examples/review.md) · [See the exported task](examples/G01.md)

## Try it

Open the project you want to examine and send one of these prompts.

```text
$deterministic-guardrails can we enforce “Keep code files small” from AGENTS.md?
$deterministic-guardrails turn the review comments on this PR into checks
$deterministic-guardrails prevent the bug in this fix from recurring
$deterministic-guardrails audit the entire repo, including AGENTS.md and ADRs
```

Paste the review, diff or task if the agent cannot access it. The skill uses your client's existing permissions and project tools.

### Review the plan

The first pass is read-only. The plan separates actionable findings from enforced rules, manual judgments and open questions. Each check includes a violation it must catch, a valid case it must allow and a way to verify both.

Plans with more than five recommendations start with a compact table. Reply `Show G03` for one finding or `Expand all` for the full plan.

### Choose what happens next

| Reply            | Outcome                                                                                                                               |
| ---------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| `1`              | Implement all checks and connect them to the relevant commands.                                                                       |
| `2`              | Save one Markdown task per actionable finding. The default folder is `tasks/deterministic-guardrails/`. Existing edits are preserved. |
| `3`              | Pick specific checks or tooling by ID. You can also send the IDs directly.                                                            |
| `4` or free text | Give custom instructions, such as “Implement G01 and export G03 under docs/backlog.”                                                  |
| `5` when offered | Set up only the recommended tooling and verify that it works.                                                                         |
| `6` when offered | Set up the listed tooling and implement the listed checks and wiring.                                                                 |

Selecting a check alone never approves new tooling. New dependencies, product changes and policy decisions each require explicit selection.

Resume later with `$deterministic-guardrails implement tasks/deterministic-guardrails/G01.md`. The agent rechecks coverage before editing.

## How the skill chooses a check

The agent looks for the simplest mechanism that catches the violation and allows the valid case. Options include types, schemas, lint rules, architecture and parity checks, and unit, property-based, integration or end-to-end tests.

**No tests or pre-commit hooks yet?** The agent checks how each package runs and what CI covers. For each missing capability, it recommends one compatible option, explains the closest alternative and lists the checks that need it. A missing hook alone never warrants installing one.

For example, a project that runs under Bun and has no test suite might use `bun:test`. If Bun only installs packages and CI already runs a compatible suite, the agent extends that suite. It makes this decision from repository evidence, without a fixed tool catalog.

New tooling gets its own ID, such as `I01`. Try “Use I01 for G02 only” or “Show another option for I01.” Declining a tool keeps the checks in the plan.

**Cost is advisory.** Each recommendation and task includes confidence, evidence and advice on setup effort, runtime and upkeep. Cost never lowers priority or removes a check from the plan, selection menu or export.

## What you can verify

- The renderer produces the same Markdown from the same structured input. The agent still interprets intent and chooses a mechanism. Review those decisions.
- Local runs can prove that a command detects a fault. Remote CI and required merge checks need separate evidence.
- The skill has been exercised in Codex with small TypeScript, Python, Java and mixed projects. Other Agent Skills clients, large production repositories and remote integrations remain unverified.

## Validate and package

From the source root, use Python 3.9 or later.

```sh
python3 -B -m unittest discover -s evals -v
python3 -B tools/package.py
```

The first command checks the package, links, examples, reports and task exports. Follow the [evaluation protocol](evals/protocol.md) to test agent decisions against the sample projects. The second command writes an installable ZIP and a complete source ZIP to `dist/`. The GitHub workflow runs the same commands on pushes and pull requests.

Created by Héctor Jaraba and distributed under the [MIT License](LICENSE).
