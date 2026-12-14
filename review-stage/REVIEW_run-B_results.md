# Reviewer reply (claude-sonnet-5-5), copied verbatim from `transcripts/e4c764b1-0cfd-4589-910d-baac3bd4274d.jsonl`

**Most serious threat: arm A is not plain self-repair, and its lead comes from leaked scoring-suite information.**

On 53 of 65 tasks (62 after the 3 first-attempt passes), arm A is shown a held-out plus input and its expected output. That is information from the scoring suite. Excluding that one input from scoring does not stop the revealed bug from helping on the other 100 or more inputs (plan §2a). The plan's argument that the bias is conservative only works if B wins (§2a). B lost, so the same bias explains the observed direction and the result cannot be read as a test of self-repair.

**Claims undermined:**
- The "H1 refuted" classification.
- The headline B−A of −40.0 pp (−52.3 to −27.7).
- The reading of A−C +26.2 pp as an effect of feedback.

**How strongly the files support this (arms_summary.md):**
- On the 53 §2a tasks, A solved 29 and B solved 5. B−A is −45.3 pp (−58.5 to −32.1), with discordant pairs 0 vs 24.
- On the 12 non-§2a tasks, the only ones with feedback from visible asserts alone, B−A is −16.7 pp (−50.0 to +16.7), discordant 1 vs 3, p = 0.625. That subset cannot show a difference.
- So the whole effect sits in the subset with leaked information, and the clean subset is uninformative.
- Plan §12c concedes the scope limit but still reports "refuted" without qualification.
- The 48% near-identical rate for B (57/119) is a second, separate threat. It is a decoding artifact (§3b) and does not explain the A–B gap on the §2a tasks, where A got the extra information.

**Single most useful addition:** run an arm A0 on the same 65 tasks, with feedback restricted to the original MBPP assertions as in the v2 design. On §2a tasks that feedback is the generic "passed examples" sentence. That is about 124 calls, under $0.05.
- B vs A0 is then a leak-free test of H1.
- A vs A0 measures the value of the held-out information directly.
- The cap and gate need your approval first.

**Numbers check:**
- Everything I checked matches.
- The 53/12 split matches `stage1_failures.json`: 12 entries have `passes_original_assertions: false` (160, 247, 260, 306, 398, 415, 468, 579, 597, 603, 769, 780).
- Solved counts and discordant pairs are mutually consistent. For example, B−A has 7 tasks solved by both, 7+1 = 8 for B and 7+27 = 34 for A. The §2a and non-§2a splits sum to the totals (A-only 18+3 = 21, C-only 2+2 = 4).
- Percentages are correct, e.g. 26/65 = 40.0.
- McNemar for B−C, 3 vs 12, is p = 0.035.
- The analytic SDs (6.45, 5.71, 6.97) match the discordant counts.
- The 3 first-attempt passes (Mbpp/294, /622, /771) are all in the 53, and (313+3)/378 = 0.836. I did not open `arms_setup.json` or `arms_calls.jsonl`, so the 3 is checked only against the plan and the retry arithmetic. The retry counts are ≤124 = 62×2 and consistent with it.

**Stale text:**
- Plan §12c says 8 reruns were logged, that Mbpp/748 was not rerun, and that A might move from 34 to 35.
- `arms_summary.md` lists 9 reruns, with 748 rerun and still failing (matching the untracked `rerun_748.py` and `arms_calls_rerun_748.jsonl`).
- The classification is unchanged, but §12c should be updated.
- The `harness.py` docstring still says "greedy first attempt".
