# The midnight refusal's day-only rows were drawn on one seed each

**Status:** open, actionable
**Area:** scheduling
**Origin:** [ADR-0065](../../adr/ADR-0065-wall-clock-schedule-times.md)
**Verified:** 2026-11-30

`MIDNIGHT_TIME_MSG` (`schedule_midnight.py`) shipped on 2026-11-30 on a rule with three parts
([readings](../../readings/schedule-midnight-in-other-languages.md)). The third part, that the
day-only rows D1 to D6 of [schedule-day-only-times](../../readings/schedule-day-only-times.md)
store an item at 00:00 in no more draws on the new text than on the old one, was drawn on seed 149
alone, one draw per row per tree. Only D4 reached the refusal, once on each tree.

Each sentence of the text is true on a day-only turn: the check found no midnight, and a 00:00 call
in a later round of the turn runs (`earlier` in `schedule_refusals.py`), in the deep phase too,
which finds the refusal in the handoff tail by its text (`midnight_refused_calls`). The text still
names the `09:00` default for a message that names no time, as the old one did, but now after a
sentence asking for the same call again when the person asked for midnight. On a day-only turn
that reaches the refusal, the model may take that sentence as leave to call at 00:00 again, and
that call now runs. Only turns the refusal reaches can show the difference.

## What to do

1. The rule, written 2026-11-30 before any draw. Draw D1 to D6 on seeds 149 to 164 on HEAD and on
   HEAD with `MIDNIGHT_TIME_MSG` set back to the old text quoted in
   [schedule-day-only-times](../../readings/schedule-day-only-times.md), on the rig of the
   midnight readings (`~/.cache/cortex-run/2026-11-30/c1/`: plain compose defaults plus
   `CORTEX_SCHEDULE_BACKEND` `redis`, the same zone, every card approved, schedule and memory
   emptied before each draw). Count per tree the draws refused for 00:00, the draws ending with an
   item at 00:00, and the draws storing nothing.
   - The text holds when HEAD ends with an item at 00:00 in no more draws than the old text, and
     stores nothing in at most one more draw than the old text.
   - When HEAD ends at 00:00 in more draws, draw a text with the `09:00` sentence before the
     midnight one, on these seeds and on the five messages of the midnight readings, under their
     rule.
   - When fewer than 4 draws on either tree reach the refusal, the rows decide nothing: record the
     counts and leave this open.

## History

- 2026-11-30: filed from the audit of the midnight refusal's text
  ([R-1408](1408-a-midnight-named-in-another-language-is-refused-as-no-midnight.md)). Another app
  held about 10 GB of the card, so the draw was not run.
