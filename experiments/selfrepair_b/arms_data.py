"""Shared loader for Run B arm outcomes. Applies the rerun override for the affected arm-A attempt-3 calls."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2] / "results" / "run-B"


def load():
    setup = {s["task_id"]: s for s in json.load(open(ROOT / "arms_setup.json"))}
    tids = sorted(setup, key=lambda s: int(s.split("/")[1]))
    rows = [json.loads(l) for l in open(ROOT / "arms_calls.jsonl")]
    rerun = {}
    rerun_files = [ROOT / "arms_calls_rerun.jsonl", ROOT / "arms_calls_rerun_748.jsonl"]
    for p_ in rerun_files:
        if p_.exists():
            for l in open(p_):
                r = json.loads(l)
                if "task_id" in r:
                    rerun[(r["task_id"], r["arm"], r["attempt"])] = r
    p = ROOT / "arms_calls_rerun.jsonl"
    attempts = []
    superseded = []
    for r in rows:
        if r.get("arm") not in ("A", "B", "C"):
            continue
        key = (r["task_id"], r["arm"], r["attempt"])
        if key in rerun:
            superseded.append({"task_id": r["task_id"], "arm": r["arm"], "attempt": r["attempt"],
                               "original_passed": r["passed"], "original_feedback": r["feedback"]})
            attempts.append(dict(rerun[key], rerun=True))
        else:
            attempts.append(dict(r, rerun=False))
    solved_at_1 = {r["task_id"] for r in rows if r.get("solved_at_1")}
    summary = next((r for r in rows if r.get("summary")), {})
    rsum = {"calls": 0, "usd": 0.0, "error": None}
    for p_ in rerun_files:
        if p_.exists():
            for l in open(p_):
                r = json.loads(l)
                if r.get("summary"):
                    rsum["calls"] += r.get("calls", 0); rsum["usd"] += r.get("usd", 0.0)
                    rsum["error"] = rsum["error"] or r.get("error")
    S = {}
    for arm in "ABC":
        S[arm] = {}
        for t in tids:
            S[arm][t] = (t in solved_at_1) or any(a["passed"] for a in attempts
                                                 if a["arm"] == arm and a["task_id"] == t)
    two_a = {t for t in tids if setup[t]["two_a"]}
    return {"setup": setup, "tids": tids, "two_a": two_a, "non2a": set(tids) - two_a,
            "attempts": attempts, "S": S, "solved_at_1": solved_at_1, "superseded": superseded,
            "arms_summary": summary, "rerun_summary": rsum}


def diffs(D, X, Y, subset):
    """Per-task paired differences X - Y in {-1, 0, 1} over subset (sorted)."""
    tasks = sorted(subset, key=lambda s: int(s.split("/")[1]))
    return tasks, [int(D["S"][X][t]) - int(D["S"][Y][t]) for t in tasks]
