# Run B retry arms: summary

Same 65 tasks in every arm. Solved = any attempt in the arm passes under final scoring, or the shared first attempt passes.

- Haiku calls used in arms: 327 of 390. Spend $0.0884. Error: none.
- Tasks: 65 (section 2a: 53; non-2a: 12). Solved at attempt 1 under final scoring: 3.

## Per-arm

| arm | solved (of 65) | retries | retries near-identical (ratio ≥ 0.95 or identical) | mean ratio | input tokens | output tokens |
|---|---|---|---|---|---|---|
| A | 34 | 95 | 13/95 (14%) | 0.546 | 24586 | 57067 |
| B | 8 | 119 | 57/119 (48%) | 0.851 | 11275 | 37185 |
| C | 17 | 113 | 6/113 (5%) | 0.492 | 23930 | 70490 |

Token columns are not logged in arms_calls.jsonl; see note below.

## Paired comparisons

- All 65: B vs A: N=65; B solved 8, A solved 34; discordant B-only 1, A-only 27; difference B-A = -40.0 pp, 95% CI -42.5 to -27.8 pp; exact McNemar p = 0.000
- All 65: B vs C: N=65; B solved 8, C solved 17; discordant B-only 3, C-only 12; difference B-C = -13.8 pp, 95% CI -19.8 to -2.2 pp; exact McNemar p = 0.035
- All 65: A vs C: N=65; A solved 34, C solved 17; discordant A-only 21, C-only 4; difference A-C = +26.2 pp, 95% CI +11.8 to +33.5 pp; exact McNemar p = 0.001

### Section 2a reporting (user decision): A vs C with and without 2a tasks

- Without the 53 section 2a tasks (non-2a only): A vs C: N=12; A solved 5, C solved 4; discordant A-only 3, C-only 2; difference A-C = +8.3 pp, 95% CI -22.4 to +31.9 pp; exact McNemar p = 1.000
- Section 2a tasks only: A vs C: N=53; A solved 29, C solved 13; discordant A-only 18, C-only 2; difference A-C = +30.2 pp, 95% CI +15.0 to +35.6 pp; exact McNemar p = 0.000
- All 65: A vs C: N=65; A solved 34, C solved 17; discordant A-only 21, C-only 4; difference A-C = +26.2 pp, 95% CI +11.8 to +33.5 pp; exact McNemar p = 0.001

### B vs A also split by section 2a

- Without 2a: B vs A: N=12; B solved 3, A solved 5; discordant B-only 1, A-only 3; difference B-A = -16.7 pp, 95% CI -30.3 to +13.3 pp; exact McNemar p = 0.625
- 2a only: B vs A: N=53; B solved 5, A solved 29; discordant B-only 0, A-only 24; difference B-A = -45.3 pp, 95% CI -45.3 to -32.8 pp; exact McNemar p = 0.000

## H1 classification (B vs A, all 65, margin -10 pp)

**REFUTED (upper bound below 0)**

Discordant-pair count for B vs A: 1 + 27 = 28.

## Note on token counts

Per-attempt token usage is in the raw rows of arms_calls.jsonl when present; see the per-call cost in the summary row.

