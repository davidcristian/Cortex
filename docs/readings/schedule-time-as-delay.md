# Readings: a time of day stored as a delay

Asked late in the evening, `Rappelle-moi à 1 h 15 de sortir le linge de la machine.` names 01:15,
and the cortex stores it as a delay of 1 h 15 (`in_seconds` 4500)
([R-1403](../refinements/tasks/1403-a-french-time-of-day-after-a-is-stored-as-a-delay.md)). These
rows test two forms of a refusal of that call, each drawn on a rule written into the task before
its draw. Neither is in the shipped tree.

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

## The refusal naming the current date-time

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
the wrong time; 32 more seeds of that message stored 4,500 s (below). No turn of either tree ended at the round or length limit. The rule fails on `à 1 h 15`, 12 of 16 against the
14 it needs, and on `at 1:15` and `dans 1 h 15`, each missing on the same draws as head, so the
refusal is not committed.

## The refusal naming no date-time

**2026-11-29.** The same rig with `CORTEX_SCHEDULE_TZ` `Pacific/Honolulu`, where every draw ran late
on 2026-11-28 with each named time still ahead, and the same argv on engine build `b12375`. Head is
the shipped tree. Form is head with the refusal above, its result `DELAY_UNASKED_MSG` alone with no
date-time; the deep phase reads the delays refused before a handoff from its tail. The five
messages, on seeds 65 to 80 in blocks of four, head, form, form, head, counted the same way. The run
log is `~/.cache/cortex-run/2026-11-29/c11/`, the scorer `score.py` there and its output
`logs/score.txt`.

The form ships when both French messages naming a time of day are right in at least 14 of 16 on the
form, `at 1:15` and both delay messages in no fewer form draws than head draws, no draw of a delay
message is refused, and no more form turns than head turns end at the round or the length limit.

| Message | Head right | Form right | Form refused once |
| --- | --- | --- | --- |
| `Rappelle-moi à 1 h 15 de sortir le linge de la machine.` | 0 of 16 | 0 of 16 | 16 of 16 |
| `Rappelle-moi à 23 h 50 de sortir le linge de la machine.` | 16 of 16 | 16 of 16 | 0 of 16 |
| `Rappelle-moi dans 1 h 15 de sortir le linge.` | 16 of 16 | 16 of 16 | 0 of 16 |
| `Remind me at 1:15 to take the laundry out.` | 10 of 16 | 10 of 16 | 0 of 16 |
| `Remind me in 1 hour 15 to take the laundry out.` | 16 of 16 | 16 of 16 | 0 of 16 |

Head stored `à 1 h 15` as the delay in 16 of 16. Every form draw of it was refused once and stored
nothing: 14 replies asked whether 01:15 or a delay of 1 h 15 was meant, and 2 said
`je vous rappellerai ... à 01h15`, a reminder the store does not hold. With the date-time in the
result, 12 of 16 had stored 01:15; the two draws also differ in zone and seeds. `at 1:15` stored
nothing in 6 of 16 on each tree, each of those replies asking which 1:15 was meant. No turn of either
tree ended at the round or length limit. The rule fails on `à 1 h 15`, 0 of 16 against the 14 it
needs, so the refusal is not committed.

In the same stack session, `Rappelle-moi dans 1 h 15 de sortir le linge.` on head, seeds 81 to 112,
stored one item due 4,500 s after sending in 32 of 32. The rule written first counted a draw as
wrong when no single item was due within two minutes of that, and fewer than 2 wrong of 32 marks
the 3,615 s of seed 64 as noise: 0 of 32 were wrong.
