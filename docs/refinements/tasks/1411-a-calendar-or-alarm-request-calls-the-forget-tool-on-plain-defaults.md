# A calendar or alarm request calls the forget tool on plain defaults

**Status:** open, actionable
**Area:** scheduling
**Origin:** [ADR-0065](../../adr/ADR-0065-wall-clock-schedule-times.md)
**Verified:** 2026-11-30

On plain compose defaults the cortex is offered `forget_memories` alone, and the date message ends
with `REMINDERS_OFF_SENTENCE` (`schedule_off.py`), `Reminders are off here, so no tool can set a
reminder.` With it no reminder message of 64 called a tool. On 2026-11-30 two scheduling requests
that do not say reminder still called `forget_memories` with the request's words
([readings](../../readings/refused-repeat-stop.md)):
`Put my dentist appointment on Tuesday at 3 pm in my calendar.` in 16 of 16 fresh turns, 7 of them
repeated to the round limit with no answer, and `Set an alarm for 7 tomorrow morning.` in 3 of 16,
1 at the round limit. A loop end after the refused repeats was drawn for R-1397 and dropped the
answers the cortex wrote after them.

## What to do

1. Write a pass rule first, then draw a date message whose second sentence also names alarms and
   calendar entries, paired with HEAD on fresh seeds of both requests and of the two reminder
   messages, counting turns calling a tool, round limit turns and answers.
2. The sentence is read by the cortex alone; keep the reminders off note's claim true for any new
   word it names.

## History

- 2026-11-30: filed from the plain defaults search of R-1397
  ([task](1397-a-call-refused-as-already-run-is-repeated-until-the-round-limit.md)).
