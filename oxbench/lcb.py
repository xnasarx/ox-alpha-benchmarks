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
    blob = zlib.decompress(base64.b64decode(raw))
    try:
        return json.loads(blob.decode("utf-8"))
    except UnicodeDecodeError:
        # Some releases store private tests as pickled lists (trusted upstream dataset)
        import pickle

        obj = pickle.loads(blob)
        if isinstance(obj, bytes):
            obj = obj.decode("utf-8")
        if isinstance(obj, str):
            return json.loads(obj)
        return obj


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
