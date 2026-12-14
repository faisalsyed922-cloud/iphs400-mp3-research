# Paper choice

- arXiv ID: 2607.26117
- Title: Try Again, Don't Look Back: Blind Resampling Outperforms Self-Repair in Small Code Models
- Author: Yuvraj Verma
- v1 date: 2026-07-28 (checked on the abstract page's submission history)
- Pages: 7 (about 6 before references)
- Code: https://github.com/vermayuvraj/self-improving-agent (uv project with pyproject.toml and uv.lock; no license file found)

## Mechanism
When generated code fails its tests, retry by sampling the original prompt again with no mention of the failed attempt (blind resampling), instead of showing the model its failed program and test output (self-repair).

## Task and metric
MBPP+ (EvalPlus, 378 short Python function tasks), scored by pass@1: a task counts as solved if any attempt up to k passes all tests.

## Why this is a methods paper
It argues for one retry rule (blind resampling over self-repair) and evaluates it against controlled alternatives. It is not a survey, position, benchmark or theory paper.

## Gap
The paper only tests models whose first-attempt pass rate on MBPP+ is at most 0.709 (Qwen2.5-Coder 7B, Table 4). Therefore, it doesn't show whether blind resampling still matches or beats self-repair for a much stronger model like Claude Haiku, whose first attempts should already pass most tasks, measured by pass@1 on MBPP+ at a budget of k = 2 retries.

Passage that shows it (Section 10, Conclusion, p. 6):
"The capability relationship suggests the sharpest remaining test: a model whose first attempts are strong enough that anchoring should cost nothing, which our correlation places not far beyond the 7B point."

## Arms (planned)
1. Base method: self-repair (failed program + test output)
2. My change: blind resampling (original prompt, no failed attempt)
3. Control: placebo (failed program + "this was wrong", no test output)

## Task set and stop rule (written before any run)
Decision: MODIFY. Keep the research question, but measure Haiku's real first-attempt failure rate before committing to the retry arms.
- Task set: all 378 MBPP+ tasks (replaces the earlier ~200).
- Stage 1 (baseline/debug run): one first attempt per task, 378 calls, no retries. Record the number of failed tasks F and the pass rate. This baseline score is recorded before any retry arm runs.
- Stop rule (threshold settled at 40 in run B v2, see refine-logs/EXPERIMENT_PLAN.md §6; this replaces the earlier 30): if F >= 40, run the three retry arms on the MBPP+ failures (a seeded random 40 if F > 40). If 19 <= F <= 39, add all 164 HumanEval+ tasks (the paper's secondary benchmark, Sec. 3) and run first attempts on them before any retry arm; if the pooled failure count is then >= 40, run the arms on a seeded random 40 of the pooled failures. If the pooled count is < 40, run no arms and report the study as underpowered. If F <= 18 (pass rate >= 0.95) or F >= 360 (pass rate <= 0.05), stop as ceiling or floor and propose a harder design.
- Why 40 and not 30: 30 was set before any power analysis. At 30% discordance the 95% interval on the rate difference is about ±19.6 pp at F = 30 and ±17.0 pp at F = 40, and 40 caps arm calls at 240 instead of 480. Neither value reaches the ±10 pp margin; the discordant-pair count is the binding constraint. See the plan, §6a.
- Reporting: report F per benchmark and pooled, and the final failed-task count per arm, whatever it is. Analyze each benchmark separately as well as pooled. If the pooled count is still < 40, say the comparison is underpowered, and report a paired interval on the difference rather than only "no significant difference."
- Why: only first-attempt failures can differ between arms, so a tie is only meaningful if enough tasks failed to detect a difference.

## Estimated calls
Retries run only on failed tasks, share one first attempt across arms, and a task stops once it passes, so retry calls are at most F x 2 retries x 3 arms = 6F.
- Stage 1: 378 calls.
- Run B v2 caps the arms at 40 failing tasks, so arm calls are at most 240. Plus the 20-call debug run.
- MBPP+ only path (F >= 40): at most 20 + 378 + 240 = 638 calls.
- HumanEval+ fallback path (19 <= F <= 39): at most 20 + 378 + 164 + 240 = 802 calls.
- Worst-case cost at Haiku 5.5 list price ($0.10/MTok input, $0.50/MTok output): about $0.57 for 802 calls. Real cost comes from the debug run's logged tokens.
- Most of the bound is not reached, because retry 2 is only needed after retry 1 fails.
- The earlier estimate (~380 total, from ~200 tasks and 15% failure) was too low. The new upper bounds can exceed the 300-600 target, so check the Stage 1 result before spending the retry budget.
- This session: 0 experiment calls and 0 reviewer calls.

## Approval
None requested.
