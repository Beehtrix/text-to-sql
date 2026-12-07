# Brownfield Tech Stack — Text-to-SQL

This document describes the observed stack and the constraints for extending it. It is not a mandate to replace working components. Confirm versions against the repository dependency files before changing or documenting exact versions.

## Current stack (observed)

| Area | Current choice | Brownfield notes |
|---|---|---|
| Language/runtime | Python (project uses modern syntax; source spec targets Python 3.11+) | Keep supported Python version consistent across runtime, dependencies, and CI. |
| API | FastAPI | Existing endpoints live in `src/main.py`; preserve response compatibility or version changes. |
| UI | Streamlit | `frontend/app.py` provides a basic query, clarification, result, confidence, and history interface. |
| Database | PostgreSQL | Sample e-commerce schema and deterministic seed SQL are in `sample_ecommerce.sql`; use PostgreSQL in integration/eval tests. |
| Database access | SQLAlchemy | Used by schema introspection, enrichment, and execution. |
| SQL safety | `sqlparse` plus custom checks | Treat parsing checks as one control, not a security boundary; verify behavior against PostgreSQL and database permissions. |
| Agent orchestration | LangGraph | SQL generation and clarification flow under `src/agent/`; maintain visible graph nodes and separate `<agent>_fns.py` from graph builder per `AGENT.md`. |
| LLM integration | LangChain-compatible structured output; configured by `src/agent/llm.py` | Keep provider/model configurable. Never assume one provider-specific structured-output behavior without tests. |
| Schema retrieval | In-memory embedding index with provider protocol and `FakeEmbedder` | Fake is for local/test wiring only; production retrieval/backcheck must use a real configured provider. |
| Validation | Backcheck LLM, sanity-check LLM, confidence aggregation | Signals are currently incomplete/un-calibrated; roadmap defines completion and disclosure. |
| Tests | Python `unittest` | Current observed suite: `uv run python -m unittest discover -s tests` (26 tests passed at review time). Add integration/evaluation coverage. |
| Packaging/run | `requirements.txt`, `frontend/requirements.txt`, `run.sh` | Normalize reproducible install/run workflows as needed; document tested commands. |

## Target stack direction

- Keep Python, FastAPI, PostgreSQL, SQLAlchemy, LangGraph, and Streamlit for the current roadmap unless a concrete requirement demonstrates they cannot meet it.
- Use PostgreSQL as the authoritative execution and test database; seed it with deterministic fixture data. Use least-privilege runtime credentials separate from owner/migration credentials.
- Keep embedding and LLM providers behind existing/adapted interfaces; select them via configuration and test fallback/error behavior. Do not commit credentials.
- Add durable storage for session history and feedback. Prefer PostgreSQL through SQLAlchemy to avoid introducing an unnecessary second database; define schema, migrations/initialization, retention, and access controls before implementation.
- Keep the golden evaluation dataset versioned and reviewable. Store expected SQL/results or semantic assertions with provenance; do not store secrets or sensitive production data in fixtures.
- Add Docker and Docker Compose for local reproducibility after startup/configuration contracts are established. Keep production secrets external to images and compose defaults.
- Add CI automation for unit tests, database-backed integration tests, guardrail tests, and deterministic evaluations. If live LLM calls are used, make the distinction from deterministic CI explicit and pin/configure model versions where possible.

## Interfaces and data contracts

- API contracts are defined by typed Pydantic request/response models. Return structured result, clarification, and error shapes; include confidence components, warnings, and execution metadata once their semantics are settled.
- Store feedback/history with conversation/request IDs and model, prompt, schema, and evaluation versions where relevant. Apply data minimization and retention rules.
- SQL values and schema-derived user data must be handled as untrusted input. Never interpolate user-controlled values into administrative SQL; parameterize values where query construction permits and validate generated SQL before execution.
- EXPLAIN should be performed without `ANALYZE` for pre-execution planning. Query timeout/resource controls should complement estimated scan limits.

## Security, privacy, and operations constraints

1. Runtime DB user is SELECT-only and scoped to the intended schema; no owner credentials in app runtime.
2. Use read-only transactions with rollback, one permitted statement, row/result limits, timeouts, and configurable scan budgets.
3. Keep secrets in environment/secret-management mechanisms; provide only placeholder examples.
4. Audit safety outcomes with correlation IDs and reason codes; avoid unrestricted raw-result logging.
5. Bound/redact schema samples and row enrichment; review personal/free-text fields and feedback content.
6. Define history/feedback authorization, retention, deletion, and access boundaries before deployment beyond a single-user local demo.
7. Health checks and logs must not reveal credentials, prompts containing sensitive data, or raw result sets.

## Compatibility policy

- Inspect `requirements.txt`, `frontend/requirements.txt`, and runtime behavior before upgrading dependencies.
- Make migrations and API changes additive where feasible. Document breaking changes and update tests, README, and this document together.
- Keep the existing public compiled-agent import path while refactoring LangGraph internals.
- Do not claim production readiness, security guarantees, or accuracy percentages without passing the relevant roadmap acceptance tests and publishing the evaluation methodology.
