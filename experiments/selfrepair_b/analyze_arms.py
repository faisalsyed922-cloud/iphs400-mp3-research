"""Run B arm analysis (no model calls). Reads arms_data.load(); writes results/run-B/arms_summary.md.
CIs: percentile bootstrap over tasks (ci_methods.boot_ci), B = 20000, seed 0 (primary).
Superseded Wilson-on-discordant-split CI is listed for transparency only. McNemar p-values are exact (binomial)."""
import math, pathlib, sys
from math import comb
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import arms_data as AD
import ci_methods as M
D = AD.load()
ROOT = AD.ROOT


def mcnemar_p(b, c):
    m = b + c
    if m == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(m, i) for i in range(k + 1)) / 2 ** m)


def compare(X, Y, subset):
    tasks, d = AD.diffs(D, X, Y, subset)
    N = len(tasks)
    b = sum(1 for x in d if x == 1)
    c = sum(1 for x in d if x == -1)
    point, lo, hi = M.boot_ci(d, B=20000, seed=0)
    _, slo, shi = M.wilson_mapped(d)
    return {"N": N, "X": sum(1 for t in tasks if D["S"][X][t]), "Y": sum(1 for t in tasks if D["S"][Y][t]),
            "b": b, "c": c, "point": point, "lo": lo, "hi": hi, "sd": M.boot_sd_analytic(d),
            "p": mcnemar_p(b, c), "sup_lo": slo, "sup_hi": shi}


def fmt(r, X, Y):
    p = "p < 0.001" if r["p"] < 0.001 else f"p = {r['p']:.3f}"
    return (f"{X} vs {Y} (N={r['N']}): {X} solved {r['X']}, {Y} solved {r['Y']}; discordant {X}-only {r['b']}, {Y}-only {r['c']}; "
            f"difference {X}-{Y} = {r['point']:+.1f} pp, 95% bootstrap CI {r['lo']:+.1f} to {r['hi']:+.1f} pp; exact McNemar {p}")


def h1(r):
    if r["hi"] < 0:
        return "REFUTED (upper bound below 0)"
    if r["lo"] > -10:
        return "SUPPORTED as non-inferior at the 10 pp margin (lower bound above -10 pp)"
    return "INCONCLUSIVE"


tids = D["tids"]; two_a = D["two_a"]; non2a = D["non2a"]
atts = D["attempts"]
arm_stats = {}
for arm in "ABC":
    rs = [a for a in atts if a["arm"] == arm]
    n_near = sum(1 for a in rs if a["near_identical"])
    arm_stats[arm] = (sum(D["S"][arm].values()), len(rs), n_near, sum(a["ratio"] for a in rs) / len(rs))

L = []
L.append("# Run B retry arms: summary\n")
L.append("Same 65 tasks in every arm. Solved = the shared first attempt passes under final scoring, or any attempt in that arm passes.\n")
L.append("- **Total Haiku requests, run B: 734** (debug 19 incl. probe, Stage 1 378, arms 327, reruns 10). Breakdown in `results/run-B/call_accounting.md`.")
L.append(f"- Haiku calls in arms: {D['arms_summary'].get('calls')} (original run; 1 more call from a failed rerun attempt was not logged). "
         f"Reruns: {D['rerun_summary'].get('calls')} logged (approved cap 9 + 1 for Mbpp/748; 1 earlier call lost, not logged). Spend: ${D['arms_summary'].get('usd', 0) + D['rerun_summary'].get('usd', 0):.4f}.")
L.append(f"- Error stops: arms {D['arms_summary'].get('error') or 'none'}; reruns {D['rerun_summary'].get('error') or 'none'}.")
L.append(f"- Tasks: {len(tids)} (section 2a: {len(two_a)}; non-2a: {len(non2a)}). Solved at attempt 1 under final scoring: {len(D['solved_at_1'])}.")
L.append(f"- Reruns superseding original rows: {len(D['superseded'])} (see table below). All 9 affected attempts were rerun; 1 earlier call was lost (not logged).\n")

L.append("## Per arm\n")
L.append("| arm | solved (of 65) | retries | near-identical retries (ratio ≥ 0.95 or identical) | mean similarity ratio |")
L.append("|---|---|---|---|---|")
for arm in "ABC":
    s, nr, nn, mr = arm_stats[arm]
    L.append(f"| {arm} | {s} | {nr} | {nn}/{nr} ({100*nn/nr:.0f}%) | {mr:.3f} |")
L.append("")
tok = {arm: (sum(a.get("input_tokens", 0) for a in atts if a["arm"] == arm),
             sum(a.get("output_tokens", 0) for a in atts if a["arm"] == arm)) for arm in "ABC"}
L.append("Tokens per arm (input / output, all logged attempts): " + "; ".join(f"{arm} {tok[arm][0]} / {tok[arm][1]}" for arm in "ABC") + ".\n")

L.append("## Paired comparisons (primary CI: percentile bootstrap over tasks)\n")
res = {}
for X, Y in [("B", "A"), ("B", "C"), ("A", "C")]:
    res[(X, Y)] = compare(X, Y, set(tids))
    L.append(f"- All 65: {fmt(res[(X, Y)], X, Y)}")
L.append("")
L.append("### Section 2a split (A vs C is the user-requested split)\n")
L.append(f"- Without 2a (12 tasks): {fmt(compare('A', 'C', non2a), 'A', 'C')}")
L.append(f"- 2a only (53 tasks): {fmt(compare('A', 'C', two_a), 'A', 'C')}")
L.append(f"- Without 2a (12 tasks), B vs A: {fmt(compare('B', 'A', non2a), 'B', 'A')}")
L.append(f"- 2a only (53 tasks), B vs A: {fmt(compare('B', 'A', two_a), 'B', 'A')}")
L.append("")
r = res[("B", "A")]
L.append(f"## H1 classification (B vs A, all 65, bootstrap CI, margin -10 pp)\n\n**{h1(r)}**\n")
L.append(f"Discordant pairs for B vs A: {r['b']} B-only, {r['c']} A-only.\n")

L.append("## SUPERSEDED: DO NOT CITE. Wilson-on-discordant-split intervals (conditional on m, boundary artifact at b = 0)\n")
L.append("These numbers were computed with an incorrect method and are retained only to document the correction. Do not use them in any report or paper. The bootstrap intervals above are the only intervals to cite.\n")
L.append("| comparison | point (pp) | superseded CI (pp) | bootstrap CI (pp) |")
L.append("|---|---|---|---|")
for X, Y in [("B", "A"), ("B", "C"), ("A", "C")]:
    r = res[(X, Y)]
    L.append(f"| {X} − {Y} | {r['point']:+.1f} | {r['sup_lo']:+.1f} to {r['sup_hi']:+.1f} | {r['lo']:+.1f} to {r['hi']:+.1f} |")
L.append("")

L.append("## Reruns (superseded rows: arm A attempt 3 with the load-error feedback bug)\n")
L.append("| task | original passed | rerun passed | rerun reason |")
L.append("|---|---|---|---|")
rer = {(a["task_id"], a["arm"], a["attempt"]): a for a in atts if a.get("rerun")}
for s_ in D["superseded"]:
    rr = rer[(s_["task_id"], s_["arm"], s_["attempt"])]
    L.append(f"| {s_['task_id']} | {s_['original_passed']} | {rr['passed']} | {rr['reason']} |")
L.append("")
(ROOT / "arms_summary.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
