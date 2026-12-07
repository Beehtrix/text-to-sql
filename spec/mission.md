# Brownfield Mission — Text-to-SQL

This document, `roadmap.md`, and `tech-stack.md` together form the project constitution. They describe the current system and govern its incremental evolution; they do not authorize a rewrite.

## Mission

Evolve the existing Text-to-SQL application into a dependable, demonstrable natural-language query tool. Preserve the working schema retrieval, SQL-agent, safety, execution, API, and Streamlit paths while closing the gaps in evaluation, feedback, auditability, deployment, and user experience.

## Brownfield baseline

The repository already contains a PostgreSQL sample database and SQLAlchemy schema introspector; in-memory schema retrieval and live row enrichment; a LangGraph SQL generation and clarification flow; SQL safety checks and read-only transaction execution; backcheck and sanity-check agents; a FastAPI API; a basic Streamlit UI; and unit tests. These are existing foundations, not proof that the corresponding product requirements are complete. In particular, some controls are implemented but not wired into the main query path, and some values are collected internally but are not returned or displayed.

The Obsidian source specification is `Text-To-SQL/Spec.md`; the repository map is `Text-To-SQL/Project Structure.md`. If either source is inaccessible to a contributor, use the requirements recorded in this folder and flag discrepancies rather than silently dropping requirements.

## Constitution / engineering principles

1. **Incremental change:** inspect current behavior and tests before modifying it. Prefer focused changes that preserve public interfaces unless a documented migration is necessary.
2. **Safety in depth:** validate generated SQL, constrain execution in a read-only transaction, and configure a database identity with SELECT-only permissions. Application checks are not a substitute for database permissions.
3. **Fail closed and explain:** unsafe, invalid, over-budget, or unresolved queries must not execute. Return a useful user-facing explanation while retaining a redacted audit event with the decision and reason.
4. **Evidence-based confidence:** expose a score with a breakdown and caveats. Never imply that an LLM estimate, SQL text agreement, or back-translation alone proves correctness.
5. **Testable behavior:** each feature includes automated tests. Safety, query correctness, and feedback-driven behavior require integration/evaluation coverage in addition to unit tests.
6. **Privacy by default:** minimize sensitive row samples and logs; redact credentials and sensitive values; make feedback retention and access explicit.
7. **Reproducible operation:** provide documented setup, deterministic seed data, configuration examples without secrets, and repeatable tests/evals.
8. **Observable operation:** capture query lifecycle, guardrail outcomes, execution metadata, and errors with correlation identifiers; avoid logging unnecessary raw result data.
9. **Accessible, comprehensible UI:** show SQL, results, safety warnings, confidence rationale, clarification state, and query history in a clear, keyboard-usable interface.
10. **No unverified claims:** portfolio/demo accuracy and safety claims must be derived from a versioned evaluation run and report its dataset and methodology.

## Product requirements

- Build prompts from relevant schema, relationships, descriptions, bounded safe examples, and a maintained schema-specific few-shot set.
- Ask for clarification when important business terms or the request are ambiguous; carry clarification answers into generation and backchecking.
- Return structured SQL, explanation, confidence signals, and referenced tables/columns, validating reported schema coverage against the actual query where practical.
- Block DDL and all write operations, restrict statement count and query shape, enforce configurable scan/resource budgets, and apply a configurable result cap. Log blocks with reason and correlation ID.
- Execute only with read-only transaction semantics and a SELECT-only database role. Capture duration, returned row count, cap/truncation status, and EXPLAIN metadata.
- Backcheck SQL against the clarified user intent; sanity-check results; compare independent approaches on complex queries; expose each signal and its limitations.
- Offer query, schema, and session history APIs; preserve conversation and history semantics across the documented deployment lifecycle.
- Provide a usable UI for natural-language input, clarifications, syntax-highlighted/editable SQL for authorized users, sortable results, confidence breakdown, warnings, and history.
- Collect correctness feedback, persist it with query/version metadata, and provide governed workflows for converting feedback into evaluation cases and approved few-shot examples.
- Maintain a versioned golden dataset with at least 50 verified cases across the scenarios in the source spec, including unanswerable and ambiguous questions. Measure execution equivalence, exact match as a diagnostic, detection performance, and safety outcomes.
- Containerize the database, API, and frontend for reproducible local demonstration and document operations and portfolio evidence.

## Definition of done

A roadmap feature is done only when its acceptance criteria are met, tests pass, relevant documentation/configuration is updated, and safety/privacy implications are reviewed. Evaluation-dependent claims must cite a reproducible report. The roadmap is authoritative for sequencing and status; update it as work lands rather than treating this mission as a checklist of completed work.
