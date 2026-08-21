# Story e01s01: LCB baseline for ox-alpha

**type:** feat
**risk:** P1
**context:** infra

## 1. Business narrative
ox-alpha has no verified LiveCodeBench score. This story produces the first
independent number: pass@1 on the latest LCB release window, run from an
8 GB laptop via OpenRouter, fully resumable.

## 5. Solution / main flow
Load LCB latest window → sequential greedy n=1 generations against
`stealth/ox-alpha` → execute generated code against hidden tests → aggregate
pass@1 → `results/lcb/latest.json` → commit batch.

## 6. Constraints and alternative flows
- Rate limits: exponential backoff, sequential requests only
- Crash at instance k: rerun resumes at k+1 (checkpoint file per problem)
- No WSL Ubuntu available: validated native-Windows fallback permitted,
  decision recorded in specs/verifications/

## Requirements

#### ADDED: Environment is reproducibly bring-up-able
Setup steps are scripted or documented; each has a runnable verify command.

#### ADDED: ox-alpha endpoint smoke-tested before any batch
A single completion round-trip must succeed before generation starts.

#### ADDED: pass@1 result persisted and committed
`results/lcb/latest.json` contains `pass@1`, window id, per-problem outcomes.

## 17. Acceptance criteria (Gherkin)
```gherkin
Scenario: smoke test passes
  When scripts/smoke_ox_alpha.py runs with a valid key in env
  Then it exits 0 and prints one non-empty completion length

Scenario: LCB run produces score
  Given the latest-window dataset loads (~100 problems)
  When scripts/run_lcb.py completes all problems sequentially
  Then results/lcb/latest.json exists with float pass@1 in [0,1]
  And a checkpoint file exists per attempted problem

Scenario: resume after interruption
  Given a checkpoint file exists for problem k
  When run_lcb.py restarts
  Then problems < k are skipped and no duplicate API calls occur
```

## 18. Out of scope
Full LCB dataset, sampling n>1, SWE-Bench work (e02), report (e03).

## Risks
- Free-tier rate limits may make ~100 problems slow → backoff + resume
- LCB dataset schema drift vs runner expectations → load-check script first
- Windows-native harness quirks → fallback decision recorded early (task 1)

### Slopcheck
| Package | Tag |
|---------|-----|
| openai | [OK] |
| pytest | [OK] |
| ruff | [OK] |
| swebench (upstream clone) | [OK] |
| mini-swe-agent (upstream clone) | [OK] |
| LiveCodeBench (upstream clone) | [OK] |

## Verification Script (Step-by-Step)
1. Run `python scripts/smoke_ox_alpha.py` → observe exit 0
2. Run `python scripts/lcb_load_check.py` → observe problem count printed
3. Run `python scripts/run_lcb.py --window latest` → wait for completion
4. Observe `results/lcb/latest.json` contains `pass@1`
