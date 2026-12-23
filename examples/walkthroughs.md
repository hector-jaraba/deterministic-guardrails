# Three ways to try the skill

Use a fresh disposable copy of a fixture for each run. Include hidden files. Each fixture is a standalone project and can be tested without downloading application dependencies.

## 1. Turn a line in AGENTS.md into a lint rule

Open a copy of the [JavaScript example](file-size) with Node.js and ESLint 9 available on your path. Its [AGENTS.md](file-size/AGENTS.md) says “Keep code files small.” Its [ESLint configuration](file-size/eslint.config.mjs) already checks JavaScript files under `src/` for undefined variables.

> $deterministic-guardrails Can we enforce “Keep code files small” from AGENTS.md?

The instruction leaves the limit and counting method open. When the agent offers options, reply in your own words.

> Allow up to 300 lines of code per JavaScript file under src/. Ignore blank lines and lines containing only comments.

This defines the rule. The agent still waits for your selection. Inspect the [sample plan](review.md) and reply `Implement G01` to enable `max-lines`, or `2` to save a [standalone task](G01.md) for later.

Try the same boundary cases before and after applying the [configuration change](../README.md#from-guidance-to-a-300-line-lint-rule). Run these commands in the disposable copy.

```sh
node -e 'process.stdout.write("// Probe\n\n" + "void 0;\n".repeat(300))' > src/probe.js
eslint src
printf 'void 0;\n' >> src/probe.js
eslint src
```

| Contents of `src/probe.js` | Original configuration | With G01 |
| --- | --- | --- |
| 300 code lines, one comment and one blank line | Pass | Pass |
| The same file with one more code line | Pass | Fail with `max-lines` |

The error points to physical line 303 because the first two lines are excluded from the count. A line with code and a trailing comment still counts. Remove the extra code line and run `eslint src` again to confirm the check passes.

You can also reproduce the published plan without running an agent. From the skill source root, run `python3 -B scripts/render_report.py < examples/review.json`.

## 2. Protect a bug fix against regression

Open a copy of [the Python project](../evals/files/python). Use Python 3 with SQLite.

> $deterministic-guardrails A retry used to overwrite the first receipt. If a tenant sends the same event ID again with a different body after the database reopens, the first receipt must win. Another tenant can reuse the same ID.

Choose `3` and select the retry check. Run `python3 -B -m unittest discover -v`. In a disposable copy, replace `INSERT OR IGNORE` with `INSERT OR REPLACE` in `storage.py`. The new assertion should catch the overwrite. Revert that one change in the copy and confirm the test passes again.

## 3. Convert repository guidance into an architecture check

Open a copy of [the Java project](../evals/files/java). Use Make and JDK 11 or later.

> $deterministic-guardrails Audit the repository against ADR-12. We must block new indirect storage dependencies while the existing bridge is migrated.

The existing check catches a direct dependency. Look for a proposal to trace indirect paths and a separate, temporary exception for the legacy path. Select both explicitly. In a clean copy, add `requires shop.bridge;` to the model module. Run `make check`. The new path through the model must fail even though it uses the same bridge as the original exception.
