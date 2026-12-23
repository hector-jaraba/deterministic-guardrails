# Choose the smallest sufficient check

## Eliminate weak candidates first

Start with the bad and good examples. For each plausible mechanism, ask whether it sees the relevant information, distinguishes the examples, covers the intended scope and produces a reproducible failure. Reject a cheaper proxy if it misses the actual failure or penalizes unrelated valid changes.

Among sufficient candidates, prefer the existing check, enabling a capability, extending a rule or fixture, then a small check in the current stack. Consider a new dependency when it saves substantial custom work or covers several important gaps. A maintained standard rule may be cheaper over time than a custom parser.

Compare incremental runtime, feedback latency, implementation effort, maintenance, false positives and clarity of remediation. Prefer earlier feedback when reliability is equal. State estimates as estimates. Avoid arbitrary weighted scores or fixed test ratios.

## Match the condition to the mechanism

| What must be true? | First candidate | Check the limit |
|---|---|---|
| An invalid combination cannot be constructed | Existing types, exhaustive matching or compiler option | Untyped input and unchecked casts can bypass static guarantees |
| External data matches a contract | Runtime schema or decoder at ingress | Exercise the actual ingress path, including malformed data |
| A local construct or import is forbidden | Built-in lint rule with narrow scope | Check aliases, resolution, dynamic imports and legitimate lookalikes |
| A structural pattern depends on context | Existing AST or semantic rule API | Use symbol information when spelling alone is ambiguous |
| Layers cannot depend on one another | Module visibility or graph constraint | Distinguish direct edges from all paths, including re-exports |
| Two representations must agree | Derive one from the authoritative source, enforce exhaustiveness or compare independently discovered sets | Confirm whether equality, subset or one-to-one mapping is required |
| A specific input changes an observable result | Focused example at the smallest public behavior boundary | A test coupled to a private call sequence can reject valid refactors |
| A law holds across many inputs | Existing property framework or deterministic parameterized cases | Use a meaningful oracle, bounded generation and repeatable inputs |
| Components agree on a real boundary | Focused integration or contract test | Preserve the dependency whose real behavior caused the failure |
| Only a complete user journey exposes the defect | Smallest representative end-to-end flow | Control state and external effects, assert the visible outcome |

Choose by observability. Distinct failure modes can justify multiple checks. Give each a separate reason. Keep changes to production types, validators or sources of truth separately selectable when they affect product code.

## Sanity checks for common mistakes

- **Parity** — If every event needs a handler, enumerate the authoritative events independently of the handlers. Guard against empty discovery and duplicates where relevant. Report missing and unexpected names. Avoid copying both lists into a test or deriving both sides from the same incomplete registry.
- **Boundaries** — A direct import ban misses a forbidden dependency through a bridge. For a reachability rule, traverse resolved dependencies with cycle handling and report a witness path. Verify that new paths to an already known destination are caught when the policy requires it.
- **Regression** — A rounding error introduced when encoding and decoding a value may require the real serializer. A mock returning the expected value would make the assertion circular. A full browser or deployed service adds cost if the local boundary reproduces the violation.

## Assess each recommendation independently

**Priority** reflects the consequence and likelihood of the failure. Lead with serious or recurring defects. A costly integration test can have the highest priority. Keep uncertain intent and subjective preferences outside the implementation queue.

**Confidence** reflects the evidence for the recommendation. Include one reason that names the evidence or its limitation.

| Level | Evidence |
|---|---|
| High | An explicit rule or reproduced failure matches inspected implementation and coverage evidence. |
| Medium | The rule is supported, but a relevant execution path or exception remains unverified. |
| Low | A concrete requirement exists, but the proposed mechanism relies on an untested assumption. Name the probe that would settle it. |

If intent itself is unclear, surface a question under Uncertain. Never turn current behavior alone into a requirement. Confidence describes evidence and has no automatic cutoff.

**Cost advice** accompanies every ID, including wiring, dependencies, product changes and policy decisions. Reuse the effort field for the one-time setup estimate. Describe incremental runtime per invocation and likely maintenance work. Give one practical way to reduce overhead or measure it while preserving detection and delivery requirements.

Use measured times only with their command and context. Otherwise label estimates or state what is unknown. A slow integration test might reuse a local database fixture and run in the existing PR job. Do not silently downgrade it to a mock, move it off the required path, or discard it because it is expensive. Cost may distinguish equally effective techniques. It never vetoes the check or changes its priority.
