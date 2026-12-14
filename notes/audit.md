# Audit of the AI draft (tag mp3-ai-draft)

## References (identity)
| Key | Identifier | Title matches | First author matches | Year | Result |
|---|---|---|---|---|---|
| verma2026blind | arXiv:2607.26117 | yes | yes (Yuvraj Verma) | v1 2026-07-28 | correct, no change |
| olausson2023silver | arXiv:2306.09896 | yes | yes (Theo X. Olausson) | v1 2023-06-16; later ICLR 2024 version, preprint year kept | correct, no change |
| arimbur2026tries | arXiv:2604.10508 | yes | yes (Johin Johny Arimbur) | v1 2026-04-12 | correct, no change |
| iscan2026falsification | arXiv:2606.31511 | yes | yes (Mehmet Iscan) | v1 2026-06-30 | correct, no change |
| liu2023evalplus | arXiv:2305.01210 | yes | yes (Jiawei Liu) | v1 2023-05-02 | correct, no change |
| austin2021mbpp | arXiv:2108.07732 | yes | yes (Jacob Austin) | v1 2021-08-16 | correct, no change |

## Citations (support)
| # | Sentence in the draft | Source passage | Decision |
|---|---|---|---|
| 1 | Verma: "a model shown its failed program writes near-identical code on later attempts, and blind resampling avoids this" | Abstract, p. 1: "We attribute this to anchoring: when shown its previous attempt, a model reproduces a near-identical program in 33–68% of retries, against 2–14% under blind resampling." | rewrite: the draft says always and never; the source gives shares. New sentence gives 33–68% vs 2–14% |
| 2 | Verma: "Qwen2.5-Coder 7B baseline has a first-attempt pass rate of 0.709 on MBPP+ ... DeepSeek-Coder (its Sec. 8)" | Table 4, Qwen 7B row: pass@1 0.709; Sec. 8 reports DeepSeek-Coder 1.3B and 6.7B | supported, no change |
| 3 | Olausson: "gains that are often modest, sometimes absent once repair cost is counted" | Abstract: "When the cost of carrying out repair is taken into account, performance gains are often modest, ... and are sometimes not present at all." | supported, no change |
| 4 | Arimbur: self-repair is "the preferred strategy for capable models" | Sec. V-I, p. 8: "The practical implication is that self-repair is the preferred strategy for capable models" | supported, no change; quotation exact; the feedback and temperature confound is already stated in the next sentence of the draft |
| 5 | Iscan: placebo arm "on small frozen models and on HumanEval+ and MBPP+. It reports that blind resampling beat a bare-code retry at small scale." | Abstract: "Blind resampling exceeded bare-code retry by +18 net unlocks (25/7, Holm p=0.0021)." and "Code-plus-facts and blind resampling tied at 26 unlocks each (not equivalence)." | rewrite: supported but too narrow; add 0.5B–1.5B models, tasks that failed eight initial candidates, and the tie with code-plus-facts |

## Numbers
| Number in the abstract | Raw file | Formula | Result |
|---|---|---|---|
| 378 tasks | results/run-B/stage1_calls.jsonl | distinct task_id | 378, correct |
| 65 failed (original scoring) | results/run-B/stage1_calls.jsonl | rows with passed = false | 65, correct |
| 62 failed (final scoring) | stage1 rows; 3 tasks pass at attempt 1 under final scoring (Mbpp/294, /622, /771, listed at the arms gate) | 65 - 3 = 62; also 378 - 316 | 62, correct |
| A solved 34/65 | results/run-B/arms_calls.jsonl | distinct task_id with arm A and passed = true, plus the 3 attempt-1 tasks | 34, correct |
| B solved 8/65 | results/run-B/arms_calls.jsonl | same, arm B | 8, correct |
| C solved 17/65 | results/run-B/arms_calls.jsonl | same, arm C | 17, correct |
| discordant 1 B-only, 27 A-only | results/run-B/arms_calls.jsonl | set differences of the solved sets | 1 and 27, correct |
| B - A = -40.0 pp | results/run-B/arms_calls.jsonl | 100 x (8 - 34) / 65 | -40.0, correct |
| 95% CI -52.3 to -27.7 pp | results/run-B/arms_calls.jsonl | by hand: mean -0.400, var 28/65 - 0.16 = 0.271, se sqrt(0.271/65) = 0.0645, +/- 1.96 se | -52.6 to -27.4 (normal approx.); agrees with the bootstrap -52.3 to -27.7 within 0.3 pp, correct |
| B near-identical 57/119 | results/run-B/arms_calls.jsonl | arm B rows with near_identical = true / arm B rows | 57 / 119, correct |
| held-out input to A on 50 tasks | results/run-B/arms_calls.jsonl | distinct arm A task_id with a quoted input | 50, correct |
| 53 section 2a tasks | results/run-B/arms_calls.jsonl | 50 two_a tasks with retry rows + 3 attempt-1 tasks | 53, correct |

## Prose
| Location | Before | After | Reason |
|---|---|---|---|
| Abstract, sentence 3 | "Prior work finds blind resampling ahead for small code models, but tests no model whose first attempts are strong." | "...work on stronger models favors self-repair but has no placebo arm and uses a different temperature in each arm." | too broad: 2604.10508 tested Llama 3.3 70B (I checked its Table VII) |
| Related work, Verma | "writes near-identical code on later attempts, and blind resampling avoids this" | "reproduces a near-identical program in 33-68% of retries, against 2-14% under blind resampling" | overstated; see Citations row 1 |
| Related work, Olausson | WebFetch and character-count sentences ending "this absence is [VERIFY]" | "It has no placebo arm." | I searched the full PDF for "placebo": 0 results; the tool details were process notes, not content |
| Related work, Arimbur | "Whether its repair prompt includes expected-versus-actual values is [VERIFY]." | states what Sec. IV-A says: problem, previous code and error message; values not specified | I read Sec. IV-A (p. 3) and replaced the placeholder with what it says |
| Related work, Iscan | scope sentence, and "its remaining content is [VERIFY]" | adds 0.5B-1.5B models, 8 failed candidates, the 25 vs 7 unlocks and the tie; placeholder sentence removed | narrower than the source (Citations row 5); every claim is checked against the abstract |
| Conclusion, next experiment | recommends arm A0 (feedback limited to original MBPP assertions) | a fourth arm: blind resampling given the same held-out input, without the failed program | A0 repeats A on the 12 non-2a tasks and is nearly C on the 53 2a tasks, as I argued at the review gate; the new arm isolates whether seeing the failed code matters |
| Whole paper, [VERIFY] marks | 3 left | 0 | each resolved by a check or removed (rows above) |
