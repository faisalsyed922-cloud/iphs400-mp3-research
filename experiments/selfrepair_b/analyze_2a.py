"""Local check (no model calls): for each Stage-1 section-2a task, where does the stage-1 program first fail,
and does any scoring input remain once the first failing PLUS input is excluded?"""
import json, pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from evalplus.data import get_mbpp_plus  # noqa
T = get_mbpp_plus()
ROOT = HERE.parents[1] / "results" / "run-B"
F = json.load(open(ROOT / "stage1_failures.json"))["failures"]
code_of = {json.loads(l)["task_id"]: json.loads(l)["code"] for l in open(ROOT / "stage1_calls.jsonl")}
RUN = r'''
import base64, copy, json, pickle, sys
CAND = {cand!r}; CANON = {canon!r}; ENTRY = {entry!r}
INPUTS = pickle.loads(base64.b64decode({inp!r}))
ns1 = {{}}; exec(CANON, ns1); canon = ns1[ENTRY]
ns2 = {{}}
try:
    exec(CAND, ns2); cand = ns2[ENTRY]
except BaseException as e:
    print("__R__" + json.dumps({{"load_fail": True}})); sys.exit(0)
fails = []
for i, a in enumerate(INPUTS):
    exp = canon(*copy.deepcopy(a))
    try: got = cand(*copy.deepcopy(a))
    except BaseException as e: got = "EXC:" + type(e).__name__
    try: ok = (got == exp)
    except Exception: ok = False
    if not ok: fails.append(i)
print("__R__" + json.dumps({{"fails": fails}}))
'''
def fails_for(task, code):
    inputs = list(task["base_input"]) + list(task["plus_input"])
    import base64, pickle
    script = RUN.format(cand=code, canon=task["canonical_solution"], entry=task["entry_point"],
                        inp=base64.b64encode(pickle.dumps(inputs)).decode())
    p = subprocess.run([sys.executable, "-I", "-"], input=script, capture_output=True, text=True, timeout=90)
    for ln in p.stdout.splitlines():
        if ln.startswith("__R__"):
            return json.loads(ln[5:])
    return {"error": p.stderr[-200:]}
out = []
for f in F:
    if not f["passes_original_assertions"]:
        continue
    tid = f["task_id"]; t = T[tid]; nb = len(t["base_input"]); npl = len(t["plus_input"])
    try:
        r = fails_for(t, code_of[tid])
    except subprocess.TimeoutExpired:
        r = {"error": "timeout"}
    fl = r.get("fails", [])
    first = fl[0] if fl else None
    first_kind = None if first is None else ("base" if first < nb else "plus")
    rest = [i for i in fl if i != first]
    out.append({"task_id": tid, "n_base": nb, "n_plus": npl, "fails": fl[:10], "n_fails": len(fl),
                "first_fail": first, "first_kind": first_kind,
                "first_plus_fail": next((i for i in fl if i >= nb), None),
                "fails_remaining_after_excluding_first_plus": None,
                "error": r.get("error")})
# after excluding first failing PLUS input, does any failure remain? (only 2a tasks)
for o in out:
    fp = o["first_plus_fail"]
    if fp is None:
        o["fails_remaining_after_excluding_first_plus"] = "no plus failure"
    else:
        o["fails_remaining_after_excluding_first_plus"] = [i for i in o["fails"] if i != fp]
(ROOT / "analysis_2a_inputs.json").write_text(json.dumps(out, indent=1))
from collections import Counter
print("2a tasks:", len(out))
print("first failure kind:", Counter(o["first_kind"] for o in out))
print("tasks with no plus failure:", sum(1 for o in out if o["first_plus_fail"] is None))
print("errors:", sum(1 for o in out if o["error"]))
print("min n_plus:", min(o["n_plus"] for o in out), " n_plus==1:", sum(1 for o in out if o["n_plus"] <= 1))
print("tasks with 0 failures left after excluding first plus failure:",
      sum(1 for o in out if isinstance(o["fails_remaining_after_excluding_first_plus"], list) and len(o["fails_remaining_after_excluding_first_plus"]) == 0))
print("tasks with a plus failure but NO other failure remaining:", [o["task_id"] for o in out if isinstance(o["fails_remaining_after_excluding_first_plus"], list) and not o["fails_remaining_after_excluding_first_plus"]][:20])
