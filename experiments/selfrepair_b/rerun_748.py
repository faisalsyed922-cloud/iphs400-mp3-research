"""Single rerun of arm A attempt 3 for Mbpp/748 (approved: 1 Haiku call). Corrected load-error feedback.
Writes results/run-B/arms_calls_rerun_748.jsonl. Loader merges it with arms_calls_rerun.jsonl."""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from evalplus.data import get_mbpp_plus
import harness as H
ROOT = HERE.parents[1] / "results" / "run-B"
out = ROOT / "arms_calls_rerun_748.jsonl"
if out.exists():
    raise SystemExit("exists")
tid = "Mbpp/748"
T = get_mbpp_plus()
rows = [json.loads(l) for l in open(ROOT / "arms_calls.jsonl")]
orig = next(r for r in rows if r.get("arm") == "A" and r["task_id"] == tid and r.get("attempt") == 3)
a2 = next(r for r in rows if r.get("arm") == "A" and r["task_id"] == tid and r.get("attempt") == 2)
setup = {s["task_id"]: s for s in json.load(open(ROOT / "arms_setup.json"))}
s = setup[tid]
t = dict(T[tid], exclude=s["quoted"], quoted=s["quoted"])
fb = H.quoted_input_feedback(a2["code"], t, s["quoted"])
budget = H.Budget(max_calls=1, max_usd=10.0)
err = None
log = open(out, "w")
try:
    a = H.model_attempt(t, "A", 3, a2["code"], fb, H.T_RETRY, H.anthropic_call, budget)
    sim = H.similarity(a["code"], a2["code"])
    row = {"task_id": tid, "arm": "A", "attempt": 3, "two_a": True, "quoted": s["quoted"],
           "superseded_original_passed": orig["passed"], "passed": a["passed"], "reason": a["reason"],
           "input_tokens": a["input_tokens"], "output_tokens": a["output_tokens"], "cost_usd": a["cost_usd"],
           "ratio": sim["ratio"], "identical": sim["identical"], "near_identical": sim["near_identical"],
           "feedback": fb, "code": a["code"], "response": a["response"]}
    log.write(json.dumps(row) + "\n")
except Exception as e:
    err = f"{type(e).__name__}: {str(e)[:300]}"
finally:
    log.write(json.dumps({"summary": True, "calls": budget.calls, "usd": budget.usd, "error": err}) + "\n")
    log.close()
print("748 orig", orig["passed"], "rerun", row["passed"] if err is None else None, "calls", budget.calls, "err", err)
