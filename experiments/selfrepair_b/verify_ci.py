"""Reference checks for the CI method. Writes results/run-B/ci_verification.md. No model calls.
1. Toy set (N = 6): exact bootstrap distribution by enumerating all 6^6 resamples, vs the Monte Carlo
   percentile method in ci_methods.boot_ci (B = 200000).
2. Real data: analytic bootstrap SD vs Monte Carlo SD (independent resampling, B = 20000) for each comparison.
3. Superseded method, b = 0 (section 2a, B vs A): point estimate vs its lower endpoint (closed form).
"""
import itertools, math, pathlib, random, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ci_methods as M
import arms_data as AD
ROOT = AD.ROOT
L = []
ok_all = True

# 1. toy: exact vs Monte Carlo
toy = [1, 1, 0, 0, -1, -1]
n = len(toy)
exact = sorted(100.0 * sum(toy[i] for i in idx) / n for idx in itertools.product(range(n), repeat=n))
N_EX = len(exact)
def q_exact(p):
    return exact[min(N_EX - 1, int(math.ceil(p * N_EX)) - 1)]
mean_ex = sum(exact) / N_EX
sd_ex = math.sqrt(sum((x - mean_ex) ** 2 for x in exact) / N_EX)
_, mc_lo, mc_hi = M.boot_ci(toy, B=200000, seed=1)
rng = random.Random(1)
mc = [100.0 * sum(toy[rng.randrange(n)] for _ in range(n)) / n for _ in range(200000)]
mc_mean = sum(mc) / len(mc)
mc_sd = math.sqrt(sum((x - mc_mean) ** 2 for x in mc) / len(mc))
t1 = abs(mc_sd - sd_ex) < 0.3 and abs(mc_lo - q_exact(0.025)) < 1e-9 and abs(mc_hi - q_exact(0.975)) < 1e-9
ok_all &= t1
L.append("## 1. Toy check: bootstrap vs exact enumeration (N = 6, 6^6 = 46656 resamples)\n")
L.append(f"- Exact: SD {sd_ex:.3f} pp; 2.5th pct {q_exact(0.025):.2f}; 97.5th pct {q_exact(0.975):.2f}")
L.append(f"- Monte Carlo (B = 200000): SD {mc_sd:.3f} pp; 2.5th pct {mc_lo:.2f}; 97.5th pct {mc_hi:.2f}")
L.append(f"- Result: {'PASS' if t1 else 'FAIL'}\n")

# 2. real data: analytic SD vs Monte Carlo SD
L.append("## 2. Real data: analytic bootstrap SD vs Monte Carlo SD (B = 20000, seed 2)\n")
L.append("| comparison | analytic SD (pp) | Monte Carlo SD (pp) | agree within 3% |")
L.append("|---|---|---|---|")
D = AD.load()
for X, Y in [("B", "A"), ("B", "C"), ("A", "C")]:
    tasks, d = AD.diffs(D, X, Y, set(D["tids"]))
    sd_a = M.boot_sd_analytic(d)
    r = random.Random(2); N = len(d); vals = []
    for _ in range(20000):
        vals.append(100.0 * sum(d[r.randrange(N)] for _ in range(N)) / N)
    mm = sum(vals) / len(vals)
    sd_m = math.sqrt(sum((x - mm) ** 2 for x in vals) / len(vals))
    agree = abs(sd_m - sd_a) / sd_a < 0.03
    ok_all &= agree
    L.append(f"| {X} − {Y} | {sd_a:.2f} | {sd_m:.2f} | {'yes' if agree else 'NO'} |")
L.append("")

# 3. superseded method at b = 0
d2a = AD.diffs(D, "B", "A", D["two_a"])[1]
pt, lo, hi = M.wilson_mapped(d2a)
t3 = abs(pt - lo) < 1e-9
L.append("## 3. Superseded method at b = 0 (section 2a, B − A)\n")
L.append(f"- b = {sum(1 for x in d2a if x == 1)}, c = {sum(1 for x in d2a if x == -1)}. Point {pt:.2f} pp; superseded lower endpoint {lo:.2f} pp; upper {hi:.2f} pp.")
L.append(f"- Endpoint equals point estimate: {'yes' if t3 else 'no'}. Cause: with every discordant pair in one direction, p̂ = 0 and the mapped lower bound is (2·0 − 1)·m/N = −m/N, which is the point estimate. Conditioning on m gives no uncertainty for that bound.\n")
L.append(f"## Overall: {'ALL CHECKS PASS' if ok_all else 'CHECK FAILURES'}\n")
(ROOT / "ci_verification.md").write_text("# CI method verification\n\n" + "\n".join(L) + "\n")
print("\n".join(L))
