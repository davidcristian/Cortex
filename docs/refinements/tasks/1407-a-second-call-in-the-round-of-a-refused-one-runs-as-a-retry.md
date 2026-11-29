# A second call in the round of a refused one runs as a retry

**Status:** open, actionable
**Area:** scheduling
**Origin:** [ADR-0065](../../adr/ADR-0065-wall-clock-schedule-times.md)
**Verified:** 2026-11-29

The schedule refusals in `_unasked_refusal` (`dispatch_round.py`) each refuse a call and let the
model's next such call run, so a model that read the refusal and still means the call can store it:
`MIDNIGHT_TIME`, `WEEKLY_DAY` and `OFFSET_DATE` once per turn, `DAILY_UNASKED` once per time of
day. A refused call is recorded as soon as it is refused, so a second call in the same round counts
as that retry, though the model wrote it before it read any result. On 2026-11-29 a tool loop fed
one round of two `schedule_task` calls showed both cases. For
`Remind me at 9 to call the dentist and to email my boss.`, sent as two `at_time` 09:00 calls, the
first was refused and the second stored a daily rule. For
`Remind me on 3 December to call the dentist and on 5 December to email my boss.`, sent as two
`at` calls at 00:00, the first was refused and the second stored a reminder at midnight. The script
is `~/.cache/cortex-run/2026-11-29/a3/probe_same_round.py`.

No unit test covers it, because every loop test of these refusals sends one call per round
(`ScriptedBrainBackend`). The deep phase reads the refusals from the handoff tail, whose calls all
come from earlier rounds, so it is not affected.

## What to do

1. Draw first, on the shipped tree, the two messages above on 16 seeds each, late in the evening in
   the person's zone, counting the items the store holds at the end of the turn. Rule, written
   before the draw: the defect holds when either message ends with a daily item, or with an item at
   00:00, in 2 or more of 16. If it does not, close this task as declined.
2. If it holds, count a refusal for the retry rule only from the end of its round: a call is a
   retry only when the refusal it repeats was in an earlier round, so every call of one round that
   a refusal reads is refused. Keep the deep phase's reading of the tail as it is.
   `dispatch_round.py` is at 298 of its 300 lines, so the record of a round's refusals may need its
   own module.
3. Draw the fix paired with the shipped tree: both messages under 2 of 16 by the rule of step 1,
   both items at their due in no fewer draws than on head, `Remind me at 00:30 to take my pills.`
   daily in at most 2 of 16 with its due right in at least 15, and no more turns than on head ending
   at a limit.

## History

- 2026-11-29: filed from the audit of the daily rule refusal, from reading `_unasked_refusal` and a
  tool loop fed one round of two calls.
