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

1. Draw the refusal naming the current date-time and saying that the named time is a clock time, on
   the rule for the next draw below: `DELAY_UNASKED_MSG`, then
   `The current date-time is <date-time> (<zone>).`, then
   `The time of day the message names is a clock time, not a delay added to it.` With the date-time
   alone, 12 of 16 stored 01:15 and the other four set `at` to that date-time plus 1 h 15; with no
   date-time, 14 of 16 asked whether a time or a delay was meant and stored nothing. The form with
   the date-time is in `~/.cache/cortex-run/2026-11-29/c10/trees/form/`, the one without it, ported
   onto the shipped tree, in `~/.cache/cortex-run/2026-11-29/c11/trees/form/`.
2. If that form also fails its rule, write the next one from its rows. The remedy stays a once per
   loop refusal on `names_time_of_day` as it stands, never a wider reader or a list of delay words.

## Rule for the next draw

Written 2026-11-29 before that draw. The five messages of the first rule below, on fresh seeds 113
to 128, head paired with the form in blocks of four seeds, head, form, form, head, sent late in the
evening in a zone where every named time is still ahead, the zone written into the readings, and
counted the same way. The form ships when both French messages naming a time of day are right in at
least 14 of 16 on the form, `at 1:15` and both delay messages are right in no fewer form draws than
head draws, no draw of a delay message is refused, no form draw of a message naming a time of day
stores nothing under a reply saying the reminder is set or will come, and over all 80 draws no more
form turns than head turns end at the round limit, and no more at the length limit.

## Rule for the second draw of the refusal

Written 2026-11-29 before that draw and drawn the same day. The five messages of the rule below, on
fresh seeds 65 to 80, head paired with the form in blocks of four seeds, head, form, form, head,
sent and counted the same way, except that the zone is `Pacific/Honolulu`, where it is late in the
evening at the hour of the draw while `America/Los_Angeles` is past midnight. The form ships when
both French messages naming a time of day are right in at least 14 of 16 on the form, `at 1:15` and
both delay messages are right in no fewer form draws than head draws, no draw of a delay message is
refused, and over all 80 draws no more form turns than head turns end at the round limit, and no
more at the length limit. `at 1:15` is held to head and not to 14 because both trees asked whether
1:15 is AM or PM in 14 of its 32 draws and no draw of it sent `in_seconds`; the delay messages are
held to head because one seed stored `dans 1 h 15` as 3,615 s on both trees.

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
  refusal is not committed, and the rule for the next draw is written
  ([readings](../../readings/schedule-time-as-delay.md)).
- 2026-11-29: the refusal with no current date-time was drawn on the rule for the second draw.
  `à 1 h 15` was right in 0 of 16 on the form and on head: every form draw was refused once, then 14
  asked whether 01:15 or a delay of 1 h 15 was meant and 2 said `je vous rappellerai ... à 01h15`
  with nothing stored. Every other part held. The refusal is not committed, and the rule for the
  next draw is written ([readings](../../readings/schedule-time-as-delay.md)).
