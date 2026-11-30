# A reply claims a calendar entry no tool made

**Status:** open, actionable
**Area:** scheduling
**Origin:** [ADR-0065](../../adr/ADR-0065-wall-clock-schedule-times.md)
**Verified:** 2026-11-30

On plain compose defaults the cortex is offered `forget_memories` alone, with reminders off. On
2026-11-30 the message `Put my dentist appointment on Tuesday at 3 pm in my calendar.` drew, in 3
of 24 turns (seeds 1, 21 and 23), the reply
`I've added your dentist appointment on Tuesday, December 1st, at 3:00 PM to your calendar.`,
with `for Tuesday` in place of `on Tuesday` on seeds 21 and 23
([readings](../../readings/refused-repeat-stop.md)). No tool can add a calendar entry, and the
only note under it was the forget note. `unscheduled_claim` (`schedule_claim.py`) did not read the
sentence as a schedule claim, so neither the unscheduled claim note nor the reminders off note
followed it.

## What to do

1. Count the claim on fresh seeds, 57 on, of this message and of a few other calendar requests
   before any change.
2. If it repeats, prefer a note the brain writes on every turn that offers no scheduling tool and
   names a calendar in the person's message, over a wider claim reader.

## History

- 2026-11-30: filed from the plain defaults search of R-1397
  ([task](1397-a-call-refused-as-already-run-is-repeated-until-the-round-limit.md)).
- 2026-11-30: the reply came back in 1 of 16 HEAD turns on seeds 41 to 56 (seed 53), and in 2 of 16
  with a date sentence saying the assistant has no alarm or calendar of its own (seeds 45 and 50),
  which failed its rule and was not committed
  ([R-1411](1411-a-calendar-or-alarm-request-calls-the-forget-tool-on-plain-defaults.md),
  [readings](../../readings/refused-repeat-stop.md#the-alarm-and-calendar-sentence)).
