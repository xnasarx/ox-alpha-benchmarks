from __future__ import annotations

import json
import sys
from pathlib import Path

from huggingface_hub import hf_hub_download  # noqa: E402

FILES = ["test6.jsonl", "test5.jsonl", "test4.jsonl"]


def main() -> int:
    last_err: Exception | None = None
    for filename in FILES:
        version = "release_v" + filename.removeprefix("test").removesuffix(".jsonl")
        try:
            path = hf_hub_download(
                repo_id="livecodebench/code_generation_lite",
                filename=filename,
                repo_type="dataset",
            )
        except Exception as err:  # noqa: BLE001
            last_err = err
            continue
        rows = [
            json.loads(line)
            for line in Path(path).read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        out_dir = Path(__file__).resolve().parent.parent / "results" / "lcb"
        out_dir.mkdir(parents=True, exist_ok=True)
        meta = {
            "window": version,
            "file": filename,
            "num_problems": len(rows),
            "columns": sorted(rows[0].keys()) if rows else [],
        }
        (out_dir / "window.json").write_text(json.dumps(meta, indent=2))
        print(json.dumps(meta))
        return 0
    print(f"no release loaded; last error: {last_err}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
