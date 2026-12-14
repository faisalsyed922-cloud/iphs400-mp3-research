"""Rerun the quoted-input search for Mbpp/765 alone with a longer total limit (many inputs hang for 10 s each).
Updates results/run-B/arms_setup.json in place. No model calls."""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from evalplus.data import get_mbpp_plus
import mbpp_scorer as S
ROOT = HERE.parents[1] / "results" / "run-B"
T = get_mbpp_plus()
tid = "Mbpp/765"
code = {json.loads(l)["task_id"]: json.loads(l)["code"] for l in open(ROOT / "stage1_calls.jsonl")}[tid]
r = S.run_outcomes(code, T[tid], total_s=1500)
if "outcomes" not in r:
    raise SystemExit(f"still no outcomes: {r}")
nb = len(T[tid]["base_input"])
bad = [o for o in r["outcomes"] if o["i"] >= nb and o["status"] != "ok"]
print("non-ok inputs:", len(bad), "of", len(r["outcomes"]), "; statuses:", sorted(set(o["status"] for o in bad)))
q = bad[0]["i"]
rescored = S.score_program(code, T[tid], exclude=q)
setup = json.load(open(ROOT / "arms_setup.json"))
for s in setup:
    if s["task_id"] == tid:
        s.update(error=None, quoted=q, quoted_status=bad[0]["status"],
                 first_passes_under_final_scoring=rescored["passed"], first_reason_final=rescored["reason"])
json.dump(setup, open(ROOT / "arms_setup.json", "w"), indent=1)
print("765 quoted index", q, "status", bad[0]["status"], "first passes under final scoring:", rescored["passed"], rescored["reason"])
