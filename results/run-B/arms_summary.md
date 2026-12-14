# Run B retry arms: summary

Same 65 tasks in every arm. Solved = the shared first attempt passes under final scoring, or any attempt in that arm passes.

- **Total Haiku requests, run B: 734** (debug 19 incl. probe, Stage 1 378, arms 327, reruns 10). Breakdown in `results/run-B/call_accounting.md`.
- Haiku calls in arms: 327 (original run; 1 more call from a failed rerun attempt was not logged). Reruns: 9 logged (approved cap 9 + 1 for Mbpp/748; 1 earlier call lost, not logged). Spend: $0.0904.
- Error stops: arms none; reruns BudgetExceeded: call cap 8 reached.
- Tasks: 65 (section 2a: 53; non-2a: 12). Solved at attempt 1 under final scoring: 3.
- Reruns superseding original rows: 9 (see table below). All 9 affected attempts were rerun; 1 earlier call was lost (not logged).

## Per arm

| arm | solved (of 65) | retries | near-identical retries (ratio ≥ 0.95 or identical) | mean similarity ratio |
|---|---|---|---|---|
| A | 34 | 95 | 12/95 (13%) | 0.535 |
| B | 8 | 119 | 57/119 (48%) | 0.851 |
| C | 17 | 113 | 6/113 (5%) | 0.492 |

Tokens per arm (input / output, all logged attempts): A 24660 / 56944; B 11275 / 37185; C 23930 / 70490.

## Paired comparisons (primary CI: percentile bootstrap over tasks)

- All 65: B vs A (N=65): B solved 8, A solved 34; discordant B-only 1, A-only 27; difference B-A = -40.0 pp, 95% bootstrap CI -52.3 to -27.7 pp; exact McNemar p < 0.001
- All 65: B vs C (N=65): B solved 8, C solved 17; discordant B-only 3, C-only 12; difference B-C = -13.8 pp, 95% bootstrap CI -24.6 to -3.1 pp; exact McNemar p = 0.035
- All 65: A vs C (N=65): A solved 34, C solved 17; discordant A-only 21, C-only 4; difference A-C = +26.2 pp, 95% bootstrap CI +12.3 to +40.0 pp; exact McNemar p < 0.001

### Section 2a split (A vs C is the user-requested split)

- Without 2a (12 tasks): A vs C (N=12): A solved 5, C solved 4; discordant A-only 3, C-only 2; difference A-C = +8.3 pp, 95% bootstrap CI -25.0 to +41.7 pp; exact McNemar p = 1.000
- 2a only (53 tasks): A vs C (N=53): A solved 29, C solved 13; discordant A-only 18, C-only 2; difference A-C = +30.2 pp, 95% bootstrap CI +15.1 to +45.3 pp; exact McNemar p < 0.001
- Without 2a (12 tasks), B vs A: B vs A (N=12): B solved 3, A solved 5; discordant B-only 1, A-only 3; difference B-A = -16.7 pp, 95% bootstrap CI -50.0 to +16.7 pp; exact McNemar p = 0.625
- 2a only (53 tasks), B vs A: B vs A (N=53): B solved 5, A solved 29; discordant B-only 0, A-only 24; difference B-A = -45.3 pp, 95% bootstrap CI -58.5 to -32.1 pp; exact McNemar p < 0.001

## H1 classification (B vs A, all 65, bootstrap CI, margin -10 pp)

**REFUTED (upper bound below 0)**

Discordant pairs for B vs A: 1 B-only, 27 A-only.

## SUPERSEDED: DO NOT CITE. Wilson-on-discordant-split intervals (conditional on m, boundary artifact at b = 0)

These numbers were computed with an incorrect method and are retained only to document the correction. Do not use them in any report or paper. The bootstrap intervals above are the only intervals to cite.

| comparison | point (pp) | superseded CI (pp) | bootstrap CI (pp) |
|---|---|---|---|
| B − A | -40.0 | -42.5 to -27.8 | -52.3 to -27.7 |
| B − C | -13.8 | -19.8 to -2.2 | -24.6 to -3.1 |
| A − C | +26.2 | +11.8 to +33.5 | +12.3 to +40.0 |

## Reruns (superseded rows: arm A attempt 3 with the load-error feedback bug)

| task | original passed | rerun passed | rerun reason |
|---|---|---|---|
| Mbpp/74 | False | False | wrong_output |
| Mbpp/109 | False | False | wrong_output |
| Mbpp/287 | False | False | wrong_output |
| Mbpp/448 | False | False | wrong_output |
| Mbpp/558 | True | True | None |
| Mbpp/620 | False | False | wrong_output |
| Mbpp/735 | False | False | wrong_output |
| Mbpp/739 | False | False | wrong_output |
| Mbpp/748 | False | False | wrong_output |

