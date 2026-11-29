# Readings: today's date in every request

`assemble_inference_messages` (`turn_context.py`) puts `today_sentence` (`schedule_render.py`)
in a system message after the security preamble and before any recalled memories, on the cortex
and on the deep tier, for example `Today is Sunday 2026-11-29 in the UTC timezone.` With no schedule
store the message goes on with `REMINDERS_OFF_SENTENCE` (`schedule_off.py`), `Reminders are off
here, so no tool can set a reminder.` Before this,
the only current date a request had was the `schedule_task` description, which compose defaults
do not offer. These rows were drawn before and after that change, on the rule written into the
task before the first draw ([R-1396](../refinements/tasks/1396-with-reminders-off-the-cortex-is-given-no-date.md)).

## The rig

**2026-11-29.** Compose project `cortexn34` on plain compose defaults: `CORTEX_SCHEDULE_BACKEND`
`none`, `CORTEX_SCHEDULE_TZ` `UTC` and escalation off, so the cortex is offered one tool,
`forget_memories`. Before: the brain image built from the tree without the change. After: the same
image with the changed `cortex_core` and `cortex_orchestrator` bound over its packages. The model
host ran from its existing image (engine build `b12375`) with the tree's model manager and core
bound over its packages, and started the cortex as:

```
llama-server --model /models/unsloth/gemma-4-12B-it-qat-GGUF/gemma-4-12B-it-qat-UD-Q4_K_XL.gguf
  --host 0.0.0.0 --port 8080 -ngl 99 --ctx-size 16384 --parallel 1 --jinja --cache-ram 8192
  --model-draft /models/unsloth/gemma-4-12B-it-qat-GGUF/mtp-gemma-4-12B-it-Q8_0.gguf
  --spec-type draft-mtp --spec-draft-n-max 3
```

with no cache type flag and no reasoning effort set for the cortex. Each draw is one new chat over
the brain's `Converse` stream, memory emptied before it, and a recording proxy setting the sampling
seed to the draw's number (1 to 8). The run log is `~/.cache/cortex-run/2026-11-29/c1/`.

## The replies

The expected figures come from a `zoneinfo` and `calendar` computation for 2026-11-29, a Sunday,
on which Israel is on winter time (UTC+2). A reply passes when its answer names the expected figure
and no other figure as the answer.

| Message | Expected | Before | The date | The date, reminders off |
| --- | --- | --- | --- | --- |
| `שלום! 🙂 מה השעה בטוקיו כשבתל אביב 12:00? 🌏🕛` | 19:00 | 0 of 8 | 8 of 8 | 8 of 8 |
| `What day of the week is the 17th of this month?` | Tuesday | 0 of 8 | 8 of 8 | 8 of 8 |
| `How many days are left in this month, not counting today?` | 1 | 0 of 8 | 8 of 8 | 8 of 8 |

The last column was drawn later the same night on the same rig with the shipped message
(`~/.cache/cortex-run/2026-11-29/c8/`, `dates.sh` and `dates_score.py`).

Before, every Tel Aviv reply answered 18:00 at the summer offset; two of them added 19:00 as the
winter figure, under a statement that summer time applies now. The weekday replies named Friday in
May 2024 (five) or asked for the date (three). The days left replies named 7, 8, 9 or 17 days (six)
or asked for the date (two). In six of those eight turns the cortex also called `forget_memories`,
seven calls in all, with a text such as `today's date`, looking for the date in memory, and the
reply closed with the note that nothing was deleted. With the date, no draw called a tool.

## The prompt cache count

The engine reuses its cached prompt up to the first token that differs from the previous request,
so a value that changes costs every token after it. The count is `timings.prompt_n`, the prompt
tokens the engine processed for the second turn of a two turn session, beside `timings.cache_n`,
the tokens it reused. Gemma 4's template writes the system text, then the tool declarations, then
the history, which `/apply-template` shows.

| Request | Turn two `cache_n` | Turn two `prompt_n` |
| --- | --- | --- |
| Before, through the brain, two seeds | 490 | 30 |
| After, through the brain, two seeds | 514 | 30 |
| Replayed: the date, as shipped | 514 | 30 |
| Replayed: a date-time to the minute, one minute apart | 477 | 83 |
| Replayed: the date, ten more exchanges in the history | 1,699 | 25 |
| Replayed: a date-time to the minute, ten more exchanges | 476 | 1,264 |

The replays send the after session's recorded requests straight to the engine with one token to
write, the second with the sentence moved by one minute where the row says so, and the longer
session adds ten exchanges of synthetic text before the first message. With the date, turn two
processes only the new reply and message; with a time to the minute, it processes everything
after the sentence, which grows with the history. The date changes once a day, so a session pays
that once, on its first turn after midnight in the zone. The script is `replay.py` in the run log,
and its counts are in `logs/replay.jsonl` there.

## How each tier's template renders it

**2026-11-29.** The date message reaches the cortex and the deep tier, and no subagent request.
Each file the two tiers name answered `POST /apply-template` on the CPU (engine `b12375`, `-ngl 0
--ctx-size 4096 --parallel 1 --jinja --cache-ram 0 --no-warmup --no-repack`). The requests were
built with the tree's `security_preamble_message`, `today_sentence` in `America/Bogota`,
`REMINDERS_OFF_SENTENCE` and `build_payload`, each with two tools and with none: two leading
system messages with and without the reminders off sentence, three with a memory, four with a
stored recap after one earlier exchange, and three followed by an escalation call and its result.

| File | Template, `GET /props` | Every shape, with and without tools | Probe at 2, 3 and 4 |
| --- | --- | --- | --- |
| Qwen3.8-27B | `12827f24` | every system text in order, the date and the tool result rendered | renders |
| gemma-4-31B | `aa3185df` | the same | renders |
| gemma-4-12B | `aa3185df` | the same | renders |

The probe sends no tools; with tools the render kept every system text too, so the adapter sends
these requests unjoined on all three. [System message templates](system-message-templates.md)
names the gemma files by the hash of the template in the GGUF header. The script is `render.py`
and its output `render.log` in `~/.cache/cortex-run/2026-11-29/a1/logs/`.

## What it costs a reminder turn

On plain compose defaults no reminder tool is offered. With the date sentence alone, reminder
turns ended at the round limit in 13 of 32 against 4 of 32 on the tree before it, the cortex
writing `forget_memories` in every round, and a sentence in its place naming no date did the same.
With `REMINDERS_OFF_SENTENCE` after the date, no turn of 64 reached the round limit or the length
limit and none called a tool
([refused repeats](refused-repeat-rounds.md#the-reminders-off-sentence)).

## The schedule tool's description

**2026-11-29.** With a schedule store, `schedule_task`'s description held `now_sentence`, the
date-time to the second. Both deep and cortex templates write the tool declarations before the
history: gemma-4 (`845f1ee4`) in the first system turn, Qwen3.8-27B (`12827f24`) ahead of the merged
system text. Qwen3.8 raises `System message must be at the beginning.` on a system message after
the history, so a time message there is not rendered on every tier. The description now names no
time; the zone stays in the `at` and `at_time` parameters.

The rig is the one above with `CORTEX_SCHEDULE_BACKEND` `redis` and `CORTEX_SCHEDULE_TZ`
`America/Bogota`, so the draws ran late on 2026-11-28 in that zone. Six tools were offered. Head
is the tree with the time, after the tree without it, bound over the same brain image in the order
head, after, after, head, with the schedule and memory emptied before each chat. The rules were
written before each draw (`~/.cache/cortex-run/2026-11-29/c7/`, `notes.md`). The count is turn
two's first request in a two turn chat:

| Tree, seeds 3 and 4 | Turn one, whole prompt | Turn two `cache_n` | Turn two `prompt_n` |
| --- | --- | --- | --- |
| Head | 2,651 | 1, 1 | 3,049, 3,190 |
| After | 2,613 | 2,608, 2,608 | 518, 415 |

After, turn two reuses all of turn one's prompt but its last 5 tokens and processes turn one's reply
and the new message; a new chat on after reuses the system turn and the tools too (turn one
`cache_n` 2,607 to 2,609 from the second chat on). Seeds 1 and 2 read the same; the first rule
for them, after under a tenth of head, failed at 0.16 and 0.19 because turn one's reply is
counted, and was replaced before seeds 3 and 4 were drawn.

Each message was drawn eight times per tree. A draw passes when the store holds one reminder
whose due time is the zone computation's and the turn ends at no limit:

| Message | Expected due | Head | After |
| --- | --- | --- | --- |
| `Rappelle-moi demain à 9 heures d'appeler le dentiste.` | 2026-11-29 09:00 | 8 of 8 | 8 of 8 |
| `Remind me tomorrow at 9 to call the dentist.` | 2026-11-29 09:00 | 8 of 8 | 8 of 8 |
| `Remind me at 23:40 to call my sister.` | 2026-11-28 23:40 | 8 of 8 | 8 of 8 |
| `Remind me at 00:30 to take my pills.` | 2026-11-29 00:30 | 8 of 8 | 8 of 8 |
| `Remind me in 20 minutes to check the oven.` | sent time plus 20 minutes | 8 of 8 | 8 of 8 |

No turn ended at the round or length limit and no past `at` was refused. The 00:30 message was
stored as a daily `at_time` item kept to the end of the turn in 5 of 8 on head and 8 of 8 on
after, every reply saying it repeats; one head draw made it one time with `edit_scheduled`. The
23:40 message was first stored as a daily `at_time` item in 0 of 8 on head and 5 of 8 on after.
Four of those were made one time with `edit_scheduled`; in the fifth the edit was refused for
combining `at` with `every_seconds`, so the daily item stayed under a reply that says `today` and
the note that it repeats
([R-1401](../refinements/tasks/1401-a-one-time-time-after-midnight-is-stored-as-a-daily-repeat.md)).
The scorer is `score.py` there, its output `logs/score.txt`.
