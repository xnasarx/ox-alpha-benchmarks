from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from openai import OpenAI  # noqa: E402

from oxbench.config import load_settings  # noqa: E402


def main() -> int:
    s = load_settings()
    client = OpenAI(base_url=s.base_url, api_key=s.api_key)
    resp = client.chat.completions.create(
        model=s.model,
        messages=[{"role": "user", "content": "Reply with exactly: OK"}],
        max_tokens=512,
        timeout=60,
    )
    choice = resp.choices[0]
    text = (choice.message.content or "").strip()
    reasoning = getattr(choice.message, "reasoning", None)
    print(f"model={s.model} reply={text!r} len={len(text)}")
    print(f"finish_reason={choice.finish_reason} usage={resp.usage}")
    if reasoning:
        print(f"reasoning_chars={len(reasoning)}")
    return 0 if text else 1


if __name__ == "__main__":
    sys.exit(main())
