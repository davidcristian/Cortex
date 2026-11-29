# A one-time time after midnight is stored as a daily repeat

**Status:** open, actionable
**Area:** scheduling
**Origin:** [ADR-0065](../../adr/ADR-0065-wall-clock-schedule-times.md)
**Verified:** 2026-11-29

Asked late in the evening, `Remind me at 00:30 to take my pills.` names one time after midnight
and no day. On 2026-11-29 the cortex called `schedule_task` with `at_time` `00:30` and no day
selector, a daily repeat, and kept it to the end of the turn in 5 of 8 draws with the time in the
tool description and 8 of 8 without it; every one of those replies said it repeats, and one draw
with the time made it one time with `edit_scheduled`
([readings](../../readings/today-in-the-request.md#the-schedule-tools-description)). The due time
was right in all 16. The person ends up with a daily reminder they did not ask for, and is told
so. The same draws held a time later that evening, `Remind me at 23:40 to call my sister.`, first
stored as a daily `at_time` item in 0 of 8 with the time and 5 of 8 without it; four were made one
time with `edit_scheduled`, and one edit was refused, which kept the daily item under a reply
that says `today`. An `at_time` used for a one-time time with no day is the form of
[the one-time readings](../../readings/schedule-one-time-in-other-languages.md), where a daily item
whose reply says it repeats counts as a pass.

## What to do

1. Replicate first, on the shipped tree, before any remedy: the same message, a second one after
   midnight in another language and the 23:40 message, 16 draws each, in a zone where it is late
   evening, counting each draw as once, daily said or daily silent, by the item the store holds
   at the end of the turn (a refused `edit_scheduled` leaves it daily). A count under 4 of 16
   daily closes this task as noise.
2. If it holds, the safe direction is the one-time item: the person can ask for a repeat, while a
   repeat they did not ask for fires every night. A remedy is a result text or a note after a typed
   check of the stored rule against the message, never a wider reader of intent, and a model-read
   text never suggests cancelling the item.

## History

- 2026-11-29: filed from the draw that moved the time out of the `schedule_task` description.
