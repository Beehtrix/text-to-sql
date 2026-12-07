# R0.1 — Implementation Plan

Feature: Baseline and traceability
Branch: `feature/r0-1-baseline-and-traceability`
Base commit: `a096bd10fb72099230a984472b7026e3df2fe632`

## Approach summary

This is a documentation-only feature. It records the current system in two durable documents, exposes them from the README, and synchronizes the roadmap with an honest status legend. It deliberately does not fix the gaps it finds; each gap stays assigned to the roadmap item that owns it.

Key architectural choices:

- **Durable location:** `docs/` at the repository root, not `spec/` and not `feature-spec/`. The roadmap is the authority for sequencing; the matrix is the authority for current evidence.
- **Row keys:** mission product requirements (`PR-1`…`PR-11`), because they are the constitution's product-level contract. A source-spec coverage index maps all 20 source-spec steps to those rows.
- **Four-state status:** `Implemented`, `Partial`, `Missing`, `Unverified`, each backed by a code path, test reference, or explicit evidence note.
- **Evidence over prose:** every non-`Missing` claim cites a file and symbol; every test claim cites a test module and test method or an explicit `none`.
- **Living documents:** a header records the last verified commit and date; future features update affected rows and refresh the header.

No runtime, API, schema, dependency, or UI change is planned.

## Prerequisites and dependencies

- Branch exists from `a096bd1`; worktree is clean at branch creation.
- The unit suite command in `README.md` is available: `uv run python -m unittest discover -s tests`.
- The authoritative source spec is accessible as Obsidian `Text-To-SQL/Spec.md`.
- R0.2 (automated smoke test) is **not** a prerequisite. R0.1 uses the existing unit suite and static inspection; it must not absorb R0.2.
- R0.3 (configuration centralization) is **not** a prerequisite. R0.1 records hardcoded thresholds as limitations without changing them.
- No live PostgreSQL or LLM credentials are required. Do not add secret-dependent checks.

## Work plan

### 1. Create `docs/traceability.md`

Files: `docs/traceability.md` (new).

Content:

1. **Header block:** title, purpose, last verified commit (`a096bd1` plus the commit at implementation time), last verified date, owner/update rule, and links to `spec/mission.md`, `spec/roadmap.md`, `spec/tech-stack.md`, and `docs/baseline.md`.
2. **Status model:** define `Implemented`, `Partial`, `Missing`, `Unverified` with one-sentence inclusion/exclusion rules. State that `Partial` requires both a working part and a named missing part, and `Unverified` requires a named check that has not been run.
3. **Matrix column contract:** requirement summary, status, code paths, tests, acceptance check, observed gaps/limitations, source-spec step(s), owning roadmap item(s).
4. **Requirement matrix:** exactly 11 rows, `PR-1`…`PR-11`, using the findings in `feature-spec/spec.md` under "Baseline findings". Do not upgrade a status without new evidence. Preserve these statuses:
   - `PR-1` Partial; `PR-2` Partial; `PR-3` Partial; `PR-4` Partial; `PR-5` Partial; `PR-6` Partial; `PR-7` Partial; `PR-8` Partial; `PR-9` Missing; `PR-10` Missing; `PR-11` Missing.
5. **Source-spec coverage index:** 20 rows covering 1.1–1.4, 2.1–2.4, 3.1–3.4, 4.1–4.3, 5.1–5.3, 6.1–6.2, each mapped to one or more `PR-*` rows.
6. **Contradictions and documentation drift:** record at least the following, with sources and observed behavior:
   - `AGENT.md` and the Obsidian project-structure note describe parallel candidate generation, but `src/agent/sql_agent.py` chains `generate_sql_candidate_direct` → `generate_sql_candidate_decomposed` sequentially.
   - `README.md` refers to `src/embedding.py`, but the implementation is the package `src/embedding/`.
   - `spec/mission.md` references `Text-To-SQL/Spec.md`; a duplicate exists under `08 - Text-to-SQL Interface with Guardrails and Hallucination Detection/`. Treat the mission-referenced note as authoritative.
   - The README says `src/main.py` uses `FakeEmbedder`; `src/query.py` also uses it for retrieval and backchecking, not only local wiring.
7. **Acceptance-check conventions:** commands use repository conventions (`uv run ...`), manual checks name the page/endpoint and expected observation, and checks that depend on later roadmap work are labeled `blocked by R-x.y`. Do not invent a test harness.
8. **Update procedure:** when a feature lands, update affected rows, add/refresh test references, refresh the header commit/date, and link the feature spec if one exists.

Verification:

- Count `PR-*` rows = 11.
- Count distinct source steps = 20.
- Spot-check every cited symbol still exists with `rg`/`git grep`.
- Confirm every `Partial`/`Missing` row names an owning roadmap item.

### 2. Create `docs/baseline.md`

Files: `docs/baseline.md` (new).

Content:

1. **Header block:** last verified commit/date, environment, and scope (static inspection + unit suite; no live DB/LLM/UI).
2. **Verified environment and commands:** Python 3.13 virtual environment managed by `uv`; dependency files `requirements.txt` and `frontend/requirements.txt`; command `uv run python -m unittest discover -s tests`; observed result `Ran 26 tests ... OK`. Record the date and commit. Do not record the database URL or API keys.
3. **Current behavior by lifecycle stage**, each with file/symbol references:
   - Schema introspection: `schema_introspector.py`, `schema_context.json`.
   - Retrieval and prompt construction: `src/query.py` (`build_user_prompt`), `src/embedding/schema_index.py`, `src/embedding/providers.py`, `src/agent/prompts.py`.
   - Enrichment and redaction: `src/enrichment.py` (five-row bound, `SENSITIVE_COLUMN_NAME`).
   - Generation and clarification: `src/agent/sql_agent.py`, `src/agent/sql_agent_fns.py`, `src/agent/types.py`.
   - Safety validation: `src/safety.py`, `src/query.py` (`_finish_query`).
   - Execution: `src/execution.py` (read-only transaction, rollback, `fetchmany(row_limit)`).
   - Signals and confidence: `src/agent/backcheck_agent.py`, `src/agent/sanity_checker_agent.py`, `src/query.py` (`_average_scores`).
   - API and history: `src/main.py`.
   - Frontend: `frontend/app.py`.
   - Run workflow: `run.sh`, `README.md`.
4. **Known limitations**, grouped and each with a file reference and owning roadmap item. Include at minimum:
   - Production retrieval/backcheck use keyword `FakeEmbedder`; no real semantic provider is wired (R2.1).
   - Backcheck rejection threshold is commented out; alignment is averaged into confidence regardless (R2.2, R2.4).
   - Model self-reported confidence, explanation, and `tables_and_columns` are dropped by the API; no schema-coverage validation (R2.4, R5.5).
   - Clarification answers are not carried into the original intent used by `_finish_query`; the follow-up TODO remains (R2.3).
   - `add_row_limit` is unused; the cap is enforced only by `fetchmany`; no truncation indicator is returned (R1.1, R1.5).
   - Thresholds are hardcoded: similarity `0.35`, subquery depth `3`, scan `100_000`, row limit `1000` (R0.3, R1.1).
   - No SELECT-only database role or setup documentation; read-only transaction only (R1.2).
   - Guardrail failures raise `ValueError` (HTTP 500), with no reason code, correlation ID, or audit event (R0.3, R1.4).
   - No safety, execution, API, integration, or end-to-end tests; 26 unit tests cover embedding, enrichment, confidence scoring, and introspection only (R0.2).
   - History is process-global and in-memory; no session scoping, retention, pagination, or authorization; restart loses data (R3.1).
   - Full raw rows and dataframe are logged at INFO in `src/execution.py` (R1.6).
   - Complex candidate generation is sequential; selection silently takes the first candidate; agreement is SQL-text only (R2.5).
   - Few-shot examples default to `"No examples configured"` (R3.5).
   - No feedback, golden dataset, eval runner, containers, CI, or operations docs (R3.2–R4.5, R5.7–R5.8).
   - Missing `.env.example` despite `.env`-based configuration (R5.8).
5. **Not verified in R0.1:** live PostgreSQL connection/seed, live LLM calls, API round trips, Streamlit UI, Docker (none exists), and any accuracy/security claim. State this explicitly.
6. **Update procedure:** re-run the documented checks, refresh the header, and amend limitations that have been closed rather than deleting history silently.

Verification:

- Every limitation has a file reference or an explicit "no implementation" statement.
- No secret values. Search the file for `postgresql://`, `OPENCODE_API_KEY=`, `sk-`, and similar.
- The environment section matches observed command output.

### 3. Link the documents from `README.md`

Files: `README.md`.

Change: add a short section, for example "Project baseline and traceability", near the test instructions, with relative links to `docs/traceability.md` and `docs/baseline.md`. State that the matrix maps product requirements to code, tests, acceptance checks, and gaps, and that the baseline records known limitations.

Verification: relative links resolve from the repository root; no existing README content is deleted.

### 4. Synchronize `spec/roadmap.md`

Files: `spec/roadmap.md`.

Changes:

1. Add a **Status notation** legend after the introductory paragraph (before Phase 0):
   - Unchecked `[ ]` means not complete and verified.
   - Checked `[x]` means complete and verified with evidence.
   - "Current status and known limitations" link to `docs/baseline.md`.
   - "Requirement traceability" link to `docs/traceability.md`.
   - Explicit note: a feature may be partially implemented while its checkbox remains unchecked.
2. Add an **R0.1 in-progress note** directly under the R0.1 item, as an indented blockquote or sub-bullet, for example: `> In progress on feature/r0-1-baseline-and-traceability. Planning: feature-spec/spec.md, plan.md, val.md. Durable docs: docs/traceability.md, docs/baseline.md. Checkbox remains unchecked until verified.`
3. Do **not** change any checkbox from `[ ]` to `[x]`. Do not reword or reorder other roadmap items.

Verification: `git diff -- spec/roadmap.md` shows only the legend, the R0.1 note, and links; `git diff` shows no added `- [x]` line.

### 5. Review and consistency pass

Files: all changed Markdown.

Checks:

- `PR-*` IDs are unique and sequential; counts match AC-1 and AC-3.
- Source-step identifiers match the source spec exactly (1.1–1.4, 2.1–2.4, 3.1–3.4, 4.1–4.3, 5.1–5.3, 6.1–6.2).
- Statuses, owning roadmap IDs, and file references agree across `spec.md`, `docs/traceability.md`, and `docs/baseline.md`.
- No claim says a feature is complete, secure, accurate, or production-ready without evidence.
- Run `git diff --check` for whitespace errors.
- Run the unit suite once more.

## Required configuration, migration, data, API, and UI changes

- Configuration: none.
- Migration: none.
- Data: none.
- API: none.
- UI: none.
- Dependencies: none.

## Risks and mitigations

| Risk | Mitigation |
|---|---|
| Documents go stale after later features | Last-verified header, update procedure, and explicit owners per row. |
| Status claims become opinion | Require code/test evidence per status; `Partial` must name both working and missing pieces. |
| Baseline accidentally absorbs R0.2/R0.3 work | Explicit out-of-scope list; documented checks only; no test harness or config change. |
| Roadmap is perceived as falsely complete | Legend states partial work stays unchecked; R0.1 note says in progress; no checkbox edits. |
| Secret leakage into docs | NFR-2 and the secret-scan validation; never copy `.env`; mention variable names only. |
| Wrong source spec / duplicate note | A-2 fixes the authoritative path and requires recording differences. |
| Matrix becomes unusably long | One row per product requirement; detail lives in the gap column and the coverage index. |

## Rollback and safe-disable strategy

R0.1 is documentation-only. Rollback is `git revert` of the documentation commit(s); no runtime state, schema, or deployment is affected. If the roadmap edit is disputed, revert only `spec/roadmap.md` while keeping the docs. If a status is challenged, change the row status and evidence rather than deleting the row.

## Documentation updates and durable artefacts

Durable artefacts created by implementation:

- `docs/traceability.md` — requirement matrix, source coverage index, contradictions, update procedure.
- `docs/baseline.md` — verified environment, behavior, limitations, not-verified list, update procedure.

Edited durable artefacts:

- `README.md` — links to both documents.
- `spec/roadmap.md` — status legend and R0.1 in-progress note.

`feature-spec/spec.md`, `feature-spec/plan.md`, and `feature-spec/val.md` remain temporary planning material and must not be linked as the durable contract.

## Completion criteria

R0.1 is complete only when:

1. AC-1 through AC-8 in `feature-spec/spec.md` are satisfied.
2. All 11 product requirements and all 20 source-spec steps are traceable.
3. The baseline is honest about unverified behavior and every known limitation has an owning roadmap item.
4. The README links resolve and the roadmap legend/note are present with no checkbox changes.
5. The unit suite still passes and no product code, tests, dependencies, schema, or UI changed.
6. A reviewer can answer "what does this requirement do today, where is it, how is it tested, what is missing, and who owns the gap?" from the two documents alone.
