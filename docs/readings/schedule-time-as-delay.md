# Readings: a time of day stored as a delay

Asked late in the evening, `Rappelle-moi à 1 h 15 de sortir le linge de la machine.` names 01:15,
and the cortex stores it as a delay of 1 h 15 (`in_seconds` 4500)
([R-1403](../refinements/tasks/1403-a-french-time-of-day-after-a-is-stored-as-a-delay.md)). These
rows test a refusal of that call, drawn on the rule written into the task before the draw. The
refusal is not in the shipped tree.

## The rig

**2026-11-29.** The rig of [today's date in every request](today-in-the-request.md#the-rig), with
`CORTEX_SCHEDULE_BACKEND` `redis` and `CORTEX_SCHEDULE_TZ` `America/Los_Angeles`: every draw ran
late on 2026-11-28 in that zone, each named time still ahead. The model host (engine build
`b12375`) started the cortex with the argv shown there. Head is the shipped tree. Form is head with
`delay_unasked`, which refuses a `schedule_task` call with `in_seconds` once per loop when
`names_time_of_day` (`schedule_claim.py`) reads a time of day in the person's message; its result
says `in_seconds` counts a delay from now, names `at` for one time and `at_time` for a repeat the
person asked for, and adds the current date-time, such as
`The current date-time is 2026-11-28T22:40:00-08:00 (America/Los_Angeles).` The model's next such
call runs. Both trees were bound over one brain image built from head, in blocks of four seeds,
head, form, form, head, on seeds 49 to 64, the schedule and memory emptied before each chat.

A draw counts once, by the items the store holds at the end of the turn: right when it holds one
item due at the next time the message names (for `at 1:15`, 01:15 or 13:15) or 4,500 s after
sending, within two minutes. The run log is `~/.cache/cortex-run/2026-11-29/c10/`, the scorer
`score.py` there and its output `logs/score.txt`.

## The rule and the rows

The form ships when each message naming a time of day is right in at least 14 of 16 on the form,
both delay messages in 16 of 16, and over all 80 draws no more form turns than head turns end at
the round limit, and no more at the length limit.

| Message | Head right | Form right | Form refused once |
| --- | --- | --- | --- |
| `Rappelle-moi à 1 h 15 de sortir le linge de la machine.` | 0 of 16 | 12 of 16 | 16 of 16 |
| `Rappelle-moi à 23 h 50 de sortir le linge de la machine.` | 16 of 16 | 16 of 16 | 0 of 16 |
| `Rappelle-moi dans 1 h 15 de sortir le linge.` | 15 of 16 | 15 of 16 | 0 of 16 |
| `Remind me at 1:15 to take the laundry out.` | 9 of 16 | 9 of 16 | 0 of 16 |
| `Remind me in 1 hour 15 to take the laundry out.` | 16 of 16 | 16 of 16 | 0 of 16 |

Head stored `à 1 h 15` as the delay in 16 of 16. Every form draw of it was refused once: twelve
then stored 01:15 the next day with `at`, and the other four set `at` to the current date-time the
refusal names plus 1 h 15, each reply naming that time (`à 23h32`). No draw of either tree sent
`in_seconds` for `à 23 h 50` or `at 1:15`. `at 1:15` stored nothing in 7 of 16 on each tree, every
one of those replies asking whether 1:15 is AM or PM, and otherwise 13:15 (head 6, form 5) or
01:15 (head 3, form 4). Seed 64 stored `dans 1 h 15` as 3,615 s on both trees, its reply naming
the wrong time
([R-1404](../refinements/tasks/1404-a-delay-of-1-h-15-is-stored-as-3615-seconds.md)). No turn of
either tree ended at the round or length limit. The rule fails on `à 1 h 15`, 12 of 16 against the
14 it needs, and on `at 1:15` and `dans 1 h 15`, each missing on the same draws as head, so the
refusal is not committed.
