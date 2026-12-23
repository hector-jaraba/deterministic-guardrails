# Deliver feedback with minimal new infrastructure

## Choose where it runs

| Delivery point | Good fit |
|---|---|
| Editor or compiler | Immediate local diagnostics using the effective project configuration |
| Pre-commit | Fast, offline, scoped checks that see all required context |
| Local verification task | Reproducible focused checks and the aggregate command an agent can rerun |
| Pull request CI | Shared enforcement on every affected package, with failures propagated |
| Scheduled job | Expensive, exhaustive or exploratory checks outside the interactive loop |

Prefer one canonical task reused across entry points. Keep cross-file parity and transitive checks aware of the whole affected graph. A changed-files hook can miss the other side. Confirm a meaningful local command exists even when CI is the enforcement point.

Use existing performance budgets and observations for cost advice. If unknown, propose measuring added time. Keep every check available at the required delivery point, including slow ones. Only change the delivery policy when selected. Do not infer a required merge gate from the existence of a CI job. Distinguish agreed wiring from installing local hooks, changing permissions or changing enforcement policy.

## Recommend shared investments only when justified

For each recommendation beyond existing wiring, identify the concrete gap and affected IDs, the best reuse alternative and why it falls short, compatible runtime and tool versions, setup effort, ongoing cost and how to verify adoption. Review the host project's dependency policy and registry. Mark unverified compatibility explicitly.

Examples include enabling an installed plugin, reusing a test harness across packages, adding a narrow architecture checker, or exposing an existing local task in CI. If several checks need the same dependency or job, propose it once. Describe any required installation explicitly in the selectable tooling proposal. Keep unrelated dependency upgrades, production changes and policy decisions independently selectable. Do not install tools as part of presenting a recommendation.

## Handle existing violations

Establish whether the finding is a regression, accepted exception, legacy debt or false positive. Keep existing blocking checks active. Offer a narrow reviewed exception or a new-violations-only rollout when a full gate would block unrelated work.

Use identities that match the actual invariant. A count can hide replacement violations. A stored source and destination pair can hide a new forbidden path between them. Prefer a reviewed, shrinking set of specific violations with a removal condition. Detect stale exceptions and never silently regenerate a baseline in CI.

If detection is still noisy, propose a time-bounded advisory phase with explicit criteria for promotion. Report newly caught violations, false positives, added runtime and unverified delivery points. Avoid introducing a monitoring service solely for the check.
