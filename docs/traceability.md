# Requirement Traceability — Text-to-SQL

| Field | Value |
|---|---|
| Purpose | Map each product requirement to code, tests, acceptance evidence, gaps, and the roadmap item that owns the gap. |
| Last verified code commit | `a096bd1` (`a096bd10fb72099230a984472b7026e3df2fe632`) |
| Repository HEAD at verification | `5ab3e2c` (adds `feature-spec/` only; no product code change) |
| Last verified date | 2026-12-07 |
| Branch | `feature/r0-1-baseline-and-traceability` |
| Update owner | Whoever changes behavior covered by a row; update the row and refresh this header. |

The R0.1 documentation changes are uncommitted working-tree changes relative to `5ab3e2c`; product code matches `a096bd1`. Re-verify the cited behavior before refreshing the commit.

Related documents:

- Constitution: [`../spec/mission.md`](../spec/mission.md), [`../spec/roadmap.md`](../spec/roadmap.md), [`../spec/tech-stack.md`](../spec/tech-stack.md)
- Baseline: [`baseline.md`](baseline.md)
- Source specification: Obsidian `Text-To-SQL/Spec.md` (authoritative; see [Contradictions](#contradictions-and-documentation-drift))

## Status model

- **Implemented** — The requirement's described behavior exists, is wired into the main runtime path, and has evidence that exercises it. Do not use this status for behavior that exists only as an unwired helper.
- **Partial** — A working part exists and is reachable, but a named part is missing, unwired, or unverified. The row must name both the working and the missing pieces.
- **Missing** — No implementation, or only a stub that cannot satisfy the requirement. Code and test cells say `none`.
- **Unverified** — Code exists, but no check has been run that demonstrates the claimed behavior. The row must name the check that was not run.

A `Partial` or `Missing` acceptance check names the roadmap item that will make the check pass; it does not claim the check passes today.

## Matrix column contract

Each row records: requirement summary, status, code paths with symbols (or `none`), test references (or `none`), acceptance check, observed gaps and limitations, source-spec step(s), and owning roadmap item(s).

## Requirement matrix

| ID | Requirement | Status | Code | Tests | Acceptance check | Observed gaps and limitations | Source steps | Roadmap owner |
|---|---|---|---|---|---|---|---|---|
| PR-1 | Build prompts from relevant schema, relationships, descriptions, bounded safe examples, and a maintained schema-specific few-shot set. | Partial | `src/query.py` (`build_user_prompt`), `src/embedding/schema_index.py` (`InMemorySchemaIndex`, `search`), `src/embedding/providers.py` (`FakeEmbedder`, `OpenAIEmbedder`), `src/enrichment.py` (`enrich_context`, `MAX_SAMPLE_ROWS`, `SENSITIVE_COLUMN_NAME`), `src/agent/prompts.py` (`USER_PROMPT`) | `tests/test_embedding.py` (`InMemorySchemaIndexTests`), `tests/test_enrichment.py` (`EnrichmentTests`); no prompt or few-shot test | `uv run python -m unittest tests.test_embedding tests.test_enrichment` passes. Manual: inspect the `USER_PROMPT` assembled by `build_user_prompt` and confirm retrieved objects include relationships, descriptions, and at most five sample rows. Few-shot acceptance is blocked by R3.5. | Working: retrieval by cosine similarity, foreign-key/column/view metadata, bounded enrichment (maximum five rows), and default redaction. Missing: the production query path builds the index with `FakeEmbedder` (R2.1), and `few_shot_examples` defaults to `"No examples configured"` with no catalog (R3.5). | 1.1, 1.2, 1.3 | R3.5, R2.1 |
| PR-2 | Ask for clarification when business terms or the request are ambiguous, and carry answers into generation and backchecking. | Partial | `src/agent/sql_agent_fns.py` (`ask_question`, `route_after_llm`), `src/agent/sql_agent.py`, `src/query.py` (`answer_handler`, TODO in `_finish_query`) | `tests/test_query_confidence.py` (`test_sql_agent_graph_compiles_and_exposes_expected_nodes`) | `uv run python -m unittest tests.test_query_confidence.QueryConfidenceTests.test_sql_agent_graph_compiles_and_exposes_expected_nodes` passes. Multi-turn API/UI acceptance is blocked by R2.7. | Working: a LangGraph interrupt pauses generation, `answer_handler` resumes it, and the answer is appended to messages for regeneration. Missing: `_finish_query` still uses the original `user_query`, keeps a follow-up TODO, and backchecks without the clarified intent (R2.3); no multi-turn API/UI test (R2.7). | 1.4 | R2.3, R2.7 |
| PR-3 | Return structured SQL, explanation, confidence signals, and referenced tables/columns; validate reported schema coverage against the query where practical. | Partial | `src/agent/types.py` (`SQLResult`, `TableColumns`), `src/query.py` (`QueryResult`), `src/main.py` (`query`, `record_result`) | `tests/test_query_confidence.py` (`test_simple_queries_use_one_generation_and_no_agreement_score`, `test_complex_queries_use_two_strategies_and_record_agreement`) | `uv run python -m unittest tests.test_query_confidence` passes. API response inspection for explanation and table/column fields is blocked by R5.5. Schema-coverage acceptance is blocked by R2.4. | Working: `SQLResult` captures SQL, explanation, self-reported confidence, and `tables_and_columns`, and the API returns SQL and rows. Missing: `QueryResult` and the API drop explanation, self-confidence, and `tables_and_columns`; there is no schema-coverage validation (R2.4, R5.5). | 2.1, 3.4 | R2.4, R5.5 |
| PR-4 | Block DDL and all writes, restrict statement count and query shape, enforce configurable scan/resource budgets and a result cap, and log blocks with reason and correlation ID. | Partial | `src/safety.py` (`is_valid_sql`, `contains_blocked_ddl`, `contains_blocked_dml`, `subquery_depth_within_limit`, `exceeds_estimated_scan_rows`, `add_row_limit`), `src/query.py` (`_finish_query`) | none | Manual: with `src` on `PYTHONPATH`, `contains_blocked_ddl("DROP TABLE t")` and `contains_blocked_dml("DELETE FROM t")` return `True`, and `_finish_query` rejects invalid, over-depth, or over-scan SQL before execution. Automated guardrail coverage is blocked by R4.4; configurable thresholds are blocked by R0.3; audit events are blocked by R1.4. | Working: syntax check, DDL/DML blocking, depth limit, and EXPLAIN scan estimation run before execution. Missing: `add_row_limit` is unused (R1.1); thresholds are hardcoded (R0.3); failures raise `ValueError` with no reason code, correlation ID, or audit event (R1.4); no tests (R4.4). | 2.1, 2.2 | R1.1, R1.3, R1.4, R0.3 |
| PR-5 | Execute only with read-only transaction semantics and a SELECT-only database role; capture duration, returned rows, cap/truncation status, and EXPLAIN metadata. | Partial | `src/execution.py` (`execute_readonly_sql`), `src/query.py` (`_finish_query`), `sample_ecommerce.sql` (no role setup) | none | Manual: inspect the `SQLExecutionResult` returned by `execute_readonly_sql` for duration, rows, row limit, and EXPLAIN; database-role denial acceptance is blocked by R1.2; API metadata exposure is blocked by R1.5. | Working: a read-only transaction is set, the transaction is rolled back in `finally`, `fetchmany(row_limit)` caps rows, and duration, rows, row limit, and EXPLAIN are captured. Missing: no SELECT-only role is provisioned or documented (R1.2); the API response does not expose duration, cap, truncation, or EXPLAIN (R1.5); no tests. | 2.3, 2.4 | R1.2, R1.5 |
| PR-6 | Backcheck SQL against the clarified intent; sanity-check results; compare independent approaches on complex queries; expose each signal and its limitations. | Partial | `src/agent/backcheck_agent.py` (`backcheck_sql`), `src/agent/sanity_checker_agent.py` (`sanity_checker`, `score_violations`), `src/agent/sql_agent_fns.py` (`_sql_matches`, `select_sql_candidate`), `src/query.py` (`_finish_query`, `_average_scores`) | `tests/test_query_confidence.py` (`test_no_violations_gives_full_sanity_score`, `test_each_unique_violation_reduces_sanity_score`, `test_sql_match_ignores_formatting_and_keyword_case`, `test_complex_queries_use_two_strategies_and_record_agreement`) | `uv run python -m unittest tests.test_query_confidence` passes. Detection-performance acceptance is blocked by R4.3; clarified-intent backcheck is blocked by R2.3. | Working: sanity checks, SQL-text agreement for complex queries, and a confidence average. Missing: backcheck similarity uses `FakeEmbedder` (R2.1); the low-alignment rejection threshold is commented out (R2.2); the second candidate is generated and ignored because selection always takes the direct candidate; results are not compared (R2.5); sanity behavior lacks representative evals (R2.6). | 3.1, 3.2, 3.3, 3.4 | R2.1, R2.2, R2.4, R2.5, R2.6 |
| PR-7 | Offer query, schema, and session history APIs; preserve conversation and history semantics across the documented deployment lifecycle. | Partial | `src/main.py` (`query`, `answer`, `schema`, `history_fn`, global `history`), `src/agent/sql_agent.py` (`InMemorySaver`) | none | Manual: call `POST /v1/query`, `POST /v1/query/{conversation_id}/answer`, `GET /v1/schema`, and `GET /v1/history` with the API running. Session-scoped history and restart behavior acceptance are blocked by R3.1; contract tests are blocked by R5.5. | Working: the four endpoints exist, history records completed results, and conversation checkpoints resume clarification. Missing: history is a process-global in-memory list with no session scoping, retention, pagination, or authorization (R3.1); `InMemorySaver` loses conversations on restart (R3.1); no tests (R5.5). | 4.1 | R3.1, R5.5 |
| PR-8 | Provide a usable UI for natural-language input, clarifications, syntax-highlighted/editable SQL, sortable results, confidence breakdown, warnings, and history. | Partial | `frontend/app.py` | none | Manual: start Streamlit against the API and confirm question input, clarification answer, sortable table, highlighted SQL, confidence, and history render. Editable SQL, breakdown, warnings, and loading/empty-state acceptance is blocked by R5.1–R5.4. | Working: question input, clarification answer, `st.dataframe` sorting, `st.code` highlighting, scalar confidence, sanity violations, and history. Missing: SQL editing (R5.1); confidence breakdown and warnings (R5.3); truncation/empty/loading states and session-aware history (R5.2, R5.4); no UI tests. | 4.2 | R5.1, R5.2, R5.3, R5.4 |
| PR-9 | Collect correctness feedback, persist it with query/version metadata, and provide governed workflows to convert feedback into evaluation cases and approved few-shot examples. | Missing | none | none | Acceptance is blocked by R3.2, R3.3, and R3.4. | No feedback API, UI, persistence, retention policy, or promotion workflow exists. | 4.3 | R3.2, R3.3, R3.4 |
| PR-10 | Maintain a versioned golden dataset of at least 50 verified cases and measure execution equivalence, exact-match diagnostics, detection performance, and safety outcomes. | Missing | none | none | Acceptance is blocked by R4.1 through R4.5. | No golden dataset, evaluator, metrics, report, or CI gate exists; demo and narrative evidence cannot be substantiated yet. | 5.1, 5.2, 6.1, 6.2 | R4.1, R4.2, R4.3, R4.4, R4.5 |
| PR-11 | Containerize the database, API, and frontend for reproducible local demonstration and document operations and portfolio evidence. | Missing | none; `run.sh` is local-only and starts the API and Streamlit without containers | none | Acceptance is blocked by R5.7 and R5.8; demo and evidence acceptance is blocked by R6.1 through R6.3. | No Dockerfile, Compose file, health checks, seed/migration flow, operations guide, or evidence-backed narrative exists. | 5.3, 6.1, 6.2 | R5.7, R5.8, R6.1, R6.2, R6.3 |

## Source-spec coverage index

All 20 numbered build steps in the authoritative Obsidian note `Text-To-SQL/Spec.md`.

| Source step | Requirement | Matrix row(s) |
|---|---|---|
| 1.1 | Auto-extract schema (tables, columns, keys, categorical samples) | PR-1 |
| 1.2 | Dynamic prompt with relevant schema, relationships, samples, descriptions, and 3–5 few-shot examples | PR-1 |
| 1.3 | Schema filtering by embedding similarity | PR-1 |
| 1.4 | Structured clarification instead of guessing | PR-2 |
| 2.1 | Structured SQL generation and syntax validation | PR-3, PR-4 |
| 2.2 | Guardrail middleware for DDL, writes, row limit, depth, scan budget, and blocked-query logging | PR-4 |
| 2.3 | Read-only transaction and SELECT-only database user | PR-5 |
| 2.4 | Execution layer with raw results, duration, rows, and EXPLAIN plan | PR-5 |
| 3.1 | SQL-to-question backcheck and low-confidence flagging | PR-6 |
| 3.2 | Result sanity checks | PR-6 |
| 3.3 | Multi-query validation and discrepancy reporting | PR-6 |
| 3.4 | Confidence score combining syntax, backcheck, sanity, agreement, and schema coverage | PR-3, PR-6 |
| 4.1 | Query, schema, and history API endpoints | PR-7 |
| 4.2 | Frontend with input, SQL, results, confidence breakdown, and history | PR-8 |
| 4.3 | Correctness feedback loop into evaluation cases and few-shot examples | PR-9 |
| 5.1 | Golden dataset of 50+ verified questions | PR-10 |
| 5.2 | Automated evals for exact match, execution match, hallucination detection, and guardrails | PR-10 |
| 5.3 | Docker Compose and documented operations | PR-11 |
| 6.1 | Sub-four-minute demo covering query, block, bad translation, and discrepancy | PR-11, PR-10 |
| 6.2 | Evidence-backed README narrative | PR-11, PR-10 |

## Contradictions and documentation drift

These are recorded as observed at the last verified commit; none was resolved silently.

| Conflicting sources | Observed behavior |
|---|---|
| `AGENT.md` ("Parallel candidate generation") and the Obsidian `Text-To-SQL/Project Structure.md` request lifecycle say complex questions use two concurrent generation strategies. | `src/agent/sql_agent.py` wires `generate_sql_candidate_direct` → `generate_sql_candidate_decomposed` with a direct edge, so the two candidates are generated sequentially. |
| `README.md` refers to `src/embedding.py`. | The implementation is the package `src/embedding/` (`schema_index.py`, `providers.py`, `similarity.py`, `formatting.py`, `types.py`). |
| `spec/mission.md` references `Text-To-SQL/Spec.md`, while a duplicate exists at `08 - Text-to-SQL Interface with Guardrails and Hallucination Detection/Spec.md`. | At verification time the duplicate's body matched the mission-referenced note. The mission-referenced `Text-To-SQL/Spec.md` remains authoritative; the duplicate is not a second contract. |
| `README.md` says `src/main.py` uses `FakeEmbedder` "for local wiring/testing", and `spec/tech-stack.md` says the fake is for local/test wiring only. | `src/query.py` also constructs the retrieval index with `FakeEmbedder` (`query_handler`) and uses it for backcheck similarity (`_finish_query`), so the fake affects the production query path, not only local wiring. |

## Acceptance-check conventions

- Commands run from the repository root and use `uv`, matching `README.md` and `feature-spec/val.md`.
- Manual checks name the endpoint or Streamlit element and the expected observation.
- A check that depends on later roadmap work is labeled `blocked by R-x.y`; it is not counted as passing today.
- No checker harness is introduced by R0.1; R0.2 owns the automated smoke test and R4.4 owns guardrail tests.

## Update procedure

When a feature lands:

1. Update every affected requirement row's status, code, tests, acceptance check, and gaps.
2. Add or refresh a test reference; do not leave a test cell blank.
3. Refresh the last-verified commit and date in this file and in [`baseline.md`](baseline.md).
4. Record new contradictions in the section above instead of resolving them by choosing one source silently.
5. Preserve prior claims only when they were re-verified; correct a row rather than deleting it.
6. Link the feature spec if one exists, but keep `feature-spec/` as temporary planning material.
