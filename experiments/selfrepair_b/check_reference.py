"""Gate check before any model call: canonical (reference) solutions must all pass our scorer.

Negative controls: a stub that returns None, and an empty program, must fail every task.
Writes results/run-B/reference_check.json. Makes no model calls.
"""
import json
import pathlib
import sys

from evalplus.data import get_mbpp_plus

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from mbpp_scorer import score_program  # noqa: E402

tasks = get_mbpp_plus()
rows = []
for tid, t in tasks.items():
    rows.append((tid, t))

ref_fail, stub_pass, empty_pass = [], [], []
for tid, t in rows:
    r = score_program(t["canonical_solution"], t)
    if not r["passed"]:
        ref_fail.append({"task_id": tid, "reason": r["reason"], "fail_index": r["fail_index"]})
    stub = f"def {t['entry_point']}(*args):\n    return None\n"
    if score_program(stub, t)["passed"]:
        stub_pass.append(tid)
    if score_program("", t)["passed"]:
        empty_pass.append(tid)

result = {
    "n_tasks": len(rows),
    "reference_passed": len(rows) - len(ref_fail),
    "reference_failed": ref_fail,
    "stub_control_passed": stub_pass,
    "empty_control_passed": empty_pass,
    "gate_ok": (not ref_fail) and (not stub_pass) and (not empty_pass),
}
out = pathlib.Path(__file__).resolve().parents[2] / "results" / "run-B" / "reference_check.json"
out.write_text(json.dumps(result, indent=2))
print(json.dumps({k: v for k, v in result.items() if k not in ("reference_failed",)}, indent=2))
print("reference_failed (first 20):", ref_fail[:20])
