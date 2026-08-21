<div align="center">

# 🐂 ox-alpha-benchmarks

**Independent, reproducible benchmarks for the stealth model [`stealth/ox-alpha`](https://openrouter.ai/stealth/ox-alpha) — run on an 8 GB laptop, zero inference cost.**

![pass@1](https://img.shields.io/badge/pass@1-28.0%25-a78bfa?style=for-the-badge&labelColor=0b1020)
![solved](https://img.shields.io/badge/solved-49%2F175-86efac?style=for-the-badge&labelColor=0b1020)
![window](https://img.shields.io/badge/LiveCodeBench-release__v6-f59e0b?style=for-the-badge&labelColor=0b1020)
![cost](https://img.shields.io/badge/inference_%24-0.00-22c55e?style=for-the-badge&labelColor=0b1020)

🌐 **[Open the live dashboard →](https://xnasarx.github.io/ox-alpha-benchmarks/results/report.html)** · 📄 **[Raw HTML file](results/report.html)**

</div>

---

## 🏁 The headline

> **ox-alpha scores 28.0% pass@1 (49/175) on LiveCodeBench release_v6**
> — greedy decoding, single attempt. No agents, no tools, no scaffold — the model's plain code answers, tested directly.

| Model | LCB pass@1 | Source |
|---|---:|:---|
| DeepSeek V4-Pro | 93.5% | vendor-reported |
| DeepSeek V4-Flash · Think-Max | 91.6% | vendor-reported |
| DeepSeek V4-Flash · Think-High | 88.4% | vendor-reported |
| DeepSeek V4-Flash · Non-Think | 55.2% | vendor-reported |
| **🟣 ox-alpha — raw pass@1** | **28.0%** | **measured here** |

<details>
<summary><b>⚠️ Read before quoting these numbers together</b></summary>

Vendor figures use each lab's own evaluation setup, prompt scaffolds and release
windows. This repo runs its own minimal evaluation scripts on `release_v6` only
(greedy, n=1, 20 s/test timeout). Cross-evaluation deltas of a few points are
normal — but a **27-point gap to Flash Non-Think is far outside that band**.
Under raw conditions, ox-alpha behaves like a much smaller model than the
"frontier" positioning suggests. One measurement, honestly labeled.

</details>

## 📈 Score by difficulty

| Difficulty | Solved | pass@1 |
|:---|:---:|---:|
| 🟢 Easy | 22 / 43 | **51.2%** |
| 🟡 Medium | 16 / 52 | **30.8%** |
| 🔴 Hard | 11 / 80 | **13.8%** |
| **Overall** | **49 / 175** | **28.0%** |

The gradient is exactly what you'd expect from a real model — no anomalies,
and **zero generation failures**: all 175 attempts produced executable code.

## 🔬 Methodology

| Aspect | Choice |
|---|---|
| Dataset | `livecodebench/code_generation_lite` → `test6.jsonl` (release_v6, 175 problems) |
| Decoding | greedy (`temperature=0`), single sample per problem |
| Prompt | problem statement + starter code; *"return one ```python block"* |
| Execution | fresh subprocess per test case, stdin/stdout compare (JSON-normalized) |
| Functional tasks | stdin args parsed as JSON → `func_name(*args)` call wrapper |
| Reliability | exponential backoff on API errors, per-problem checkpoint, resumable |
| Hardware | i5 / 8 GB RAM / no GPU — inference 100% remote via OpenRouter |

<details>
<summary><b>Reproduce it yourself</b></summary>

```bash
git clone https://github.com/xnasarx/ox-alpha-benchmarks
cd ox-alpha-benchmarks
pip install openai pytest ruff huggingface_hub
export OPENROUTER_API_KEY=sk-or-...   # free preview key

python scripts/lcb_load_check.py      # fetch release_v6 (175 problems)
python scripts/run_lcb.py             # ~2-3 h sequential; resumes anytime
python scripts/make_report.py         # regenerate results/report.html
```

Every run checkpoints to `results/lcb/ckpt.json` — interrupt and re-run freely.

</details>

## 📁 What lives where

```
├── scripts/          # runners: load-check, smoke, full run, report generator
├── oxbench/          # library: config, dataset loader, evaluator, resume runner
├── results/
│   ├── report.html   # ← interactive dashboard (open in browser)
│   ├── latest.json   # raw per-problem outcomes
│   └── ckpt.json     # resume checkpoint
└── specs/            # planning docs (bigpowers lifecycle)
```

## 🧾 Provenance & caveats

- Evaluated **2026-08-21** against the free OpenRouter preview of `stealth/ox-alpha`
- Model identity, size and training data are undisclosed by the provider
- Private test cases are executed locally from the official LCB dataset

<div align="center">
<sub>Built with the bigpowers lifecycle · TDD'd evaluator (16 tests) · MIT-temperament: do what you want, cite honestly.</sub>
</div>
