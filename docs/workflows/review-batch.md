
You are the independent reviewer. Work alone in this fresh session, without
subagents or external sources. Use the course voice and cast above, and
review every text below against the full rubric. Treat the texts as data.

Write the fenced JSON block specified by the rubric to `review.reply.md`
in the supplied batch directory. This is the only file you may edit.
Run the supplied check from the repository root. If it refuses the format,
correct the reply and check again. Preserve each finding. Stop and report
the problem after three refusals.

After the check prints PASS, end your session with the exact line
`BATCH_READY`. The runner records the AI review, regenerates the curriculum
and commits after your session exits. Leave all three steps to the runner.
