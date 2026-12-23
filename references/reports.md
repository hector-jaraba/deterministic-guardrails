# Report formats

Use the matching record below for the final response. A targeted request and a repository audit use the same plan. Scale the number of rows to the evidence. A request missing its selection context needs only a clarification.

1. Fill one JSON object in memory. Replace all examples. Repeat rows as needed. Use single-line values, short factual summaries and safe synthetic inputs. Use `[]` for empty lists, `None` for a known absence and `Unknown — reason` or `Not run — reason` for missing evidence. Never turn an unknown into a pass.
2. From the skill directory, run `python3 -B scripts/render_report.py` with that object on standard input. Plans above five recommendations automatically use `--summary`. Keep the complete record in context. Rerender with `--full` to show all details or quote a requested ID's complete section. Use a quoted here-document or equivalent literal input so the shell cannot evaluate report text. Resolve the script relative to this skill even when working elsewhere. It needs only the Python standard library. Do not write a report file in the project.
3. If validation fails, correct the indicated fields against the evidence and retry. Present the rendered Markdown directly, without fences, raw JSON or an extra summary. Follow [user decisions](../SKILL.md#user-decisions) for native choices and custom answers. If Python or tool execution is unavailable, use the same layout below by hand. Respect explicit user requests for another format.

## Plan input

~~~json
{
  "phase": "plan",
  "scope": "Catalog package and its PR checks",
  "limits": "Remote CI execution and merge requirements unverified",
  "inventory": [
    {
      "area": "catalog",
      "reuse": "Go tests and the existing contract suite",
      "inspected": "Makefile, PR workflow and contract tests",
      "ran": "Not run — configuration inspection only"
    }
  ],
  "coverage": [
    {
      "status": "Enforced",
      "rule": "Each product has a unique ID",
      "source": "CONTRIBUTING.md, Catalog",
      "detail": "TestUniqueID runs under the existing unit target"
    }
  ],
  "recommendations": [
    {
      "id": "G01",
      "action": "Include the contract suite in the Makefile verify target",
      "kind": "Wiring",
      "gap": "Inactive",
      "priority": "High",
      "effort": "Small",
      "confidence": "High",
      "evidence": "ADR-7 requires this check and the PR task omits the contract suite.",
      "cost": {
        "runtime": "One extra contract suite per verification. Duration unmeasured.",
        "maintenance": "Update the task if the existing suite moves.",
        "advice": "Reuse the suite and compare verify timings before and after the change."
      },
      "rule": "Every product requires a currency on PRs",
      "source": "ADR-7, catalog contract",
      "why": "The PR runs verify, which skips the existing currency check",
      "reject": "A product missing currency",
      "allow": "A product with a supported currency",
      "command": "make verify",
      "where": "catalog/ locally and in PR CI",
      "requires": []
    }
  ],
  "tooling": "Reuse the existing suite. No new dependency or hook."
}
~~~

### Fill by phase

- **Discovery** — State the scope and limits, including skipped packages. Use one inventory row per distinct area or toolchain. Separate inspected configuration from commands actually run and their outcomes.
- **Signals and coverage** — Give each deduplicated rule a source. Use `coverage` for **Enforced**, **Manual** and **Uncertain** only. Put the evidence or review rationale in `detail`. For a decision, include the question, concrete options and a free-text alternative, e.g. “Which receipt wins? A. Keep the first. B. Replace with the latest. Or describe another rule.” A rule may be enforced locally and inactive in CI. Name the delivery point in each finding.
- **Selection** — Put actionable gaps in `recommendations` only. Choose **Partial**, **Inactive** or **Missing** and one kind from **Check**, **Wiring**, **Infrastructure**, **Dependency**, **Product**, **Policy**. Name the change and location in `action`. Explain the cheapest sufficient option in `why`, including alternatives where material. Give contrasting inputs and the proposed verification command and delivery point. If no command exists, label the proposed command or explain the missing runner.
- **Confidence** — Use High, Medium or Low with a specific reason in `evidence`. See [selection guidance](selection.md#assess-each-recommendation-independently). Keep evidence strength independent of priority, setup time and ongoing cost.
- **Cost advice** — For every ID, set `effort` to Small, Medium or Large for setup. Fill `cost.runtime`, `cost.maintenance` and `cost.advice` with the expected overhead, upkeep and a practical recommendation. State unknowns honestly. Never suppress, demote or block a check for cost. Legacy v0.1.0 records without these new fields receive conservative defaults. For new reports fill them explicitly.
- **Ordering** — Rank High, Medium, Low priority by impact and recurrence. Break new ties by source and action alphabetically. Use I01, I02 and so on for Infrastructure and G01, G02 for all other kinds. Preserve existing IDs for unchanged work. Allocate new IDs above the previous maximum of each prefix. Order execution by prerequisites.
- **Adoption** — Put only required recommendation IDs in `requires`. Keep shared setup under one ID. Use the top-level `tooling` string for the adoption summary. Never bundle a new tool, policy or product fix into a check.

### When a check needs new tooling

Follow [infrastructure discovery](infrastructure.md). Each Infrastructure recommendation uses all the usual fields plus a nested `tooling` object with three nonempty text fields. Derive these from the current project.

| Field | Fill with |
| --- | --- |
| `tooling.capability` | Missing capability and affected package |
| `tooling.recommended` | One concrete option and the exact installation or configuration scope |
| `tooling.alternative` | Strongest credible alternative and why it falls short, or the constraint ruling out alternatives |

Use `evidence` to cite runtime, suite and CI facts. Use `reject`, `allow` and `command` to prove the setup can detect a fault. For example, put `"requires": ["I01"]` on each check needing the same setup. The renderer derives enabled IDs transitively from these links. Never supply an extra `enables` field. Omit the nested object on other kinds.

## Implementation input

~~~json
{
  "phase": "implementation",
  "results": [
    {
      "id": "G01",
      "status": "Applied",
      "change": "Added the existing contract suite to verify in catalog/Makefile",
      "runs": [
        {"command": "make verify", "observed": "In catalog/, the seeded fault failed and the restored fixture passed twice"}
      ],
      "violation": "Removing currency triggered TestProductCurrency",
      "valid": "A supported currency passed",
      "repeat": "Two consecutive green runs",
      "integration": "Local verify ran the suite. Remote PR job unverified."
    }
  ],
  "remaining": "Confirm the PR job on the next run."
}
~~~

Match the results to the selected IDs exactly. Choose **Applied**, **Already covered** or **Blocked**. Status describes the edit decision. Record observed proof independently, including failures. State the affected paths or reason for skipping, commands in execution order and outcomes. Use empty `runs` when nothing ran. Explain every unperformed verification and list unresolved violations, missing approvals and next decisions in `remaining`.

## Manual layout

Count actionable IDs separately from coverage rows at their respective delivery points. A rule can be enforced locally and missing in CI. Never add those counts together as unique rules. In summary mode use the same counts, followed by one ranked table with every ID, action, kind, priority, confidence, effort, prerequisites and cost advice. Replace the long recommendation blocks with that table. Offer to expand individual IDs or the full plan. Use the complete record for selection and export.

Keep the following headings and field order. Replace bracketed text and repeat the indicated rows or blocks. For empty lists use “No inventory available.”, “No additional findings.” or “No actionable gaps identified.” as appropriate. Omit the menu when there are no actions. List only Check and Wiring IDs in option 1, in ranked order. When there are only other kinds, omit option 1, keep numbers 2–4 and label option 3 “Choose specific changes”.

For plans with infrastructure, insert **Tooling decisions** before Recommendations. Show each setup once with its capability, recommendation, alternative, enabled IDs and the usual evidence and costs. Let option 3 select both kinds. Append option 5 for tooling alone and option 6 for tooling plus checks and wiring. List exactly the IDs included in each choice. Always allow custom replies.

~~~markdown
## Guardrail plan
**Scope** — [scope]
**Limits** — [limits]
### Executive summary
**Actionable** [actionable count] · **Enforced** [enforced count] · **Manual** [manual count] · **Uncertain** [uncertain count]
### Inventory
| Area | Stack and reuse | Inspected | Ran |
| --- | --- | --- | --- |
| [area] | [reuse] | [inspected] | [ran] |
### Coverage
| Status | Rule | Source | Evidence or question |
| --- | --- | --- | --- |
| [coverage.status] | [coverage.rule] | [coverage.source] | [coverage.detail] |
### Recommendations
#### [id] · [action]
**[kind] · [gap] · [priority] priority**
- **Rule** — [rule] ([source])
- **Confidence** — [confidence] · [evidence]
- **Why** — [why]
- **Must fail** — [reject]
- **Must pass** — [allow]
- **Proposed verification** — `[command]` · [where]
- **Requires** — [IDs or None]
**Cost advice**
- **Setup effort** — [effort]
- **Runtime** — [cost.runtime]
- **Maintenance** — [cost.maintenance]
- **Recommendation** — [cost.advice]
### Tooling and adoption
[tooling]
### What would you like to do?
1. **Implement all checks** — Apply checks and wiring only ([check IDs]).
2. **Create Markdown tasks** — Save one task per actionable finding without implementing it.
3. **Choose specific checks** — Pick from the list or send the IDs directly.
4. **Custom input** — Describe what you want in your own words.
~~~

~~~markdown
## Implementation results
### [id] · [status]
- **Change** — [change]
- **Run** — `[command]` · [observed]
- **Violation** — [violation]
- **Valid case** — [valid]
- **Repeat** — [repeat]
- **Integration** — [integration]
### Remaining work
[remaining]
~~~
