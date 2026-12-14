# mp3-check output (mp3-v2-20261111)

Repository: `iphs400-mp3-research`. Script checks: PASS earns the point, FAIL does not, SKIP could not be decided on this machine and is decided by the instructor. HUMAN checks are always decided by the instructor.

| Check | Result | What was checked |
|---|---|---|
| F1.1 | PASS | paper/main.tex and paper/references.bib exist |
| F1.2 | SKIP | paper/main.pdf exists; rebuild skipped (--no-build) |
| F1.3 | FAIL | the PDF has None pages (4 to 10 required) |
| F1.4 | PASS | abstract 204 words (250 at most); missing sections: none |
| F1.5 | PASS | placeholder marks in the LaTeX source: none |
| F1.6 | PASS | 2 table or figure environment(s) with a caption |
| F2.1 | PASS | raw result rows named in REPORT facts: results/run-B/stage1_calls.jsonl, results/run-B/arms_calls.jsonl (709 rows; 30 at least) |
| F2.2 | HUMAN | the baseline arm implements the base paper's mechanism, and the paper names the base-paper section |
| F2.3 | HUMAN | three arms on the same items: base method, your change, a simple control or ablation |
| F2.4 | HUMAN | 30 distinct items per arm, or 3 independent batches, or a stop rule written before the run fired and is reported with counts |
| F2.5 | HUMAN | the README's one recompute command rebuilds the main table from the committed raw rows with no model call (run in the grader's sandbox) |
| F3.1 | HUMAN | the plan records the debug-run baseline score before the main run (transcript or commit order shows it) |
| F3.2 | HUMAN | ceiling or floor decision: if the debug baseline was within 5 points of 0% or 100%, the plan says what changed or why the run went ahead |
| F3.3 | HUMAN | every rate in the abstract and the main results table has its count beside it (12/30, not only 40%) |
| F3.4 | HUMAN | an interval or the count of discordant items for the main comparison, and one sentence on the small-sample limit |
| T1.1 | PASS | 10 raw session file(s) in transcripts/; unparseable lines: 0 |
| T1.2 | PASS | 6 session(s) contain turns you typed (20 turns in total) |
| T1.3 | PASS | `/research-pipeline ... ref paper:` appears in a turn of a transcript |
| T1.4 | PASS | run A: runs/A/ present; tag mp3-run-a found; AUTO_PROCEED: true session found |
| T1.5 | PASS | 6 session(s) run by a model other than the executor (claude-haiku-5-5); if 0, the instructor reads the raw reviewer reply files instead |
| T1.6 | PASS | REPORT facts name the executor and reviewer models seen in the transcripts (claude-haiku-5-5, claude-sonnet-5-5) |
| T1.7 | PASS | transcripts/INDEX.md lists every session file and transcripts/DIALOGUE.md exists |
| T1.8 | PASS | files containing an Anthropic API key pattern: none |
| T2.1 | PASS | 16 replies you typed to the agent outside run A (3 at least) |
| T2.2 | PASS | 16 replies you typed to the agent outside run A (6 at least) |
| T2.3 | PASS | 13 replies carry a `DECISION: ACCEPT/REJECT/MODIFY` line (3 at least) |
| T2.4 | PASS | 15 of 16 replies have 25 words or more (half at least) |
| T2.5 | PASS | 15 replies set a call budget for the next step (2 at least) |
| T2.6 | PASS | 12 replies name, in backticks, a file that exists in the repository (3 at least) |
| T3.1 | FAIL | 0 reviewer reply file(s) under review-stage/ or .aris/traces/ |
| T3.2 | HUMAN | REPORT section 4 or the review file quotes one reviewer criticism from the raw reply |
| T3.3 | HUMAN | its disposition (fixed, accepted as a limitation, or rejected with a reason) is visible in a file or the paper |
| T4.1 | PASS | turns sent in bypassPermissions mode: 0 (0 required) |
| T4.2 | PASS | refine-logs/EXPERIMENT_PLAN.md: missing nothing |
| T4.3 | FAIL | usage ledger rows missing for session(s): 153a068c, 2b9b370a, 4807c1b9 |
| D1.1 | PASS | 6 references are both in references.bib and cited in main.tex (5 at least) |
| D1.2 | PASS | cited but not in the .bib: none; in the .bib but never cited: none |
| D1.3 | SKIP | at most one reference with a metadata mismatch (run with --online; the instructor confirms) |
| D1.4 | SKIP | no reference with a metadata mismatch (run with --online; the instructor confirms) |
| D1.5 | PASS | audit references table has 6 rows for 6 .bib entries |
| D2.1 | HUMAN | at least 80% of the numbers in the abstract trace to a raw file and a formula in the audit numbers table |
| D2.2 | HUMAN | all of them do |
| D2.3 | HUMAN | of the first five sentences in Related Work that attribute a claim to a source, at least four are supported by the quoted passage in the audit |
| D2.4 | HUMAN | all five are |
| D3.1 | FAIL | tags: mp3-ai-draft found, mp3-final missing, draft is an ancestor of final: no |
| D3.2 | PASS | audit tables: references 6 rows, numbers 12 rows, prose 7 rows (1 at least in each) |
| D3.3 | HUMAN | the first numbers row and the first prose row of the audit reproduce: the stated check or edit is what the files show |
| D3.4 | HUMAN | the abstract's main claim is no wider than the main results table supports |
| D4.1 | FAIL | README is missing: what this is, rebuild the PDF, recompute the results, repository map |
| D4.2 | FAIL | README AI-use statement; models in transcripts not named there: claude-haiku-5-5, claude-sonnet-5-5 |
| C1.1 | HUMAN | the gap is one specific unmet condition, stated in one sentence |
| C1.2 | HUMAN | a quoted base-paper passage with its section or page shows the gap |
| C1.3 | HUMAN | the three closest related works are named, each with its mechanism in one sentence |
| C1.4 | HUMAN | the paper says how the change differs from each of the three |
| C1.5 | HUMAN | the novelty claim is bounded by the search that was done (no 'first' or 'novel' without it) |
| C2.1 | HUMAN | the change is an operational rule or pseudocode, not a rewording |
| C2.2 | PASS | method code named in REPORT facts exists: experiments/selfrepair_b/run_arms.py |
| C2.3 | HUMAN | a falsifiable hypothesis and the outcome that would refute it are in the plan |
| C2.4 | HUMAN | the paper says which alternative explanation the control or ablation rules out |
| C2.5 | HUMAN | the paper says what was learned about the mechanism, also when the result is null |
| C3.1a | PASS | decision 1: your quoted words (12 or more) are in a turn you typed in `45ee186b-8b21-4073-b267-2fec5aaa83b2.jsonl` (record 1098) |
| C3.1b | PASS | decision 1: the agent's quoted proposal (8 words or more) is in an agent message before it |
| C3.1c | HUMAN | decision 1: what you say you checked is true in the file you name |
| C3.1d | HUMAN | decision 1: its effect is visible afterwards in a file, a commit or a later record |
| C3.2a | PASS | decision 2: your quoted words (12 or more) are in a turn you typed in `45ee186b-8b21-4073-b267-2fec5aaa83b2.jsonl` (record 1330) |
| C3.2b | PASS | decision 2: the agent's quoted proposal (8 words or more) is in an agent message before it |
| C3.2c | HUMAN | decision 2: what you say you checked is true in the file you name |
| C3.2d | HUMAN | decision 2: its effect is visible afterwards in a file, a commit or a later record |
| C3.3a | PASS | decision 3: your quoted words (12 or more) are in a turn you typed in `fe4a7e18-91ad-475f-a0e1-caa07fc0cfec.jsonl` (record 507) |
| C3.3b | PASS | decision 3: the agent's quoted proposal (8 words or more) is in an agent message before it |
| C3.3c | HUMAN | decision 3: what you say you checked is true in the file you name |
| C3.3d | HUMAN | decision 3: its effect is visible afterwards in a file, a commit or a later record |
| C4.1 | HUMAN | the three decisions come from at least two stages (choice or design, experiment, review or writing) |
| C4.2 | HUMAN | two threats to validity, each with its likely direction of effect, are in the paper |
| C4.3 | HUMAN | a next experiment and the outcome that would change the conclusion are stated |
| R1.1 | PASS | the seven numbered sections are present, in order: 1. facts; 2. what i tested; 3. three decisions; 4. run a and run b; 5. what my audit found; 6. result, weakest point and one traced number; 7. how my thinking changed |
| R1.2 | PASS | REPORT.md has 1445 words by this count (900 to 1,500) |
| R1.3 | PASS | unfilled template fields (<<...>>) left: 0 |
| R1.4 | PASS | 19 of 19 file pointers in REPORT.md resolve (10 pointers at least, 90% at least) |
| R1.5 | PASS | pointers that do not resolve: none |
| R2.1 | FAIL | fact 'paper pages': REPORT says '6'; the files say None |
| R2.2 | PASS | fact 'references cited': REPORT says '6'; the files say 6 |
| R2.3 | PASS | fact 'transcript sessions': REPORT says '10'; the files say 10 |
| R2.4 | PASS | fact 'replies to the agent': REPORT says '16'; the files say 16 |
| R2.5 | PASS | fact 'replies with a decision line': REPORT says '13'; the files say 13 |
| R3.1 | PASS | run A / run B table: 6 rows with both runs filled (6 at least) |
| R3.2 | HUMAN | one difference between the runs is attributed to one of your three decisions, or the report says no decision changed the outcome |
| R3.3 | HUMAN | the report says where run B was not better, or what it cost |
| R3.4 | HUMAN | the ceiling check result is stated with its number |
| R4.1 | PASS | audit counts in REPORT (6, 12, 7) against rows in the audit tables (6, 12, 7) |
| R4.2 | PASS | the Before quotation is in main.tex at mp3-ai-draft and gone from the final; the After quotation is in the final main.tex |
| R4.3 | HUMAN | one check that found nothing wrong is reported, with what was checked |
| R5.1 | HUMAN | the result is stated with counts |
| R5.2 | HUMAN | the weakest point and the test that would settle it are named |
| R5.3 | HUMAN | one number from the abstract is traced: value, raw file, formula |
| R5.4 | HUMAN | the instructor's recomputation of that number from the raw file matches |
| R6.1 | PASS | 'At the start': the quotation (8 words or more) is in the file named (transcripts/153a068c-fb0f-410f-ad68-0ec075b03113.jsonl) |
| R6.2 | FAIL | 'Turning point': the quotation (8 words or more) is in the file named (results/run-B/arms_summary.md) |
| R6.3 | HUMAN | what changed in your thinking is stated and follows from the turning point you quote |
| R6.4 | HUMAN | one concrete thing you would do differently next time |

Script checks: 45 PASS, 8 FAIL, 3 SKIP of 56. Human checks: 44. Total checks: 100 (one point each).
