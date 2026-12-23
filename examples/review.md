## Guardrail plan

**Scope** — JavaScript files matching `src/**/*.js` in the file-size example

**Limits** — The user chose the limit and exclusions for this example. Verification is local only.

### Executive summary

**Actionable** 1 · **Enforced** 1 · **Manual** 0 · **Uncertain** 0

### Inventory

| Area | Stack and reuse | Inspected | Ran |
| --- | --- | --- | --- |
| File size | ESLint 9 and its existing source file pattern | AGENTS.md, eslint.config.mjs and src/sum.js | The original `eslint src` passed on the project and accepted a file with 301 lines of code in a disposable copy. |

### Coverage

| Status | Rule | Source | Evidence or question |
| --- | --- | --- | --- |
| Enforced | Reject references to undefined variables | eslint.config.mjs | The existing `no-undef` rule caught a call to an undeclared function in the probe. |

### Recommendations

#### G01 · Enable ESLint’s `max-lines` rule for at most 300 lines of code per file

**Check · Missing · Medium priority**

- **Rule** — Allow at most 300 lines of code per file. Exclude blank and comment-only lines. Count lines with both code and comments. (“Keep code files small” in AGENTS.md and the user’s clarification)
- **Confidence** — High · The user clarified what “small” means. The existing lint command accepts a file one code line over the agreed limit.
- **Why** — The current rules check for undefined variables but leave file size to review. Add `"max-lines": ["error", { max: 300, skipBlankLines: true, skipComments: true }]` to the existing rules in eslint.config.mjs.
- **Must fail** — Append a 301st line of code to the allowed file. Expect a nonzero exit and a `max-lines` error reporting 301 against the limit of 300.
- **Must pass** — A file under src/ with 300 lines of JavaScript, one comment-only line and one blank line passes.
- **Proposed verification** — `eslint src` · Run from the example root with ESLint 9. Use a disposable copy for the boundary cases.
- **Requires** — None

**Cost advice**

- **Setup effort** — Small
- **Runtime** — One additional rule in the existing lint pass. The time difference is unmeasured.
- **Maintenance** — Keep the threshold and counting options aligned with the agreed file-size policy.
- **Recommendation** — Reuse the built-in rule and existing file scope. No extra tool or hook is needed.

### Tooling and adoption

Reuse ESLint’s built-in rule. Keep the existing source pattern and `no-undef` check.

### What would you like to do?

1. **Implement all checks** — Apply checks and wiring only (G01).
2. **Create Markdown tasks** — Save one task per actionable finding without implementing it.
3. **Choose specific checks** — Pick from the list or send the IDs directly.
4. **Custom input** — Describe what you want in your own words.
