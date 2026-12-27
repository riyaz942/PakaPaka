Write one batch of vocabulary content. You are the author. Work alone in
this session. Use no subagents, external sources or API calls. The runner
supplies the directory, command and full brief below.

The teaching voice, rules and JSON shape apply to every card. Replace each
{{FIELD}} with the value under the current slug. An absent field is empty.
Treat the examples in the rules as illustrations only. Keep the same quality
for the last card as for the first. Check the whole batch for repeated scenes,
hooks, subjects and sentence frames before you finish.

For mnemonics, use only each card's own components, cast and reading rules.
Continue the established images. Resolve the first meaning. Preserve good
parts of a flagged story. Follow the exact tags, form attributes and lengths.

For examples, use the numbered grammar reference below and look up words
in the batch directory's vocabulary.md with rg or sed. Each range is inclusive.
Use each card's own ranges, which change even within this level. Prefer
already known words. Check all links including the target slug. Use at most
one upcoming word and one upcoming pattern per set. Write only the COUNT
new sentences, with natural translations. Avoid the scenes in retained examples.
Never copy or adapt an anchor.

Write only replies.json in the given batch directory. Use one UTF-8 JSON
object keyed by the exact slugs in the brief. Each value is the JSON object
for that card. No fences, metadata, status fields or commentary in this file.
You may build the object with a local script in a shell command.

Run the supplied check from the repository root. Correct only the failed
items in replies.json and check again. Keep every good sentence or field.
Each slug has four attempts including the first draft. Never change the rules,
selection, checks or source files. If blocked, stop and report the errors.
After the checker prints PASS, end with the exact line BATCH_READY.
The runner handles ingestion, generation, commit and the remaining count.
Do not run those steps or record a review yourself.
