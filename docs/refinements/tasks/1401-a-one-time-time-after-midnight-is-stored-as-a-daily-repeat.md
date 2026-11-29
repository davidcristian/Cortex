# A one-time time after midnight is stored as a daily repeat

**Status:** open, actionable
**Area:** scheduling
**Origin:** [ADR-0065](../../adr/ADR-0065-wall-clock-schedule-times.md)
**Verified:** 2026-11-29

Asked late in the evening, `Remind me at 00:30 to take my pills.` names one time after midnight
and no day. The cortex calls `schedule_task` with `at_time` `00:30` and no day selector, a daily
repeat, and keeps it to the end of the turn. On 2026-11-29 the store held a daily item at the end
of the turn in 30 of 32 draws on the shipped tree, whose `schedule_task` description names no
time, against 13 of 32 on the tree whose description named the time to the second, and every
reply over a daily item said it repeats
([readings](../../readings/today-in-the-request.md#evening-reminders-stored-as-a-daily-repeat)).
The due time was right in every draw that stored one. The person ends up with a daily reminder
they did not ask for, and is told so. The 23:40 message of the same draws ended daily in 0 of 16
and 1 of 16: the cortex made most first daily items one time with `edit_scheduled`. A daily item
whose reply says it repeats counts as a pass in
[the one-time readings](../../readings/schedule-one-time-in-other-languages.md).

The shipped description is the cause of the rise: paired by seed on the 00:30 message, 10 pairs
were daily only on the shipped tree and none only on the earlier one, a sign test of 0.001 on a
rule written before that draw. A first rule over three messages pooled read 0.055 and decided
nothing.

## What to do

1. The count is drawn (2026-11-29, above). Remedy next.
2. The safe direction is the one-time item: the person can ask for a repeat, while a repeat they
   did not ask for fires every night. A remedy is a result text or a refusal after a typed check
   of the stored rule against the message, never a wider reader of intent, and a model-read text
   never suggests cancelling the item. It must keep the cache count of the shipped description,
   so it sits after the history. The current time in the `schedule_task` result text would act
   only after the first call, where the result already asks for the edit and the cortex kept the
   daily item in 30 of 31. The cheaper form that reaches the call is a once per turn refusal of
   `at_time` with no day selector when the message states no repeat by the reply readers of
   `schedule_daily.py`, its text saying `at_time` alone repeats every day and naming `at` for
   one time; the model's retry runs, so an unread repeat request costs a round and keeps its
   repeat. Write its rule before its draw: the 00:30 message daily in at most 2 of 16 with its due
   time right in at least 15, `Remind me every day at 00:30 to take my pills.` daily in at least 15
   of 16, and no more turns at the round limit than the shipped tree.

## History

- 2026-11-29: filed from the draw that moved the time out of the `schedule_task` description.
- 2026-11-29: step 1 drawn on the shipped tree paired with the tree before that change; the count
  holds and the change raised it. The French message of that draw was stored as a delay, filed as
  [R-1403](1403-a-french-time-of-day-after-a-is-stored-as-a-delay.md).
