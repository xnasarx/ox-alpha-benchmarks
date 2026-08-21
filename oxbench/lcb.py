from __future__ import annotations

import base64
import json
import zlib
from dataclasses import dataclass


@dataclass
class LCBProblem:
    question_id: str
    content: str
    starter_code: str
    func_name: str | None
    tests: list[dict]


def decode_tests(raw: str) -> list[dict]:
    if raw.strip().startswith("["):
        return json.loads(raw)
    decoded = zlib.decompress(base64.b64decode(raw)).decode("utf-8")
    return json.loads(decoded)


def problem_from_row(row: dict) -> LCBProblem:
    starter = row.get("starter_code") or ""
    metadata = row.get("metadata") or "{}"
    try:
        func_name = json.loads(metadata).get("func_name")
    except json.JSONDecodeError:
        func_name = None
    if not starter.strip():
        func_name = None
    tests = decode_tests(row["public_test_cases"]) + decode_tests(
        row["private_test_cases"]
    )
    return LCBProblem(
        question_id=str(row["question_id"]),
        content=row["question_content"],
        starter_code=starter,
        func_name=func_name,
        tests=tests,
    )
