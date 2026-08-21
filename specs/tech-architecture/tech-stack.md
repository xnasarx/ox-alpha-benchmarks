# Tech stack — ox-alpha-benchmarks

- **Runtime:** Python 3.10 (Windows host), Docker Desktop 28 (WSL2 backend)
- **Inference:** OpenRouter API (`https://openrouter.ai/api/v1/chat/completions`), model id `stealth/ox-alpha`, OpenAI-compatible; auth via `Authorization: Bearer $OPENROUTER_API_KEY`
- **Upstream harnesses** (cloned to `D:\Projects\_upstream`, never vendored):
  - `SWE-bench/SWE-bench` — grading harness (`swebench.harness.run_evaluation`)
  - `SWE-bench/mini-swe-agent` — rollout scaffold for SWE-Bench
  - `LiveCodeBench/LiveCodeBench` — LCB dataset + runner
- **Python deps:** `openai` (OpenRouter client), `pytest`, `ruff`; harness deps installed from upstream repos
- **Environment decision:** WSL Ubuntu preferred for harness compatibility; native-Windows fallback allowed if validated by smoke run (recorded in specs/verifications/)
- **Gray areas:** OpenRouter free-tier rate limits unknown → sequential calls + backoff; LCB "latest window" resolved at runtime from dataset metadata
