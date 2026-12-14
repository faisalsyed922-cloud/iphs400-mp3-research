"""Rerun the 9 arm-A attempt-3 calls whose feedback hit the load-error bug (approved: max 9 Haiku calls).
Attempt 2 is unchanged. Attempt 3 uses the same prompt builder with the corrected feedback.
Writes results/run-B/arms_calls_rerun.jsonl. The rerun row supersedes the original attempt-3 row in analysis."""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from evalplus.data import get_mbpp_plus
import harness as H
ROOT = HERE.parents[1] / "results" / "run-B"
out = ROOT / "arms_calls_rerun.jsonl"
if out.exists():
    raise SystemExit("rerun file exists: refusing to overwrite")
T = get_mbpp_plus()
rows = [json.loads(l) for l in open(ROOT / "arms_calls.jsonl")]
setup = {s["task_id"]: s for s in json.load(open(ROOT / "arms_setup.json"))}
affected = [r for r in rows if r.get("arm") == "A" and r.get("two_a") and r.get("attempt") == 3
            and (r.get("feedback") or "").startswith("The code did not produce")]
budget = H.Budget(max_calls=8, max_usd=10.0)  # 1 call already spent by a failed first run (result not logged); 8 remain of the 9 approved
log = open(out, "w")
error = None
try:
    for orig in affected:
        tid = orig["task_id"]
        a2 = next(r for r in rows if r.get("arm") == "A" and r["task_id"] == tid and r.get("attempt") == 2)
        s = setup[tid]
        t = dict(T[tid], exclude=s["quoted"], quoted=s["quoted"])
        fb = H.quoted_input_feedback(a2["code"], t, s["quoted"])
        a = H.model_attempt(t, "A", 3, a2["code"], fb, H.T_RETRY, H.anthropic_call, budget)
        sim = H.similarity(a["code"], a2["code"])
        row = {"task_id": tid, "arm": "A", "attempt": 3, "two_a": True, "quoted": s["quoted"],
               "superseded_original_passed": orig["passed"], "passed": a["passed"], "reason": a["reason"],
               "input_tokens": a["input_tokens"], "output_tokens": a["output_tokens"], "cost_usd": a["cost_usd"],
               "ratio": sim["ratio"], "identical": sim["identical"], "near_identical": sim["near_identical"],
               "feedback": fb, "code": a["code"], "response": a["response"]}
        log.write(json.dumps(row) + "\n"); log.flush()
        print(tid, "orig", orig["passed"], "rerun", a["passed"], a["reason"], flush=True)
except Exception as e:
    error = f"{type(e).__name__}: {str(e)[:300]}"
finally:
    log.write(json.dumps({"summary": True, "calls": budget.calls, "usd": budget.usd, "error": error}) + "\n")
    log.close()
print("calls", budget.calls, "usd", round(budget.usd, 5), "error", error)
