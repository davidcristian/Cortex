# The reminders off sentence shipped on a rule written after its first draw

**Status:** open, actionable
**Area:** scheduling
**Origin:** [ADR-0065](../../adr/ADR-0065-wall-clock-schedule-times.md)
**Verified:** 2026-11-29

With no schedule store, the date message goes on with `REMINDERS_OFF_SENTENCE` (`schedule_off.py`,
`turn_context.py`). The rule written before its first draw shipped the sentence only beside a
date row of 10 of 32 or more turns at the round limit. That row read 8 of 32, and 7 of 32 when the
same pairing was drawn again under the same rule in a later session, so the first rule is unread
twice. The sentence shipped on a second rule, beside the tree before the date sentence, written
after the first pairing was read. In every block the sentence was drawn, 96 turns in all, no turn
reached the round or length limit and none called a tool
([readings](../../readings/refused-repeat-rounds.md#the-reminders-off-sentence)).

## What to do

1. Draw the decision under this rule, written before any draw of it: on plain compose defaults,
   seeds 17 to 32 of the French and English reminder messages of the readings, the tree before the
   date sentence (base) and the shipped tree in ABBA blocks of eight seeds. The sentence stays
   when the shipped tree ends at the round limit in no more than 6 of 32 turns and in no more than
   base's count, and at the length limit in no more than 3 of 32. Otherwise the sentence is removed
   from the date message and the task records the counts.
2. Count each turn once: round limit (the rounds note in the reply), length limit (the length note,
   or a last completion that stopped at `length` with no content), or reply.

## History

- 2026-11-29: filed from the audit that drew the first rule's pairing again.
