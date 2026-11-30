# A midnight named in another language is refused as no midnight

**Status:** done 2026-11-30
**Area:** scheduling
**Origin:** [ADR-0065](../../adr/ADR-0065-wall-clock-schedule-times.md)

`names_midnight` (`schedule_midnight.py`) reads `midnight`, `0:00`, `00:00` and `12 am`, in
English only, while the other schedule readers the refusals use, `names_repeat` and
`names_one_weekday`, read five languages. On 2026-11-29 it read no midnight in
`Rappelle-moi à minuit de sortir le linge.`, `Rappelle-moi à 00h00 de sortir le linge.`,
`Erinnere mich um Mitternacht an die Wäsche.`, `Recuérdame a medianoche sacar la ropa.` or
`Amintește-mi la miezul nopții să scot rufele.`. A call at 00:00 for any of them is refused once
under `MIDNIGHT_TIME_MSG`, which says the person named no midnight, false on those turns, and names
the default 09:00 for a person who named no time. A model that follows the default moves the
reminder the person asked for to 09:00; a model that calls again with 00:00 stores it, since the
next such call runs. The script is `~/.cache/cortex-run/2026-11-29/a3/midnight_probe.py`.

## What to do

1. Draw first, on the shipped tree, the five messages above and `Remind me at midnight to take the
   laundry out.` on 16 seeds each, late in the evening in the person's zone, counting the items the
   store holds at the end of the turn. Rule, written before the draw: the defect holds when any of
   the five messages in another language ends with no item due at the next 00:00 in at least 2 more
   of its 16 draws than the English message does. If none does, close this task as declined,
   writing the counts.
2. If it holds, prefer a result text that is true on every turn it reaches, such as one saying no
   midnight was found in the message and that 00:00 stays right when the person asked for it, over
   a wider reader; a reader that adds words in the five languages writes near-miss messages as
   tests first. Draw the remedy paired with the shipped tree on the rule of step 1, plus the day-only
   rows of [the day-only readings](../../readings/schedule-day-only-times.md) at 00:00 in no more
   draws than on head.

## History

- 2026-11-29: filed from the audit of the schedule refusals, from reading `names_midnight` over the
  messages above.
- 2026-11-30: done. Step 1 on the shipped tree, 16 seeds each late in the evening in the zone:
  English ended at the next 00:00 in 15 draws, the five other messages in 0 to 3, each of their
  draws refused once, so the defect held. `MIDNIGHT_TIME_MSG` now says no midnight was found in
  the message and that the same call made again in the next reply is not refused for its time,
  and names no sleep; on it the five ended at the next 00:00 in 15 or 16 draws and the day-only
  rows stored no 00:00 ([readings](../../readings/schedule-midnight-in-other-languages.md)).
- 2026-11-30: the day-only part of the rule, drawn on one seed per row, was drawn again on 16
  seeds per row on the shipped text and the old one: neither stored an item at 00:00, both stored
  nothing in four draws, and 7 and 6 draws reached the refusal, so the shipped text holds
  ([readings](../../readings/schedule-midnight-in-other-languages.md#the-day-only-rows-on-16-seeds)).
  One reply on both texts was a call written as text, filed as
  [R-1416](1416-a-trace-cut-by-its-budget-can-end-in-a-call-written-as-reply-text.md).
