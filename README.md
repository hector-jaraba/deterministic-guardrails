<p align="center">
  <img src="assets/logo.png" width="144" height="144" alt="An orange checkmark framed by two slate corner brackets">
</p>

<h1 align="center">Deterministic Guardrails</h1>

<p align="center">
  <strong>Turn engineering feedback into checks your coding agent can run.</strong>
</p>

<p align="center">
  <a href="https://skills.sh/hector-jaraba/deterministic-guardrails">
    <img src="https://img.shields.io/badge/dynamic/xml?url=https://www.skills.sh/hector-jaraba/deterministic-guardrails&amp;query=//span%5Bcontains(.,%27total+install%27)%5D/text()%5B1%5D&amp;label=skills.sh+installs&amp;labelColor=2d3142&amp;color=bf4520" alt="Deterministic Guardrails installs on skills.sh">
  </a>
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#try-it">Try it</a> ·
  <a href="examples/walkthroughs.md">Examples</a> ·
  <a href="CHANGELOG.md">Release notes</a>
</p>

## How it works

Give your agent a review comment, a bug fix or a repository to audit. It looks for rules your code, tests and CI let you break, then proposes a check for each one. **You choose what to implement or save as a task.** Once in place, the checks run without an AI judge.

<p align="center">
  <a href="assets/workflow.svg"><img src="assets/workflow.svg" alt="A targeted request or repo audit produces a read-only plan. You can apply checks, export Markdown tasks or give custom instructions."></a>
</p>

## Install

For Codex, run the [Skills CLI](https://github.com/vercel-labs/skills#quick-start) from your project root with Node.js 22.20 or later.

```sh
npx skills add hector-jaraba/deterministic-guardrails -a codex
```

Add `-g` to install for all your projects. Omit `-a codex` to choose another supported agent.

<details>
<summary>Manual Codex install without Node.js</summary>

Copy the [`skills/deterministic-guardrails/`](skills/deterministic-guardrails) folder from a checkout into `.agents/skills/` in your project or `~/.agents/skills/` for all projects. You can also extract the [installable ZIP](CONTRIBUTING.md#build-the-archives) directly into either location.

</details>

Type `$` in Codex and select `$deterministic-guardrails`. If it doesn't appear, restart Codex. The report and task helpers use Python 3.9+. Without Python, the agent follows the Markdown templates manually.

## From guidance to a 300-line lint rule

The [example project](examples/file-size) has one instruction in [`AGENTS.md`](examples/file-size/AGENTS.md).

> Keep code files small.

ESLint already checks `src/**/*.js`. To turn “small” into a rule, the agent can ask you to define the limit.

> **Agent** — Should we limit each file to 300 lines of code, 300 total lines, or a limit you specify?
>
> **You** — Allow 300 lines of code. Ignore blank lines and lines containing only comments.

The agent proposes **G01**, a change to the [existing ESLint configuration](examples/file-size/eslint.config.mjs) that enables [`max-lines`](https://eslint.org/docs/latest/rules/max-lines).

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

Reply `Implement G01` to apply the rule. Now `eslint src` **passes at 300 lines of code and fails at 301**.

[Reproduce the result](examples/walkthroughs.md) · [Read the plan](examples/review.md) · [See the exported task](examples/G01.md)

## Try it

Open your project and send one of these prompts. Paste the review or diff if the agent can't access it.

```text
$deterministic-guardrails Turn the review comments on this PR into checks.
```

```text
$deterministic-guardrails Add a regression check for the bug in this diff.
```

```text
$deterministic-guardrails Audit this repo against AGENTS.md and the ADRs.
```

The first pass is **read-only**. Each proposed check shows a violation it must catch, a valid case it must allow and how to verify both.

## Choose what happens next

| Reply | Outcome |
| --- | --- |
| `1` | Implement all checks and connect them to existing commands. |
| `2` | Export Markdown tasks to `tasks/deterministic-guardrails/`. |
| `3` | Choose specific checks or tools from the plan. |
| `4` or free text | Give custom instructions, such as “Implement G01 and save G03 as a task.” |
| `5` when offered | Set up and verify the recommended tools. |
| `6` when offered | Set up the tools and implement the checks. |

## Design principles

- **Reuse what works.** Inspect the project's actual tools and test commands before proposing new ones.
- **Choose the simplest reliable check.** A type, schema or lint rule may be enough. Use a test when the failure depends on runtime behavior.
- **Keep every valid check.** Setup, runtime and maintenance costs inform your decision. They never remove a finding or lower its priority.
- **Ask before making changes.** New tooling, dependencies, product changes and policy decisions each need explicit approval.

Review the agent's interpretation of each rule. Testing so far covers small projects in Codex. Verify remote CI execution and merge requirements separately.

## Contributing

**PRs are welcome.** If the skill misses a rule or suggests a check that rejects valid code, please include a small example. The [contribution guide](CONTRIBUTING.md) covers local tests and the [evaluation guide](evals/protocol.md) covers agent behavior.

## License

Created by Héctor Jaraba and distributed under the [MIT License](LICENSE).
