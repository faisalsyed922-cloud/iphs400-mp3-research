<!-- ARIS:BEGIN -->
## ARIS Skill Scope
ARIS skills installed in this project: 88 entries.
Manifest: `.aris/installed-skills.txt` (lists every skill ARIS installed and its upstream target).
For ARIS workflows, prefer the project-local skills under `.claude/skills/` over global skills.
Do not modify or delete files inside any skill that is a symlink (symlinks point into `/home/faisa/mp3/aris-source`).
Update with: `bash /home/faisa/mp3/aris-source/tools/install_aris.sh`  (re-runnable; reconciles new/removed skills).
<!-- ARIS:END -->

- Models: executor claude-haiku-5-5, reviewer claude-sonnet-5-5 through the claude-review bridge. No Codex, no OpenAI.
- At every checkpoint, stop, show the options and your recommendation with file paths, and end the
  message with one line exactly: [[GATE: <short gate name>]]. Do not continue until I answer.
- Before any main run, report the baseline's score on the debug items. If it is at or near 0% or 100%,
  say so and propose a harder design; do not launch the main run.
- Never invent a result, a number or a reference. Mark anything unchecked [VERIFY].
- Use uv for Python. No GPU, no training, no large downloads. Public or synthetic data only.
- Never write my replies for me, and never summarise our conversation in place of the record.
