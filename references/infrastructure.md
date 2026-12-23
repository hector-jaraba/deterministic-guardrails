# Recommend tooling from live evidence

The user supplies engineering intent. Discover the stack yourself. Apply the same decision criteria in every repository and derive candidate tools afresh for each package. Never maintain a preferred library list, infer a required framework from a file extension or ask the user to design the stack.

## Find the gap

1. Group valid checks by the capability they need, such as exercising a real persistence boundary or detecting forbidden dependency paths. Keep each check even when its prerequisites are missing or expensive.
2. Use [discovery evidence](discovery.md) to classify relevant capabilities as working, incomplete, missing or unknown. A missing test directory or pre-commit hook alone creates no requirement. If no check needs a capability, propose no setup for it.
3. Inspect the paths that actually execute the code locally and in CI. Look at nearby suites, supported runtime versions, approved dependency sources and constraints on environment, fixtures, plugins and network access. Resolve conflicting signals per package. A tool used just to install dependencies may never execute a test.

## Make one recommendation

- Start with effective project conventions, compatible capabilities built into the actual runtime, and installed tools that can be enabled. Continue using an established runner when it already exposes the required behavior. A built-in option can be the best fit for a new suite even if it needs no installation.
- When these options fall short, investigate compatible candidates using local help, versioned project documentation and, if permitted and necessary, current upstream documentation. Avoid sharing private project details externally. Never fetch, install or enable a candidate during discovery.
- Compare the strongest feasible options on detection and false positives, local and CI compatibility, reliable failure reporting, setup, runtime and upkeep. Choose one supported option. Cite the decisive repository evidence and the tradeoff with the closest credible alternative. When no contender is credible, explain the constraint. Do not invent a comparison or claim an unverified feature works.
- When evidence is incomplete, state the assumption, confidence and a minimal probe to verify fit. If even the runtime cannot be determined, keep the checks visible and propose a discovery step or ask a focused question about the missing constraint. Do not present a guessed package as settled.

## Separate setup from checks

Use an **Infrastructure** ID for adopting or configuring a new capability, including first use of a built-in runner, a new test harness or a new hook. Name the exact proposed changes, installation if any, and affected package. Adding a check to an established suite needs only a **Check** ID. Connecting an existing command to an existing verification path is **Wiring**.

Share an infrastructure action across all checks that can use the same compatible setup. Keep isolated packages separate when their requirements differ. Link checks through `requires`. Every infrastructure proposal must support at least one concrete Check or Wiring action. Keep unrelated dependency upgrades, product changes and policy decisions separate. Never include new infrastructure in a check's implementation scope.

Present the selected option, evidence, alternative, affected IDs, costs and proof before asking the user to choose. Accept the setup alone, a subset with checks, or an alternative in free text. If declined, reassess compatible options without that choice. Keep uncovered checks available for export and later implementation, and mark any remaining blocker. Avoid repeated prompts for an already declined option.
