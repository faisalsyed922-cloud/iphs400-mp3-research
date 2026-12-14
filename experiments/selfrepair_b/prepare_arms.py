"""Setup for the Run B arms (no model calls).

For each Stage-1 failure:
- section 2a tasks: quoted input q = first failing PLUS input of the Stage-1 program (per-input outcomes).
  q is excluded from scoring for every attempt on that task, in all three arms.
- non-2a tasks: q = None, standard scoring.
The shared first attempt is re-scored with the final exclusion. Writes results/run-B/arms_setup.json.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from evalplus.data import get_mbpp_plus  # noqa: E402
import mbpp_scorer as S  # noqa: E402

ROOT = HERE.parents[1] / "results" / "run-B"
T = get_mbpp_plus()
F = json.load(open(ROOT / "stage1_failures.json"))["failures"]
code_of = {json.loads(l)["task_id"]: json.loads(l)["code"] for l in open(ROOT / "stage1_calls.jsonl")}
setup = []
problems = []
for f in F:
    tid = f["task_id"]
    t = T[tid]
    nb = len(t["base_input"])
    q = None
    if f["passes_original_assertions"]:
        r = S.run_outcomes(code_of[tid], t)
        if "outcomes" not in r:
            problems.append((tid, r.get("error")))
            setup.append({"task_id": tid, "two_a": True, "quoted": None, "error": r.get("error")})
            continue
        bad_plus = [o["i"] for o in r["outcomes"] if o["i"] >= nb and o["status"] != "ok"]
        if not bad_plus:
            problems.append((tid, "no failing plus input"))
            setup.append({"task_id": tid, "two_a": True, "quoted": None, "error": "no failing plus input"})
            continue
        q = bad_plus[0]
    rescored = S.score_program(code_of[tid], t, exclude=q)
    setup.append({"task_id": tid, "two_a": f["passes_original_assertions"], "quoted": q,
                  "quoted_status": (next((o["status"] for o in r["outcomes"] if o["i"] == q), None) if q is not None else None),
                  "first_passes_under_final_scoring": rescored["passed"],
                  "first_reason_final": rescored["reason"], "error": None})

(ROOT / "arms_setup.json").write_text(json.dumps(setup, indent=1))
n2a = sum(1 for s in setup if s["two_a"])
print("tasks:", len(setup), " 2a:", n2a, " non-2a:", len(setup) - n2a)
print("problems:", problems)
print("first attempt passes under final scoring:", sum(1 for s in setup if s.get("first_passes_under_final_scoring")))
print("quoted status counts:", {k: sum(1 for s in setup if s.get("quoted_status") == k) for k in set(s.get("quoted_status") for s in setup if s.get("quoted_status"))})
print("min plus inputs among 2a (after exclusion):", min(len(T[s['task_id']]['plus_input']) - 1 for s in setup if s['two_a'] and s.get('quoted') is not None))
