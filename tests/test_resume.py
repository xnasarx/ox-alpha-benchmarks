from oxbench.lcb import LCBProblem
from oxbench.runner import run_benchmark


def _prob(pid):
    return LCBProblem(
        question_id=pid,
        content="dummy",
        starter_code="",
        func_name=None,
        tests=[{"input": "1\n", "output": "1\n"}],
    )


def test_completed_problems_are_skipped(tmp_path):
    ckpt = tmp_path / "ckpt.json"
    ckpt.write_text('{"p1": {"status": "passed"}}')
    calls = []

    def gen(prob, settings):
        calls.append(prob.question_id)
        return "print(1)"

    summary = run_benchmark(
        [_prob("p1"), _prob("p2")],
        generate=gen,
        out_path=tmp_path / "out.json",
        checkpoint_path=ckpt,
        on_sleep=lambda s: None,
    )
    assert calls == ["p2"]
    assert summary["pass@1"] == 1.0  # p1 passed (from ckpt), p2 printed 1 -> passes eval


def test_retry_on_failure_then_success(tmp_path):
    attempts = {"n": 0}

    def gen(prob, settings):
        attempts["n"] += 1
        if attempts["n"] == 1:
            raise RuntimeError("rate limited")
        return "x = int(input())\nprint(x)"

    sleeps = []
    summary = run_benchmark(
        [_prob("p1")],
        generate=gen,
        out_path=tmp_path / "out.json",
        checkpoint_path=tmp_path / "ckpt.json",
        on_sleep=sleeps.append,
        max_retries=3,
    )
    assert attempts["n"] == 2
    assert len(sleeps) == 1
    assert summary["pass@1"] == 1.0


def test_exhausted_retries_marks_failed(tmp_path):
    def gen(prob, settings):
        raise RuntimeError("always failing")

    summary = run_benchmark(
        [_prob("p1")],
        generate=gen,
        out_path=tmp_path / "out.json",
        checkpoint_path=tmp_path / "ckpt.json",
        on_sleep=lambda s: None,
        max_retries=2,
    )
    assert summary["results"][0]["status"] == "generation_failed"
    assert summary["pass@1"] == 0.0


def test_checkpoint_updated_after_each_problem(tmp_path):
    ckpt = tmp_path / "ckpt.json"
    run_benchmark(
        [_prob("p1"), _prob("p2")],
        generate=lambda prob, settings: "print(1)",
        out_path=tmp_path / "out.json",
        checkpoint_path=ckpt,
        on_sleep=lambda s: None,
    )
    import json

    state = json.loads(ckpt.read_text())
    assert sorted(state.keys()) == ["p1", "p2"]


def test_result_ids_are_not_collapsed_to_last_problem(tmp_path):
    summary = run_benchmark(
        [_prob("alpha"), _prob("beta"), _prob("gamma")],
        generate=lambda prob, settings: "print(1)",
        out_path=tmp_path / "out.json",
        checkpoint_path=tmp_path / "ckpt.json",
        on_sleep=lambda s: None,
    )
    ids = [r["question_id"] for r in summary["results"]]
    assert ids == ["alpha", "beta", "gamma"]
    assert len(set(ids)) == 3
