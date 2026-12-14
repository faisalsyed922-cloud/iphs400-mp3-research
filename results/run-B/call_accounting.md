# Run B: Haiku call accounting (every request that reached the API)

| Stage | Requests | Source of count |
|---|---|---|
| Debug run (10 real first attempts, 2 forced-failure tasks with arms A/B/C once, 4 real-failure retries) | 18 | `calls.jsonl` (18 rows) |
| Debug probe: temperature parameter, rejected with HTTP 400 | 1 | the one-off probe; no response logged |
| Stage 1 (378 first attempts, default decoding) | 378 | `stage1_calls.jsonl` (378 rows) |
| Retry arms A, B, C on 65 failing tasks, up to 2 retries each | 327 | `arms_calls.jsonl` (327 rows, summary `calls`: 327) |
| Reruns of 9 arm-A attempt-3 calls (load-error feedback bug): 8 logged | 8 | `arms_calls_rerun.jsonl` (summary `calls`: 8) |
| Reruns: 1 call from the failed first rerun script (KeyError on `ratio`), result not logged | 1 | its summary line showed `calls 1` before the error; result lost |
| Rerun of Mbpp/748 (approved extra call) | 1 | `arms_calls_rerun_748.jsonl` (summary `calls`: 1) |
| **Total Haiku requests, run B** | **734** | 18 + 1 + 378 + 327 + 8 + 1 + 1 |

Not counted as requests: one attempt that failed in the Python client before any request was sent (a TypeError on the `temperature` argument), and a `BudgetExceeded` stop raised before a call.

Reviewer calls, run B: 1 (claude-sonnet-5-5, one review round). Run A's reviewer calls are not part of run B.

Estimated spend from logged usage at Haiku 5.5 list prices: about $0.13 (debug $0.0017; Stage 1 $0.0362; arms $0.0884; reruns about $0.0022, including the unlogged call estimated at $0.00013).
