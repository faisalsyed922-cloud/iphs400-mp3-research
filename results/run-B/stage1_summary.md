# Run B Stage 1 summary (first attempts only)

Default decoding (temperature not settable for claude-haiku-5-5). No retry arm was run.

- Tasks attempted: 378 of 378. Error stop: none.
- Haiku calls: 378 of 378 cap. Spend from logged usage: $0.0362 (cap $10).
- **F (failing first attempts): 65**
- **First-attempt pass rate: 0.8280 (313/378)**
- **Stop-rule branch: S1: run arms A, B, C on the failing tasks (seeded random 40 if F > 40)**
- Section 2a category among failures (passes every original MBPP assertion, full suite fails): 53 of 65.
- Failure list: `results/run-B/stage1_failures.json`. Per-call rows: `results/run-B/stage1_calls.jsonl`.
- Retry arms: NOT started. Waiting for user review of these numbers.
