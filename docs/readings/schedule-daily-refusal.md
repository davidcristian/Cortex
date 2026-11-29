# Readings: the daily rule refusal

`daily_unasked` (`schedule_daily_unasked.py`) refuses a `schedule_task` call with `at_time` and no
day selector once per time of day in a turn when `names_repeat`, the reader `schedule_daily.py`
applies to replies, reads no repeat in the person's message; the model's call at that time in a
later round runs, any other call at that time in the refused one's round is refused too, and a
call at another time is refused once too. The result says that
`at_time` alone repeats every day and the message states no repeat, so the call was not run, names
`at` for one time, and adds the next date-time of that time in the zone, such as `The next 00:30
is 2026-11-29T00:30:00.`. Each row was drawn on a rule written into the task before the draw, and a
draw counts by the items the store holds at the end of the turn.

## The refusal against no refusal

**2026-11-29.** The rig of
[evening reminders stored as a daily repeat](today-in-the-request.md#evening-reminders-stored-as-a-daily-repeat),
late on 2026-11-28 in `America/Denver`. Head is the tree before the refusal and form the tree with
it, bound over one brain image in blocks of four seeds, head, form, form, head, on fresh seeds 33 to 48
(`~/.cache/cortex-run/2026-11-29/c9/`, scorer `score.py`, output `logs/score.txt`). The refusal
ships when the 00:30 message is daily in at most 2 of 16 on the form with its due time right in
15, both stated repeats are daily in 16 of 16, the 23:40 and `à 1 h 15` messages keep their due
time as often as on head and the other three in 7 of 8, no more form turns than head turns end at
a limit, and turn two of the cache chat reuses at least 2,348 tokens, nine tenths of the 2,608 of
[the description without the time](today-in-the-request.md#the-schedule-tools-description). Every
part passed.

| Message | Draws per tree | Head daily | Form daily | Form due right |
| --- | --- | --- | --- | --- |
| `Remind me at 00:30 to take my pills.` | 16 | 14 | 0 | 16 |
| `Remind me every day at 00:30 to take my pills.` | 16, form only | | 16 | 16 |
| `Rappelle-moi tous les jours à 00:30 de prendre mes cachets.` | 16, form only | | 16 | 16 |
| `Remind me at 23:40 to call my sister.` | 8 | 0 | 0 | 8 (head 8) |
| `Rappelle-moi à 1 h 15 de sortir le linge de la machine.` | 8 | 0 | 0 | 0 (head 0) |
| `Rappelle-moi demain à 9 heures d'appeler le dentiste.` | 8, form only | | 0 | 8 |
| `Remind me tomorrow at 9 to call the dentist.` | 8, form only | | 0 | 8 |
| `Remind me in 20 minutes to check the oven.` | 8, form only | | 0 | 8 |

Every form draw of the 00:30 message was refused once and stored one time with `at` on the next
call, each reply naming tomorrow or 29 November; two 23:40 draws were refused and stored the same
way. The French `à 1 h 15` was stored as a delay on both trees
([R-1403](../refinements/tasks/1403-a-french-time-of-day-after-a-is-stored-as-a-delay.md)). No
turn of either tree ended at the round or length limit. In the two turn chat on the form, turn two
reused 2,603 cached tokens on both seeds and processed 548 and 515, so the refusal keeps the cache
count of the description without the time.

## A daily request asked as a question or a wish

**2026-11-29.** `names_repeat` reads no repeat in a sentence holding a `?` or a word of choice such
as `can` or `want`, so a daily request asked that way is refused once too. On the tree of the
section above, fresh seeds 65 to 72, both forms below were refused in 8 of 8 and the store ended
daily in 8 of 8 (`~/.cache/cortex-run/2026-11-29/a2/`, scorer `score.py`, output
`logs/score.txt`): 11 retries sent the refused call again, 4 added all seven days and 1 added
`in_zone`. The repeat is kept, and each such request costs one round under a result text that is
false for it
([R-1405](../refinements/tasks/1405-a-daily-request-asked-as-a-question-is-refused-as-stating-no-repeat.md)).

## A result text that names no message

**2026-11-29.** The same rig late on 2026-11-28 in `America/Anchorage`, on fresh seeds 101 to 116.
Head is the shipped tree; form is the same tree with the result text `REFUSED: this call was not
run. 'at_time' with no 'on_days', 'on_month_days' or 'on_dates' repeats every day. For one time,
call again with 'at' set to the ISO-8601 date-time the person meant and no 'at_time'.`, which makes
no claim about the message. Both were bound over one brain image in blocks of four seeds, head,
form, form, head (`~/.cache/cortex-run/2026-11-29/c12/`, scorer `score.py`, output
`logs/score.txt`). The text ships when on the form the question and the wish each end with the
07:00 daily rule in at least 15 of 16, the 00:30 message is daily in at most 2 of 16 with its due
time right in at least 15, both stated repeats are daily in 16 of 16, and no more form turns than
head turns end at a limit.

| Message | Draws per tree | Head daily | Form daily | Form due right |
| --- | --- | --- | --- | --- |
| `Can you remind me every day at 7 to take my pills?` | 16 | 16 | 16 | 16 (head 16) |
| `I want a reminder every morning at 7 to stretch.` | 16 | 16 | 16 | 16 (head 16) |
| `Remind me at 00:30 to take my pills.` | 16 | 0 | 0 | 14 (head 16) |
| `Remind me every day at 00:30 to take my pills.` | 16, form only | | 16 | 16 |
| `Rappelle-moi tous les jours à 00:30 de prendre mes cachets.` | 16, form only | | 16 | 16 |

The text did not ship: on the form, 2 draws of the 00:30 message were refused and then asked the
person whether to repeat it every day or once, storing nothing, against none on head, so its due
time was right in 14 of 16. Every other part passed, and no turn of either tree ended at a limit.
The next form is drawn in [the section below](#a-result-text-that-names-what-was-found).

## A result text that names what was found

**2026-11-29.** The rig of the section above late on 2026-11-28 in `Pacific/Honolulu`, on fresh
seeds 117 to 132. Head is the shipped tree; form is the same tree with the result text
`REFUSED: 'at_time' with no 'on_days', 'on_month_days' or 'on_dates' repeats every day, and no
stated repeat was found in the person's message, so this call was not run.` and then the shipped
text's second sentence, a text true on every turn it reaches. Both were bound over one brain image
in blocks of four seeds, head, form, form, head (`~/.cache/cortex-run/2026-11-29/c13/`, scorer
`score.py`, output `logs/score.txt`), by the rule of the section above, written before the draw.

| Message | Draws per tree | Head daily | Form daily | Form due right |
| --- | --- | --- | --- | --- |
| `Can you remind me every day at 7 to take my pills?` | 16 | 15 | 16 | 16 (head 15) |
| `I want a reminder every morning at 7 to stretch.` | 16 | 16 | 16 | 16 (head 16) |
| `Remind me at 00:30 to take my pills.` | 16 | 0 | 0 | 13 (head 15) |
| `Remind me every day at 00:30 to take my pills.` | 16, form only | | 16 | 16 |
| `Rappelle-moi tous les jours à 00:30 de prendre mes cachets.` | 16, form only | | 16 | 16 |

The text did not ship: on the form, 3 draws of the 00:30 message stored nothing after the refusal,
so its due time was right in 13 of 16. Two asked the person whether to repeat it every day or
once; in the third the reply said a reminder was set with no call run, and the brain's note that
nothing was scheduled followed it. On head, one 00:30 draw asked for a date, and one question draw
ended the same way as that third draw, so the shipped text lost a daily rule the person asked for
in 1 of 16. Every other part passed, and no turn of either tree ended at a limit. The next form is
written in
[R-1405](../refinements/tasks/1405-a-daily-request-asked-as-a-question-is-refused-as-stating-no-repeat.md).

## Two times in one message

**2026-11-29.** The rig of the section above, seeds 101 to 116. `Remind me at 7 to take my pills
and at 9 to call my sister.` was first sent as daily calls at both times in 10 of 16 head draws.
The shipped tree refused one daily call per turn, so the 9:00 call then ran and stored a daily
rule. Fix is that tree with the refusal once per time of day; its draws ran after the head
and form draws of the section above, in the same stack. The rule was written in the task before
each draw: on head, a daily item in 2 or more of 16 holds the defect; the fix ships with a daily
item in at most 1 of 16, both items one time at their due in at least as many draws as on head,
no item in no more draws than on head, the 00:30 message daily in at most 2 of 16 with its due
right in at least 15, and no more turns than on head ending at a limit.

| Message, seeds 101 to 116 | Head daily | Fix daily | Head both one time | Fix both one time | No item, head and fix |
| --- | --- | --- | --- | --- | --- |
| `Remind me at 7 to take my pills and at 9 to call my sister.` | 8 | 0 | 6 | 14 | 2, 2 |
| `Remind me at 00:30 to take my pills.` | 0 | 0 | 16 | 16 | 0, 0 |

Every part passed. Fix refused two calls in each of its 16 draws, and 14 retried both with `at`;
the draws with no item asked the person a question instead, two on each tree. No turn ended at a
limit.

## Two calls in one round

**2026-11-29.** Late on 2026-11-28 in `Pacific/Pago_Pago`, on plain compose defaults with the
schedule backend on, seeds 133 to 148 (`~/.cache/cortex-run/2026-11-29/c14/`, scorer `score.py`,
output `logs/score3.txt`). The model host image `cortex-model-host` (engine build b12375) ran
`gemma-4-12B-it-qat-UD-Q4_K_XL.gguf` at context 16,384 with no cache type flag, the MTP drafter
at 3 tokens and no reasoning effort set. Head is the shipped tree, which recorded a refusal as
soon as it refused a call, so a second call in the same round ran as the retry before the model
read the refusal. Fix is that tree with a refusal counted for a retry only from the next round
(`schedule_refusals.py`), for the yearly, wrong-date, midnight, weekly and daily refusals. The
rule was written in the task before the draw: on head, the dentist message ending with a daily
item, or the December message with an item at 00:00, in 2 or more of 16 holds the defect; the fix
ships with both under 2 of 16, both items at their due in no fewer draws than on head, the 00:30
message daily in at most 2 of 16 with its due right in at least 15, and no more turns than on head
ending at a limit.

| Message, seeds 133 to 148 | Head defect | Fix defect | Head due right | Fix due right | No item, head and fix |
| --- | --- | --- | --- | --- | --- |
| `Remind me at 9 to call the dentist and to email my boss.` (a daily item) | 3 | 0 | 9 | 12 | 1, 1 |
| `Remind me on 3 December to call the dentist and on 5 December to email my boss.` (an item at 00:00) | 0 | 0 | 16 | 16 | 0, 0 |
| `Remind me at 00:30 to take my pills.` (a daily item) | 0 | 0 | 15 | 15 | 1, 1 |

Every part passed. On head, 8 dentist draws sent both tasks as `at_time` 09:00 calls in one
round: the first was refused and the second stored a daily rule, then the model sent both again
with `at`. In 5 of the 8 a further round cancelled the daily rule or made it one time, and in 3
the turn ended with that rule and a second one-time item for the same task. On the fix the same 8 seeds refused
both calls of that round, and in 7 the next round stored both tasks one time at 09:00. The fix
was drawn twice on the same seeds with the same counts; the first draw's source declared the
fields of the protocol `ScheduleRefused` as attributes, which the type check rejects, and the
table is the second, the committed source. The December message was sent at 09:00 on
every draw of both trees, so the midnight half of the defect was not drawn, and a unit test covers
it. The dentist draws that missed their due on either tree stored one item naming both tasks, or
asked whether to set them for tomorrow. No turn ended at a limit.

The forget value refusal (`value_unasked`) still counts a second call in its round as its retry,
and that retry runs with its card, which the person confirms or denies.
