from __future__ import annotations

import json

from oxbench.eval_code import evaluate


def run_benchmark(
    problems,
    generate,
    out_path,
    checkpoint_path,
    on_sleep=lambda s: None,
    max_retries: int = 3,
    settings=None,
):
    checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
    done: dict = {}
    if checkpoint_path.exists():
        done = json.loads(checkpoint_path.read_text())

    for prob in problems:
        pid = str(prob.question_id)
        if pid in done:
            continue
        entry = None
        for attempt in range(max_retries + 1):
            try:
                raw = generate(prob, settings)
                passed, per_test = evaluate(raw, prob)
                entry = {
                    "status": "passed" if passed else "failed",
                    "per_test": per_test,
                }
                break
            except Exception as err:  # noqa: BLE001
                if attempt >= max_retries:
                    entry = {"status": "generation_failed", "error": str(err)[:300]}
                    break
                on_sleep(2**attempt * 2)
        assert entry is not None
        done[pid] = entry
        checkpoint_path.write_text(json.dumps(done))

    results = [
        {"question_id": str(p.question_id), **done[str(p.question_id)]}
        for p in problems
        if str(p.question_id) in done
    ]
    solved = sum(1 for r in results if r["status"] == "passed")
    summary = {
        "pass@1": round(solved / len(results), 4) if results else 0.0,
        "solved": solved,
        "total": len(results),
        "results": results,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(summary, indent=2))
    return summary
