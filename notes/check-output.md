# mp3-check output (mp3-v2-20261111)

Repository: `iphs400-mp3-research`. Script checks: PASS earns the point, FAIL does not, SKIP could not be decided on this machine and is decided by the instructor. HUMAN checks are always decided by the instructor.

| Check | Result | What was checked |
|---|---|---|
| F1.1 | FAIL | paper/main.tex and paper/references.bib exist |
| F1.2 | FAIL | paper/main.pdf exists; rebuild skipped (--no-build) |
| F1.3 | FAIL | the PDF has None pages (4 to 10 required) |
| F1.4 | FAIL | abstract 0 words (250 at most); missing sections: introduction, related work, method or setup, results, limitations, conclusion |
| F1.5 | SKIP | placeholder marks in the LaTeX source: none |
| F1.6 | FAIL | 0 table or figure environment(s) with a caption |
| F2.1 | FAIL | raw result rows named in REPORT facts: none (0 rows; 30 at least) |
| F2.2 | HUMAN | the baseline arm implements the base paper's mechanism, and the paper names the base-paper section |
| F2.3 | HUMAN | three arms on the same items: base method, your change, a simple control or ablation |
| F2.4 | HUMAN | 30 distinct items per arm, or 3 independent batches, or a stop rule written before the run fired and is reported with counts |
| F2.5 | HUMAN | the README's one recompute command rebuilds the main table from the committed raw rows with no model call (run in the grader's sandbox) |
| F3.1 | HUMAN | the plan records the debug-run baseline score before the main run (transcript or commit order shows it) |
| F3.2 | HUMAN | ceiling or floor decision: if the debug baseline was within 5 points of 0% or 100%, the plan says what changed or why the run went ahead |
| F3.3 | HUMAN | every rate in the abstract and the main results table has its count beside it (12/30, not only 40%) |
| F3.4 | HUMAN | an interval or the count of discordant items for the main comparison, and one sentence on the small-sample limit |
| T1.1 | FAIL | 0 raw session file(s) in transcripts/; unparseable lines: 0 |
| T1.2 | FAIL | 0 session(s) contain turns you typed (0 turns in total) |
| T1.3 | FAIL | `/research-pipeline ... ref paper:` appears in a turn of a transcript (not found) |
| T1.4 | FAIL | run A: runs/A/ missing; tag mp3-run-a not found; AUTO_PROCEED: true session not found |
| T1.5 | FAIL | 0 session(s) run by a model other than the executor (None); if 0, the instructor reads the raw reviewer reply files instead |
| T1.6 | FAIL | REPORT facts name the executor and reviewer models seen in the transcripts (None, None) |
| T1.7 | FAIL | transcripts/INDEX.md lists every session file and transcripts/DIALOGUE.md exists |
| T1.8 | PASS | files containing an Anthropic API key pattern: none |
| T2.1 | FAIL | 0 replies you typed to the agent outside run A (3 at least) |
| T2.2 | FAIL | 0 replies you typed to the agent outside run A (6 at least) |
| T2.3 | FAIL | 0 replies carry a `DECISION: ACCEPT/REJECT/MODIFY` line (3 at least) |
| T2.4 | FAIL | 0 of 0 replies have 25 words or more (half at least) |
| T2.5 | FAIL | 0 replies set a call budget for the next step (2 at least) |
| T2.6 | FAIL | 0 replies name, in backticks, a file that exists in the repository (3 at least) |
| T3.1 | FAIL | 0 reviewer reply file(s) under review-stage/ or .aris/traces/ |
| T3.2 | HUMAN | REPORT section 4 or the review file quotes one reviewer criticism from the raw reply |
| T3.3 | HUMAN | its disposition (fixed, accepted as a limitation, or rejected with a reason) is visible in a file or the paper |
| T4.1 | FAIL | turns sent in bypassPermissions mode: 0 (0 required) |
| T4.2 | FAIL | no plan found (notes/plan.md, notes/budget-plan.md or refine-logs/EXPERIMENT_PLAN.md) |
| T4.3 | FAIL | usage ledger rows missing for session(s): none |
| D1.1 | FAIL | 0 references are both in references.bib and cited in main.tex (5 at least) |
| D1.2 | FAIL | cited but not in the .bib: none; in the .bib but never cited: none |
| D1.3 | SKIP | at most one reference with a metadata mismatch (run with --online; the instructor confirms) |
| D1.4 | SKIP | no reference with a metadata mismatch (run with --online; the instructor confirms) |
| D1.5 | FAIL | audit references table has 0 rows for 0 .bib entries |
| D2.1 | HUMAN | at least 80% of the numbers in the abstract trace to a raw file and a formula in the audit numbers table |
| D2.2 | HUMAN | all of them do |
| D2.3 | HUMAN | of the first five sentences in Related Work that attribute a claim to a source, at least four are supported by the quoted passage in the audit |
| D2.4 | HUMAN | all five are |
| D3.1 | FAIL | tags: mp3-ai-draft missing, mp3-final missing, draft is an ancestor of final: no |
| D3.2 | FAIL | audit tables: references 0 rows, numbers 0 rows, prose 0 rows (1 at least in each) |
| D3.3 | HUMAN | the first numbers row and the first prose row of the audit reproduce: the stated check or edit is what the files show |
| D3.4 | HUMAN | the abstract's main claim is no wider than the main results table supports |
| D4.1 | FAIL | README is missing: what this is, rebuild the PDF, recompute the results, repository map |
| D4.2 | FAIL | README AI-use statement; models in transcripts not named there: none |
| C1.1 | HUMAN | the gap is one specific unmet condition, stated in one sentence |
| C1.2 | HUMAN | a quoted base-paper passage with its section or page shows the gap |
| C1.3 | HUMAN | the three closest related works are named, each with its mechanism in one sentence |
| C1.4 | HUMAN | the paper says how the change differs from each of the three |
| C1.5 | HUMAN | the novelty claim is bounded by the search that was done (no 'first' or 'novel' without it) |
| C2.1 | HUMAN | the change is an operational rule or pseudocode, not a rewording |
| C2.2 | FAIL | method code named in REPORT facts exists: none named |
| C2.3 | HUMAN | a falsifiable hypothesis and the outcome that would refute it are in the plan |
| C2.4 | HUMAN | the paper says which alternative explanation the control or ablation rules out |
| C2.5 | HUMAN | the paper says what was learned about the mechanism, also when the result is null |
| C3.1a | FAIL | decision 1: your quoted words (12 or more) are in a turn you typed in no session named |
| C3.1b | FAIL | decision 1: the agent's quoted proposal (8 words or more) is in an agent message before it |
| C3.1c | HUMAN | decision 1: what you say you checked is true in the file you name |
| C3.1d | HUMAN | decision 1: its effect is visible afterwards in a file, a commit or a later record |
| C3.2a | FAIL | decision 2: your quoted words (12 or more) are in a turn you typed in no session named |
| C3.2b | FAIL | decision 2: the agent's quoted proposal (8 words or more) is in an agent message before it |
| C3.2c | HUMAN | decision 2: what you say you checked is true in the file you name |
| C3.2d | HUMAN | decision 2: its effect is visible afterwards in a file, a commit or a later record |
| C3.3a | FAIL | decision 3: your quoted words (12 or more) are in a turn you typed in no session named |
| C3.3b | FAIL | decision 3: the agent's quoted proposal (8 words or more) is in an agent message before it |
| C3.3c | HUMAN | decision 3: what you say you checked is true in the file you name |
| C3.3d | HUMAN | decision 3: its effect is visible afterwards in a file, a commit or a later record |
| C4.1 | HUMAN | the three decisions come from at least two stages (choice or design, experiment, review or writing) |
| C4.2 | HUMAN | two threats to validity, each with its likely direction of effect, are in the paper |
| C4.3 | HUMAN | a next experiment and the outcome that would change the conclusion are stated |
| R1.1 | FAIL | the seven numbered sections are present, in order: 1. MISSING; 2. MISSING; 3. MISSING; 4. MISSING; 5. MISSING; 6. MISSING; 7. MISSING |
| R1.2 | FAIL | REPORT.md has 0 words by this count (900 to 1,500) |
| R1.3 | FAIL | unfilled template fields (<<...>>) left: 0 |
| R1.4 | FAIL | 0 of 0 file pointers in REPORT.md resolve (10 pointers at least, 90% at least) |
| R1.5 | FAIL | pointers that do not resolve: none |
| R2.1 | FAIL | fact 'paper pages': REPORT says 'nothing'; the files say None |
| R2.2 | FAIL | fact 'references cited': REPORT says 'nothing'; the files say 0 |
| R2.3 | FAIL | fact 'transcript sessions': REPORT says 'nothing'; the files say 0 |
| R2.4 | FAIL | fact 'replies to the agent': REPORT says 'nothing'; the files say 0 |
| R2.5 | FAIL | fact 'replies with a decision line': REPORT says 'nothing'; the files say 0 |
| R3.1 | FAIL | run A / run B table: 0 rows with both runs filled (6 at least) |
| R3.2 | HUMAN | one difference between the runs is attributed to one of your three decisions, or the report says no decision changed the outcome |
| R3.3 | HUMAN | the report says where run B was not better, or what it cost |
| R3.4 | HUMAN | the ceiling check result is stated with its number |
| R4.1 | FAIL | audit counts in REPORT (?, ?, ?) against rows in the audit tables (0, 0, 0) |
| R4.2 | FAIL | the Before quotation is in main.tex at mp3-ai-draft and gone from the final; the After quotation is in the final main.tex |
| R4.3 | HUMAN | one check that found nothing wrong is reported, with what was checked |
| R5.1 | HUMAN | the result is stated with counts |
| R5.2 | HUMAN | the weakest point and the test that would settle it are named |
| R5.3 | HUMAN | one number from the abstract is traced: value, raw file, formula |
| R5.4 | HUMAN | the instructor's recomputation of that number from the raw file matches |
| R6.1 | FAIL | 'At the start': the quotation (8 words or more) is in the file named (no existing file named) |
| R6.2 | FAIL | 'Turning point': the quotation (8 words or more) is in the file named (no existing file named) |
| R6.3 | HUMAN | what changed in your thinking is stated and follows from the turning point you quote |
| R6.4 | HUMAN | one concrete thing you would do differently next time |

Script checks: 1 PASS, 52 FAIL, 3 SKIP of 56. Human checks: 44. Total checks: 100 (one point each).
