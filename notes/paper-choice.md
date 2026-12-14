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
- Stop rule: if F >= 30, run the three retry arms on the MBPP+ failures only. If F < 30, add all 164 HumanEval+ tasks (the paper's secondary benchmark, Sec. 3) and run first attempts on them before any retry arm. Then run the retry arms on all failures from both benchmarks.
- Reporting: report F per benchmark and pooled, and the final failed-task count per arm, whatever it is. Analyze each benchmark separately as well as pooled. If the pooled count is still < 30, say the comparison is underpowered, and report a paired interval on the difference rather than only "no significant difference."
- Why: only first-attempt failures can differ between arms, so a tie is only meaningful if enough tasks failed to detect a difference.

## Estimated calls
Retries run only on failed tasks, share one first attempt across arms, and a task stops once it passes, so retry calls are at most F x 2 retries x 3 arms = 6F.
- Stage 1: 378 calls.
- If F >= 30 (MBPP+ only): 378 + at most 6F. F = 30 gives at most 558. F = 57 (15% failure) gives at most 720.
- If F < 30 (add HumanEval+): 378 + 164 + at most 6 x (F_mbpp + F_humaneval). With about 19 + 8 failures that is at most 704.
- Most of the bound is not reached, because retry 2 is only needed after retry 1 fails.
- The earlier estimate (~380 total, from ~200 tasks and 15% failure) was too low. The new upper bounds can exceed the 300-600 target, so check the Stage 1 result before spending the retry budget.
- This session: 0 experiment calls and 0 reviewer calls.

## Approval
None requested.
