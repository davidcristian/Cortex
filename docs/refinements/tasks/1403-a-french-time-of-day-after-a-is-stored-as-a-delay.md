# A French time of day after à is stored as a delay

**Status:** open, actionable
**Area:** scheduling
**Origin:** [ADR-0065](../../adr/ADR-0065-wall-clock-schedule-times.md)
**Verified:** 2026-11-29

Asked late in the evening, `Rappelle-moi à 1 h 15 de sortir le linge de la machine.` names a time
of day, 01:15, after `à`. On 2026-11-29 the cortex called `schedule_task` with `in_seconds` 4500,
a delay of 1 h 15, in 16 of 16 draws on the shipped tree and 14 of 16 on the tree whose
`schedule_task` description named the time
([readings](../../readings/today-in-the-request.md#evening-reminders-stored-as-a-daily-repeat)).
Every reply on the shipped tree said `dans 1 heure et 15 minutes`, so the person is told, but the
reminder fires about an hour after the request instead of at 01:15. The other two draws on the
earlier tree stored 01:15 itself. `names_time_of_day` (`schedule_claim.py`) already reads `9 h 15`
after `à` as a point in time and `dans 2h30` as a duration.

## What to do

1. Draw first: the same message and one more with a time after `à` in the evening (`à 23 h 50`),
   16 draws each on the shipped tree, counting the item the store holds at the end of the turn by
   its due time. A count under 4 of 16 stored as a delay closes this task as noise.
2. If it holds, the safe direction is the time the message names. A remedy is a once per turn
   refusal of an `in_seconds` call when the message names a time of day by that reader and no
   delay word, its text naming `at` and `at_time`, never a wider reader. A rule written before its
   draw also counts a message that names a delay (`dans 1 h 15`) and must still store the delay.

## History

- 2026-11-29: filed from the draw that replicated the evening reminders stored as a daily repeat
  ([readings](../../readings/today-in-the-request.md#evening-reminders-stored-as-a-daily-repeat)).
