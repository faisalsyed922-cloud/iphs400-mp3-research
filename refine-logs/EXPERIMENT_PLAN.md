# Experiment plan (run B), v2: blind resampling vs self-repair for claude-haiku-5-5

Status: v2 approved by user (MODIFY, four changes). Debug run approved after the reference gate passed (done).
**Amendment after the debug probe (new decision, §3a):** claude-haiku-5-5 rejects the `temperature` parameter (HTTP 400). All calls therefore use API default decoding. The greedy-first-attempt and temperature-0.8 settings below are void.
Budget until next gate: max 20 Haiku calls, 0 reviewer calls. Reviewer calls used: 0.
Stop and return to user if cumulative spend reaches $10 (see §7).
Prior work: arXiv:2604.10508 (Sec. V-I, Table VII) and arXiv:2606.31511 (Sec. 2.1.2, 2.2.2, 3). See `idea-stage/IDEA_REPORT.md`.
Code: reimplemented in `experiments/selfrepair_b/`. Nothing copied from github.com/vermayuvraj/self-improving-agent (no LICENSE).

## Changelog v1 → v2
1. **Cost and cap.** Haiku 5.5 price is $0.10/MTok input and $0.50/MTok output for prompts up to 100K tokens (pricing page). The debug run logs tokens per call, and the full-experiment cost is estimated from those numbers. Hard spend stop at $10.
2. **Inconclusive class added** (§6). Explicit three-way classification.
3. **Threshold settled at F ≥ 40** (was 30 in `notes/paper-choice.md`). Both files now say 40. Reasoning in §6.
4. **Reference gate before any Haiku call.** The scorer must pass all 378 EvalPlus reference solutions. Result: 378/378 pass, and both negative controls fail on every task (`results/run-B/reference_check.json`). The gate failed twice before it passed; the scorer was fixed each time (§5a).
Also in v2: arm-cap reduced from 80 to 40 failing tasks; feedback uses only original MBPP assertions (approved).

## 1. Question and hypothesis

**Question:** For claude-haiku-5-5, does blind resampling match or beat self-repair when each task gets three attempts in total (one first attempt plus two retries), measured by pass@1 at k=2 retries on MBPP+?

**H1:** On the tasks where the first attempt fails, blind resampling (B) matches or beats self-repair (A). Operationally: non-inferiority with a 10 pp margin, on the paired failing set (§6).

**Refutation of H1:** self-repair is significantly better: the upper 95% bound of (B − A) is below 0.

**H2 (placebo):** B vs C and A vs C separate "showing the failed program" from "showing test output". Both are reported with CIs. H2 is exploratory and has no pass/fail threshold beyond the CI reading.

**Expected direction from prior work:** 2604.10508 reports self-repair preferred for capable models, at 5 attempts, on HumanEval. H1 predicts the reverse at 3 attempts on MBPP+.

## 2. Arms

All arms share one first attempt per task (API default decoding, see §3a). Only retries differ.

| Arm | Name | Retry prompt (attempts 2 and 3) |
|---|---|---|
| A | Self-repair | Original task prompt, the most recent failed program, and the feedback. For ordinary failures: the first failing ORIGINAL MBPP assertion, with expected and actual values. For §2a tasks: the quoted plus input q (§2a, option 2), with the previous program's output and the expected output. |
| B | Blind resampling | Original task prompt only. |
| C | Placebo | Original task prompt, the most recent failed program, and "Your solution failed the tests. Write a corrected, different solution." No test output. |

**2a. Section 2a tasks: option 2 (decided, v3).** A §2a task passes every original MBPP assertion but fails the full MBPP+ suite. The first design gave arm A only a generic sentence on these tasks. Stage 1 showed 53 of 65 failures are §2a, so arm A would have been a placebo for most of the experiment. The user therefore chose option 2:
- Arm A receives the first failing PLUS-test input q of the Stage-1 program, with the expected and actual output (or the timeout, or the exception).
- q is excluded from scoring for that task in all three arms, including the shared first attempt, which is re-scored with q excluded.
- **Reasoning (documented per the user's request).** 2604.10508 §9 (Threats to validity, verified in the HTML text) states: "Feedback quotes failing inputs drawn from the same suite used for scoring," and "any leakage would inflate the condition that lost." In that paper, the losing arm was self-repair. Our design gives arm A held-out information from the scoring suite, so any such information biases the comparison toward A. If blind resampling (B) still matches or beats A under this bias, the conclusion for B is conservative. Limit of the argument: the held-out information is assumed to help A, not measured. The exclusion removes q from A's score, but the revealed behaviour may still help A on other inputs, and that direction also favours A.
- **Answer to the question "does every §2a task keep a plus test after exclusion?"** Yes. The minimum is 100 plus inputs after excluding one (from 101 before). Three further facts matter:
  - Mbpp/294, /622 and /771 have only one failing input in the Stage-1 program, and it is a plus input. Once q is excluded, the Stage-1 program passes every remaining input. These three tasks are solved at attempt 1 in all arms, so no arm can differ on them. They stay in the 65-task set.
  - Mbpp/126, /300 and /765 time out on q or nearby inputs. Mbpp/765 needed a longer total limit (1,500 s) to attribute its outcomes. After excluding q it still fails (10 other inputs time out), so it remains a failure.
  - Mbpp/737, /787 and /794 first fail on a base input. Their quoted input is the first failing plus input.
- The first attempt passes under final scoring for 3 tasks (above). The first-attempt pass rate on all 378 tasks under final scoring is therefore (313+3)/378 = 0.836, not 0.828. Both are reported.

**Feedback source:** only `task["assertion"]` (the original MBPP asserts). The MBPP+ base and plus inputs are used only for scoring. All 378 tasks have an `assertion` field (checked).

## 3. Fixed settings (identical across arms)

| Setting | Value | Why |
|---|---|---|
| Model | claude-haiku-5-5 | User's choice |
| First attempt | API default decoding (no temperature set) | Same for all arms. The model rejects `temperature`. |
| Retries | API default decoding, same for all arms | No temperature confound, as in 2604.10508 (which used different temperatures). Diversity for blind resampling now depends on the model's default sampling: see §3a. |
| Max output tokens | 1,024 per call | Same cap as 2606.31511 |
| Attempts | 3 total (1 first + 2 retries), stop at first full pass | Matches "k=2 retries" |
| Scoring | `experiments/selfrepair_b/mbpp_scorer.py`: all base and plus inputs vs canonical output | Primary metric |
| Feedback execution | subprocess, 10 s timeout, empty temp dir | Same sandbox pattern |
| Seed | task selection uses `random.Random(0)` | Reproducibility. Whether the API accepts a seed is [VERIFY]. |

Token accounting: every call logs input and output tokens, per arm and per task.

## 3a. Decoding amendment (after the debug probe)

- **Finding:** `claude-haiku-5-5` returned HTTP 400 "temperature: Extra inputs are not permitted" (probe, 2026-12-13). The installed Anthropic SDK also has no temperature argument. Temperature is therefore not controllable for this model.
- **Consequence:** the design no longer varies temperature. All arms use default decoding, which removes the temperature confound. The first attempt is a default-decoding sample, not a greedy one, so the failing set is a sample. This is still shared across arms.
- **Risk to blind resampling:** if default decoding is near-deterministic, a blind retry can reproduce the previous program. Then arm B adds nothing. The debug run recorded identical-to-previous retries (0 of 8, small n). Stage 1 must record this for every retry. **Decision for the next gate:** accept default decoding for all arms, or stop the study and report that the model cannot run the temperature design.
- **Cost of the probe:** one request rejected with 400. Counted in the 20-call cap.

## 3b. Limitation to acknowledge in every report (user decision)

This design deviates from 2604.10508, which used greedy decoding for the first attempt and temperature 0.8 for retries. Here, `claude-haiku-5-5` does not accept a temperature parameter, so every call uses API default decoding. Consequences to state with any result:
- The first attempt is a default-decoding sample, not greedy. The failing set is therefore a sample, not the greedy failing set in the paper.
- Blind resampling's diversity depends on default sampling. Near-identical retries (§5b) are reported as the check on this.
- The temperature confound is removed, but the comparison is not the paper's decoding regime. Results do not transfer to greedy-first-attempt settings without a separate test.

## 5b. Similarity logging (all arms, no extra calls)

- **Metric:** for every retry, the similarity to the attempt it follows (the immediately previous attempt in the same arm). Code is extracted from the response. Comments and whitespace are dropped, using the tokenizer, so only code tokens are compared. Similarity is `difflib.SequenceMatcher` ratio on the normalised code (`harness.similarity`).
- **Reference:** 2604.10508 §5 defines anchoring as a longest-matching-subsequence ratio over extracted code, with 0.95 as the near-identical threshold (fetched text; their exact normalisation is not stated [VERIFY]). Our ratio is a close approximation, not the same computation. We use the same 0.95 threshold.
- **Near-identical:** ratio ≥ 0.95, or normalised code exactly equal.
- **Reported per arm (A, B, C):** the proportion of retries that are near-identical to the previous attempt, with the count beside it (n_near / n_retries), and the mean ratio. For the arms, "retry" means attempts 2 and 3 in that arm.
- **Debug retries:** 8 retries from the debug run have code in `calls.jsonl`, so their similarity can be computed retroactively without any API call. These are reported as a check only, not as a result.

## 5c. Section 2a reporting (user decision)

- A 2a task is a failed first attempt that passes every original MBPP assertion but fails the full suite. Arm A receives the generic sentence and no test values, so arm A on that task is in effect the placebo.
- Count the 2a tasks in the failing set, and report them per stage.
- Report the A vs C comparison twice: on all tasks, and with the 2a tasks removed. Both show counts beside rates and the paired CI.
- Do not drop 2a tasks from the primary analysis. They are reported as a separate line.

## 6c. Arms run (v3, executed)

- Set: all 65 Stage-1 failures. Same tasks for A, B and C. Budget: 390 Haiku calls, no reviewer calls.
- Code: `experiments/selfrepair_b/prepare_arms.py` (quoted inputs, re-scoring; `fix_765.py` for the one task that needed a longer limit), `run_arms.py` (arms), `analyze_arms.py` (summary). Output: `results/run-B/arms_setup.json`, `arms_calls.jsonl`, `arms_summary.md`.
- The debug run and Stage 1 are unaffected by the exclusion. The earlier debug rows and Stage-1 rows are not rescored.

## 6b. Same-task rule (user question, answered)

Every task in the failing set goes through all three arms, A, B and C, each with its own two retries. The debug run gave each failed task only one arm, because it was a harness check and not a comparison. The main experiment does not do that. The failing set is fixed after Stage 1 and is identical across the three arms. If F > 40, the seeded random 40 are the same set for all three arms. No arm runs on a task that the others do not run on. Any task that fails to run in one arm (API error, budget stop) is reported as missing for that arm, and the comparison is restricted to tasks present in all three.

## 4. Items

- **Primary:** MBPP+ (378 tasks), EvalPlus `get_mbpp_plus()` (dataset from evalplus release v0.2.0, read at run time). Version pin: [VERIFY the exact evalplus package version in `uv.lock`] — evalplus 0.3.1 was installed for this check.
- **Secondary, conditional (§6):** HumanEval+ (164 tasks).

## 5. Metric

**pass@1 at k=2 retries** (solved within three attempts). A task is solved if any of attempts 1, 2, or 3 passes all scorer tests. Reported as count/total, for example "solved 31/40". Never labelled first-attempt pass@1.

## 5a. Reference gate (done, before any Haiku call)

| Check | Result |
|---|---|
| Canonical solutions, all 378 tasks | 378 pass (`results/run-B/reference_check.json`, `gate_ok: true`) |
| Negative control: stub `return None` | 0 pass |
| Negative control: empty program | 0 pass |

The gate failed twice before it passed. Each cause was in the scorer, not the data:
- Two equal `re.Match` objects compared unequal (identity). Fixed by normalising matches to (span, text) before comparing.
- Inputs with `inf` and `nan` could not round-trip through `repr`. Fixed by pickling the inputs.
- 4 reference solutions timed out at 5 s. The slowest, Mbpp/599, needs about 21 s over all its inputs. The timeout is now 60 s per task. Mbpp/255 also needed a raw-equality check before normalising, because its output has about 1.6M tuples.

## 6. Stop rule (numeric, F threshold settled at 40)

Let p1 = first-attempt pass rate on MBPP+ (378 tasks, default decoding), and F = failing tasks.

| Condition | Action |
|---|---|
| **S0 ceiling/floor:** p1 ≥ 0.95 (F ≤ 18) or p1 ≤ 0.05 (F ≥ 360) | Stop. Report the baseline score. Propose a harder design. Run no arms. (Project rule, 5-point threshold.) |
| **S1:** F ≥ 40 | Run arms A, B, C on all F failing tasks. No subsample (v3 decision: 65 tasks, 390 calls). |
| **S2:** 19 ≤ F ≤ 39 | Run the 164 HumanEval+ first attempts. Pool failures: F_pool = F_mbpp + F_humaneval. If F_pool ≥ 40, run the arms on a seeded random 40 of them. |
| **S3:** F_pool < 40 after S2 | Run no arms. Report underpowered, with the first-attempt baseline only. No tie or win claim. |

**Why 40 and not 30 (settles the conflict with `notes/paper-choice.md`).** The two numbers were both judgement calls. The earlier 30 came before any power analysis. 40 is chosen because: (a) with 30% of failing tasks discordant between arms, the 95% interval on the rate difference is ±19.6 pp at F = 30 and ±17.0 pp at F = 40; (b) it caps arm calls at 240 instead of 480. Neither value reaches the ±10 pp margin, and §6a shows why the count is not the binding constraint. `notes/paper-choice.md` now says 40 too.

**6a. What the failing count can and cannot show (answers "how many failures for a 2–3 task difference").**
- A net difference of 2–5 solved tasks is never significant under an exact paired (McNemar) test, at any failure count. The smallest significant pattern is 6 discordant pairs all in one direction (6 vs 0, p = 0.031).
- The 95% interval on the task-count difference is about ±1.96·√d, where d is the number of discordant pairs. Keeping it within ±3 tasks needs d ≤ 2. Realistic disagreement is far higher. At F = 40 with 30% discordance (d = 12) the interval is about ±7 tasks.
- So the answer is: no realistic number of failing tasks resolves a 2–3 task difference. The study can detect differences of about 6 tasks or more, and only when disagreement is mostly one-sided.

**Decision rule on the paired failing set (S1 and S2).** Paired CI for the rate difference: percentile bootstrap over tasks, B = 20,000, seed 0 (`experiments/selfrepair_b/ci_methods.py`). Verified against exact enumeration on a toy set and against the analytic bootstrap SD on the real data (`results/run-B/ci_verification.md`). The earlier Wilson-on-discordant-split interval is superseded (see §12c). Exact McNemar p-values are reported alongside.

| Classification | Condition on the 95% CI for (B − A) | Reading |
|---|---|---|
| **Supported (H1)** | lower bound > −10 pp | Blind resampling is non-inferior at the 10 pp margin |
| **Refuted (H1)** | upper bound < 0 pp | Self-repair is significantly better |
| **Inconclusive** | neither of the above | Not supported and not refuted. Report as underpowered, with the discordant-pair count. |

Example: CI from −14 to +3 pp. The lower bound is below −10, so H1 is not supported. The upper bound is above 0, so H1 is not refuted. Classification: **inconclusive**.

Inconclusive is the expected outcome given §6a, and it is stated now so that it cannot be argued into a win or a tie afterwards. Report the discordant-pair count for every comparison.

## 7. Call cap and cost

### Call cap

| Phase | Haiku calls | Notes |
|---|---|---|
| Debug run | ≤ 20 | §8. Hard cap. |
| Stage 1, MBPP+ first attempts | 378 | Greedy. The 10 debug first attempts are reused, so the true count is 368 new calls. The cap still counts all 378. |
| Stage 1b, HumanEval+ (only in S2) | ≤ 164 | Conditional |
| Arms A, B, C | ≤ 6 × 65 = 390 | 2 retries per failing task per arm, all 65 tasks (v3). Tasks solved at attempt 1 use no retries. |
| **Total, MBPP-only path** | **≤ 638** | 20 + 378 + 240 |
| **Total, with HumanEval fallback** | **≤ 802** | 20 + 378 + 164 + 240 |

The v1 cap was 1,042. It is now 802 at most, and 638 on the MBPP-only path.

### Cost

Price: Haiku 5.5, $0.10/MTok input, $0.50/MTok output (prompts up to 100K tokens).

- **Worst-case estimate per call** (before the debug run): 1,500 input tokens, +30% tokenizer allowance → about 2,000 input tokens, and 1,024 output tokens. Cost = 2,000 × $0.10/MTok + 1,024 × $0.50/MTok ≈ $0.00071.
- **Worst case for the whole plan:** 802 × $0.00071 ≈ **$0.57**. The $10 limit is therefore a backstop, not an expected constraint.
- **Real estimate:** after the debug run, replace the worst-case per-call number with the measured average input and output tokens, then multiply by the planned call count. The estimate is recorded in `results/run-B/debug_summary.md`.
- **Hard spend stop:** the harness adds up cost from logged usage after every call. At $10.00 cumulative, it stops and returns control to the user. This is an exit condition, not an optimisation.
- The "+30% tokenizer allowance" is taken from the pricing page's note on newer Claude models. Whether it applies to Haiku 5.5 is [VERIFY].

## 8. Debug run (approved): ≤ 20 Haiku calls

Purpose: check the harness, the prompt formats, the feedback path, and the token and cost logging. This is not a result.

| Part | Calls | What it tests |
|---|---|---|
| 10 MBPP+ tasks (`random.Random(0)`), first attempt | 10 | Real first-attempt pass rate, token logging |
| 2 forced-failure tasks (not among the 10), a stub `return None` as the failed first attempt, arms A, B, C once each | 6 | Arm prompts, feedback path, retry logging |
| Up to 4 real first-attempt failures, one retry each, arms cycled A, B, C | ≤ 4 | Retry path on real failures |
| **Total** | **≤ 20** | Enforced by the Budget class before each call |

Reporting: first-attempt pass rate on the 10 real tasks, with an interval. With n = 10 the interval is wide. The S0 ceiling rule is applied at Stage 1, not here. Forced-failure rows are reported separately and are never counted in any rate. Tokens and cost per call, and the measured average, feed the §7 cost estimate.

Unit tests (`experiments/selfrepair_b/test_harness.py`, mock model, no API calls): code extraction, arm prompts, feedback content, stop-on-pass, temperature, token and cost logging, and both budget caps. All pass.

## 9. Outputs

- `results/run-B/reference_check.json`: reference gate (done).
- `results/run-B/calls.jsonl`: one row per model call. Fields: run, task_id, benchmark, phase, arm, attempt, temperature, input tokens, output tokens, cost, passed, reason, forced flag, feedback, code, raw response.
- `results/run-B/debug_summary.md`: debug results, tokens, cost, and the cost estimate for §7.
- `results/run-B/summary.md` (later): counts beside every rate, paired CIs, discordant-pair counts, tokens per arm, and the H1 classification.
- `results/run-B/stop_rule_log.md` (later): the S0–S3 branch taken, with the numbers that triggered it.
- Raw outputs are kept. No row is deleted after the fact.

## 10. Alternative explanations to rule out or report

1. **Token budget (not matched):** report tokens per arm. A token-matched comparison is post hoc, if any.
2. **Held-out information in arm A:** for ordinary failures, feedback uses only the original MBPP asserts. For §2a tasks, arm A receives one held-out plus input and its expected output (§2a, §12c). Placebo C tests whether being told the attempt was wrong explains any gain, but C is not content-free (§12c).
3. **Ceiling or floor:** handled by S0.
4. **Contamination:** MBPP+ may be in Haiku's training data [VERIFY]. This cannot be controlled, and it is a stated limitation.
5. **Shared failing set:** the failing set comes from the same first attempt in every arm, so it does not bias the arm comparison.

## 11. What counts as a useful result

- H1 supported: a non-inferiority result for MBPP+, 3 attempts, one model, default decoding for all calls.
- H1 refuted: self-repair is significantly better. This matches the direction of 2604.10508, and extends it to a stronger model at a smaller budget.
- Inconclusive: the most likely outcome (§6a). It is reported with its discordant-pair count, and it is not read as a tie.

## 12. Decisions needed at the next gate

1. Confirm the feedback amendment (§2a).
2. Confirm the F threshold of 40 and the §6 classification.
3. Stage 1 approved and run (see `results/run-B/stage1_summary.md`). Retry arms not started; awaiting review.

## 12b. Stage 1 result (run; retry arms NOT started)

- Source: `results/run-B/stage1_summary.md`, `stage1_calls.jsonl`, `stage1_failures.json`.
- 378 first attempts, default decoding, 378 Haiku calls, $0.036.
- **F = 65 failing first attempts. First-attempt pass rate 0.828 (313/378).**
- **Branch: S1** (F ≥ 40). Arms A, B, C run on all 65 failing tasks (v3 decision, §6c; no subsample of 40). Executed: 327 arm attempts plus 9 reruns (§12c; `results/run-B/call_accounting.md`).
- **§2a tasks among the 65 failures: 53.** These pass every original MBPP assertion and fail the full suite. Arm A on them receives only the generic sentence. In a random 40 this is about 33.
- Implication for the H1 comparison: most of the self-repair arm would be a placebo-style line. This needs a decision before any arm runs (see the report).

## 12c. Results of the retry arms, CI correction, and interpretation (v3, executed)

**Reviewer round (claude-sonnet-5-5, one call, 2026-12-14).** Main threat named by the reviewer: arm A's lead comes from held-out scoring-suite information on the §2a tasks, so the H1 refutation cannot be read as a test of self-repair. The reviewer found the reported numbers consistent with the files (53/12 split, discordant counts, percentages, McNemar and analytic SDs). Suggested single check: an arm A0 on the same 65 tasks, with feedback limited to the original MBPP assertions (about 124 calls). A0 is not run. It needs approval, and the user rejected a similar arm before (arm D), so the decision is open.

**Calls.** Arms: 327 Haiku calls. Reruns: 1 lost (failed first attempt, result not logged, cost about $0.0001) and 8 logged, against the 9 approved. Total spend about $0.090. No reviewer calls.

**Results (65 tasks, same tasks in every arm).**

| Arm | Solved within 3 attempts | Retries near-identical to previous attempt |
|---|---|---|
| A, self-repair | 34 | 12/95 (13%) |
| B, blind resampling | 8 | 57/119 (48%) |
| C, placebo | 17 | 6/113 (5%) |

Paired differences, bootstrap CI, exact McNemar p:
- B − A: −40.0 pp (−52.3 to −27.7); discordant 1 B-only, 27 A-only; p < 0.001.
- B − C: −13.8 pp (−24.6 to −3.1); discordant 3 and 12; p = 0.035.
- A − C: +26.2 pp (+12.3 to +40.0); discordant 21 and 4; p < 0.001.
- §2a split: A − C is +30.2 pp (+15.1 to +45.3) on 53 tasks, and +8.3 pp (−25.0 to +41.7) on 12 non-2a tasks.

**CI correction (raised at review).**
- *Method used before:* a Wilson interval on the discordant split p = b/m, mapped to D = (2p − 1)·m/N. It conditions on the discordant count m and ignores its uncertainty.
- *Why the interval touched the estimate:* in the §2a set for B − A, b = 0 and c = 24. Every discordant pair goes one way, so p̂ = 0, and the mapped lower bound is exactly −m/N, the point estimate. This is a consequence of conditioning, not a data error. Confirmed by closed form (`results/run-B/ci_verification.md`, check 3).
- *Method now used:* percentile bootstrap over tasks, which does not condition on m. Checked against exact enumeration of all 6^6 resamples for a 6-task toy set (SD and percentiles agree), and against the analytic bootstrap SD on the real data (agreement within 0.1 pp). For B − A, the analytic SD is 6.45 pp, and ±1.96 SD gives −52.6 to −27.4, matching the bootstrap CI.
- *Superseded CIs* are kept in `arms_summary.md` for transparency, under a header marked DO NOT CITE. They must not appear in any report or paper. Only the bootstrap intervals above may be cited.
- The McNemar p-values are exact and unchanged.

**Reruns and H1.** All nine affected attempts were rerun. The rerun of Mbpp/748 was approved as one extra call (1 Haiku call, `results/run-B/arms_calls_rerun_748.jsonl`) and gave the same result as the original, so the solved counts are unchanged: A 34, B 8, C 17. The earlier lost call is not logged; it cost about $0.0001. The rerun results match the original attempts for all nine tasks, including Mbpp/558, which still passes.

**H1 classification.** REFUTED under the pre-registered rule: the upper bound of the bootstrap CI for B − A (−27.7) is below 0. The reruns do not change this.

**Interpretation of arm A's advantage (revised after review).**
- The advantage is concentrated in the 53 §2a tasks. On those, A solved 29 and B solved 5. On the 12 non-2a tasks, A, B and C solved 5, 3 and 4. That subset is too small to show any difference.
- Attributed to information about intended behaviour in an edge case: the expected output of a held-out plus input, which blind resampling never receives. This is the purpose of execution feedback.
- **Scope limit.** The information comes from the scoring suite, so it is held-out test feedback. Ordinary deployment does not have access to held-out tests. The result therefore says something about held-out test feedback in this design. It does not show that visible execution feedback helps in general.
- The bias direction still holds: any scoring-suite information favours A (2604.10508 §9, verified: "any leakage would inflate the condition that lost"). This design does not separate that information from the repair mechanism.
- **Working hypothesis, not a finding.** Stronger models' remaining MBPP+ failures may largely be misunderstandings of the specification, which execution feedback corrects and blind resampling does not. Evidence so far: the 53 §2a programs pass the original example assertions but fail a held-out input, and the held-out expected output shows the intended behaviour. This comes from one model, one benchmark, and 53 tasks. It is untested.

**Limitation: placebo wording.** Arm C's sentence "Your solution failed the tests. Write a corrected, different solution." is not content-free. The word "different" is an instruction, unlike the content-free notice in 2606.31511. This may have contributed to C solving more than B, and to C's low near-identical rate (5%). The C − B result therefore cannot be read as the effect of showing the failed program alone.

**Limitation: blind resampling under default decoding.** 48% of B's retries are near-identical to the previous attempt (57/119). Under default decoding B largely repeats its own program. B is therefore not a faithful test of blind resampling as the paper runs it (greedy first attempt, temperature 0.8 retries). The H1 refutation holds for this implementation, not for blind resampling in general. This is the decoding limitation of §3b, and it must be reported with the result.

**Harness fix, documented.** The load-error bug is fixed: `quoted_input_feedback` now reports the load error. It affected 9 arm-A attempt-3 calls. The reruns are in `arms_calls_rerun.jsonl` and supersede the original rows in the analysis. The original rows are kept.

## 13. Unverified items

- evalplus version pin in `uv.lock`, and the dataset release [VERIFY].
- Whether the API accepts a sampling seed for Haiku 5.5 [VERIFY].
- Whether the +30% tokenizer allowance applies to Haiku 5.5 [VERIFY].
- Newcombe (1998) method 10 for paired proportions was not implemented, and its formulas were not verified here. The bootstrap is used instead.
- Contamination of MBPP+ in Haiku's training data [VERIFY].
- Whether the 2606.31511 placebo wording is content-free as described in the paper [VERIFY on the full text].
- 2606.31511 beyond the first 100K characters [VERIFY].
- 2604.10508 feedback content for assertion failures [VERIFY].
