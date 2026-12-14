"""Run B Stage 1: one first attempt per MBPP+ task (378 tasks), default decoding, cap 378 Haiku calls.
Approved by user. Stops after Stage 1: NO retry arms are run here.
Writes results/run-B/stage1_calls.jsonl, stage1_failures.json, stage1_summary.md.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from evalplus.data import get_mbpp_plus  # noqa: E402
import harness as H  # noqa: E402

OUT = HERE.parents[1] / "results" / "run-B"
OUT.mkdir(parents=True, exist_ok=True)
calls_path = OUT / "stage1_calls.jsonl"
if calls_path.exists():
    raise SystemExit("stage1_calls.jsonl exists: refusing to overwrite")

T = get_mbpp_plus()
ids = sorted(T, key=lambda s: int(s.split("/")[1]))
budget = H.Budget(max_calls=378, max_usd=10.0)
results = {}
error = None
log = open(calls_path, "w")
try:
    for tid in ids:
        a = H.model_attempt(T[tid], "first", 1, None, None, H.T_FIRST, H.anthropic_call, budget)
        results[tid] = a
        row = {"task_id": tid, "passed": a["passed"], "reason": a["reason"],
               "input_tokens": a["input_tokens"], "output_tokens": a["output_tokens"],
               "cost_usd": a["cost_usd"], "code": a["code"], "response": a["response"]}
        log.write(json.dumps(row) + "\n")
        log.flush()
except Exception as e:  # stop on any API or budget error; do not retry automatically
    error = f"{type(e).__name__}: {str(e)[:300]}"
finally:
    log.close()

n = len(results)
F_ids = [t for t in ids if t in results and not results[t]["passed"]]
F = len(F_ids)
p1 = (n - F) / n if n else float("nan")

# Section 2a flag for each failure (no model call): passes every original MBPP assertion?
failures = []
for tid in F_ids:
    fb = H.original_feedback(results[tid]["code"], T[tid])
    failures.append({"task_id": tid, "reason": results[tid]["reason"],
                     "passes_original_assertions": fb == H.PASSED_EXAMPLES})
n_2a = sum(1 for f in failures if f["passes_original_assertions"])
(OUT / "stage1_failures.json").write_text(json.dumps({"n_tasks_attempted": n, "F": F, "failures": failures}, indent=2))

# Stop-rule branch (plan §6), applied to the full set of 378 if the run completed
if n == 378 and error is None:
    if F <= 18 or F >= 360:
        branch = "S0 ceiling/floor: stop, propose harder design, run no arms"
    elif F >= 40:
        branch = "S1: run arms A, B, C on the failing tasks (seeded random 40 if F > 40)"
    elif 19 <= F <= 39:
        branch = "S2: add 164 HumanEval+ first attempts, pool failures, then re-check F_pool >= 40"
    else:
        branch = "unclassified"
else:
    branch = "not determined: Stage 1 did not complete"

lines = [
    "# Run B Stage 1 summary (first attempts only)\n",
    "Default decoding (temperature not settable for claude-haiku-5-5). No retry arm was run.\n",
    f"- Tasks attempted: {n} of 378. Error stop: {error or 'none'}.",
    f"- Haiku calls: {budget.calls} of 378 cap. Spend from logged usage: ${budget.usd:.4f} (cap $10).",
    f"- **F (failing first attempts): {F}**",
    f"- **First-attempt pass rate: {p1:.4f} ({n - F}/{n})**",
    f"- **Stop-rule branch: {branch}**",
    f"- Section 2a category among failures (passes every original MBPP assertion, full suite fails): {n_2a} of {F}.",
    f"- Failure list: `results/run-B/stage1_failures.json`. Per-call rows: `results/run-B/stage1_calls.jsonl`.",
    "- Retry arms: NOT started. Waiting for user review of these numbers.",
]
(OUT / "stage1_summary.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
