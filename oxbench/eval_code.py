from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

FUNCTIONAL_TEMPLATE = """\
import sys, json

{code}

def _oxbench_main():
    args = []
    for line in sys.stdin.read().splitlines():
        if line.strip():
            args.append(json.loads(line))
    result = {func_name}(*args)
    try:
        print(json.dumps(result))
    except (TypeError, ValueError):
        print(result)

_oxbench_main()
"""


def _normalize(text: str) -> str:
    return "\n".join(line.rstrip() for line in text.strip().splitlines())


def _outputs_match(expected: str, actual: str) -> bool:
    exp, act = expected.strip(), actual.strip()
    if exp == act or _normalize(exp) == _normalize(act):
        return True
    try:
        return json.loads(exp) == json.loads(act)
    except (json.JSONDecodeError, TypeError):
        return False


def evaluate(code: str, problem, timeout_s: int = 20) -> tuple[bool, list[bool]]:
    if problem.func_name:
        code = FUNCTIONAL_TEMPLATE.format(code=code, func_name=problem.func_name)
    per_test: list[bool] = []
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "solution.py"
        script.write_text(code, encoding="utf-8")
        for test in problem.tests:
            try:
                proc = subprocess.run(
                    [sys.executable, str(script)],
                    input=test["input"],
                    capture_output=True,
                    text=True,
                    timeout=timeout_s,
                    cwd=tmp,
                    check=False,
                )
                ok = proc.returncode == 0 and _outputs_match(
                    test["output"], proc.stdout
                )
            except subprocess.TimeoutExpired:
                ok = False
            except Exception:  # noqa: BLE001
                ok = False
            per_test.append(ok)
    return all(per_test) and len(per_test) > 0, per_test
