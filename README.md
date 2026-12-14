# IPHS 400 MP3: Blind resampling vs self-repair for claude-haiku-5-5

## What this is

For this project, I wanted to see whether the findings of the base paper (arXiv 2607.26117) would hold up when using a significantly stronger model, claude-haiku-5-5. I compared self-repair, blind resampling, and a placebo across 65 MBPP+ tasks that Haiku failed on its first attempt. Self-repair solved 34 tasks, compared to 17 for the placebo and 8 for blind resampling. However, most of self-repair's advantage came from tasks where it was the only arm given a held-out test input, which limits what I can conclude about self-repair in general. The full paper is in `paper/main.pdf`, and my report is in `REPORT.md`.

## Rebuild the PDF

    cd paper && tectonic main.tex

## Recompute the main table from the raw rows (no model calls)

    uv run python paper/recompute_run_b.py

## Repository map

| Path | Contents |
|---|---|
| `paper/` | LaTeX source, bibliography, generated tables and numbers, built PDF |
| `results/run-B/` | raw rows (`stage1_calls.jsonl`, `arms_calls.jsonl`) and summaries |
| `experiments/selfrepair_b/` | scorer, harness, tests and run scripts |
| `refine-logs/EXPERIMENT_PLAN.md` | the experiment plan, including the stop rule and decisions |
| `idea-stage/`, `NARRATIVE_REPORT.md` | run B idea report and narrative report |
| `runs/A/` | run A (unguided) output, unchanged since tag `mp3-run-a` |
| `notes/` | paper choice, audit, my own recompute script, usage ledger, checker output |
| `transcripts/` | raw Claude Code sessions, `INDEX.md` and `DIALOGUE.md` |

## Generative AI use statement

- **claude-haiku-5-5** (Claude Code executor, API key): I used Haiku to run the ARIS pipeline, develop the experimental code, carry out all 734 experiment calls, and produce the initial draft of the paper.
- **claude-sonnet-5-5** (reviewer through the claude-review bridge, and Claude Code on my Pro plan): I used Sonnet to critically evaluate my research idea, review the experimental results, and assess the paper draft. I also used it when searching for papers and identifying potential gaps in the existing research.
- **Claude in the claude.ai app** (outside Claude Code, so not in `transcripts/`): I used Claude to help me work through the manual and understand the agent's outputs. At each approval gate it gave me sample replies, which I rewrote in my own words and then pasted into Claude Code. It also helped me draft and revise portions of `notes/audit.md` and `REPORT.md`. I reviewed and rewrote the material myself, and personally carried out the checks documented in both files.
- I independently verified every reference, recalculated every number in the abstract using the raw experimental data, and made my own edits during the audit. Although I used AI throughout the research process, the final decisions about the experimental design, interpretation of the results, and direction of the project were mine.