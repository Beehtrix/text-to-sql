# R0.1 — Validation Plan

Feature: Baseline and traceability
Branch: `feature/r0-1-baseline-and-traceability`
Base commit: `a096bd10fb72099230a984472b7026e3df2fe632`

## Validation strategy

R0.1 changes documentation only, so validation combines:

- **Document completeness checks** on `docs/traceability.md` and `docs/baseline.md`.
- **Consistency checks** across the matrix, baseline, README, roadmap, and this feature spec.
- **Evidence spot-checks** that cited code symbols and tests exist.
- **Regression checks** proving the unit suite is unchanged and no product code moved.
- **Privacy checks** proving no secrets or sensitive values were copied.
- **Manual review** for honesty of status and limitations.

No new automated test harness is added. R0.2 owns the API → query → database smoke test.

## Test matrix

| ID | Setup | Action | Expected result | Requirements | Acceptance criteria |
|---|---|---|---|---|---|
| T-1 | Implementation branch with docs written | Count rows whose first cell is `PR-` in `docs/traceability.md` | Exactly 11 rows, IDs `PR-1`…`PR-11`, no duplicates or gaps | FR-1 | AC-1 |
| T-2 | Same | Inspect each row's columns | Each row has requirement, status, code, tests, acceptance check, gaps, source steps, roadmap owner; status is one of the four allowed values; code/test cells cite a file/test or `none` | FR-2, NFR-1 | AC-2 |
| T-3 | Same | Inspect every `Partial` row | It names both what works and what is missing, and names at least one owning roadmap item | FR-2, NFR-1, NFR-5 | AC-2 |
| T-4 | Same | Read the source-spec coverage index | All 20 steps present exactly once: 1.1–1.4, 2.1–2.4, 3.1–3.4, 4.1–4.3, 5.1–5.3, 6.1–6.2; every step maps to at least one `PR-*` row | FR-3 | AC-3 |
| T-5 | Same | Inspect `docs/baseline.md` header and section list | Last-verified commit/date present; environment, commands, lifecycle behavior, limitations, and not-verified list all present | FR-4, FR-8 | AC-4 |
| T-6 | Same | Inspect every limitation | Each has a file/symbol reference or an explicit "no implementation" statement, plus an owning roadmap item | FR-4, NFR-1 | AC-4 |
| T-7 | Same | Inspect README section and resolve links | `docs/traceability.md` and `docs/baseline.md` are linked with relative paths that exist from the repository root | FR-5 | AC-5 |
| T-8 | Same | Inspect `spec/roadmap.md` and its diff | Status legend and R0.1 in-progress note present; no checkbox changed; no other roadmap item reworded or reordered | FR-6, NFR-5 | AC-6 |
| T-9 | Repository with `uv` available | Run `uv run python -m unittest discover -s tests` | `Ran 26 tests` and `OK` | NFR-3 | AC-7 |
| T-10 | Same | Run the secret scan over changed Markdown | No credential values, API keys, connection strings, or sensitive row data | NFR-2 | AC-8 |
| T-11 | Same | Inspect the contradictions section | At least the sequential-vs-parallel generation, `src/embedding.py` vs package, duplicate source-spec, and `FakeEmbedder` scope contradictions are recorded with sources | FR-7 | AC-2, AC-4 |
| T-12 | Same | Inspect `git diff --stat` and `git status --porcelain` | Only `README.md`, `spec/roadmap.md`, `docs/traceability.md`, `docs/baseline.md`, and `feature-spec/` appear; no `src/`, `tests/`, `frontend/`, or dependency changes | FR-1–FR-8, NFR-3 | AC-7 |
| T-13 | Same | Spot-check three rows at random | Every cited file/symbol and test method exists in the repository; status matches observed code | NFR-1 | AC-2 |
| T-14 | Same | Inspect the update procedure in both docs | It says to update affected rows, refresh the last-verified commit/date, and add evidence; it does not say to delete history silently | FR-8, NFR-6 | AC-4 |

Boundary and failure cases covered:

- A requirement with no code at all (`PR-9`, `PR-10`, `PR-11`) must say `Missing` and `none`, not leave blanks.
- A requirement with a working read-only transaction but no database role (`PR-5`) must say `Partial`, not `Implemented`.
- A requirement whose signal exists but is fed by `FakeEmbedder` (`PR-6`) must say `Partial` and name the fake.
- A step that maps to more than one product requirement (2.1, 3.4, 6.1, 6.2) must list all relevant rows.
- A roadmap item that is partially implemented must remain unchecked.

## Exact commands

Run from the repository root.

### Unit regression

```bash
uv run python -m unittest discover -s tests
```

Expected: `Ran 26 tests in ...` followed by `OK`.

### Matrix counts

```bash
grep -c '^| PR-' docs/traceability.md
```

Expected: `11`.

```bash
grep -oE '^\| [1-6]\.[0-9] ' docs/traceability.md | sort -u | wc -l
```

Expected: `20` when coverage rows begin with `| 1.1 |`, `| 2.1 |`, and so on. If the table format differs, verify the 20 steps manually and adjust the command; do not change the document format just to satisfy the command.

### Status vocabulary

```bash
grep -oE '\| (Implemented|Partial|Missing|Unverified) \|' docs/traceability.md | sort | uniq -c
```

Expected: a count for each status used; no other status words in the status column. Manual inspection confirms the status column specifically.

### Roadmap safety

```bash
git diff -U0 -- spec/roadmap.md
```

Expected: only the legend, links, and R0.1 note. Confirm no added line matches `- [x]`.

```bash
git diff -U0 -- spec/roadmap.md | grep -E '^\+.*- \[x\]' || true
```

Expected: no output.

### Scope and whitespace

```bash
git diff --stat
git diff --check
git status --porcelain
```

Expected: only documentation/planning paths changed; `git diff --check` reports no whitespace errors.

### Secret scan

```bash
grep -RInE 'postgresql(\+psycopg)?://|OPENCODE_API_KEY[[:space:]]*=|sk-[A-Za-z0-9]{10,}' \
  docs README.md spec/roadmap.md || true
```

Expected: no credential or key values. Variable names without values are acceptable; connection strings are not.

### Link existence

```bash
test -f docs/traceability.md && test -f docs/baseline.md
grep -n 'docs/traceability.md' README.md
grep -n 'docs/baseline.md' README.md
```

Expected: both files exist and both links appear in README.

## Fixtures, environment, and external services

- Python runtime: the project virtual environment (Python 3.13 observed), with dependencies from `requirements.txt`.
- Test runner: `uv` as documented in `README.md`.
- Database: not required for R0.1. Do not seed or connect to PostgreSQL.
- LLM/API keys: not required. Do not call the live model.
- Frontend: not required. Do not start Streamlit.
- Environment variables: none required for validation. `.env` exists locally but must not be read, copied, or referenced by value.
- Secrets: handled by reference only; mention variable names at most.

## Manual checks and evidence

| Check | Evidence to capture |
|---|---|
| Matrix completeness | Output of the `PR-` row count and coverage-step count. |
| Status honesty | A short reviewer note confirming each `Partial` row names a working part and a missing part; no row upgraded without evidence. |
| Code/test spot-check | For three sampled rows, the cited file/symbol and test method were found. Record the commands used. |
| Roadmap diff | Output of `git diff -U0 -- spec/roadmap.md`, showing no checkbox changes. |
| Regression | Full unit-test output showing 26 tests and `OK`. |
| Scope | `git diff --stat` and `git status --porcelain` output. |
| Privacy | Secret-scan output (empty) and confirmation that no `.env` content was read or pasted. |
| Render | The two docs and README section render as Markdown tables/links (viewer check; no screenshot required). |

Record the verification commit hash and date in both document headers. Redact any local absolute paths from pasted logs if they reveal usernames.

## Release / complete gate

Before the R0.1 roadmap checkbox may be changed, all of the following must be true:

1. AC-1 through AC-8 in `feature-spec/spec.md` pass.
2. T-1 through T-14 pass, with T-9 (unit suite) and T-10 (secret scan) green.
3. A reviewer confirms that every `Partial`/`Missing` status is plausible from the cited evidence and that no unverified behavior is described as complete.
4. The roadmap diff contains the legend and R0.1 note only, with no checkbox change.
5. The verification commit/date is recorded in both durable documents.

This feature's own implementation leaves R0.1 unchecked. Marking it complete is a separate verification action after the gate passes; it is not part of the planning or documentation change described here.

## Known validation limitations

- Documentation content is not linted automatically; status honesty depends on human review.
- Count commands depend on the chosen table format. If rows are reformatted, the counts must be verified manually rather than weakening the document.
- Code references are symbol-based to reduce drift, but later refactors can still make them stale; the update procedure and last-verified header are the mitigation.
- R0.1 does not validate live database execution, LLM output, API responses, or UI behavior. Those are explicitly recorded as not verified and remain with their roadmap owners.
- Relative-link validation checks file existence, not anchor validity or rendering in every Markdown viewer.
