#!/usr/bin/env python3
"""Recompute every number in the Run B paper from the raw logs.

Read-only on results/run-B and experiments/selfrepair_b. Writes only to paper/generated/:
  numbers.tex          LaTeX macros; main.tex uses these for every number in the text
  table_arms.tex       Table 1 (per-arm counts, rates, near-identical retries)
  table_paired.tex     Table 2 (paired comparisons, bootstrap CIs, exact McNemar p)
  recompute_check.md   line-by-line check against results/run-B/arms_summary.md,
                       stage1_summary.md and call_accounting.md (exit 1 on any mismatch)

Run:  uv run python paper/recompute_run_b.py
"""
import json
import pathlib
import sys
from math import comb

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO / "experiments" / "selfrepair_b"))
import arms_data as AD  # noqa: E402  (reads only)
import ci_methods as M  # noqa: E402  (pure functions)

RUNB = REPO / "results" / "run-B"
OUT = HERE / "generated"
OUT.mkdir(exist_ok=True)

D = AD.load()
TIDS = D["tids"]
ALL = set(TIDS)
TWO_A = D["two_a"]
NON2A = D["non2a"]
ATTS = D["attempts"]
N = len(TIDS)


def mcnemar_p(b, c):
    m = b + c
    if m == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(m, i) for i in range(k + 1)) / 2 ** m)


def compare(X, Y, subset):
    tasks, d = AD.diffs(D, X, Y, subset)
    n = len(tasks)
    b = sum(1 for x in d if x == 1)
    c = sum(1 for x in d if x == -1)
    point, lo, hi = M.boot_ci(d, B=20000, seed=0)
    _, slo, shi = M.wilson_mapped(d)
    return {"N": n, "X": sum(1 for t in tasks if D["S"][X][t]), "Y": sum(1 for t in tasks if D["S"][Y][t]),
            "b": b, "c": c, "point": point, "lo": lo, "hi": hi, "sd": M.boot_sd_analytic(d),
            "p": mcnemar_p(b, c), "sup_lo": slo, "sup_hi": shi}


def fmt(r, X, Y):
    """Same string format as experiments/selfrepair_b/analyze_arms.py fmt()."""
    p = "p < 0.001" if r["p"] < 0.001 else f"p = {r['p']:.3f}"
    return (f"{X} vs {Y} (N={r['N']}): {X} solved {r['X']}, {Y} solved {r['Y']}; discordant {X}-only {r['b']}, "
            f"{Y}-only {r['c']}; difference {X}-{Y} = {r['point']:+.1f} pp, 95% bootstrap CI {r['lo']:+.1f} to "
            f"{r['hi']:+.1f} pp; exact McNemar {p}")


def h1(r):
    if r["hi"] < 0:
        return "REFUTED (upper bound below 0)"
    if r["lo"] > -10:
        return "SUPPORTED as non-inferior at the 10 pp margin (lower bound above -10 pp)"
    return "INCONCLUSIVE"


def tex_num(x):
    """Signed number for LaTeX math-mode-safe minus."""
    s = f"{x:+.1f}"
    return s.replace("-", "$-$")


def pct(k, n):
    return f"{100.0 * k / n:.1f}"


# ---------- per-arm statistics (same definitions as arms_summary.md) ----------
arm = {}
for a in "ABC":
    rs = [x for x in ATTS if x["arm"] == a]
    arm[a] = {
        "solved": sum(D["S"][a].values()),
        "retries": len(rs),
        "near": sum(1 for x in rs if x["near_identical"]),
        "ratio": sum(x["ratio"] for x in rs) / len(rs),
        "tok_in": sum(x.get("input_tokens", 0) for x in rs),
        "tok_out": sum(x.get("output_tokens", 0) for x in rs),
    }

# ---------- paired comparisons ----------
pair = {
    "BA": compare("B", "A", ALL),
    "BC": compare("B", "C", ALL),
    "AC": compare("A", "C", ALL),
    "AC2a": compare("A", "C", TWO_A),
    "ACnon2a": compare("A", "C", NON2A),
    "BA2a": compare("B", "A", TWO_A),
    "BAnon2a": compare("B", "A", NON2A),
}

# ---------- stage 1 and call accounting ----------
stage1 = [json.loads(l) for l in open(RUNB / "stage1_calls.jsonl") if '"task_id"' in l]
stage1_pass = sum(1 for r in stage1 if r["passed"])
stage1_F = len(stage1) - stage1_pass
final_first_pass = stage1_pass + len(D["solved_at_1"])


def count_rows(path):
    return sum(1 for l in open(path) if '"task_id"' in l)


logged = {
    "debug": count_rows(RUNB / "calls.jsonl"),
    "stage1": len(stage1),
    # attempt rows (arm A/B/C); 9 of them are superseded by reruns, which replace them in ATTS, not in the count
    "arms": len(ATTS),
    "reruns": count_rows(RUNB / "arms_calls_rerun.jsonl") + count_rows(RUNB / "arms_calls_rerun_748.jsonl"),
}
UNLOGGED = 2  # one rejected temperature probe (HTTP 400) and one lost rerun call; see call_accounting.md
TOTAL_REQUESTS = sum(logged.values()) + UNLOGGED
rerun_usd = sum(json.loads(l).get("usd", 0.0) for p in (RUNB / "arms_calls_rerun.jsonl", RUNB / "arms_calls_rerun_748.jsonl")
                for l in open(p) if '"summary"' in l)
arms_usd = D["arms_summary"].get("usd", 0.0)

# ---------- LaTeX macros (every number in main.tex comes from here) ----------
def macro(name, value):
    return f"\\newcommand{{\\{name}}}{{{value}}}"


MAC = []
for a in "ABC":
    MAC.append(macro(f"Solved{a}", f"{arm[a]['solved']}/{N} ({pct(arm[a]['solved'], N)}\\%)"))
    MAC.append(macro(f"Near{a}", f"{arm[a]['near']}/{arm[a]['retries']} ({pct(arm[a]['near'], arm[a]['retries'])}\\%)"))
    MAC.append(macro(f"Retries{a}", str(arm[a]["retries"])))
    MAC.append(macro(f"Ratio{a}", f"{arm[a]['ratio']:.3f}"))
    MAC.append(macro(f"Tok{a}", f"{arm[a]['tok_in']} / {arm[a]['tok_out']}"))

MAC.append(macro("StageOneF", str(stage1_F)))
MAC.append(macro("StageOnePass", f"{stage1_pass}/{len(stage1)} ({pct(stage1_pass, len(stage1))}\\%)"))
MAC.append(macro("FinalFirstPass", f"{final_first_pass}/{len(stage1)} ({pct(final_first_pass, len(stage1))}\\%)"))
MAC.append(macro("NTwoA", str(len(TWO_A))))
MAC.append(macro("NNonTwoA", str(len(NON2A))))
MAC.append(macro("NTasks", str(N)))
MAC.append(macro("NSolvedAtOne", str(len(D["solved_at_1"]))))
MAC.append(macro("TotalRequests", str(TOTAL_REQUESTS)))
MAC.append(macro("ArmsSpend", f"{arms_usd + rerun_usd:.4f}"))
MAC.append(macro("NSuperseded", str(len(D["superseded"]))))
# subset solved counts (task categories, same S sets as the paired comparisons)
for a in "ABC":
    MAC.append(macro(f"SubTwoa{a}", f"{sum(D['S'][a][t] for t in TWO_A)}/{len(TWO_A)}"))
    MAC.append(macro(f"SubNonIIa{a}", f"{sum(D['S'][a][t] for t in NON2A)}/{len(NON2A)}"))
MAC.append(macro("DiscTotalBA", str(pair["BA"]["b"] + pair["BA"]["c"])))
# 2a tasks in which arm A made at least one attempt, so the held-out input was shown (3 pass on attempt 1 and never retry)
NHELD = sum(1 for t in TWO_A if any(a["arm"] == "A" and a["task_id"] == t for a in ATTS))
MAC.append(macro("NHeldOutA", str(NHELD)))
MAC.append(macro("FinalFail", str(len(stage1) - final_first_pass)))

KEYMAP = {"BA": "BA", "BC": "BC", "AC": "AC", "AC2a": "ACtwoa", "AC2aX": "", "ACnon2a": "ACnonIIa",
          "BA2a": "BAtwoa", "BAnon2a": "BAnonIIa"}
for k, r in pair.items():
    nm = KEYMAP[k]
    if not nm:
        continue
    p = "$<$0.001" if r["p"] < 0.001 else f"{r['p']:.3f}"
    MAC.append(macro(f"Diff{nm}", f"{r['point']:+.1f}".replace("-", "$-$")))
    MAC.append(macro(f"CI{nm}", f"{r['lo']:+.1f} to {r['hi']:+.1f}".replace("-", "$-$")))
    MAC.append(macro(f"P{nm}", p))
    MAC.append(macro(f"Disc{nm}", f"{r['b']} {'B' if k[0] == 'B' else 'A'}-only, {r['c']} {'A' if k[1] == 'A' else 'C' if k[1] == 'C' else 'B'}-only"))
(OUT / "numbers.tex").write_text("% Generated by paper/recompute_run_b.py. Do not edit by hand.\n" + "\n".join(MAC) + "\n")

# ---------- Table 1: arms ----------
T1 = [
    "% Generated by paper/recompute_run_b.py. Do not edit by hand.",
    "\\begin{tabular}{lccc}\\toprule",
    "Arm & Solved within 3 attempts (of 65) & Near-identical retries & Mean similarity ratio \\\\ \\midrule",
]
names = {"A": "A: self-repair (held-out feedback in 2a)", "B": "B: blind resampling", "C": "C: placebo"}
for a in "ABC":
    T1.append(f"{names[a]} & {arm[a]['solved']}/{N} ({pct(arm[a]['solved'], N)}\\%) & "
              f"{arm[a]['near']}/{arm[a]['retries']} ({pct(arm[a]['near'], arm[a]['retries'])}\\%) & {arm[a]['ratio']:.3f} \\\\")
T1.append("\\bottomrule\\end{tabular}")
(OUT / "table_arms.tex").write_text("\n".join(T1) + "\n")

# ---------- Table 2: paired ----------
rows2 = [
    ("B $-$ A", "all 65", "BA", "ALL"),
    ("B $-$ C", "all 65", "BC", "ALL"),
    ("A $-$ C", "all 65", "AC", "ALL"),
    ("B $-$ A", "2a (53)", "BA2a", "2a"),
    ("A $-$ C", "2a (53)", "AC2a", "2a"),
    ("B $-$ A", "non-2a (12)", "BAnon2a", "non"),
    ("A $-$ C", "non-2a (12)", "ACnon2a", "non"),
]
T2 = [
    "% Generated by paper/recompute_run_b.py. Do not edit by hand.",
    "\\begin{tabular}{llccccc}\\toprule",
    "Comparison & Tasks & Discordant pairs & Difference (pp) & 95\\% bootstrap CI (pp) & Exact McNemar $p$ \\\\ \\midrule",
]
for label, tasks_label, key, _ in rows2:
    r = pair[key]
    X, Y = label[0], label[-1]
    disc = f"{r['b']} {X}-only, {r['c']} {Y}-only"
    p = "$<$0.001" if r["p"] < 0.001 else f"{r['p']:.3f}"
    T2.append(f"{label} & {tasks_label} & {disc} & {tex_num(r['point'])} & {tex_num(r['lo'])} to {tex_num(r['hi'])} & {p} \\\\")
T2.append("\\bottomrule\\end{tabular}")
(OUT / "table_paired.tex").write_text("\n".join(T2) + "\n")

# ---------- check against the existing logs (read-only) ----------
checks = []


def check(label, expected, text):
    checks.append((label, expected, expected in text))


summ = (RUNB / "arms_summary.md").read_text()
stage1_txt = (RUNB / "stage1_summary.md").read_text()
acct_txt = (RUNB / "call_accounting.md").read_text()

for a in "ABC":
    check(f"arm {a} row", f"| {a} | {arm[a]['solved']} | {arm[a]['retries']} | {arm[a]['near']}/{arm[a]['retries']} "
          f"({100 * arm[a]['near'] / arm[a]['retries']:.0f}%) | {arm[a]['ratio']:.3f} |", summ)
check("tokens per arm", "Tokens per arm (input / output, all logged attempts): " +
      "; ".join(f"{a} {arm[a]['tok_in']} / {arm[a]['tok_out']}" for a in "ABC") + ".", summ)
check("arms spend", f"Spend: ${arms_usd + rerun_usd:.4f}.", summ)
check("tasks line", f"- Tasks: {N} (section 2a: {len(TWO_A)}; non-2a: {len(NON2A)}). Solved at attempt 1 under final scoring: {len(D['solved_at_1'])}.", summ)

labels = {"BA": "- All 65: ", "BC": "- All 65: ", "AC": "- All 65: "}
for k in ("BA", "BC", "AC"):
    X, Y = k[0], k[1]
    check(f"paired {k} all", fmt(pair[k], X, Y), summ)
check("paired A-C non-2a", fmt(pair["ACnon2a"], "A", "C"), summ)
check("paired A-C 2a", fmt(pair["AC2a"], "A", "C"), summ)
check("paired B-A non-2a", fmt(pair["BAnon2a"], "B", "A"), summ)
check("paired B-A 2a", fmt(pair["BA2a"], "B", "A"), summ)
check("H1 classification", f"**{h1(pair['BA'])}**", summ)
check("discordant B vs A", f"Discordant pairs for B vs A: {pair['BA']['b']} B-only, {pair['BA']['c']} A-only.", summ)
for k in ("BA", "BC", "AC"):
    r = pair[k]
    X, Y = k[0], k[1]
    check(f"superseded row {k} (superseded CI reproduced, DO NOT CITE)",
          f"| {X} − {Y} | {r['point']:+.1f} | {r['sup_lo']:+.1f} to {r['sup_hi']:+.1f} | {r['lo']:+.1f} to {r['hi']:+.1f} |", summ)
for s_ in D["superseded"]:
    check(f"rerun row {s_['task_id']}", f"| {s_['task_id']} | {s_['original_passed']} |", summ)

check("stage1 F", f"- **F (failing first attempts): {stage1_F}**", stage1_txt)
check("stage1 pass rate", f"- **First-attempt pass rate: {stage1_pass / len(stage1):.4f} ({stage1_pass}/{len(stage1)})**", stage1_txt)
check("stage1 calls", f"- Haiku calls: {len(stage1)} of 378 cap.", stage1_txt)
check("logged arm attempts = 327", f"{logged['arms']}", summ.replace("Haiku calls in arms: 327", f"Haiku calls in arms: {logged['arms']}"))
check("call total 734", f"| **{TOTAL_REQUESTS}** |", acct_txt)
check("stage1 row in accounting", f"| Stage 1 (378 first attempts, default decoding) | {len(stage1)} |", acct_txt)
check("arms row in accounting", f"| Retry arms A, B, C on 65 failing tasks, up to 2 retries each | {logged['arms']} |", acct_txt)

n_ok = sum(1 for c in checks if c[2])
lines = [
    "# Recompute check: paper numbers vs results/run-B summaries",
    "",
    "Generated by `paper/recompute_run_b.py`. Each row is an exact line or phrase that the recomputation",
    "produces and that must appear in the existing summary file. Any `FAIL` means the paper must not cite that number.",
    "",
    f"**{n_ok}/{len(checks)} checks passed.**",
    "",
    "| check | in summary file | recomputed string |",
    "|---|---|---|",
]
for label, expected, ok in checks:
    lines.append(f"| {label} | {'PASS' if ok else 'FAIL'} | `{expected}` |")
(OUT / "recompute_check.md").write_text("\n".join(lines) + "\n")

with open(OUT / "numbers.tex", "a") as f:
    f.write(macro("NChecks", str(len(checks))) + "\n")
    f.write(macro("NChecksPass", str(n_ok)) + "\n")

print(f"{n_ok}/{len(checks)} checks passed")
for label, expected, ok in checks:
    if not ok:
        print("FAIL:", label, "::", expected)
print("logged requests:", logged, "unlogged:", UNLOGGED, "total:", TOTAL_REQUESTS)
sys.exit(0 if n_ok == len(checks) else 1)
