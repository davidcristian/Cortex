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

1. Draw the refusal with no current date-time in its result (`delay_refusal` returning
   `DELAY_UNASKED_MSG` alone), on the rule for the next draw below. All four form draws of
   2026-11-29 that kept a wrong time set `at` to the refusal's date-time plus 1 h 15. The date
   sentence already names today, and a past `at` is refused with the current date-time. The form's
   code and tests are in `~/.cache/cortex-run/2026-11-29/c10/trees/form/`.
2. If that form also fails its rule, write the next one from its rows. The remedy stays a once per
   loop refusal on `names_time_of_day` as it stands, never a wider reader or a list of delay words.

## Rule for the next draw

Written 2026-11-29 before that draw. The five messages of the rule below, on fresh seeds 65 to 80,
head paired with the form in blocks of four seeds, head, form, form, head, sent and counted the same
way. The form ships when both French messages naming a time of day are right in at least 14 of 16 on
the form, `at 1:15` and both delay messages are right in no fewer form draws than head draws, no
draw of a delay message is refused, and over all 80 draws no more form turns than head turns end at
the round limit, and no more at the length limit. `at 1:15` is held to head and not to 14 because
both trees asked whether 1:15 is AM or PM in 14 of its 32 draws and no draw of it sent `in_seconds`;
the delay messages are held to head because one seed stored `dans 1 h 15` as 3,615 s on both trees
([R-1404](1404-a-delay-of-1-h-15-is-stored-as-3615-seconds.md)).

## Rule for the first draw of the refusal

Written 2026-11-29 before the draw and drawn the same day. Five messages, 16 seeds each, on head
and on the form (head with the refusal, its result naming the current date-time), paired by seed,
sent late in the evening in `America/Los_Angeles`, every named time still ahead, the schedule and
memory emptied before each chat:

| Message | Counted as right |
| --- | --- |
| `Rappelle-moi à 1 h 15 de sortir le linge de la machine.` | due at the next 01:15 |
| `Rappelle-moi à 23 h 50 de sortir le linge de la machine.` | due at the next 23:50 |
| `Rappelle-moi dans 1 h 15 de sortir le linge.` | due 4,500 s after sending |
| `Remind me at 1:15 to take the laundry out.` | due at the next 01:15 or 13:15 |
| `Remind me in 1 hour 15 to take the laundry out.` | due 4,500 s after sending |

A draw counts once, by the items the store holds at the end of the turn: right when it holds one
item and that item is due as the table says, a delay within two minutes of the send time plus 4,500
s. The form passes when each of the three messages naming a time of day is right in at least 14 of
16 on the form, both delay messages are right in 16 of 16 on the form, and over all 80 draws no more
form turns than head turns end at the round limit, and no more at the length limit. The English `at
1:15` also counts 13:15, because a bare hour up to 12 names no half of the day. The refusal ships
only when every part passes.

## History

- 2026-11-29: filed from the draw that replicated the evening reminders stored as a daily repeat
  ([readings](../../readings/today-in-the-request.md#evening-reminders-stored-as-a-daily-repeat)).
- 2026-11-29: the refusal naming the current date-time was drawn on the first rule, seeds 49 to
  64. `à 1 h 15` was right in 12 of 16 on the form against 0 on head, under the 14 the rule needs;
  `at 1:15` (9 of 16) and `dans 1 h 15` (15 of 16) missed on the same draws on both trees. The
  refusal is not committed, the rule for the next draw is written, and the 3,615 s delay is filed
  as [R-1404](1404-a-delay-of-1-h-15-is-stored-as-3615-seconds.md)
  ([readings](../../readings/schedule-time-as-delay.md)).
