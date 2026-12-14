# Idea report (lite): blind resampling vs self-repair for claude-haiku-5-5

Status: NOT ACCEPTED. Waiting at Gate 1. No model calls have been made.

## Candidate idea
Test whether blind resampling still matches or beats self-repair for a much stronger model (claude-haiku-5-5), measured by pass@1 at k=2 retries on MBPP+.

- Source paper: arXiv:2607.26117 (Verma, submitted 28 Jul 2026). Checked via the abstract page: the page has only the abstract and metadata. The Conclusion quote in `notes/paper-choice.md` ("sharpest remaining test") is from the full PDF and is NOT verified here [VERIFY].
- Code: https://github.com/vermayuvraj/self-improving-agent. Python, uv project, tests under `tests/`. No LICENSE file found, so reuse of code needs a check [VERIFY].
- Planned arms: (1) self-repair, (2) blind resampling, (3) placebo control.

## Novelty check (lite, not done)
No literature search or novelty check was run in this pass. The reviewer's suggested prior-work leads are unverified: Olausson et al. on repair vs. sample budget, and reports of frontier models benefiting from execution feedback [VERIFY both].

## Reviewer verdict (claude-sonnet-5-5, tools off)
MODIFY. Main points:
1. The gap is weak. Extrapolating a trend from three points (r = 0.96) suggests a tie. The gap may be answered by equal-budget comparisons in prior work [VERIFY].
2. The stop rule "F >= 30, else add HumanEval+" is a count threshold, not a power rule. What matters is the number of discordant pairs. With about 30 paired outcomes the interval is roughly ±15 pp.
3. Confounds: blind resampling is independent draws (effectively pass@3 relative to sequential arms); early exit gives unequal token budgets; greedy first attempts selected for failures; quoting assertion outputs in feedback may enable hardcoding; MBPP+ contamination is possible.
4. Required change: a power-based stop rule, stated before the run, with a pre-registered equivalence margin. If it cannot be reached, report the study as underpowered.

## Plan as it stands (from `notes/paper-choice.md`)
- Stage 1 baseline: 378 greedy first attempts on claude-haiku-5-5, no retries. Record F.
- Project rule: report the baseline score before any main run. If it is at or near 0% or 100% failure, say so and propose a harder design. Do not launch the main run.
- Cost ceiling if F >= 30: 378 + at most 6F calls. Reviewer suggests raising the threshold to F >= 100 or a discordant-pair target.

## Options
1. **Modify, then run Stage 1 (recommended).** Adopt the reviewer's power-based stop rule and a stated equivalence margin, fix the decoding settings (greedy first attempt, temperature 0.8 retries, max 2 retries), and run the 378-call baseline. Then decide on the arms.
2. **Harder design.** Use the HumanEval+ set or a harder task pool from the start, which gives more failures per call.
3. **Stop.** Keep the paper choice and gap as notes only.

Recommendation: option 1. It is the smallest change that answers the reviewer's main objection, and the baseline result decides whether the main run is worth the cost.

## Items needing your decision before Stage 1
- Confirm the stop rule and equivalence margin.
- Confirm the exact prompt text (not yet written).
- Confirm that a 378-call Haiku baseline is approved (this spends API budget; no call has been made).
- Confirm that no LICENSE means the repo is used only as a reference, not copied.

[[GATE: idea selection]]
