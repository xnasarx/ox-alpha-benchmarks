# ox-alpha-benchmarks

Reproducible benchmark harness scoring the **ox-alpha** model (via OpenRouter,
model id `stealth/ox-alpha`) on:

- **LiveCodeBench** — latest release window, pass@1
- **SWE-Bench Verified** — seeded random subset of 50 instances via mini-swe-agent

Results are compared against published DeepSeek V4-Flash baselines
(SWE-V 79.0%, LCB 91.6 Think-Max / 55.2 Non-Think).

## Layout

| Path | Purpose |
|------|---------|
| `scripts/` | runners, smoke tests, report generation |
| `results/` | raw JSON scores + final comparison report |
| `specs/` | bigpowers planning docs (scope, epics, state) |
| `_upstream/` (outside repo, gitignored) | clones of SWE-bench, mini-swe-agent, LiveCodeBench |

## Hardware contract

Runs target an 8 GB RAM / i5 / no-GPU machine: all model inference is remote
(OpenRouter API), grading uses Docker with `--workers 1`, every phase is
resumable per instance.

Secrets live in the `OPENROUTER_API_KEY` environment variable only — never in
this repository.
