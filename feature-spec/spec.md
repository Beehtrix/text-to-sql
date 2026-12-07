# R0.1 — Baseline and Traceability

| Field | Value |
|---|---|
| Feature ID | `R0.1` |
| Title | Baseline and traceability |
| Roadmap phase | Phase 0 — Establish a reliable baseline |
| Branch | `feature/r0-1-baseline-and-traceability` |
| Base commit | `a096bd10fb72099230a984472b7026e3df2fe632` |
| Status | Draft |
| Date | 2026-12-07 |

## Context and problem

The roadmap requires: "Map each source-spec requirement to code, tests, and an acceptance check; record current behavior and known limitations. Keep this roadmap synchronized with implementation."

No traceability document exists today. The repository has a constitution (`spec/mission.md`, `spec/roadmap.md`, `spec/tech-stack.md`), but nothing that answers, for a given product requirement: what code implements it, what tests prove it, what check would accept it, what is missing, and which roadmap item owns the gap. The mission explicitly warns that "some controls are implemented but not wired into the main query path, and some values are collected internally but are not returned or displayed" (`spec/mission.md`, "Brownfield baseline"). Without a baseline, later features can accidentally re-implement work, claim unverified behavior, or contradict the roadmap.

Observed evidence from the repository at the base commit:

- The unit suite passes: `uv run python -m unittest discover -s tests` ran 26 tests successfully.
- There are no tests for `src/safety.py`, `src/execution.py`, `src/main.py`, or end-to-end API behavior.
- Retrieval and backchecking use `FakeEmbedder` in the production query path (`src/query.py`, `query_handler`, `_finish_query`).
- The row-limit helper `add_row_limit` exists in `src/safety.py` but is not called by the validated execution path.
- Guardrail thresholds are hardcoded (`0.35` similarity, `3` subquery depth, `100_000` estimated scan rows, `1000` execution row limit), and the backcheck threshold is commented out (`src/query.py`).
- Execution logs full raw rows and a full dataframe at INFO level (`src/execution.py`).
- History is a process-global in-memory list (`src/main.py`), and conversation checkpoints use `InMemorySaver` (`src/agent/sql_agent.py`).
- Complex-query generation is described as concurrent in `AGENT.md` and the Obsidian project-structure note, but the graph currently chains the direct and decomposed candidates sequentially (`src/agent/sql_agent.py`).
- No feedback, golden dataset, evaluation runner, container definitions, CI, or operations documentation exist.

## Goal and measurable outcome

Deliver a durable, evidence-based baseline so that a reviewer can pick any mission product requirement or source-spec build step and immediately see its implementation status, code location, test evidence, acceptance check, known gaps, and owning roadmap item.

Measurable outcomes:

1. All 11 product-requirement bullets in `spec/mission.md` have exactly one matrix row.
2. All 20 numbered build steps in the Obsidian source spec (`Text-To-SQL/Spec.md`, Phases 1–6) appear in a coverage index at least once.
3. Every row uses the four-state status model and cites a code path or explicitly says `none`.
4. The baseline records what was verified, how, at which commit, and what was not verified.
5. The roadmap gains a status legend and an accurate R0.1 "in progress" note, with no checkbox marked complete.
6. The unit suite remains green and no product code or dependency changes.

## In scope

- Create `docs/traceability.md`: requirement matrix and source-spec coverage index.
- Create `docs/baseline.md`: verified environment, current behavior by lifecycle stage, and known limitations.
- Link both documents from `README.md`.
- Add a status legend and an R0.1 in-progress note to `spec/roadmap.md`.
- Record contradictions between the constitution, source spec, project-structure note, and code.
- Verify the baseline by reading code and running the existing unit suite.

## Out of scope

- Fixing any identified gap. Each gap remains owned by its roadmap item (for example R1.1 row cap, R1.2 database role, R1.4 audit events, R2.1 real embedder, R3.1 session history).
- Adding automated tests, a smoke test, or a documentation checker; R0.2 owns the automated baseline, and R0.3 owns configuration/error centralization.
- Changing runtime behavior, configuration, API contracts, dependencies, or database schema.
- Running live PostgreSQL queries, live LLM calls, or end-to-end UI checks as part of R0.1.
- Marking any roadmap checkbox complete. Completion requires implemented and verified work.
- Copying the source spec into the repository or duplicating durable contracts in `feature-spec/`.

## User-visible and operational behavior

R0.1 changes documentation only. There is no runtime or API behavior change.

- `docs/traceability.md` is the entry point for "where is requirement X implemented and how is it proven?"
- `docs/baseline.md` is the entry point for "what does the system actually do today, and what is known to be missing?"
- `README.md` links both documents so they are discoverable from the project front page.
- `spec/roadmap.md` explains how status is recorded and points to the baseline; R0.1 is annotated as in progress but remains unchecked.
- Update behavior: a feature that changes behavior updates the affected matrix row, refreshes the last-verified commit/date, and adds evidence. A feature that does not change behavior leaves the baseline untouched.

Edge cases:

- If a requirement has no code, the row says `Missing` and the code/test cells say `none`; the acceptance check names the future roadmap item instead of pretending a current check exists.
- If a requirement is partly wired, the row says `Partial` and lists both the working and missing pieces.
- If code and documentation disagree, the contradiction is recorded in a dedicated section rather than resolved silently by choosing one side.
- If a source-spec step maps to multiple product requirements, the coverage index lists all relevant rows; if several steps map to one requirement, they are all listed in that row.
- If the duplicate source spec (`08 - Text-to-SQL Interface with Guardrails and Hallucination Detection/Spec.md`) differs, the mission-referenced `Text-To-SQL/Spec.md` remains authoritative and the duplicate is noted.

## Functional requirements

- **FR-1** `docs/traceability.md` contains one row per mission product requirement, with stable IDs `PR-1` through `PR-11`.
- **FR-2** Each `PR-*` row contains: requirement summary, status (`Implemented`, `Partial`, `Missing`, `Unverified`), code path(s) with symbol names or `none`, test reference(s) or `none`, an acceptance check (command, test ID, or manual step), observed gaps/limitations, source-spec step(s), and owning roadmap item(s).
- **FR-3** `docs/traceability.md` contains a source-spec coverage index covering every numbered build step in Phases 1.1–6.2 (20 steps), each mapped to at least one `PR-*` row.
- **FR-4** `docs/baseline.md` records the verification date, commit, runtime/dependency context, exact commands run, current behavior by lifecycle stage, known limitations with file references, and an explicit "not verified" list.
- **FR-5** `README.md` links `docs/traceability.md` and `docs/baseline.md` with working relative links.
- **FR-6** `spec/roadmap.md` contains a status-notation legend and an R0.1 in-progress note that links the baseline documents and branch; no roadmap checkbox changes state.
- **FR-7** Contradictions found during the baseline are recorded with the conflicting sources and the observed code behavior.
- **FR-8** Both new documents carry a "last verified" header with commit and date, plus a short update procedure for future features.

## Non-functional requirements

- **NFR-1** Every status and limitation claim is backed by a code reference, a test reference, or an explicit "not verified" note. No status may be inferred from intent or README prose alone.
- **NFR-2** No secret values, credentials, connection strings, or sensitive row data appear in the documents. `.env` content is never copied; only variable names may be mentioned.
- **NFR-3** R0.1 changes no product code, tests, dependencies, schema, or runtime configuration; the existing unit suite must still pass.
- **NFR-4** Documents are plain Markdown with stable relative links and tables that render on GitHub.
- **NFR-5** No roadmap checkbox is marked complete, and no requirement is described as complete when evidence is partial.
- **NFR-6** The documents are living: each update refreshes the last-verified commit/date and preserves prior claims only when re-verified.

## Baseline findings (evidence for the matrix)

The following is the observed starting point. The implementation must confirm and carry these into `docs/traceability.md`; it must not soften them.

| ID | Mission requirement (short) | Status | Primary code | Tests today | Owning roadmap item(s) |
|---|---|---|---|---|---|
| PR-1 | Relevant schema, relationships, descriptions, bounded safe examples, maintained few-shot set | Partial | `src/query.py` (`build_user_prompt`), `src/embedding/`, `src/enrichment.py`, `src/agent/prompts.py` | `tests/test_embedding.py`, `tests/test_enrichment.py`; no prompt few-shot test | R3.5, R2.1 |
| PR-2 | Ask for clarification and carry answers into generation/backchecking | Partial | `src/agent/sql_agent_fns.py` (`ask_question`, `route_after_llm`), `src/agent/sql_agent.py`, `src/query.py` (`answer_handler`, TODO at `_finish_query`) | `tests/test_query_confidence.py` (graph nodes only) | R2.3, R2.7 |
| PR-3 | Structured SQL, explanation, confidence signals, referenced tables/columns, schema-coverage validation | Partial | `src/agent/types.py` (`SQLResult`), `src/query.py` (`QueryResult`), `src/main.py` | `tests/test_query_confidence.py` | R2.4, R5.5 |
| PR-4 | Block DDL/writes, restrict statement count/shape, configurable scan/result budgets, log blocks with reason/correlation ID | Partial | `src/safety.py`, `src/query.py` (`_finish_query`) | none | R1.1, R1.3, R1.4, R0.3 |
| PR-5 | Read-only transaction and SELECT-only role; duration, rows, cap/truncation, EXPLAIN metadata | Partial | `src/execution.py`, `src/query.py`, `sample_ecommerce.sql` (no role setup) | none | R1.2, R1.5 |
| PR-6 | Backcheck clarified intent, sanity checks, independent approaches, expose signals and limitations | Partial | `src/agent/backcheck_agent.py`, `src/agent/sanity_checker_agent.py`, `src/query.py`, `src/agent/sql_agent_fns.py` | `tests/test_query_confidence.py` (scoring/agreement) | R2.1, R2.2, R2.4, R2.5, R2.6 |
| PR-7 | Query, schema, and session history APIs; lifecycle-safe conversation/history semantics | Partial | `src/main.py`, `src/agent/sql_agent.py` (`InMemorySaver`) | none | R3.1, R5.5 |
| PR-8 | Usable UI: input, clarification, editable/highlighted SQL, sortable results, confidence breakdown, warnings, history | Partial | `frontend/app.py` | none | R5.1, R5.2, R5.3, R5.4 |
| PR-9 | Collect, persist, govern correctness feedback and convert it into eval/few-shot material | Missing | none | none | R3.2, R3.3, R3.4 |
| PR-10 | Versioned 50+ golden dataset; execution equivalence, exact match diagnostic, detection and safety metrics | Missing | none | none | R4.1, R4.2, R4.3, R4.4, R4.5 |
| PR-11 | Containerize DB/API/frontend; document operations and portfolio evidence | Missing | none (`run.sh` is local-only) | none | R5.7, R5.8, R6.1, R6.2, R6.3 |

Notes on the observed state:

- **PR-1:** Schema filtering, FK/column/view metadata, bounded enrichment (maximum five rows), and redaction exist. `few_shot_examples` defaults to `"No examples configured"`, and `query_handler` constructs the index with `FakeEmbedder`.
- **PR-2:** Clarification is requested through a LangGraph interrupt and resumed through the answer endpoint. `_finish_query` still carries a follow-up TODO, uses the original `user_query`, and backchecks the SQL without the clarified intent.
- **PR-3:** `SQLResult` carries explanation, self-reported confidence, and `tables_and_columns`, but `QueryResult` returns only SQL, rows, sanity violations, and an averaged float. No schema-coverage validation exists.
- **PR-4:** `is_valid_sql`, DDL/DML blocking, depth checking, and EXPLAIN scan estimation run before execution. Thresholds are hardcoded, `add_row_limit` is unused, and blocks raise `ValueError` without reason codes, correlation IDs, or audit records.
- **PR-5:** `execute_readonly_sql` sets a read-only transaction, rolls back in `finally`, and captures duration, rows, row limit, and EXPLAIN. The response does not expose duration/cap/truncation/EXPLAIN, and no SELECT-only role is documented or provisioned.
- **PR-6:** Backcheck similarity uses `FakeEmbedder`; the rejection threshold is commented out. Sanity checks and SQL-text agreement feed a simple average. The second candidate is generated sequentially, selection always takes the direct candidate, and no result-set comparison exists.
- **PR-7:** `/v1/query`, `/v1/query/{conversation_id}/answer`, `/v1/schema`, and `/v1/history` exist. History is global, in-memory, unpaginated, unauthenticated, and lost on restart.
- **PR-8:** The Streamlit page supports questions, clarification answers, `st.dataframe` sorting, `st.code` highlighting, a scalar confidence, violations, and history. It has no SQL editing, confidence breakdown, warnings, loading states, or empty-state handling.
- **PR-9–PR-11:** No feedback, evaluation, or container assets exist.

## Source-spec coverage index

All numbered steps in `Text-To-SQL/Spec.md` (`Text-To-SQL/Spec.md`, Phases 1–6):

| Source step | Requirement | Matrix row(s) |
|---|---|---|
| 1.1 | Auto-extract schema (tables, columns, keys, categorical samples) | PR-1 |
| 1.2 | Dynamic prompt with relevant schema, relationships, samples, descriptions, and 3–5 few-shot examples | PR-1 |
| 1.3 | Schema filtering by embedding similarity | PR-1 |
| 1.4 | Structured clarification instead of guessing | PR-2 |
| 2.1 | Structured SQL generation and syntax validation | PR-3, PR-4 |
| 2.2 | Guardrail middleware for DDL, writes, row limit, depth, scan budget, blocked-query logging | PR-4 |
| 2.3 | Read-only transaction and SELECT-only database user | PR-5 |
| 2.4 | Execution layer with raw results, duration, rows, EXPLAIN plan | PR-5 |
| 3.1 | SQL-to-question backcheck and low-confidence flagging | PR-6 |
| 3.2 | Result sanity checks | PR-6 |
| 3.3 | Multi-query validation and discrepancy reporting | PR-6 |
| 3.4 | Confidence score combining syntax, backcheck, sanity, agreement, schema coverage | PR-3, PR-6 |
| 4.1 | Query, schema, and history API endpoints | PR-7 |
| 4.2 | Frontend with input, SQL, results, confidence breakdown, history | PR-8 |
| 4.3 | Correctness feedback loop into eval cases and few-shot examples | PR-9 |
| 5.1 | Golden dataset of 50+ verified questions | PR-10 |
| 5.2 | Automated evals for exact match, execution match, hallucination detection, guardrails | PR-10 |
| 5.3 | Docker Compose and documented operations | PR-11 |
| 6.1 | Sub-four-minute demo covering query, block, bad translation, discrepancy | PR-11, PR-10 |
| 6.2 | Evidence-backed README narrative | PR-11, PR-10 |

## Decisions and assumptions

Decisions (user-confirmed):

- **D-1** Durable artefacts live in `docs/traceability.md` and `docs/baseline.md`, linked from `README.md`. `feature-spec/` remains temporary planning material.
- **D-2** Matrix rows are keyed by the mission product requirements; a separate source-spec coverage index ensures every source-spec build step is traceable.
- **D-3** Status vocabulary is `Implemented`, `Partial`, `Missing`, `Unverified`, each backed by evidence.
- **D-4** Acceptance checks are documented commands, test references, or manual steps. R0.1 does not add a checker harness; R0.2 owns the automated smoke test.
- **D-5** The documents are living and carry a last-verified commit/date header.
- **D-6** The roadmap receives a status legend and an R0.1 in-progress note; no checkbox is marked complete.

Assumptions:

- **A-1** `spec/mission.md` contains 11 product-requirement bullets (not 12); the matrix therefore has 11 rows.
- **A-2** The authoritative source spec is the mission-referenced Obsidian note `Text-To-SQL/Spec.md`. The duplicate under `08 - Text-to-SQL Interface with Guardrails and Hallucination Detection/` is not authoritative; any material difference is noted rather than silently merged.
- **A-3** "Map each source-spec requirement" is satisfied by the 20-step coverage index plus the per-row source-step column, without duplicating a second 20-row matrix.
- **A-4** Baseline verification is static code inspection plus the existing unit suite. Live PostgreSQL, live LLM, API, and UI behavior are recorded as "not verified" for R0.1 because exercising them requires external services and belongs to later integration work.
- **A-5** For `Missing` or `Partial` capabilities, the acceptance check names the future roadmap item that will make the check pass; it does not claim the check passes today.

## Acceptance criteria

- **AC-1** `docs/traceability.md` exists and contains exactly 11 `PR-*` requirement rows (`PR-1` through `PR-11`).
- **AC-2** Every `PR-*` row includes all fields in FR-2; every status is one of the four allowed values; every code/test cell has a file reference or `none`.
- **AC-3** The source-spec coverage index contains all 20 steps (1.1–1.4, 2.1–2.4, 3.1–3.4, 4.1–4.3, 5.1–5.3, 6.1–6.2), and each maps to at least one `PR-*` row.
- **AC-4** `docs/baseline.md` contains the last-verified header, environment/commands, behavior by lifecycle stage, limitations with file references, and an explicit not-verified list.
- **AC-5** `README.md` links both documents with relative links that resolve from the repository root.
- **AC-6** `spec/roadmap.md` contains a status legend and an R0.1 in-progress note; `git diff` shows no checkbox state change.
- **AC-7** `uv run python -m unittest discover -s tests` still reports 26 passing tests, and `git diff` contains no changes under `src/`, `tests/`, `frontend/`, `requirements.txt`, or `frontend/requirements.txt`.
- **AC-8** A secret scan of the changed Markdown finds no credential values or connection strings.

## Open questions

None. All decisions above were confirmed before writing. New contradictions discovered while implementing are recorded under FR-7 rather than deferred.

## Traceability

- Roadmap item: `R0.1 — Baseline and traceability`, Phase 0, `spec/roadmap.md`.
- Constitution: `spec/mission.md` (mission, principles, product requirements, definition of done), `spec/tech-stack.md` (observed stack, interfaces, constraints).
- Source spec: Obsidian `Text-To-SQL/Spec.md` (Phases 1–6).
- Repository guidance: `AGENT.md`, `README.md`, Obsidian `Text-To-SQL/Project Structure.md`.
- Durable outputs to be created by implementation: `docs/traceability.md`, `docs/baseline.md`; edits to `README.md` and `spec/roadmap.md`.
