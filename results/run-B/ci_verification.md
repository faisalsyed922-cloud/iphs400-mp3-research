# CI method verification

## 1. Toy check: bootstrap vs exact enumeration (N = 6, 6^6 = 46656 resamples)

- Exact: SD 33.333 pp; 2.5th pct -66.67; 97.5th pct 66.67
- Monte Carlo (B = 200000): SD 33.344 pp; 2.5th pct -66.67; 97.5th pct 66.67
- Result: PASS

## 2. Real data: analytic bootstrap SD vs Monte Carlo SD (B = 20000, seed 2)

| comparison | analytic SD (pp) | Monte Carlo SD (pp) | agree within 3% |
|---|---|---|---|
| B − A | 6.45 | 6.48 | yes |
| B − C | 5.71 | 5.74 | yes |
| A − C | 6.97 | 6.97 | yes |

## 3. Superseded method at b = 0 (section 2a, B − A)

- b = 0, c = 24. Point -45.28 pp; superseded lower endpoint -45.28 pp; upper -32.79 pp.
- Endpoint equals point estimate: yes. Cause: with every discordant pair in one direction, p̂ = 0 and the mapped lower bound is (2·0 − 1)·m/N = −m/N, which is the point estimate. Conditioning on m gives no uncertainty for that bound.

## Overall: ALL CHECKS PASS

