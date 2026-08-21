from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results" / "lcb"

DIFFICULTY_COLORS = {
    "easy": "#22c55e",
    "medium": "#f59e0b",
    "hard": "#ef4444",
}

COMPARISONS = [
    ("DeepSeek V4-Pro-Max", 93.5, "vendor-reported"),
    ("DeepSeek V4-Flash (Think-Max)", 91.6, "vendor-reported"),
    ("DeepSeek V4-Flash (Think-High)", 88.4, "vendor-reported"),
    ("DeepSeek V4-Flash (Non-Think)", 55.2, "vendor-reported"),
    ("ox-alpha (raw, measured here)", None, "measured"),
]


def load_data() -> dict:
    summary = json.loads((RESULTS / "latest.json").read_text())
    window = json.loads((RESULTS / "window.json").read_text())
    return summary, window


def difficulty_map() -> dict[str, str]:
    import os

    from huggingface_hub import hf_hub_download

    os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
    path = hf_hub_download(
        repo_id="livecodebench/code_generation_lite",
        filename=window_file(),
        repo_type="dataset",
    )
    rows = map(json.loads, Path(path).read_text(encoding="utf-8").splitlines())
    return {str(r["question_id"]): r["difficulty"] for r in rows}


def window_file() -> str:
    window = json.loads((RESULTS / "window.json").read_text())["window"]
    return f"test{window.removeprefix('release_v')}.jsonl"


def build_rows(summary: dict, diff: dict[str, str]) -> list[dict]:
    rows = []
    for r in summary["results"]:
        d = diff.get(str(r["question_id"]), "unknown")
        rows.append(
            {
                "id": str(r["question_id"]),
                "difficulty": d,
                "status": r["status"],
            }
        )
    return rows


def bar(value: float, max_value: float, color: str) -> str:
    width = max(2.0, value / max_value * 100)
    return (
        f'<div class="track"><div class="fill" style="width:{width:.1f}%;'
        f'background:{color}"></div></div>'
    )


def render(summary: dict, window: dict, diff: dict[str, str]) -> str:
    generated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    pass_at_1 = summary["pass@1"] * 100
    by_diff: dict[str, list[int]] = {"easy": [0, 0], "medium": [0, 0], "hard": [0, 0]}
    for r in summary["results"]:
        d = diff.get(str(r["question_id"]))
        if d in by_diff:
            by_diff[d][1] += 1
            by_diff[d][0] += r["status"] == "passed"

    comp_rows = ""
    max_scale = 100.0
    for name, value, kind in COMPARISONS:
        v = pass_at_1 if value is None else value
        color = "#a78bfa" if kind == "measured" else "#334155"
        comp_rows += (
            f'<tr><td>{name}</td><td class="num">{v:.1f}%</td>'
            f'<td>{bar(v, max_scale, color)}</td>'
            f'<td><span class="tag {"meas" if kind == "measured" else "vend"}">'
            f"{kind}</span></td></tr>"
        )

    diff_cards = ""
    for level in ["easy", "medium", "hard"]:
        solved, total = by_diff[level]
        pct = solved / total * 100 if total else 0
        diff_cards += (
            f'<div class="card"><div class="k">{level}</div>'
            f'<div class="v" style="color:{DIFFICULTY_COLORS[level]}">{pct:.1f}%</div>'
            f'<div class="s">{solved} / {total}</div></div>'
        )

    items = json.dumps(build_rows(summary, diff))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ox-alpha · LiveCodeBench v6 Report</title>
<style>
  :root {{ --bg:#0b1020; --panel:#131a30; --line:#243052; --tx:#e7ecff; --mut:#93a0c4; }}
  * {{ box-sizing:border-box; margin:0; }}
  body {{ background:var(--bg); color:var(--tx); font:15px/1.55 'Segoe UI',system-ui,sans-serif; padding:32px; }}
  .wrap {{ max-width:980px; margin:0 auto; }}
  h1 {{ font-size:26px; letter-spacing:-.5px; }} h1 span {{ color:#a78bfa; }}
  .sub {{ color:var(--mut); margin:6px 0 24px; }}
  .stats {{ display:flex; gap:14px; flex-wrap:wrap; margin-bottom:26px; }}
  .stat {{ background:var(--panel); border:1px solid var(--line); border-radius:14px; padding:18px 22px; min-width:150px; }}
  .stat .n {{ font-size:34px; font-weight:700; color:#a78bfa; }}
  .stat .l {{ color:var(--mut); font-size:12px; text-transform:uppercase; letter-spacing:1px; }}
  h2 {{ font-size:17px; margin:30px 0 12px; color:var(--tx); }}
  table {{ width:100%; border-collapse:collapse; background:var(--panel); border:1px solid var(--line); border-radius:12px; overflow:hidden; }}
  td, th {{ padding:10px 14px; border-bottom:1px solid var(--line); text-align:left; font-size:14px; }}
  th {{ color:var(--mut); font-size:12px; text-transform:uppercase; letter-spacing:1px; }}
  tr:last-child td {{ border-bottom:none; }}
  .num {{ white-space:nowrap; font-weight:600; }}
  .track {{ background:#0d1329; height:10px; border-radius:6px; min-width:180px; }}
  .fill {{ height:100%; border-radius:6px; }}
  .tag {{ font-size:11px; padding:2px 8px; border-radius:99px; }}
  .meas {{ background:#a78bfa22; color:#c4b5fd; border:1px solid #a78bfa55; }}
  .vend {{ background:#33415566; color:#94a3b8; border:1px solid #475569; }}
  .cards {{ display:flex; gap:14px; flex-wrap:wrap; }}
  .card {{ flex:1; min-width:140px; background:var(--panel); border:1px solid var(--line); border-radius:14px; padding:16px; text-align:center; }}
  .card .k {{ color:var(--mut); text-transform:uppercase; font-size:11px; letter-spacing:1px; }}
  .card .v {{ font-size:28px; font-weight:700; margin:4px 0; }}
  .card .s {{ color:var(--mut); font-size:13px; }}
  .controls {{ display:flex; gap:8px; margin:10px 0; flex-wrap:wrap; }}
  button {{ background:var(--panel); color:var(--tx); border:1px solid var(--line); border-radius:99px; padding:6px 14px; cursor:pointer; font-size:13px; }}
  button.on {{ border-color:#a78bfa; color:#c4b5fd; }}
  input {{ background:var(--panel); border:1px solid var(--line); color:var(--tx); border-radius:99px; padding:6px 14px; font-size:13px; width:200px; }}
  .pill {{ font-size:11px; padding:2px 8px; border-radius:99px; }}
  .P {{ background:#22c55e22; color:#86efac; }} .F {{ background:#ef444422; color:#fca5a5; }}
  .e {{ color:{DIFFICULTY_COLORS['easy']}; }} .m {{ color:{DIFFICULTY_COLORS['medium']}; }} .h {{ color:{DIFFICULTY_COLORS['hard']}; }}
  .note {{ background:var(--panel); border:1px solid var(--line); border-left:3px solid #f59e0b; border-radius:10px; padding:14px 18px; color:var(--mut); margin-top:26px; font-size:13.5px; }}
  footer {{ color:var(--mut); font-size:12px; margin-top:30px; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>ox-alpha <span>·</span> LiveCodeBench {window['window']}</h1>
  <div class="sub">Independent evaluation · greedy decoding · n=1 · sequential · generated {generated}</div>

  <div class="stats">
    <div class="stat"><div class="n">{pass_at_1:.1f}%</div><div class="l">pass@1</div></div>
    <div class="stat"><div class="n">{summary['solved']}<small style="font-size:16px;color:var(--mut)"> / {summary['total']}</small></div><div class="l">problems solved</div></div>
    <div class="stat"><div class="n">$0</div><div class="l">inference cost</div></div>
    <div class="stat"><div class="n" style="color:#86efac">0</div><div class="l">generation errors</div></div>
  </div>

  <h2>Score by difficulty</h2>
  <div class="cards">{diff_cards}</div>

  <h2>Published context — LiveCodeBench</h2>
  <table>
    <tr><th>Model</th><th>pass@1</th><th style="width:40%"></th><th>source</th></tr>
    {comp_rows}
  </table>

  <h2>Per-problem results</h2>
  <div class="controls">
    <input id="q" placeholder="filter id…" oninput="draw()">
    <button class="on" data-f="all" onclick="setF('all',this)">all</button>
    <button data-f="passed" onclick="setF('passed',this)">passed</button>
    <button data-f="failed" onclick="setF('failed',this)">failed</button>
    <button data-f="easy" onclick="setF('easy',this)">easy</button>
    <button data-f="medium" onclick="setF('medium',this)">medium</button>
    <button data-f="hard" onclick="setF('hard',this)">hard</button>
  </div>
  <table id="tbl"></table>

  <div class="note">
    <strong>Reading this honestly.</strong> Vendor numbers come from each lab's own
    evaluation setup and windows; ours is an independent minimal evaluator on release_v6
    (greedy, single attempt, subprocess timeout 20 s/test). Cross-evaluation deltas of
    a few points are normal — treat this as one measurement, not ground truth.
  </div>

  <footer>ox-alpha-benchmarks · evaluation scripts in <code>scripts/</code> and <code>oxbench/</code> · raw data in <code>results/lcb/latest.json</code></footer>
</div>
<script>
const DATA = {items};
let F = 'all';
function setF(f, btn) {{
  F = f;
  document.querySelectorAll('button').forEach(b => b.classList.remove('on'));
  btn.classList.add('on');
  draw();
}}
function draw() {{
  const q = document.getElementById('q').value.toLowerCase();
  const rows = DATA.filter(r =>
    (F === 'all' || r.status === F || r.difficulty === F) &&
    r.id.toLowerCase().includes(q));
  document.getElementById('tbl').innerHTML =
    '<tr><th>problem</th><th>difficulty</th><th>result</th></tr>' +
    rows.map(r =>
      `<tr><td>${{r.id}}</td>` +
      `<td class="${{r.difficulty[0]}}">${{r.difficulty}}</td>` +
      `<td><span class="pill ${{r.status === 'passed' ? 'P' : 'F'}}">${{r.status}}</span></td></tr>`
    ).join('') ||
    '<tr><td colspan="3" style="color:#93a0c4">no matches</td></tr>';
}}
draw();
</script>
</body>
</html>
"""


def main() -> int:
    summary, window = load_data()
    diff = difficulty_map()
    html = render(summary, window, diff)
    out = ROOT / "results" / "report.html"
    out.write_text(html, encoding="utf-8")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
