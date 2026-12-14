"""Run B debug run: <= 20 Haiku calls. Approved by user after the reference gate passed.

Parts: 10 real MBPP+ first attempts (default decoding); 2 forced-failure tasks with a stub first attempt, arms A/B/C once each
(harness check, never counted as a rate); then up to 4 retries on real failures, arms cycled A, B, C.
Writes results/run-B/calls.jsonl (one row per model call) and results/run-B/debug_summary.md.
"""
import json
import math
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from evalplus.data import get_mbpp_plus  # noqa: E402
import harness as H  # noqa: E402

OUT = HERE.parents[1] / "results" / "run-B"
OUT.mkdir(parents=True, exist_ok=True)
calls_path = OUT / "calls.jsonl"
if calls_path.exists():
    raise SystemExit("calls.jsonl exists: refusing to overwrite a debug run")

T = get_mbpp_plus()
ids = sorted(T, key=lambda s: int(s.split("/")[1]))
rng = random.Random(0)
real = rng.sample(ids, 10)
rest = [i for i in ids if i not in real]
forced = rng.sample(rest, 2)
budget = H.Budget(max_calls=19, max_usd=10.0)  # 1 probe call already used (400 error, temperature rejected)
rows = []
log = open(calls_path, "w")
error = None


def log_attempt(tid, phase, is_forced, a):
    row = {"run": "debug", "task_id": tid, "benchmark": "mbpp+", "phase": phase, "forced": is_forced,
           "arm": a["arm"], "attempt": a["attempt"], "temperature": a["temperature"],
           "input_tokens": a["input_tokens"], "output_tokens": a["output_tokens"],
           "cost_usd": a["cost_usd"], "passed": a["passed"], "reason": a["reason"],
           "feedback": a["feedback"], "code": a["code"], "response": a["response"]}
    rows.append(row)
    log.write(json.dumps(row) + "\n")
    log.flush()


first_results = {}
try:
    for tid in real:
        a = H.model_attempt(T[tid], "first", 1, None, None, H.T_FIRST, H.anthropic_call, budget)
        log_attempt(tid, "first", False, a)
        first_results[tid] = a

    for tid in forced:
        t = T[tid]
        stub = f"def {t['entry_point']}(*args):\n    return None\n"
        first = {"arm": "first", "attempt": 1, "temperature": 0.0, "passed": False,
                 "reason": "forced_stub", "code": stub, "feedback": None}
        for arm in ["A", "B", "C"]:
            atts = H.solve_with_retries(t, arm, first, H.anthropic_call, budget, max_retries=1)
            for a in atts[1:]:
                log_attempt(tid, "retry-forced", True, a)

    failed = [tid for tid in real if not first_results[tid]["passed"]]
    for i, tid in enumerate(failed):
        if budget.calls >= budget.max_calls:
            break
        arm = ["A", "B", "C"][i % 3]
        atts = H.solve_with_retries(T[tid], arm, first_results[tid], H.anthropic_call, budget, max_retries=1)
        for a in atts[1:]:
            log_attempt(tid, "retry-real", False, a)
except Exception as e:  # API or budget error: stop, record, never retry automatically
    error = f"{type(e).__name__}: {str(e)[:300]}"
finally:
    log.close()

# ---- summary ----
first_rows = [r for r in rows if r["phase"] == "first"]
k = sum(1 for r in first_rows if r["passed"])
n = len(first_rows)
def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (100 * (c - h), 100 * (c + h))
lo, hi = wilson(k, n)
model_rows = rows
tot_in = sum(r["input_tokens"] for r in model_rows)
tot_out = sum(r["output_tokens"] for r in model_rows)
nc = len(model_rows)
avg_in = tot_in / nc if nc else float("nan")
avg_out = tot_out / nc if nc else float("nan")
cost_per_call = (avg_in * H.PRICE_IN_PER_TOK + avg_out * H.PRICE_OUT_PER_TOK) if nc else float("nan")
est_mbpp = 638 * cost_per_call
est_he = 802 * cost_per_call

lines = []
lines.append("# Run B debug summary\n")
lines.append("Harness check, not a result. Model: claude-haiku-5-5. ≤ 20 calls, $10 spend stop.\n")
lines.append(f"- Calls made: {budget.calls} of 19 (+1 earlier probe, HTTP 400 on the temperature parameter). Spend from logged usage: ${budget.usd:.5f}.")
lines.append("- Decoding: temperature is rejected by claude-haiku-5-5, so all calls use API default decoding. No greedy first attempt; retries are not temperature 0.8.")
lines.append(f"- Error stop: {error or 'none'}.")
lines.append(f"- Real first attempts (default decoding, n = {n}): passed {k}/{n} = {100*k/n:.0f}% (Wilson 95% CI {lo:.0f}–{hi:.0f}%). "
             f"Too few tasks for the S0 ceiling rule, which is applied at Stage 1.")
lines.append(f"- Tokens over all {nc} debug calls: input {tot_in}, output {tot_out}. "
             f"Average per call: input {avg_in:.0f}, output {avg_out:.0f}.")
lines.append(f"- Measured cost per call: ${cost_per_call:.6f}.")
lines.append(f"- Estimated full-plan cost at measured per-call cost: MBPP-only path (638 calls) ${est_mbpp:.3f}; "
             f"HumanEval fallback path (802 calls) ${est_he:.3f}. These use the debug averages, which may differ on the full set.")
lines.append("\n## Real first attempts\n")
lines.append("| task | passed | reason |\n|---|---|---|")
for r in first_rows:
    lines.append(f"| {r['task_id']} | {r['passed']} | {r['reason']} |")
lines.append("\n## Retries (real failures and forced-failure checks)\n")
lines.append("| task | forced | arm | attempt | passed | reason | identical to previous attempt | feedback |\n|---|---|---|---|---|---|---|---|")
prev_code = {tid: first_results[tid]["code"] for tid in real}
for r in rows:
    if r["phase"] == "first":
        continue
    prev = prev_code.get(r["task_id"])
    if r["forced"]:
        prev = [s for s in [f"def {T[r['task_id']]['entry_point']}(*args):\n    return None\n"]][0]
    same = (r["code"].strip() == (prev or "").strip())
    fb = (r["feedback"] or "").replace("|", "/").replace("\n", " ")
    lines.append(f"| {r['task_id']} | {r['forced']} | {r['arm']} | {r['attempt']} | {r['passed']} | {r['reason']} | {same} | {fb} |")
n_retry = sum(1 for r in rows if r["phase"] != "first")
n_same = sum(1 for r in rows if r["phase"] != "first" and r["code"].strip() == ((prev_code.get(r["task_id"]) or "").strip() if not r["forced"] else f"def {T[r['task_id']]['entry_point']}(*args):\n    return None\n".strip()))
lines.append(f"\nRetries identical to the previous attempt: {n_same} of {n_retry}. Identical retries mean the arm adds no new program.")
(OUT / "debug_summary.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines[:9]))
print("retry rows:", sum(1 for r in rows if r['phase'] != 'first'))
