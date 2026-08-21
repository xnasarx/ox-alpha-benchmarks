from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from huggingface_hub import hf_hub_download  # noqa: E402
from openai import OpenAI  # noqa: E402

from oxbench.config import load_settings  # noqa: E402
from oxbench.lcb import problem_from_row  # noqa: E402
from oxbench.runner import run_benchmark  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

PROMPT = """You are an expert competitive programmer. Solve this problem.

{content}

{starter_section}Return ONLY one complete Python solution in a single ```python code block. No explanations.
"""


def extract_code(text: str) -> str:
    match = re.search(r"```python\n(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return text.strip()


def build_prompt(problem) -> str:
    starter_section = ""
    if problem.starter_code.strip():
        starter_section = (
            "Implement exactly this function signature (do not read stdin):\n"
            f"```python\n{problem.starter_code}\n```\n\n"
        )
    return PROMPT.format(content=problem.content, starter_section=starter_section)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--file", default="test6.jsonl")
    args = parser.parse_args()

    settings = load_settings()
    data_path = hf_hub_download(
        repo_id="livecodebench/code_generation_lite",
        filename=args.file,
        repo_type="dataset",
    )
    rows = [
        json.loads(line)
        for line in Path(data_path).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    problems = [problem_from_row(r) for r in rows]
    if args.limit:
        problems = problems[: args.limit]

    client = OpenAI(base_url=settings.base_url, api_key=settings.api_key)

    def generate(prob, _settings):
        resp = client.chat.completions.create(
            model=settings.model,
            messages=[{"role": "user", "content": build_prompt(prob)}],
            max_tokens=16384,
            temperature=0,
            timeout=300,
        )
        return extract_code(resp.choices[0].message.content or "")

    summary = run_benchmark(
        problems,
        generate=generate,
        out_path=ROOT / "results" / "lcb" / "latest.json",
        checkpoint_path=ROOT / "results" / "lcb" / "ckpt.json",
        on_sleep=time.sleep,
        settings=settings,
    )
    print(f"pass@1={summary['pass@1']} solved={summary['solved']}/{summary['total']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
