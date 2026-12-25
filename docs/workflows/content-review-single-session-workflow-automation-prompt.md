Task: Review Texts That Another Session Wrote — Single Session, No Subagents

You are the independent reviewer. Read the next texts of one level against the rubric and record what you
find. You did not write them. You do not repair them: the lane that wrote a text gets your finding and
writes it again. Run this same prompt again in a fresh session for the next batch.

Level (one ladder level, 1–60, per run):
<level = 1>
Kind of text (`all`, or one of `radical`, `kanji`, `vocab`, `grammar`, `examples`, `pool`, `lesson`, `passage`):
<type = all>
Texts this session (more than 20 makes the last ones less careful):
<item-count = 20>

Use a strong reasoning model at high effort. It can be the same model that wrote the texts, but it must be a
new session.

---

Work from `curriculum/_build`.

Step 1: Get the texts

.venv/bin/python -m generate_content.content_review webprompts --levels <level> --limit <item-count>

Add `--lane <type>` when <type> is not `all`. The command prints the path of the prompt and the name of the
reply. It selects the texts that nobody read yet, without the open items of the work list (those texts will
change first). If it prints `0 texts wait for a review`, the level is done: stop and report.

Step 2: Read the voice of the course, once

Read `generate_content/prompts/persona.md` and `generate_content/prompts/cast-bible.md`. A story may be silly and
may use this cast. A cast member always has the same reading.

Step 3: Review

Read the prompt file. It has the rubric, the texts and the form of the reply. Judge each text alone, with the same
care for the last one as for the first. Write the reply file next to the prompt. Do not look for the session that
wrote a text, and do not change a content file.

Step 4: Record

.venv/bin/python -m generate_content.content_review ingest --file <the reply file> --model <this session's model name>

If the command prints `REFUSED`, nothing was recorded. Correct the form of the reply (a missing row, a quote that is
not in the text) and run it again. Do not remove a finding to make the command pass. After 3 refused attempts, stop
and report.

The result is in `review_records.json` as an AI review. It is not a human review: never set `review_status`, and
never write a "human" record.

Step 5: Regenerate

.venv/bin/python generate.py

Final report: the level, the number of texts, each finding (id, code, quote, correction), and the number of texts that
still wait (Step 1 again).

---

Last step of every run: commit, then end with the level status

1. An error that you found in a text is the result of this work, not an issue of the run. The run has issues if a
   command stopped with an error that you did not resolve, or if a file changed outside `curriculum/` (ignore
   `.DS_Store`).
2. No issues: stage only the changed files under `curriculum/`, by name (never `git add -A` or `git add .`), and
   commit on the current branch. Message: `chore(review): AI review of <number> texts of level <level>`. Do not push.
   If no file changed, do not commit.
3. Issues: do not stage and do not commit. Leave every change in the working tree for the maintainer, and name each
   issue in the final report.
4. Run Step 1 again. The last line of the final report is exactly one of these two lines:

   LEVEL_STATUS: done
   LEVEL_STATUS: more

   `done` means that no text of the level waits for a review. `more` means that texts are left.
   `scripts/run-content-lane.sh` reads this line to choose the next run.
