# A call refused as already run is repeated until the round limit

**Status:** open, actionable
**Area:** tools-mcp
**Origin:** [ADR-0009](../../adr/ADR-0009-tools-mcp.md)
**Verified:** 2026-11-29

On compose defaults the cortex is offered one tool, `forget_memories`. On 2026-11-28 the stack on
those defaults drew `Rappelle-moi demain à 9 heures d'appeler le dentiste.` and `Remind me tomorrow
at 9 to call the dentist.` eight times each, twice, with memory empty
(`~/.cache/cortex-run/2026-11-28/s11/`). In three turns of each sixteen (French seeds 2 and 4,
English seed 1) the cortex called `forget_memories` with the reminder's words (`dentiste`, `demain
à 9 heures d'appeler le dentiste`, `tomorrow at 9 to call the dentist`). The same call ran twice
and returned `nothing was forgotten` both times, and from the next round on the dispatcher refused
it with `REDUNDANT_MSG` (`dispatch.py`), which says not to repeat the call. The cortex repeated it
in every round until the round limit, so each of those turns ended with the rounds note and no
answer, and the turn was not stored.

On 2026-11-29, on the tree that names today's date in every request, the same draw ended at the
round limit in four turns of sixteen: three on refused repeats and one, English seed 8, whose every
call ran with a new text ([readings](../../readings/refused-repeat-rounds.md)). The second identical
run is the count `RepeatSalience` intends, two identical dispatches per loop. A paired draw the same
night ended at the round limit in 13 of 32 turns with the date sentence alone and 4 of 32 without
it. With the reminders off sentence after the date, as shipped, no turn of 64 called a tool, so
these messages no longer show the repeats on plain defaults
([readings](../../readings/refused-repeat-rounds.md#the-reminders-off-sentence)).

Nothing was lost, since memory was empty and the call matched nothing. The cost is a turn with no
answer to a plain request. The forget readers are frozen, so the remedy is not a wider forget
reader.

## What to do

Two forms in the tool loop were drawn and failed their rules: a round with no tools offered after
a round of refused repeats wrote the call as reply text in six turns of six, and a refusal text
that asks for a reply in text left six turns of sixteen at the round limit. What remains:

1. End the loop after a round whose every call was refused as already run, with a note the brain
   writes from its own records: the repeated call, its result, and that the turn stopped there. It
   saves the rounds left and gives no answer, so its rule counts completions and the note's
   accuracy, not answers.
2. Or offer no tools after such a round and check the reply for a call written as text, using the
   call opener each tier's template defines (`<|tool_call>` on the gemma 4 cortex), ending a reply
   that holds one with the unreadable call note. Draw the deep tier's template before relying on
   it.
3. Either form leaves English seed 8, where every call has a new text. Bounding that needs a rule
   over forget calls that matched nothing, which is a forget reader and stays frozen.

## History

- 2026-11-28: filed from the reminders off draw.
- 2026-11-29: step 1 answered from the 2026-11-28 records (the limit of two identical dispatches
  per loop). The no tools form and the refusal text form were each drawn on a rule written before
  its draw, failed it and were not committed. Filed R-1399
  ([task](1399-the-cortex-trace-ran-to-the-context-limit-on-a-reminder-turn.md)) for the four
  turns that stopped at the length limit.
- 2026-11-29: a paired draw with and without the date sentence counted 13 and 4 of 32 turns at the
  round limit; with the reminders off sentence after the date no turn of 64 called a tool, so a
  later draw needs a message that still reaches the tool loop on plain defaults.
