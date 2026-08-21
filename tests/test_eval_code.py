from types import SimpleNamespace

from oxbench.eval_code import evaluate


def _prob(tests, starter_code="", func_name=None):
    return SimpleNamespace(
        tests=tests, starter_code=starter_code, func_name=func_name
    )


def test_stdin_stdout_correct_passes():
    prob = _prob([{"input": "1 2\n", "output": "3\n"}])
    passed, per_test = evaluate(
        "a, b = map(int, input().split())\nprint(a + b)", prob
    )
    assert passed is True and per_test == [True]


def test_wrong_output_fails():
    prob = _prob([{"input": "1 2\n", "output": "4\n"}])
    passed, _ = evaluate("print(3)", prob)
    assert passed is False


def test_runtime_error_fails_not_crashes():
    prob = _prob([{"input": "", "output": "1\n"}])
    passed, per_test = evaluate("raise ValueError('boom')", prob)
    assert passed is False and per_test == [False]


def test_timeout_is_killed():
    import sys

    prob = _prob([{"input": "", "output": "1\n"}])
    passed, _ = evaluate("import time; time.sleep(30)", prob, timeout_s=2)
    assert passed is False


def test_multiple_tests_all_must_pass():
    prob = _prob(
        [
            {"input": "1\n", "output": "1\n"},
            {"input": "2\n", "output": "2\n"},
        ]
    )
    passed, per_test = evaluate("x = int(input()); print(x)", prob)
    assert passed is True and per_test == [True, True]


def test_functional_style_call():
    starter = "from typing import List\ndef f(grid: List[List[int]]) -> List[int]:\n"
    body = '    return [grid[0][0], grid[-1][-1]]'
    prob = _prob(
        [{"input": "[[1, 2], [3, 4]]", "output": "[1, 4]"}],
        starter_code=starter,
        func_name="f",
    )
    passed, per_test = evaluate(starter + body, prob)
    assert passed is True and per_test == [True]


def test_private_zlib_decoding():
    from oxbench.lcb import decode_tests

    import base64
    import json
    import zlib

    payload = base64.b64encode(
        zlib.compress(json.dumps([{"input": "1\n", "output": "1\n"}]).encode())
    ).decode()
    assert decode_tests(payload) == [{"input": "1\n", "output": "1\n"}]
