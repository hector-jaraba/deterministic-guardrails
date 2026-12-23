# Prove the selected check works

## Demonstrate the distinction

1. Establish the current result with the narrowest relevant repository command. Note existing failures and whether the intended files or tests are included.
2. Exercise a deliberate violation. Look for the expected assertion or diagnostic at the intended location. A missing dependency, unrelated compile error, timeout or empty suite is inconclusive.
3. Exercise the nearest valid case and any important documented exception. Confirm the new check passes for the right reason.
4. Repeat the focused command under the same conditions. Run the relevant aggregate entry point and inspect discovery, exclusions and exit status. Report local proof separately from remote CI or branch protection.

Use the project's test helpers, a temporary fixture or an isolated copy for deliberate breakage. Preserve user edits. Never reset a working tree or leave a seeded fault in product files. Remove only artifacts you created for the demonstration.

## Pick appropriate evidence

| Check | Useful proof |
|---|---|
| Regression | Run the same assertion against buggy and corrected behavior. If the original is unavailable, use a representative seeded fault in isolation and label it as such. |
| Compiler or schema | Verify a minimally invalid value is rejected for the intended reason and a valid boundary value passes. Check the real compiler invocation or runtime entry point. |
| Lint or AST | Pair valid and invalid fixtures. Assert diagnostic identity, location and any proposed autofix output. Check representative overrides. |
| Graph or parity | Introduce one forbidden path or missing entry. Preserve a legal neighbor. Confirm the inspected graph or source set is populated and the failure names the mismatch. |
| Wiring | Show that a known fault previously skipped by the aggregate command now fails it, then passes after restoring the valid example. A standalone failing command proves only that command. |
| Infrastructure | After selection, verify discovery and a noninteractive invocation in the relevant package. A temporary invalid fixture must exit nonzero for the intended diagnostic. A valid neighbor must pass twice. Confirm existing checks still run. Remove disposable probes. |

If the current product still violates the rule, keep the assertion honest. Report the observed failure and separate fix needed. Never alter product behavior, add suppressions or update snapshots merely to claim success.

## Make results repeatable and useful

- Fix clocks, locale and time zones when relevant. Isolate persistent state, concurrency and external services. Wait for observable completion instead of sleeping.
- For property checks, use deterministic generation in the blocking run, bound the search, report replay details and retain a minimized failing example. Separate exploratory randomness from required feedback.
- Prefer diagnostics that name the offending location or input, expected rule, observed difference and actionable remedy. Avoid printing secrets or customer data.
- For each ID, give the commands, observed bad and good outcomes, repeated result and integration status. Explicitly label skipped or unavailable evidence, including missing runners or inaccessible CI.
