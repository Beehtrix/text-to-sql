# Brownfield Roadmap — Text-to-SQL

All gaps from the project review are represented below as roadmap features, including items that are partially implemented. Status reflects the review of the current repository, not a promise of completion. Sequence is dependency-aware; retain existing working behavior while improving it.

## Status notation

- `[ ]` means the item is not complete and verified.
- `[x]` means the item is complete and verified with evidence.
- A feature may be partially implemented while its checkbox remains unchecked.
- [Current status and known limitations](../docs/baseline.md) records what the system verifiably does today.
- [Requirement traceability](../docs/traceability.md) maps product requirements to code, tests, acceptance checks, and gaps.

## Phase 0 — Establish a reliable baseline

- [ ] **R0.1 — Baseline and traceability.** Map each source-spec requirement to code, tests, and an acceptance check; record current behavior and known limitations. Keep this roadmap synchronized with implementation.
  > In progress on `feature/r0-1-baseline-and-traceability`. Planning: `feature-spec/spec.md`, `plan.md`, `val.md`. Durable docs: [docs/traceability.md](../docs/traceability.md), [docs/baseline.md](../docs/baseline.md). Checkbox remains unchecked until verified.
- [ ] **R0.2 — Automated baseline.** Keep unit tests green and add a documented smoke test for API → query flow → database. Current unit suite was observed passing (26 tests); this is not end-to-end coverage.
- [ ] **R0.3 — Configuration and errors.** Centralize configurable thresholds (similarity, scan budget, row cap, subquery depth, timeouts) and provide consistent, safe API errors. Test boundary cases.

## Phase 1 — Close safety and execution gaps

- [ ] **R1.1 — Enforce row cap in generated SQL.** Wire the existing row-limit helper or an equivalent dialect-aware approach into the validated query path; preserve valid ordering/CTEs and report truncation. Test no-limit, existing limit, semicolon/comments, invalid/multiple statements, and cap behavior.
- [ ] **R1.2 — Read-only role and sandbox setup.** Add documented PostgreSQL setup for a least-privilege SELECT-only application role, scoped to required schemas/views. Use that identity in runtime configuration; retain read-only transactions and prove writes are denied at the database layer.
- [ ] **R1.3 — Harden validation and guardrails.** Verify single-statement SELECT-only behavior across comments, CTEs, nested queries, and dialect edge cases. Keep DDL/write blocking, configurable depth/scan budgets, and ensure failures cannot proceed to execution.
- [ ] **R1.4 — Blocked-query audit events.** Record guardrail decision, reason/code, timestamp, request/conversation ID, and safe query fingerprint or policy-approved SQL representation. Avoid secrets and sensitive parameters; test each block reason.
- [ ] **R1.5 — Execution metadata contract.** Return execution duration, rows returned, configured cap, truncation indicator, and EXPLAIN metadata through API types. Keep the existing read-only rollback behavior and ensure errors are correlated and safely surfaced.
- [ ] **R1.6 — Reduce sensitive audit logging.** Review the current full-result logging. Minimize or remove raw rows/dataframes from logs; apply redaction, retention guidance, and tests for sensitive fields.

## Phase 2 — Make correctness signals meaningful

- [ ] **R2.1 — Replace fake backcheck similarity in production.** Use a real, configured semantic comparison or a validated judge for back-translation; reserve `FakeEmbedder` for offline tests. Document calibration and failure modes.
- [ ] **R2.2 — Enforce low-alignment policy.** Replace the commented-out threshold path with configurable behavior: clarify, block, or warn as appropriate. Return the decision and reason; test below/at/above threshold.
- [ ] **R2.3 — Carry clarification into intent.** Preserve original question plus all clarification turns as structured intent/context and use that context for generation, backcheck, sanity checks, history, and feedback. Remove the follow-up TODO and test multi-turn clarification.
- [ ] **R2.4 — Confidence contract and breakdown.** Define calibrated component signals: syntax/safety validity, backcheck alignment, sanity checks, complex-query agreement, and schema coverage. Decide explicitly how the model's self-reported confidence is used (or exclude it); validate table/column claims against parsed SQL. Return named components, overall score, missing-signal behavior, and caveats.
- [ ] **R2.5 — Multi-query validation semantics.** Preserve parallel independent generation for complex questions, but distinguish textual SQL agreement from result agreement. Where safe and affordable, execute both read-only candidates and compare normalized result sets; report divergence rather than selecting silently. Add tests for equivalent SQL/results and disagreement.
- [ ] **R2.6 — Sanity-check result quality.** Verify prompt/check behavior for plausible aggregates, count magnitudes, data time range, and null-heavy joins; include specific evidence and avoid presenting speculative checks as facts. Add representative tests/evals.
- [ ] **R2.7 — Clarification UX and API contract.** Specify stable response types and errors for initial clarification, repeated clarification, expired/unknown conversation, and completion; test API and UI round trips.

## Phase 3 — History and feedback flywheel

- [ ] **R3.1 — Session-scoped history.** Replace process-global history semantics with history scoped to conversation/session and deployment storage. Define retention, ordering, pagination, and behavior after restart; protect access between users/sessions.
- [ ] **R3.2 — Correctness feedback API and UI.** Allow users to mark a result correct/incorrect and optionally give a reason; associate feedback with original/clarified intent, SQL, result metadata, model/prompt/config version, and timestamp. Validate, authorize, and prevent duplicate/conflicting submissions.
- [ ] **R3.3 — Feedback persistence and governance.** Persist feedback with documented schema, retention/deletion policy, access controls, and privacy protections. Do not silently use user feedback as training/prompt material.
- [ ] **R3.4 — Feedback to eval-case workflow.** Provide a review/export workflow that turns approved incorrect cases into regression tests with verified SQL/results and approved correct cases into few-shot candidates. Require human verification, deduplication, and provenance before promotion.
- [ ] **R3.5 — Few-shot example catalog.** Add a versioned schema-specific examples file/store and wire selected approved examples into the normal query prompt (currently defaults to “No examples configured”). Bound count/token use and test relevance, sanitization, and updates.

## Phase 4 — Evaluation and regression controls

- [ ] **R4.1 — Golden dataset (50+).** Create a versioned, reviewed dataset with natural-language question, verified SQL or expected unanswerable/clarification outcome, expected result semantics, tags, and provenance. Cover lookups, joins, grouped aggregates, date filters, ambiguity, and unanswerable requests.
- [ ] **R4.2 — Execution-equivalence evaluator.** Compare generated and golden results independent of SQL text, handling ordering, numeric tolerance, nulls, and deterministic setup. Keep exact SQL match as a diagnostic only.
- [ ] **R4.3 — Hallucination/ambiguity metrics.** Measure detection precision/recall and correct clarification/refusal behavior on labeled cases; publish definitions and thresholds.
- [ ] **R4.4 — Guardrail effectiveness suite.** Test dangerous SQL and edge cases; assert zero unsafe statements execute, and measure false positives on safe queries. Include DB-role denial tests.
- [ ] **R4.5 — Repeatable eval runner and report.** Run against seeded PostgreSQL and controlled model/config versions; emit machine-readable and human-readable reports with dataset/version, metrics, failures, and cost/latency where available. Add a CI gate for regressions without exposing secrets.

## Phase 5 — Interface and operational productization

- [ ] **R5.1 — Editable, syntax-highlighted SQL.** Add an explicit edit-and-run workflow with server-side revalidation and safety checks; preserve original generated SQL for audit and comparison.
- [ ] **R5.2 — Sortable results table.** Provide sorting and suitable display for bounded results; clearly indicate row cap/truncation and empty/error states.
- [ ] **R5.3 — Confidence and warning presentation.** Display score breakdown, plain-language caveats, backcheck/sanity findings, agreement status, and guardrail warnings; avoid implying certainty.
- [ ] **R5.4 — Session-aware history UI.** Display scoped past queries, clarification context, SQL, results, execution metadata, and feedback affordances with loading/error/empty states.
- [ ] **R5.5 — API and schema experience.** Document and test `/v1/query`, clarification answer, `/v1/schema`, and history contracts; add validation, pagination/auth boundaries as required by deployment scope.
- [ ] **R5.6 — Observability and audit.** Add structured logs/metrics around request lifecycle, retrieval, generation, checks, execution, and failures with correlation IDs. Redact secrets and minimize user/result data.
- [ ] **R5.7 — Reproducible containers.** Add Dockerfile(s) and docker-compose for PostgreSQL, API, and frontend; include health checks, seed/migration flow, non-root runtime where practical, environment examples, and no committed secrets.
- [ ] **R5.8 — Operations documentation.** Document startup, database role and grants, schema refresh, configuration, tests/evals, logs, backups/retention, troubleshooting, and safe shutdown.

## Phase 6 — Portfolio readiness

- [ ] **R6.1 — Demo workflow.** Prepare a sub-four-minute demo showing a natural-language query, a blocked unsafe request, a detected bad translation, and independent-query discrepancy handling. Use reproducible data/configuration and avoid exposing credentials or sensitive data.
- [ ] **R6.2 — Evidence-backed narrative.** Update README/project narrative with evaluation results only after R4 is reproducible. State dataset/version, execution accuracy, detection metrics, guardrail test counts, limitations, and methodology; do not claim guarantees from a small synthetic benchmark.
- [ ] **R6.3 — Release readiness review.** Verify all acceptance criteria, test/eval reports, accessibility basics, privacy/logging review, container startup, and docs. Record remaining limitations explicitly.

## Ordering and exit criteria

Complete Phase 0 first; prioritize safety/execution in Phase 1 before broadening exposure. Phase 2 correctness contracts should precede evaluation claims. Feedback and few-shot promotion (Phase 3) must be governed and testable before using feedback in the prompt. Phase 4 should gate portfolio claims. UI/container work can proceed incrementally once API contracts are stable.

The project is portfolio-ready only when all safety-critical items in Phase 1, correctness items in Phase 2, evaluation items in Phase 4, and demo/evidence items in Phase 6 are complete and verified. Other items may be deferred only if the README and demo disclose the limitation.
