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

## What it costs a reminder turn

On plain compose defaults no reminder tool is offered. With the date sentence alone, reminder
turns ended at the round limit in 13 of 32 against 4 of 32 on the tree before it, the cortex
writing `forget_memories` in every round, and a sentence in its place naming no date did the same.
With `REMINDERS_OFF_SENTENCE` after the date, no turn of 64 reached the round limit or the length
limit and none called a tool
([refused repeats](refused-repeat-rounds.md#the-reminders-off-sentence)).
