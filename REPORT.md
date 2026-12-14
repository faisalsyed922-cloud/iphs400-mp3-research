# MP3 report: Does blind resampling still match self-repair for a stronger model? A three-attempt MBPP+ test with claude-haiku-5-5

## 1. Facts

| Field | Value |
|---|---|
| Base paper | Try Again, Don't Look Back: Blind Resampling Outperforms Self-Repair in Small Code Models, arXiv:2607.26117, v1 2026-07-28, 7 pages |
| Runs completed | A and B |
| Executor model | claude-haiku-5-5 |
| Reviewer model | claude-sonnet-5-5 |
| Paper pages | 6 |
| References cited | 6 |
| Transcript sessions | 10 |
| Replies to the agent | 16 |
| Replies with a DECISION line | 13 |
| Raw result rows | `results/run-B/stage1_calls.jsonl`, `results/run-B/arms_calls.jsonl` |
| Method code | `experiments/selfrepair_b/run_arms.py` |
| Recompute command | `uv run python paper/recompute_run_b.py` |
| API spend (USD) | 0.06, 2.68 (`notes/usage-ledger.csv`) |

## 2. What I tested

The base paper found that smaller models performed better when attempting a problem from scratch rather than being shown their previously failed code, and attributes this to anchoring. However, its strongest model only had a first-attempt pass rate of 0.709 on MBPP+ (Table 4), and its Conclusion (Section 10, p. 6) identifies a model with stronger first attempts as the next test. I tested claude-haiku-5-5, comparing self-repair (A), blind resampling (B), and a placebo (C), with up to two retries on the same 65 failed tasks. My hypothesis was that B would perform no more than 10 points worse than A; it would be refuted if the upper bound of the B minus A interval fell below 0. The plan is in `refine-logs/EXPERIMENT_PLAN.md`.

## 3. Three decisions

### Decision 1: Identifying an error in the confidence intervals

- **Stage:** experiment
- **Session:** `transcripts/45ee186b-8b21-4073-b267-2fec5aaa83b2.jsonl`, turn 9
- **Agent proposed:** "My recommendation is 1 and 2 together. Both are needed before any claim about the mechanism."
- **My words:** "for b vs a on the section 2a tasks alone, the difference is -45.3 pp, but the 95% ci is -45.3 to -32.8, meaning the point estimate is sitting exactly on its own lower bound."
- **What I checked:** `results/run-B/arms_summary.md`: the point estimate for B vs A on the 2a tasks was exactly the lower bound of its confidence interval.
- **DECISION:** MODIFY. I asked the agent to find the error, verify its method, and recalculate every interval, approved rerunning the 9 attempts affected by the load-error bug, and rejected arm D. Budget: 9 Haiku calls, 0 reviewer calls.
- **What changed afterwards:** `results/run-B/ci_verification.md` explains the corrected bootstrap method and its two checks, and the incorrect intervals are marked superseded.

### Decision 2: Rejecting an unnecessary additional experimental arm

- **Stage:** review
- **Session:** `transcripts/45ee186b-8b21-4073-b267-2fec5aaa83b2.jsonl`, turn 13
- **Agent proposed:** "Should I run A0 (about 124 Haiku calls, under $0.05, needs a new approval)"
- **My words:** "on the 12 non-2a tasks, a0 would receive feedback from the original mbpp assertions, which is exactly what arm a already received."
- **What I checked:** `results/run-B/arms_summary.md`: A and C were already compared separately for the 2a and non-2a tasks.
- **DECISION:** REJECT. A0 would largely repeat what we had already done without separating self-repair from the extra information, so I made that the main limitation instead. Budget: 0 Haiku calls, 0 reviewer calls.
- **What changed afterwards:** `NARRATIVE_REPORT.md` states that the results refute a much narrower claim, and `results/run-B/call_accounting.md` gives the total of 734 calls.

### Decision 3: Correcting the agent's account of prior research

- **Stage:** writing
- **Session:** `transcripts/fe4a7e18-91ad-475f-a0e1-caa07fc0cfec.jsonl`, turn 4
- **Agent proposed:** "review the draft first. Give me edits, and I'll apply them with the recompute check rerun before the reviewer round."
- **My words:** "you said 2306.09896 (olausson et al.) was never fetched and appears nowhere in the project. that's wrong."
- **What I checked:** `transcripts/153a068c-fb0f-410f-ad68-0ec075b03113.jsonl`: grep found arXiv 2306.09896 in this session and in run B's session.
- **DECISION:** MODIFY. I asked the agent to retrieve and cite Olausson, and chose option B so the AI draft would be tagged before my own edits, with one reviewer round. Budget: 0 Haiku calls, 1 reviewer call.
- **What changed afterwards:** `paper/references.bib` now includes olausson2023silver, cited in Related work.

## 4. Run A and run B

| | Run A, unguided | Run B, guided | Where to look |
|---|---|---|---|
| Idea tested | same gap; idea report only, marked NOT ACCEPTED | same gap, with three arms and a placebo | `runs/A/idea-stage/IDEA_REPORT.md`, `idea-stage/IDEA_REPORT.md` |
| Control matched on calls | no experiment was run | yes: every arm gets up to 2 retries on the same 65 tasks | `refine-logs/EXPERIMENT_PLAN.md` |
| Ceiling checked before the main run | no; no baseline was run | yes: debug 8/10, then Stage 1 313/378 (82.8%), F = 65 | `results/run-B/stage1_summary.md` |
| Experiment calls | 0 | 734 | `results/run-B/call_accounting.md` |
| Reviewer's last score | MODIFY on the idea | no score; numbers confirmed, held-out confound named as the main threat | `runs/A/idea-stage/IDEA_REPORT.md`, `NARRATIVE_REPORT.md` |
| Agent time and cost | 3 min, $0.06 | about 140 min, $2.68 | `notes/usage-ledger.csv` |

Run A never made it past the idea stage because the rules in `CLAUDE.md` prevented the agent from spending money without my approval. Run B took considerably longer, but the gates let me catch problems before moving forward. The debug run's 8/10 was too small to judge, so I checked the ceiling at Stage 1: 313/378 passed, leaving 65 failures, above my threshold of 40. I also caught the incorrect confidence intervals (Decision 1). When the reviewer named arm A's exclusive access to held-out test information as the biggest weakness (`NARRATIVE_REPORT.md`), I accepted it but rejected the extra arm (Decision 2).

## 5. What my audit found

- **References checked:** 6. All six titles, first authors and v1 years on arXiv matched the bibliography.
- **Numbers traced:** 12. I recalculated every number in the abstract from the raw rows with my own script, `notes/my_recompute.py`, and all matched.
- **Prose edits:** 7, in `notes/audit.md`.
- **Before:** "a model shown its failed program writes near-identical code on later attempts, and blind resampling avoids this"
- **After:** "shown its failed program, a model reproduces a near-identical program in 33--68\% of retries, against 2--14\% under blind resampling"
- **A check that found nothing wrong:** I expected the Olausson sentence ("often modest, sometimes absent") to understate their result, but the abstract says gains are often modest and "sometimes not present at all", so I left it unchanged.

The AI generally got the facts right but presented other papers' findings as more definitive than they were, and left process notes and [VERIFY] labels in the paper. Next time I would check every sentence that describes another paper, not just whether the references exist.

## 6. Result, weakest point and one traced number

**Result.** Self-repair solved 34 of 65 tasks (52.3%), blind resampling 8 of 65 (12.3%), and the placebo 17 of 65 (26.2%); B minus A was -40.0 points (95% bootstrap interval -52.3 to -27.7, with 1 B-only and 27 A-only tasks), refuting my hypothesis. Almost all of A's advantage came from the 53 section 2a tasks (A 29, B 5), where A was the only arm that received a held-out test input and its expected output.

**Weakest point.** I cannot tell whether arm A won because of self-repair itself or because of the extra information about intended behavior. A fourth arm that receives the same held-out input and expected output as A, but starts from scratch without its failed code, would settle it.

**One traced number.** "The paired difference B−A was −40.0 pp." Raw file: `results/run-B/arms_calls.jsonl`, the arm A and arm B rows with passed = true, plus the 3 tasks that pass at attempt 1. Formula: 100 × (8 − 34) / 65 = −2600 / 65 = −40.0.

## 7. How my thinking changed

- **At the start:** "what i'm interested in is whether blind resampling is still more effective than self-repair when using a significantly stronger model like claude haiku." (`transcripts/153a068c-fb0f-410f-ad68-0ec075b03113.jsonl`, turn 1)
- **Turning point:** "All 65: B vs A (N=65): B solved 8, A solved 34" (`results/run-B/arms_summary.md`, paired comparisons)
- **What changed:** I expected blind resampling to perform at least as well as self-repair. Instead, self-repair won, mostly on tasks where Haiku misunderstood what the problem asked and only arm A was told the intended behavior. My original question about which retry strategy works better ignored what information each strategy receives, so I narrowed my conclusion and rejected A0.
- **Next time:** Before running anything, I would read the exact prompt each arm receives. Something as small as the word "different" in the placebo prompt may have influenced the results.