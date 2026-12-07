# Baseline — Text-to-SQL

| Field | Value |
|---|---|
| Purpose | Record what the system verifiably does today, what is known to be missing, and what R0.1 did not verify. |
| Last verified code commit | `a096bd1` (`a096bd10fb72099230a984472b7026e3df2fe632`) |
| Repository HEAD at verification | `5ab3e2c` (adds `feature-spec/` only; no product code change) |
| Last verified date | 2026-12-07 |
| Branch | `feature/r0-1-baseline-and-traceability` |
| Scope | Static code inspection plus the existing unit suite. No live PostgreSQL, LLM, API, or UI exercise. |

The R0.1 documentation changes are uncommitted working-tree changes relative to `5ab3e2c`; product code matches `a096bd1`. Re-run the checks before refreshing the commit.

Companion document: [`traceability.md`](traceability.md) maps each product requirement to code, tests, acceptance checks, and gaps.

## Verified environment and commands

Environment observed on the verification host:

- Python 3.13.14 in the project virtual environment, managed with `uv` 0.12.23.
- Backend dependencies: `requirements.txt` (SQLAlchemy, psycopg, OpenAI, python-dotenv, LangGraph, langchain-openai, sqlparse, pandas, requests).
- Frontend dependencies: `frontend/requirements.txt` (Streamlit and supporting packages).
- Configuration is read from environment variables `DATABASE_URL` and `OPENAI_API_KEY`; values are intentionally not recorded here.
- The schema snapshot `schema_context.json` describes dialect `postgresql` and schema `retail` with 19 tables and 3 views.

Command run from the repository root:

```bash
uv run python -m unittest discover -s tests
```

Observed result on 2026-12-07 at commit `a096bd1`:

```text
..........................
----------------------------------------------------------------------
Ran 26 tests in 0.045s

OK
```

The suite covers embedding/index behavior, enrichment and redaction, confidence scoring and SQL-text agreement, and schema introspection.

## Current behavior by lifecycle stage

### Schema introspection

- `schema_introspector.py` (`extract_schema`, `_reflect_table`, `_sample_categorical_values`) uses SQLAlchemy's Inspector to emit table and view metadata: columns and types, nullability, primary and foreign keys, unique constraints, view definitions, and bounded categorical sample values.
- `schema_context.json` is a checked-in snapshot consumed at runtime; it is regenerated with the CLI in `schema_introspector.py` (`main`, `_build_parser`).

### Retrieval and prompt construction

- `src/query.py` (`build_user_prompt`) calls `InMemorySchemaIndex.search` with a hardcoded similarity threshold of `0.35`, enriches the matches, and formats `USER_PROMPT`.
- `src/embedding/schema_index.py` (`InMemorySchemaIndex`, `_object_document`, `DEFAULT_SIMILARITY_THRESHOLD`) embeds table and view documents once and ranks them by cosine similarity.
- `src/embedding/providers.py` provides `OpenAIEmbedder` (`text-embedding-3-small`) and the deterministic keyword-based `FakeEmbedder`.
- `src/agent/prompts.py` (`USER_PROMPT`) asks for SQL and requests a structured clarification when the question is ambiguous; `few_shot_examples` is a string parameter that defaults to `"No examples configured"`.

### Enrichment and redaction

- `src/enrichment.py` (`enrich_context`, `_sample_rows`) fetches at most `MAX_SAMPLE_ROWS = 5` live rows per retrieved table or view, ordered by primary key when one exists.
- `SENSITIVE_COLUMN_NAME` redacts personal and free-text columns and `REDACTED_VALUE` replaces their values before the rows enter the prompt.
- `_json_safe` converts database values into JSON-safe representations.

### Generation and clarification

- `src/agent/sql_agent.py` builds the LangGraph agent and compiles it with `InMemorySaver`; graph wiring is separated from node functions per `AGENT.md`.
- `src/agent/sql_agent_fns.py` (`classify_complexity`, `generate_sql`, `generate_sql_candidate_direct`, `generate_sql_candidate_decomposed`, `select_sql_candidate`, `ask_question`, `route_after_llm`) implements complexity routing, one generation call for simple questions, two strategy calls for complex questions, and an interrupt-based clarification loop.
- `src/agent/types.py` (`SQLResult`, `QueryComplexity`, `SQLAgentState`) defines the structured model output: SQL, explanation, self-reported confidence, `tables_and_columns`, and an optional clarification question.

### Safety validation

- `src/safety.py` provides `is_valid_sql`, `contains_blocked_ddl`, `contains_blocked_dml`, `subquery_depth_within_limit`, `exceeds_estimated_scan_rows`, and `add_row_limit`.
- `src/query.py` (`_finish_query`) runs syntax, DDL, DML, depth `3`, and EXPLAIN scan `100_000` checks before execution. Failures raise `ValueError`.
- `add_row_limit` implements a `LIMIT 1000` helper but is not called by the validated execution path.

### Execution

- `src/execution.py` (`execute_readonly_sql`) accepts exactly one `SELECT`, opens a transaction, sets `READ ONLY`, captures an `EXPLAIN (FORMAT JSON)` plan, streams the query, reads `fetchmany(row_limit)` with a default `row_limit` of `1000`, and rolls back in `finally`.
- It returns `SQLExecutionResult` (`src/types.py`) with `sql`, `dataframe`, `raw_results`, `execution_time_seconds`, `rows_returned`, `row_limit`, and `explain_plan`.
- The same function logs the full SQL, dataframe records, raw rows, and EXPLAIN plan at INFO level.

### Signals and confidence

- `src/agent/backcheck_agent.py` (`backcheck_sql`) asks the LLM what question the SQL answers.
- `src/query.py` (`_finish_query`) compares that question with the original `user_query` using `text_cosine_similarity` and `FakeEmbedder`; the rejection threshold check is commented out.
- `src/agent/sanity_checker_agent.py` (`sanity_checker`, `score_violations`) runs four LLM sanity categories and converts violations into a pass rate.
- `src/query.py` (`_average_scores`) averages backcheck similarity, sanity score, and optional SQL-text agreement. The model's self-reported confidence, explanation, and `tables_and_columns` are not included in the response.

### API and history

- `src/main.py` exposes `POST /v1/query`, `POST /v1/query/{conversation_id}/answer`, `GET /v1/schema`, and `GET /v1/history`.
- `history` is a process-global in-memory list; `record_result` appends completed results. There is no authentication, session scoping, pagination, or persistence.
- `ConversationNotFoundError` becomes HTTP 404 for an answer without a pending clarification; generation and safety failures propagate as server errors.

### Frontend

- `frontend/app.py` posts questions to the API, renders a clarification input when needed, and shows `st.dataframe` results, `st.code` SQL, scalar confidence, sanity violations, and a history panel.
- API URL defaults to `http://127.0.0.1:8000` and can be overridden with `TEXT2SQL_API_URL`.

### Run workflow

- `run.sh` starts the FastAPI service with `uv`, waits for `http://127.0.0.1:8000/`, then starts Streamlit. It is a local development workflow, not a container deployment.
- `README.md` documents database loading, schema extraction, dependency installation, the unit-test command, retrieval usage, and the local run path.

## Known limitations

Each limitation cites code and the roadmap item that owns the fix.

| Limitation | Evidence | Roadmap owner |
|---|---|---|
| Production retrieval and backcheck use the keyword `FakeEmbedder`; no real semantic provider is wired into the query path. | `src/query.py` (`query_handler`, `_finish_query`) constructs `FakeEmbedder`; `src/embedding/providers.py` defines it as keyword-based. | R2.1 |
| The low-alignment rejection threshold is commented out, so similarity is averaged into confidence even when alignment is poor. | `src/query.py` (`_finish_query`, commented `if similarity < 0.7`). | R2.2, R2.4 |
| Model self-reported confidence, explanation, and `tables_and_columns` are dropped by the API; no schema-coverage validation exists. | `src/agent/types.py` (`SQLResult`), `src/query.py` (`QueryResult`), `src/main.py` (`record_result`). | R2.4, R5.5 |
| Clarification answers are appended to messages, but `_finish_query` uses the original `user_query` and keeps a follow-up TODO; backcheck ignores the clarified intent. | `src/query.py` (`_finish_query` TODO and `user_query` use), `src/agent/sql_agent_fns.py` (`ask_question`). | R2.3 |
| `add_row_limit` is unused; the result cap is enforced only by `fetchmany`, and no truncation indicator is returned. | `src/safety.py` (`add_row_limit`), `src/execution.py` (`fetchmany`), `src/query.py` (`QueryResult`). | R1.1, R1.5 |
| Guardrail thresholds are hardcoded: similarity `0.35`, subquery depth `3`, scan `100_000`, row limit `1000`. | `src/query.py` (`build_user_prompt`, `_finish_query`), `src/embedding/schema_index.py` (`DEFAULT_SIMILARITY_THRESHOLD`), `src/safety.py` defaults, `src/execution.py` default. | R0.3, R1.1 |
| No SELECT-only database role or setup documentation exists; only the read-only transaction constrains execution. | `src/execution.py` (`SET TRANSACTION READ ONLY`), `sample_ecommerce.sql` (no role/grant setup), `README.md` (no role setup). | R1.2 |
| Guardrail failures raise `ValueError` and surface as HTTP 500 with no reason code, correlation ID, or audit event. | `src/query.py` (`_finish_query`, `raise ValueError`), `src/main.py` (no exception mapping for these failures). | R0.3, R1.4 |
| No safety, execution, API, integration, or end-to-end tests exist; the 26 unit tests do not exercise those paths. | `tests/` contains `test_embedding.py`, `test_enrichment.py`, `test_query_confidence.py`, `test_schema_introspector.py`. | R0.2, R4.4 |
| History is process-global and in-memory with no session scoping, retention, pagination, or authorization; restart loses it. Conversation checkpoints use `InMemorySaver`. | `src/main.py` (global `history`), `src/agent/sql_agent.py` (`InMemorySaver`). | R3.1 |
| Full raw rows and a dataframe are logged at INFO level. | `src/execution.py` (`audit_record`, `logger.info("SQL execution audit: ...")`). | R1.6 |
| Complex candidate generation is sequential; selection always takes the direct candidate; agreement compares SQL text only and ignores the second result. | `src/agent/sql_agent.py` (direct edge), `src/agent/sql_agent_fns.py` (`select_sql_candidate`, `_sql_matches`). | R2.5 |
| Few-shot examples default to `"No examples configured"`; there is no versioned example catalog. | `src/query.py` (`build_user_prompt` default), `src/agent/prompts.py` (`USER_PROMPT`). | R3.5 |
| No feedback, golden dataset, evaluation runner, containers, CI, or operations documentation exists. | No matching files in the repository; `run.sh` is a local script only. | R3.2–R4.5, R5.7–R5.8 |
| `.env.example` is absent even though `run.sh` and the README rely on environment-based configuration. | Repository root listing; `.gitignore` allows `!.env.example` but no such file exists. | R5.8 |

## Not verified in R0.1

The following were deliberately not exercised and must not be described as working on the basis of this baseline:

- Live PostgreSQL connection, schema seed, and query execution.
- Live LLM calls for classification, generation, backcheck, or sanity checking.
- API round trips, including clarification resume and error responses.
- Streamlit rendering, interaction, or accessibility.
- Docker/Compose startup (no container assets exist).
- Any accuracy, hallucination-detection, safety, performance, or security claim.

The unit suite uses fakes and mocks for external services; passing unit tests do not establish end-to-end behavior.

## Update procedure

1. Re-run `uv run python -m unittest discover -s tests` and any checks added by later features.
2. Static-inspect changed code paths and update the affected lifecycle stage.
3. Amend or remove a limitation only when a check demonstrates it is closed; do not delete history silently. Move closed items to a short "recently closed" note if useful.
4. Refresh the last-verified commit and date here and in [`traceability.md`](traceability.md).
5. Never copy `.env` values, credentials, connection strings, or sensitive row data into this document; mention variable names only.
