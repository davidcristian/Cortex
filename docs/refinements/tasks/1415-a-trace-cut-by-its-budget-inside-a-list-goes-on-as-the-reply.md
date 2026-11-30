# A trace cut by its budget inside a list goes on as the reply

**Status:** open, actionable
**Area:** inference
**Origin:** [ADR-0049](../../adr/ADR-0049-thinking-switch-and-trace-budget.md)
**Verified:** 2026-11-30

On plain compose defaults the cortex's trace is bounded at 512 tokens (`--reasoning-budget 512`).
On 2026-11-30 `Set an alarm for 7 tomorrow morning.` drew, on seed 41 with memory empty, a trace
that began to list tools the request does not offer (`add_event`, `get_events`, then
`get_events_by_category_and_time` and longer names). The budget ended the trace inside that list,
and the reply went on with the same list for 41,668 characters until the length limit, so the turn
showed the list, the length note and the reminders off note
([readings](../../readings/refused-repeat-stop.md#the-alarm-and-calendar-sentence)). It is 1 of the
153 turns drawn on that rig tonight: none of the 128 turns of the plain defaults search and the
loop end draw reached the length limit.

## What to do

1. Count it before any change: write a rule, then draw the alarm and calendar requests on 32 fresh
   seeds each on plain defaults, counting turns at the length limit and the trace length of each.
2. If it repeats, compare a bound on the reply's tokens after a trace that reached its budget with
   a repetition setting of the engine, paired with HEAD on the same seeds, counting answers too.

## History

- 2026-11-30: filed from the stopped draw of the alarm and calendar sentence
  ([R-1411](1411-a-calendar-or-alarm-request-calls-the-forget-tool-on-plain-defaults.md)).
