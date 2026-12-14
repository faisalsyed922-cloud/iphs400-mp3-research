# Idea report (run B, lite): blind resampling vs self-repair for claude-haiku-5-5

Status: MODIFY ACCEPTED by user. Plan written in `refine-logs/EXPERIMENT_PLAN.md`. Not executed.
Model calls so far: 0 Haiku, 0 reviewer. `runs/A/` is unchanged (frozen for comparison).

## Idea
Test whether blind resampling still matches or beats self-repair for a much stronger model (claude-haiku-5-5), measured by pass@1 at k=2 retries on MBPP+.

Metric label (agreed): **pass@1 at k=2 retries** = fraction of tasks solved by any of the first three attempts (1 first attempt + 2 retries). Not first-attempt pass@1. This matches the paper's Eq. 1, pass@1(k), which counts a task solved if any attempt up to k passes.

## Source paper
- arXiv:2607.26117 (Verma, 28 Jul 2026). Verified in the HTML version: 0.709 first-attempt pass rate for Qwen2.5-Coder 7B (Tables 2 and 4); the Conclusion phrase "the sharpest remaining test" (Sec. 10); the pass@1(k) definition (Sec. 3, Eq. 1). The full quoted sentence in `notes/paper-choice.md` is still [VERIFY] beyond that phrase.
- Code: github.com/vermayuvraj/self-improving-agent. No LICENSE file. Used as a reference only; loops will be reimplemented.

## Prior work checked (full text read for the comparison, not just abstracts)

### arXiv:2604.10508, "How Many Tries Does It Take? Iterative Self-Repair..." (12 Apr 2026)
This is the closest prior work and it does answer part of the question.
- Table VII (Sec. V-I), HumanEval (164 tasks), self-repair with up to 5 sequential attempts vs resampling with 5 independent samples at T=0.8:
  - Llama 3.1 8B: self-repair 76.8% (195K tokens) vs resampling pass@5 79.9% (219K tokens)
  - Llama 3.3 70B: self-repair 93.3% (112K tokens) vs resampling pass@5 90.9% (231K tokens)
  - Llama 4 Scout 17B (16E): 89.6% (155K) vs 86.0% (255K)
  - Qwen3 32B: 92.7% (102K) vs 92.7% (223K)
- Their conclusion for capable models: "self-repair is the preferred strategy for capable models" (Sec. V-I).
- **Placebo or control arm: none.** The resampling arm has no error feedback, but there is no feedback-free "try again" or generic-retry control.
- **Matched budget: attempts yes (5 vs 5), tokens no.** Llama 70B used 112K tokens for self-repair and 231K for resampling. The paper says controlling the token budget more precisely would strengthen the analysis (Sec. VII).
- **Confounds the paper names itself:** the two arms differ in feedback and in temperature ("involves two differences").
- Feedback content: the repair prompt includes "the error message" and traceback. The paper does not say whether expected-vs-actual test values are included [VERIFY].

### arXiv:2606.31511, "Falsification, Not Exposure: An Internally Preregistered Placebo-Controlled Decomposition of Self-Repair Feedback in Frozen Small Code Models" (30 Jun 2026)
- Models: qwen2.5-coder 1.5B, qwen2.5-coder 0.5B-instruct, deepseek-coder 1.3B. Benchmarks: HumanEval+ (164) and MBPP+ (365 after 13 loader exclusions).
- Has a placebo arm (GR-SHAPE: same structure, generic requirement bullets, "Your solution failed the tests. Write a corrected, different solution.") and a blind-resampling arm at matched output count (4 outputs per unit, 1,024-token cap, input tokens not matched).
- Result: blind resampling beat bare-code retry (net +18). Placebo vs its comparison arm: +3, not significant. Almost all units were dead (first-attempt public pass 1.8–4.0%). **No model with a first-attempt pass rate above 0.7 is reported** [VERIFY the remaining 86K characters of the paper, which were not read].

## What is and is not already answered
| Question | Answered by 2604.10508? | Answered by 2606.31511? |
|---|---|---|
| Repair vs resampling for a capable model (Llama 70B, Qwen3 32B) | Yes, at 5 attempts on HumanEval; repair preferred on their conclusion | No (small models only) |
| Matched attempt count = 3 (k=2 retries) | No (5 attempts) | No |
| Placebo arm for a capable model | No | No (placebo only at small scale) |
| Matched token budget | No | No (input tokens not matched) |
| Temperature held fixed across arms | No (two differences) | Not stated |
| MBPP+ for a capable model | No (HumanEval only) | No (small models) |
| claude-haiku-5-5 | No | No |

**Conclusion:** The gap is narrower than the original framing. The "stronger model" part is partly covered by 2604.10508, and that paper's conclusion points the other way (repair preferred). The remaining difference is real but specific: a matched 3-attempt budget on MBPP+, a placebo arm for a capable model, temperature held fixed across arms, and token use reported per arm. The paper must not claim "first" for the placebo or the strong-model result without bounding it to these conditions.

## Planned arms (detail in refine-logs/EXPERIMENT_PLAN.md)
1. Self-repair: failed program plus MBPP original-assertion feedback (expected vs actual).
2. Blind resampling: original prompt only.
3. Placebo: failed program plus "Your solution failed the tests. Write a corrected, different solution." with no test output.

## Open risks
- Ceiling: Haiku's MBPP+ first-attempt pass rate is unknown. If it is high, few tasks fail and the power is low.
- Power: at about 40 failing tasks, the paired CI on the difference is roughly ±15 pp. Equivalence within ±10 pp is not reachable at this size unless discordant pairs are few.
- Contamination of MBPP+ in Haiku's training data [VERIFY, cannot be controlled].
- The MBPP+ base vs plus test split must be confirmed in the dataset [VERIFY].

## Decision needed at next gate
- Approve or change the stop rule and power numbers in the plan.
- Approve the debug run (≤20 Haiku calls) before Stage 1.
- Approve Stage 1 (378 first attempts, MBPP+) only after the debug run is reported.

[[GATE: experiment plan review]]
