# Turn signals into testable invariants

## Read for intent

| Source | Extract | Watch for |
|---|---|---|
| Agent instructions, contribution rules, ADRs | Required outcome, affected paths, accepted exceptions | Superseded decisions, optional preferences, rules scoped to a subtree |
| Review discussion | Failure the reviewer wants to prevent, relevant diff and resolution | A suggested implementation may be only one way to satisfy the requirement |
| Bug report or regression diff | Trigger, observable incorrect result, expected outcome and smallest reproducer | Incidental refactoring, environment failures, behavior changes outside the fix |
| Task or acceptance criteria | Separate verifiable behaviors, including negative cases and boundary values | Undefined terms and unconfirmed product decisions |
| Inline comments | Ordering constraints, paired edits, forbidden states, exhaustive lists, reasons for a workaround | Stale advice and temporary workarounds |

In an audit, inspect guidance and tests alongside source. Search for obligations and coupling in the project's languages, including phrases such as “keep in sync”, “must”, “never”, “only after” and “if you add”. Follow references to the other side of a contract. Check suppression comments and repeated manual assertions for recurring gaps. Search hits are leads. Inspect the surrounding logic before promoting them.

## Normalize and deduplicate

Express each candidate as **given** a scope and precondition, **when** a trigger occurs, **then** an observable property holds, **except** for documented exclusions. Retain the source path and section, review thread, issue reference or relevant diff location. Use synthetic examples free of customer data.

- Identify a minimal violation and the closest valid variant a naive detector might reject. If neither pair nor a trustworthy expected result can be stated, surface the ambiguity.
- Compare scope, trigger, property and exceptions across signals. Merge equivalent requirements, keep all useful source pointers and separate genuinely different guarantees. Repeated mentions strengthen evidence without multiplying checks.
- Reconcile applicable instructions, decision status and scope. A deviation in production may reveal a bug or an approved exception. Report unresolved conflict instead of choosing a policy based on frequency.
- Avoid turning an incidental implementation detail into an API guarantee. If a comment protects a workaround, identify the behavior that would regress when it disappears.

## Worked example

“Do not remove this sort” and a review requesting stable pagination might describe one rule. If the contract requires stable ordering across timestamp ties, test two equal timestamps spanning a page boundary. An equivalent query that already orders records correctly should pass. Checking for a particular sort call would reject that valid implementation.

“Use intuitive names” stays in review unless a concrete, agreed criterion exists. Do not invent a proxy such as a maximum identifier length.
