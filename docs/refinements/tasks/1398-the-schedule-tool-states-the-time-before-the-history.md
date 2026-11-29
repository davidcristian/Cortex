# The schedule tool states the time before the history

**Status:** open, actionable
**Area:** inference
**Origin:** [ADR-0065](../../adr/ADR-0065-wall-clock-schedule-times.md)
**Verified:** 2026-11-29

With a schedule store configured, the `schedule_task` description holds `now_sentence`
(`schedule_tools.py`), the current date-time to the second, so the tool list changes on every
request. Gemma 4's template writes the tool declarations into the system turn, after the system
text and before the whole history (`/apply-template` on 2026-11-29). The engine reuses its cached
prompt only up to the first token that changed, so every turn with the backend on processes its
whole history again. A replay of the same mechanism, a date-time to the minute in the system
message, made the second turn of a twelve exchange session process 1,264 prompt tokens where a
fixed text processed 25 ([readings](../../readings/today-in-the-request.md#the-prompt-cache-count)).
Since the date is now in every request's system message, the tool needs the time only for a
request that depends on the time of day.

## What to do

1. Draw the count first, with `CORTEX_SCHEDULE_BACKEND=redis` on otherwise plain defaults: a two
   turn session, the turns more than a second apart, turn two's `timings.prompt_n` and `cache_n`.
2. Write the rule before changing the description: the reminder messages of
   [the reminders off note](../../readings/reminders-off-note.md) and a request for a time later
   today (`remind me at 15:00`) keep their due times, eight draws each, before and after.
3. Then move the time out of the tool list, to a place after the history that every tier's
   template renders, or leave the time to the result that refuses a past `at`, which already names
   the current date-time. Check the deep tier's tool list the same way.

## History

- 2026-11-29: filed from R-1396 ([task](1396-with-reminders-off-the-cortex-is-given-no-date.md)),
  whose cache count showed the mechanism.
