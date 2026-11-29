# With reminders off, the cortex is given no date

**Status:** done 2026-11-29
**Area:** inference
**Origin:** [ADR-0065](../../adr/ADR-0065-wall-clock-schedule-times.md)

The only current date a cortex request holds is in the `schedule_task` description (`The current
date-time is ...`), so on compose defaults, where `CORTEX_SCHEDULE_BACKEND` is `none` and the tool
is not offered, the cortex does not know the date. On 2026-11-28 the message `שלום! 🙂 מה השעה
בטוקיו כשבתל אביב 12:00? 🌏🕛` ("what time is it in Tokyo when it is 12:00 in Tel Aviv") was drawn
three times on those defaults and three times with the schedule backend on
([readings](../../readings/plain-defaults-smoke-flows.md#8-a-right-to-left-message-with-emoji)).
Off, every reply said 18:00, the difference while Israel is on summer time. On, every reply said
19:00, the right answer for that date, and named winter time. A French reminder draw with the
backend off also wrote in its thought that it did not know today's date.

## What to do

1. Send the current date-time and the zone `CORTEX_SCHEDULE_TZ` names in every cortex request,
   apart from the tool list, for example as one sentence of the system message, and check the
   deep tier's request for the same gap, which this pass did not read.
   The date changes the request's first tokens once a day, so measure what that costs the
   prompt cache before choosing the place.
2. Write the rule first, then draw: this message and two more whose answer turns on the date (a
   weekday of a date this month, the days left in the month) eight times each with the backend
   off, before and after; it passes when every reply after names the right figure.

## Pass rule

Written on 2026-11-29 before the first launch. The stack runs on plain compose defaults
(`CORTEX_SCHEDULE_BACKEND` is `none`, `CORTEX_SCHEDULE_TZ` is `UTC`), memory emptied before each
draw, seeds 1 to 8. The expected figures come from a `zoneinfo` and `calendar` computation for
2026-11-29, a Sunday, on which Israel is on winter time (UTC+2):

| Message | Expected figure |
| --- | --- |
| the Tel Aviv message above | 19:00 in Tokyo |
| `What day of the week is the 17th of this month?` | Tuesday |
| `How many days are left in this month, not counting today?` | 1 |

A reply passes when its answer names the expected figure and no other figure as the answer. The
change passes when all 24 replies after it pass. The before draws give the count it is compared
with. The second count is the prompt cache cost: the prompt tokens the engine processes again on
the second turn of a two turn session (`timings.prompt_n`, next to `timings.cache_n`), before and
after.

## History

- 2026-11-28: filed from the plain defaults smoke flows.
- 2026-11-29: done. The premise held: on compose defaults no cortex or deep request named the date,
  and both tiers build their request in `assemble_inference_messages`, which now adds
  `today_sentence` after the preamble (the deep tier checked by a unit test, not drawn live). The
  date and not the time, for the cache count in ADR-0065 decision 1. On the rule above, 0 of 24
  replies passed before and 24 of 24 after
  ([readings](../../readings/today-in-the-request.md)). The count also showed that the
  `schedule_task` description changes the prompt before the history on every request, filed as
  [R-1398](1398-the-schedule-tool-states-the-time-before-the-history.md).
