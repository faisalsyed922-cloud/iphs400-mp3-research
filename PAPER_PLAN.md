# Paper plan: blind resampling vs self-repair, claude-haiku-5-5 on MBPP+ (run B)

Status: draft compiled (`paper/main.pdf`, 5 pages). Not yet reviewed. Next gate: author review, then the one planned reviewer round.

## Decisions

- **Assurance:** draft (effort lite). No audit gate.
- **Reviewer budget:** one round, by claude-sonnet-5-5, on the full compiled draft, after the author's review. No plan, contract, figure, or section reviews.
- **Model calls until the next gate:** 0 Haiku, 0 reviewer.
- **Numbers:** every number in the text and tables comes from `paper/recompute_run_b.py` through `paper/generated/numbers.tex` and the two generated tables. No number is typed by hand.
- **Figures:** none. The study has no figure in the plan. The two tables are generated from the raw logs.
- **Sources:** the four arXiv papers and the MBPP paper were fetched in this session (abstract pages). The EvalPlus paper was fetched in this session. arXiv 2306.09896 was not fetched and is not cited.
- **Quote:** the Section 10 sentence is verified (author copied it from PDF page 6; matches `notes/paper-choice.md` line 23).
- **Unverified items kept as [VERIFY]:** the repair prompt contents of 2604.10508; the remaining text of 2606.31511 (only the first 100,000 characters were read).

## Structure (ICLR-style length, article class per course manual Appendix B)

1. Abstract (about 200 words; counts beside every rate)
2. Introduction: the gap in one sentence and the Section 10 passage from 2607.26117
3. Related work: 2607.26117 (anchoring, small models), 2604.10508 (self-repair preferred for capable models, HumanEval), 2606.31511 (placebo decomposition, small models)
4. Method: model and decoding, data and scoring, Stage 1, three arms, the metric labelled "solved within 3 attempts", statistics, call accounting
5. Results: Table 1 (per-arm counts), Table 2 (paired comparisons, bootstrap CIs, exact McNemar p), claim status
6. Limitations: opens with the required sentence from `NARRATIVE_REPORT.md`; held-out information confound; placebo wording; near-identical blind retries; small sample; same model family
7. Conclusion: what was learned; next experiment (arm A0, about 124 calls, not run)
8. Reproducibility and AI use statement: the recompute command; which model did what; the unreviewed-edits acknowledgment

## Checks completed

- `uv run python paper/recompute_run_b.py`: **34/34 checks pass** against `results/run-B/arms_summary.md`, `stage1_summary.md`, and `call_accounting.md`. Frozen folders `results/run-B/` and `runs/A/` unchanged (checksums before and after).
- Call total recomputed: 734 (18 debug + 378 Stage 1 + 327 arms + 9 reruns + 2 unlogged).
- Compiled with tectonic: no unresolved references, no overfull boxes.

## Known inconsistencies (not fixed; the source files are frozen)

- `results/run-B/stage1_summary.md` still says "seeded random 40 if F > 40" on its branch line. The run used all 65 (plan v3, §6c). The paper follows v3.
- `NARRATIVE_REPORT.md` states rates as whole percentages (for example 13%). The paper gives one decimal (12.6%). Counts are identical.
- 2604.10508 repair-prompt contents: [VERIFY].
- 2606.31511: partial read; its remaining content is [VERIFY].

## Open items for the author

- Review the draft; name any changes before the reviewer round.
- Decide whether to run arm A0 (about 124 Haiku calls, needs approval; not run).
