# A delay of 1 h 15 is stored as 3,615 seconds

**Status:** open, actionable
**Area:** scheduling
**Origin:** [ADR-0065](../../adr/ADR-0065-wall-clock-schedule-times.md)
**Verified:** 2026-11-29

Asked late in the evening, `Rappelle-moi dans 1 h 15 de sortir le linge.` names a delay of
4,500 s. On 2026-11-29 seed 64 called `schedule_task` with `in_seconds` 3615, one hour and 15
seconds, on both trees of the draw in
[a time of day stored as a delay](../../readings/schedule-time-as-delay.md); the other 15 seeds
of each tree stored 4,500 s. The reply said `dans 1 heure et 15 minutes (à 23h35)`: the time it
names is the stored one, so the person reads a time about a quarter of an hour earlier than the
delay they asked for. `Remind me in 1 hour 15 to take the laundry out.` stored 4,500 s in 16 of 16
on both trees.

## What to do

1. Draw first: the French message on 32 fresh seeds on the shipped tree, counting the item the
   store holds at the end of the turn by its due time. A count under 2 of 32 closes this task as
   noise.
2. If it holds, design the remedy before building. The safe direction is the delay the message
   states. The remedy must not be a new word list or a wider reader.

## History

- 2026-11-29: filed from the draw of the refusal of a delay for a named time of day
  ([R-1403](1403-a-french-time-of-day-after-a-is-stored-as-a-delay.md)).
