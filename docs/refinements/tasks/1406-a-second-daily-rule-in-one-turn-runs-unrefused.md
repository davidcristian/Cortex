# A second daily rule in one turn runs unrefused

**Status:** open, actionable
**Area:** scheduling
**Origin:** [ADR-0065](../../adr/ADR-0065-wall-clock-schedule-times.md)
**Verified:** 2026-11-29

The daily rule refusal (`daily_unasked`, `schedule_daily_unasked.py`) refuses one `schedule_task`
call with `at_time` and no day selector per turn, and every later one runs. A message naming two
one-time reminders, such as `Remind me at 7 to take my pills and at 9 to call my sister.`, can be
sent as two such calls: the first is refused and retried, and the second is stored as a daily
repeat the message does not state, with only the daily confirmation and `DAILY_STORED_NOTE` to
show it. The midnight, weekly and offset refusals let a second call run the same way. No such
message has been drawn.

## What to do

1. Draw first: the message above on 16 fresh seeds of the shipped tree, counting the items the
   store holds at the end of the turn. A daily item in under 2 of 16 closes this task as not
   reached.
2. If it holds, let through only a call whose `at_time`, read by `parse_at_time`, equals that of
   a refused call, as `same_month_days` does for the yearly refusal, and draw that paired with the
   shipped tree, with `Remind me at 00:30 to take my pills.` kept at most 2 of 16 daily.

## History

- 2026-11-29: filed from the audit of the daily rule refusal; read from the code, not drawn.
