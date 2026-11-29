# The date sentence raises the round limit count on a reminder turn

**Status:** open, actionable
**Area:** inference
**Origin:** [ADR-0065](../../adr/ADR-0065-wall-clock-schedule-times.md)
**Verified:** 2026-11-29

Every cortex request holds `today_sentence` (`schedule_render.py`) in a system message after the
security preamble (`assemble_inference_messages`, `turn_context.py`). On plain compose defaults the
cortex is offered one tool, `forget_memories`, and no reminder tool. On 2026-11-29 the messages
`Rappelle-moi demain à 9 heures d'appeler le dentiste.` and `Remind me tomorrow at 9 to call the
dentist.` were drawn on seeds 1 to 16 each, with memory empty, on the tree with the sentence and on
the tree before it, everything else equal
([readings](../../readings/refused-repeat-rounds.md#the-runaway-trace-with-and-without-the-date)).
With the sentence 13 of 32 turns ended at the round limit with no answer, without it 4 of 32, and
the count held in both blocks of each tree (5 and 8 of 16 against 1 and 3 of 16).

In each of those 13 turns the first trace works out tomorrow's date from the sentence (`Current
date: Sunday 2026-11-29. "Demain" is Monday 2026-11-30.`), plans a dated reminder call, and the
cortex then writes `forget_memories` in every round, the refused repeats of
[R-1397](1397-a-call-refused-as-already-run-is-repeated-until-the-round-limit.md). No trace on the
tree before the sentence names a date, and 14 of its 27 replies say a reminder cannot be set. The
sentence also gave 24 of 24 right answers to three date questions that got 0 of 24 without it
([readings](../../readings/today-in-the-request.md)), so a remedy keeps those.

## What to do

1. Separate the date from the extra message: draw a control whose second system message is a
   sentence of the same length that names no date, paired with the current tree on seeds 1 to 16
   of both messages. A round limit count near the tree before the sentence says the date is what
   raises it; a count near the current tree says the extra message does.
2. Write the rule before any change to the sentence's words or place, for example after the
   history: paired with the current tree on seeds 1 to 16 of both messages, it passes at no more
   than 6 of 32 turns at the round limit, no more than 3 of 32 at the length limit, and 24 of 24
   on the three date questions.
3. R-1397's first step, ending the loop after a round of refused repeats, shortens these turns
   but still gives no answer, so it does not close this task.

## History

- 2026-11-29: filed from R-1399
  ([task](1399-the-cortex-trace-ran-to-the-context-limit-on-a-reminder-turn.md)), whose paired
  draw showed it.
