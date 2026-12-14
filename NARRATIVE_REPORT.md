# Narrative report: blind resampling vs self-repair for claude-haiku-5-5 on MBPP+ (run B)

**Direction:** Does blind resampling still match or beat self-repair for a much stronger model (claude-haiku-5-5), measured by pass@1 at k=2 retries (solved within three attempts) on MBPP+? Ref paper: arXiv:2607.26117. Prior work checked: arXiv:2604.10508 (Sec. V-I, Table VII) and arXiv:2606.31511.
**Pipeline:** idea discovery (lite) → experiment plan → Stage 1 → retry arms → one review round. AUTO_PROCEED false. Human checkpoints at each gate. Paper writing (Workflow 3) not run; venue not set. HTML render not requested.
**Dates:** 2026-12-13 to 2026-12-14.
**Haiku requests, run B: 734** (debug 19 including the rejected probe; Stage 1 378; retry arms 327; reruns 10). Breakdown: `results/run-B/call_accounting.md`. Reviewer calls, run B: 1 (claude-sonnet-5-5).

## Main limitation (opening sentence)

**This study refutes one narrow claim: that blind resampling matches self-repair when the self-repair arm is also given a held-out test input and its expected output. It does not show that self-repair is more effective than blind resampling in general.**

## 1. Problem and claim

Prior work (2607.26117) finds that blind resampling beats self-repair for small code models (up to a first-attempt pass rate of 0.709 on MBPP+). It does not test a model with a much higher first-attempt pass rate. 2604.10508 compares repair and resampling on capable models, but on HumanEval, at five attempts, with no placebo arm, with different temperatures and without a token-matched budget. It reports that self-repair is preferred for capable models.

Our question: for claude-haiku-5-5 on MBPP+, with three attempts per task (one first attempt and two retries), does blind resampling match or beat self-repair?

Pre-registered hypothesis H1: on the first-attempt failures, blind resampling is non-inferior to self-repair at a 10 pp margin (lower bound of the 95% CI for B − A above −10 pp). H1 is refuted if the upper bound of that CI is below 0.

**Result:** H1 is refuted under this design. Given the confound in §4, this refutes H1 only for self-repair with held-out test feedback. It does not establish a general ordering of the two methods.

## 2. Method

- **Model and decoding:** claude-haiku-5-5 via the Messages API. The model rejects a temperature parameter (HTTP 400), so every call uses the API default decoding. This deviates from 2604.10508, which used greedy first attempts and temperature 0.8 retries.
- **Data:** MBPP+ (EvalPlus `get_mbpp_plus`, 378 tasks). Scoring uses all base and plus inputs against the canonical solution's output. Our scorer is reimplemented (no code copied from an unlicensed repository). It passed all 378 reference solutions, and both negative controls (a stub and an empty program) failed on every task.
- **Stage 1:** one first attempt per task, 378 calls. F = 65 failures. First-attempt pass rate 0.828 (313/378). Three of the 65 pass under the final scoring (see §2a), so the rate is 0.836 (316/378) on the final scoring.
- **Arms:** on the same 65 tasks, arm A (self-repair) gets the failed program and feedback. For ordinary failures, feedback is the first failing original MBPP assertion, with expected and actual values. For the 53 "§2a" tasks (those passing every original assertion but failing the full suite), feedback is one held-out plus input and its expected output. That input is excluded from scoring in every arm for that task. Arm B (blind resampling) gets the original prompt only. Arm C (placebo) gets the failed program and "Your solution failed the tests. Write a corrected, different solution." Each arm has up to two retries.
- **Similarity logging:** every retry is compared with the attempt it follows (difflib ratio on normalised code; near-identical is ratio ≥ 0.95 or identical). The 0.95 threshold follows 2604.10508 §5.
- **Statistics:** paired differences over the same 65 tasks, percentile bootstrap CIs over tasks (20,000 resamples, seed 0), exact McNemar p-values. The CI method was verified against exact enumeration on a toy set and against the analytic bootstrap SD (`results/run-B/ci_verification.md`).

## 3. Results

Solved within three attempts (out of 65 tasks):

| Arm | Solved | Near-identical retries (ratio ≥ 0.95 or identical) |
|---|---|---|
| A, self-repair | 34 | 12/95 (13%) |
| B, blind resampling | 8 | 57/119 (48%) |
| C, placebo | 17 | 6/113 (5%) |

Paired differences (bootstrap 95% CI, exact McNemar p):

| Comparison | Difference (pp) | 95% CI (pp) | Discordant pairs | p |
|---|---|---|---|---|
| B − A, all 65 | −40.0 | −52.3 to −27.7 | 1 B-only, 27 A-only | < 0.001 |
| B − C, all 65 | −13.8 | −24.6 to −3.1 | 3 B-only, 12 C-only | 0.035 |
| A − C, all 65 | +26.2 | +12.3 to +40.0 | 21 A-only, 4 C-only | < 0.001 |
| B − A, §2a (53 tasks) | −45.3 | −58.5 to −32.1 | 0 B-only, 24 A-only | < 0.001 |
| A − C, §2a (53 tasks) | +30.2 | +15.1 to +45.3 | 18 A-only, 2 C-only | < 0.001 |
| B − A, non-§2a (12 tasks) | −16.7 | −50.0 to +16.7 | 1 B-only, 3 A-only | 0.625 |
| A − C, non-§2a (12 tasks) | +8.3 | −25.0 to +41.7 | 3 A-only, 2 C-only | 1.000 |

Solved counts on the §2a and non-§2a subsets: A 29 and 5; B 5 and 3; C 13 and 4.

**Claim status.**
- **H1 (B vs A, non-inferiority at 10 pp): refuted** under the pre-registered rule, since the upper bound (−27.7 pp) is below 0. Reruns did not change the counts.
- **The A advantage is concentrated in the §2a tasks.** On the 12 non-§2a tasks, the arms differ by at most two tasks. That subset is too small to show a difference.
- **The H1 result is confounded by the held-out information in arm A** (§4), so it does not establish that self-repair is better than blind resampling in general.
- **Blind-resampling retries are often near-identical** (48%) under default decoding. Blind resampling in this implementation is therefore weaker than the paper's version. This is a second limitation.

## 4. Limitations

**Main: held-out information in arm A.** On the 53 §2a tasks, arm A alone receives a held-out plus input and its expected output. Excluding that input from scoring does not remove its information about the intended behaviour, which can help on the other inputs too. Arm A's advantage on these tasks (29 vs 5 for B) is therefore not separable from the repair mechanism in this design. The result refutes "blind resampling matches self-repair with held-out test feedback." It does not refute "blind resampling matches self-repair with visible execution feedback," and it does not show self-repair is generally better. A separate design would be needed for that. A control with only visible-test feedback would separate the two, but it was not run. The user declined a further arm (A0) because, on the §2a tasks, it would be close to the placebo arm C, which is already reported.

**Secondary 1: placebo wording.** Arm C's sentence "Your solution failed the tests. Write a corrected, different solution." is not content-free. The word "different" is an instruction, unlike the content-free notice in 2606.31511. It may have contributed to C solving more tasks than B, and to C's low near-identical rate (5%). The C − B difference cannot be read as the effect of showing the failed program alone.

**Secondary 2: near-identical blind retries under default decoding.** 48% of B's retries are near-identical to the previous attempt, which means B largely repeats its own program. B is therefore not a faithful test of blind resampling as the paper runs it (greedy first attempt, temperature 0.8 retries). The result holds for this implementation only.

**Other limitations:**
- Decoding differs from 2604.10508 throughout (§2).
- Power: 65 failing tasks; discordant pairs are 28 for B vs A. An interval of ±10 pp is not reachable at this size.
- Only one model and one benchmark. The specification-mismatch account of the §2a failures (below) is a working hypothesis from 53 tasks.
- The 12 non-§2a tasks cannot distinguish the arms.
- The bootstrap CI is an approximation at small N and extreme proportions. Newcombe (1998) method 10 for paired proportions was not implemented and not verified here.

**Working hypothesis (not a finding).** The §2a programs pass the original example assertions but fail a held-out input, and the held-out expected output shows the intended behaviour. This suggests that a stronger model's remaining MBPP+ failures may often be misreadings of the specification, which execution feedback corrects and blind resampling does not. This comes from one model, one benchmark and 53 tasks. It was not tested.

**Scope of the claim.** Results apply to claude-haiku-5-5, MBPP+, default decoding, three attempts, and held-out test feedback in arm A. They do not establish a general ordering of self-repair and blind resampling.

## 5. Figure and table inventory

- Table 1: per-arm solved counts and near-identical rates (§3).
- Table 2: paired comparisons with bootstrap CIs and McNemar p-values (§3).
- Table 3: CI verification checks (`results/run-B/ci_verification.md`).
- Figures: none. No manual figures are required.

## 6. Corrections and superseded numbers

- The earlier Wilson-on-discordant-split CIs (conditional on the discordant count) are **superseded and must not be cited**. It touched the point estimate at b = 0 (§2a, B − A) because of the conditioning, which is not a data error. The superseded values appear only in `results/run-B/arms_summary.md` under a DO NOT CITE header.
- Arm A's near-identical count is **12/95 (13%)** after the reruns. Earlier outputs showed 13/95; use 12/95.
- The 9 affected arm-A attempt-3 calls had a feedback bug (a load error was reported as a generic message). All 9 were rerun and the rerun rows supersede the originals; the pass/fail results are unchanged (`arms_calls_rerun.jsonl`, `arms_calls_rerun_748.jsonl`).

## 7. Follow-ups (not run)

- Arm A0 (self-repair with feedback limited to the original assertions on all 65 tasks): declined by the user. Not run.
- Newcombe (1998) method 10 for paired proportions: not implemented.
- Verify the placebo wording in 2606.31511 against the full text.
- Confirm the MBPP+ dataset version and the base-versus-plus split in the EvalPlus release used.
- Contamination of MBPP+ in Haiku's training data: unknown.

## 8. Unverified items

- EvalPlus package version in `uv.lock` [VERIFY].
- Whether the API accepts a sampling seed for Haiku 5.5 [VERIFY]. Not used.
- Whether the +30% tokenizer allowance applies to Haiku 5.5 [VERIFY]. Cost estimates were replaced by measured usage.
- 2604.10508 feedback content for assertion failures [VERIFY].
- 2606.31511 full text beyond the first 100,000 characters [VERIFY].

## 9. Files

- Plan: `refine-logs/EXPERIMENT_PLAN.md` (v3, §12c).
- Idea stage: `idea-stage/IDEA_REPORT.md`.
- Run A (frozen, unchanged): `runs/A/`.
- Results: `results/run-B/` (`reference_check.json`, `debug_summary.md`, `stage1_summary.md`, `stage1_failures.json`, `arms_setup.json`, `arms_summary.md`, `ci_verification.md`, `call_accounting.md`, and the call logs).
- Code: `experiments/selfrepair_b/`.
- Paper: not written.
