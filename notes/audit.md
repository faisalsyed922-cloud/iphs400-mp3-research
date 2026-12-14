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

## Prose
| Location | Before | After | Reason |
|---|---|---|---|
