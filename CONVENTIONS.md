# Conventions — ox-alpha-benchmarks

All agents MUST read this file before any git/GitHub operation or code change.

## specs/ output convention
All planning documents live in `specs/`. YAML files are canonical:
`state.yaml`, `release-plan.yaml`, `product/SCOPE_LATEST.yaml`, `epics/eNN-*/`.
Legacy markdown in `specs/archive/` is not source of truth.

## Commits
Conventional Commits. One logical change per commit. Results batches are their
own commits (`chore(results): ...`).

## Always Green / Shift Left
Defects cost 1 unit to fix at the gate, 10 in CI, 100 in production. Preflight
(`pytest -q && ruff check .`) MUST pass before forward work. A red gate stops
all new features.

## Discovered Defects
Fix-or-log ladder: trivial data-only defect → `quick-fix`; anything else →
`fix-bug` (investigate → TDD fix → validate). Discovered-defect fixes get a
separate commit from feature work.

### Banned dismissive phrases
| Phrase | Why banned |
|--------|-----------|
| "pre-existing" | dodges the red gate |
| "unrelated to my session" | gate is global |
| "not introduced by my changes" | same — fix or log it |
| "out of scope" (for a red gate) | scope is set by the gate |

## Defensive code categories (selected)
- **Retry** with exponential backoff on OpenRouter 429/5xx
- **Timeout** on every API call and every container grading step
- **Graceful degradation**: per-instance checkpoints; a crashed batch resumes,
  never restarts

## Hardware guardrails
- Model inference is remote only (OpenRouter). No local model loading.
- SWE-bench grading: `--workers 1`, always.
- Prune Docker images after each grading batch.

## Secrets
`OPENROUTER_API_KEY` lives in the environment only. NEVER write keys to any
committed file, log, trajectory, or result JSON. This repo is PUBLIC.
