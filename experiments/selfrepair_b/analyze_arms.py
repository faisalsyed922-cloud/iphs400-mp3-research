"""Analysis of Run B retry arms (no model calls). Reads results/run-B/arms_setup.json, arms_calls.jsonl.
Writes results/run-B/arms_summary.md.

Paired difference X - Y on a task set S (N tasks): b = tasks solved by X only, c = by Y only, m = b + c.
D = (b - c) / N. Exact two-sided McNemar p for b vs c. CI for D: Wilson 95% on p = b/m, mapped to (2p - 1) * m / N.
That is an approximation (Wilson on the discordant split), not an exact CI for D [VERIFY against a reference].
"""
import json, math, pathlib
from math import comb
ROOT = pathlib.Path(__file__).resolve().parents[2] / "results" / "run-B"
setup = {s["task_id"]: s for s in json.load(open(ROOT / "arms_setup.json"))}
rows = [json.loads(l) for l in open(ROOT / "arms_calls.jsonl")]
summary = next((r for r in rows if r.get("summary")), {})
attempts = [r for r in rows if "arm" in r and r["arm"] in ("A", "B", "C")]
solved_at_1 = {r["task_id"] for r in rows if r.get("solved_at_1")}
tids = sorted(setup, key=lambda s: int(s.split("/")[1]))
N_ALL = len(tids)
two_a = {t for t in tids if setup[t]["two_a"]}
non2a = set(tids) - two_a

def solved(arm, tid):
    if tid in solved_at_1:
        return True
    return any(a["passed"] for a in attempts if a["arm"] == arm and a["task_id"] == tid)

S = {arm: {t: solved(arm, t) for t in tids} for arm in "ABC"}

def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)

def mcnemar_p(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)

def paired(X, Y, subset):
    tasks = sorted(subset, key=lambda s: int(s.split("/")[1]))
    N = len(tasks)
    b = sum(1 for t in tasks if S[X][t] and not S[Y][t])
    c = sum(1 for t in tasks if S[Y][t] and not S[X][t])
    m = b + c
    D = (b - c) / N
    if m == 0:
        lo = hi = 0.0
    else:
        plo, phi = wilson(b, m)
        lo, hi = (2 * plo - 1) * m / N, (2 * phi - 1) * m / N
    return {"N": N, "X_solved": sum(S[X][t] for t in tasks), "Y_solved": sum(S[Y][t] for t in tasks),
            "b": b, "c": c, "D_pp": 100 * D, "lo_pp": 100 * lo, "hi_pp": 100 * hi, "p": mcnemar_p(b, c)}

def fmt(r, X, Y):
    return (f"{X} vs {Y}: N={r['N']}; {X} solved {r['X_solved']}, {Y} solved {r['Y_solved']}; "
            f"discordant {X}-only {r['b']}, {Y}-only {r['c']}; difference {X}-{Y} = {r['D_pp']:+.1f} pp, "
            f"95% CI {r['lo_pp']:+.1f} to {r['hi_pp']:+.1f} pp; exact McNemar p = {r['p']:.3f}")

def h1(r):
    if r["lo_pp"] > -10:
        if r["hi_pp"] < 0:
            return "REFUTED (upper bound below 0)"
        return "SUPPORTED as non-inferior at 10 pp (lower bound above -10)"
    if r["hi_pp"] < 0:
        return "REFUTED (upper bound below 0)"
    return "INCONCLUSIVE"

lines = ["# Run B retry arms: summary\n",
         "Same 65 tasks in every arm. Solved = any attempt in the arm passes under final scoring, or the shared first attempt passes.\n",
         f"- Haiku calls used in arms: {summary.get('calls')} of 390. Spend ${summary.get('usd', 0):.4f}. Error: {summary.get('error') or 'none'}.",
         f"- Tasks: {N_ALL} (section 2a: {len(two_a)}; non-2a: {len(non2a)}). Solved at attempt 1 under final scoring: {len(solved_at_1)}.",
         ""]
lines.append("## Per-arm\n")
lines.append("| arm | solved (of 65) | retries | retries near-identical (ratio ≥ 0.95 or identical) | mean ratio | input tokens | output tokens |")
lines.append("|---|---|---|---|---|---|---|")
for arm in "ABC":
    rs = [a for a in attempts if a["arm"] == arm]
    n_near = sum(1 for a in rs if a["near_identical"])
    mean_ratio = (sum(a["ratio"] for a in rs) / len(rs)) if rs else float("nan")
    lines.append(f"| {arm} | {sum(S[arm].values())} | {len(rs)} | {n_near}/{len(rs)} ({(100*n_near/len(rs)) if rs else 0:.0f}%) | {mean_ratio:.3f} | "
                 f"{sum(a.get('input_tokens', 0) for a in rs)} | {sum(a.get('output_tokens', 0) for a in rs)} |")
lines.append("")
lines.append("Token columns are not logged in arms_calls.jsonl; see note below.\n")

lines.append("## Paired comparisons\n")
pairs = [("B", "A"), ("B", "C"), ("A", "C")]
res_all = {}
for X, Y in pairs:
    r = paired(X, Y, set(tids)); res_all[(X, Y)] = r
    lines.append(f"- All 65: {fmt(r, X, Y)}")
lines.append("")
lines.append("### Section 2a reporting (user decision): A vs C with and without 2a tasks\n")
r_no2a = paired("A", "C", non2a)
lines.append(f"- Without the 53 section 2a tasks (non-2a only): {fmt(r_no2a, 'A', 'C')}")
r_2a_only = paired("A", "C", two_a)
lines.append(f"- Section 2a tasks only: {fmt(r_2a_only, 'A', 'C')}")
lines.append(f"- All 65: {fmt(res_all[('A','C')], 'A', 'C')}")
lines.append("")
lines.append("### B vs A also split by section 2a\n")
lines.append(f"- Without 2a: {fmt(paired('B', 'A', non2a), 'B', 'A')}")
lines.append(f"- 2a only: {fmt(paired('B', 'A', two_a), 'B', 'A')}")
lines.append("")
r_h1 = res_all[("B", "A")]
lines.append(f"## H1 classification (B vs A, all 65, margin -10 pp)\n\n**{h1(r_h1)}**\n")
lines.append(f"Discordant-pair count for B vs A: {r_h1['b']} + {r_h1['c']} = {r_h1['b'] + r_h1['c']}.\n")

# near-identical proportion among retries, plus identical-to-previous check
lines.append("## Note on token counts\n")
lines.append("Per-attempt token usage is in the raw rows of arms_calls.jsonl when present; see the per-call cost in the summary row.\n")
(ROOT / "arms_summary.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
