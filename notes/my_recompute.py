# My own recompute of the abstract numbers, straight from the raw rows.
import json
def rows(path): return [json.loads(l) for l in open(path) if l.strip()]
s1 = rows("results/run-B/stage1_calls.jsonl")
arms = [r for r in rows("results/run-B/arms_calls.jsonl") if r.get("arm") in ("A","B","C") and isinstance(r.get("attempt"), int)]
at_one = {"Mbpp/294", "Mbpp/622", "Mbpp/771"}   # pass on the shared first attempt under final scoring
print("stage1 tasks:", len({r["task_id"] for r in s1}))
print("stage1 failed:", sum(1 for r in s1 if not r["passed"]))
solved = {a: {r["task_id"] for r in arms if r["arm"] == a and r["passed"]} | at_one for a in "ABC"}
for a in "ABC": print("solved", a, len(solved[a]), "of 65")
b_only = len(solved["B"] - solved["A"]); a_only = len(solved["A"] - solved["B"])
print("B-only", b_only, "A-only", a_only, "B-A pp", round(100*(len(solved["B"]) - len(solved["A"]))/65, 1))
B = [r for r in arms if r["arm"] == "B"]
print("B near-identical", sum(1 for r in B if r.get("near_identical")), "of", len(B))
print("2a tasks with retry rows", len({r["task_id"] for r in arms if r.get("two_a")}))
print("A tasks given a held-out input", len({r["task_id"] for r in arms if r["arm"] == "A" and r.get("quoted") is not None}))
