"""Run B retry arms A, B, C on the Stage-1 failing set (65 tasks), up to 2 retries per arm. Cap 390 Haiku calls.
Same tasks in every arm. Tasks whose shared first attempt passes under the final scoring get no retries (solved at attempt 1).
Writes results/run-B/arms_calls.jsonl. No reviewer calls. Analysis is in analyze_arms.py."""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from evalplus.data import get_mbpp_plus
import harness as H
ROOT = HERE.parents[1] / "results" / "run-B"
out_path = ROOT / "arms_calls.jsonl"
if out_path.exists():
    raise SystemExit("arms_calls.jsonl exists: refusing to overwrite")
T = get_mbpp_plus()
setup = {s["task_id"]: s for s in json.load(open(ROOT / "arms_setup.json"))}
code_of = {json.loads(l)["task_id"]: json.loads(l)["code"] for l in open(ROOT / "stage1_calls.jsonl")}
tids = sorted(setup, key=lambda s: int(s.split("/")[1]))
budget = H.Budget(max_calls=390, max_usd=10.0)
log = open(out_path, "w")
error = None
try:
    for tid in tids:
        s = setup[tid]
        t = dict(T[tid], exclude=s["quoted"], quoted=s["quoted"] if s["two_a"] else None)
        if s.get("first_passes_under_final_scoring"):
            log.write(json.dumps({"task_id": tid, "arm": "none", "solved_at_1": True}) + "\n")
            log.flush()
            continue
        first = {"arm": "first", "attempt": 1, "passed": False, "code": code_of[tid], "feedback": None}
        for arm in ["A", "B", "C"]:
            atts = H.solve_with_retries(t, arm, first, H.anthropic_call, budget, max_retries=2)
            for a in atts[1:]:
                row = {"task_id": tid, "arm": arm, "attempt": a["attempt"], "two_a": s["two_a"],
                       "quoted": s["quoted"], "passed": a["passed"], "reason": a["reason"],
                       "input_tokens": a["input_tokens"], "output_tokens": a["output_tokens"],
                       "cost_usd": a["cost_usd"], "ratio": a["ratio"], "identical": a["identical"],
                       "near_identical": a["near_identical"], "feedback": a["feedback"],
                       "code": a["code"], "response": a["response"]}
                log.write(json.dumps(row) + "\n"); log.flush()
        print(tid, "done; calls so far", budget.calls, flush=True)
except Exception as e:
    error = f"{type(e).__name__}: {str(e)[:300]}"
finally:
    log.write(json.dumps({"summary": True, "calls": budget.calls, "usd": budget.usd, "error": error}) + "\n")
    log.close()
print("calls", budget.calls, "usd", round(budget.usd, 4), "error", error)
