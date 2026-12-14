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

## Estimated calls
About 200 MBPP+ tasks x 1 first attempt = 200 calls.
If Haiku fails about 15% (about 30 tasks): 30 failures x 2 retries x 3 arms = 180 calls.
Total about 380 Haiku calls, inside the 300-600 target.
If Haiku fails far fewer tasks, the debug run will show it, and I will use harder tasks or more of them.

## Approval
None requested.
