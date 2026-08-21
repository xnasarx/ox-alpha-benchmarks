# ox-alpha-benchmarks — AI Agents

Read CONVENTIONS.md before any GitHub or git operation.

<!-- BEGIN bigpowers:project -->
## Project
Reproducible benchmark harness scoring the ox-alpha model on LiveCodeBench and SWE-Bench Verified against DeepSeek V4-Flash baselines.
Stack: Python 3.10 + Docker Desktop; upstream harnesses cloned to `D:\Projects\_upstream\`, never vendored.

## Commands
| Action | Command |
|--------|---------|
| Run (LCB) | `python scripts/run_lcb.py --window latest` |
| Run (SWE) | `python scripts/run_swe.py --subset 50` |
| Test | `python -m pytest tests/ -q` |
| Lint | `ruff check .` |
| Preflight | `python -m pytest tests/ -q && ruff check .` |
| CI | `gh pr checks` (when a PR is open) |

## Architecture
`scripts/` orchestrates upstream harnesses via the OpenRouter API; `results/` stores raw JSON and the final report; every run is resumable per instance.
<!-- END bigpowers:project -->

## Conventions
- Conventional Commits (`feat:`, `fix:`, `chore:`)
- Results committed after every completed batch
- Upstream clones stay outside this repository

## Never
- Never commit API keys, `.env`, or trajectories containing secrets
- Never raise SWE-bench grading above `--workers 1` on this 8 GB machine
- Never dismiss reproducible gate failures as pre-existing or out of scope
- Never proceed on red Preflight or red CI — invoke quick-fix or fix-bug first

## Agent Rules
- **Workflow Mandate:** You MUST use the bigpowers skills (`plan-work`, `develop-tdd`, `orchestrate-project`) to perform tasks. DO NOT write code directly in response to a user prompt like "build this feature".
- **Always Green:** Preflight and CI must be green before forward work. Reproducible gate failures require fix-or-log (quick-fix → fix-bug) per CONVENTIONS § Discovered Defects.
- Read specs/ before writing code.
- All planning and specifications MUST be written to `specs/` before any code is generated.
- Write the minimum code that solves the stated problem. Nothing extra.
- Run tests after every change. Show evidence before declaring done.
- One clarifying question beats a wrong assumption baked into 200 lines.

<!-- BEGIN bigpowers:context-routing -->
| Glob | Route to |
|------|----------|
| `specs/**` | planning docs conventions in CONVENTIONS.md |
| `results/**` | never hand-edit generated score files |
<!-- END bigpowers:context-routing -->

<!-- BEGIN bigpowers:learned-preferences -->
## Learned User Preferences
- (none recorded)

## Workspace Facts
- Host: Windows 11, 8 GB RAM, i5, no GPU; WSL2 present (docker-desktop distro only at seed time)
- Repo: public https://github.com/xnasarx/ox-alpha-benchmarks
<!-- END bigpowers:learned-preferences -->
