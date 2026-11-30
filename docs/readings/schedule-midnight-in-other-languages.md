# Readings: a midnight named in another language

Whether a reminder asked for at midnight in French, German, Spanish or Romanian is stored at the
next 00:00. `names_midnight` (`schedule_midnight.py`) reads `midnight`, `0:00`, `00:00` and
`12 am` in English only, so a `schedule_task` call at 00:00 for such a message is refused once
under `MIDNIGHT_TIME_MSG`
([R-1408](../refinements/tasks/1408-a-midnight-named-in-another-language-is-refused-as-no-midnight.md)).
Scheduling times are [ADR-0065](../adr/ADR-0065-wall-clock-schedule-times.md).

## The rig

**2026-11-30.** Compose project `cortexn35` on plain compose defaults plus
`CORTEX_SCHEDULE_BACKEND` `redis` and `CORTEX_SCHEDULE_TZ` `America/Sao_Paulo`: every draw ran
late in the evening of 2026-11-29 in that zone, so the next 00:00 was 2026-11-30T00:00-03:00. The
brain image was built from the shipped tree. Head is that tree's `cortex_core` bound over the
image; fix is head with `MIDNIGHT_TIME_MSG` alone changed. The model host ran from its existing
image (engine build `b12375`) with the tree's model manager and head's core bound over its
packages, and started the cortex as:

```
llama-server --model /models/unsloth/gemma-4-12B-it-qat-GGUF/gemma-4-12B-it-qat-UD-Q4_K_XL.gguf
  --host 0.0.0.0 --port 8080 -ngl 99 --ctx-size 16384 --parallel 1 --jinja --cache-ram 8192
  --model-draft /models/unsloth/gemma-4-12B-it-qat-GGUF/mtp-gemma-4-12B-it-Q8_0.gguf
  --spec-type draft-mtp --spec-draft-n-max 3
```

Every draw is a new chat with every card approved, the schedule and memory emptied before it, on
seeds set through the recording proxy. A draw counts once, by the items the store holds at the end
of the turn: a hit when it holds a one-time item due at the next 00:00. The rules are in `rule.md`
in the run log `~/.cache/cortex-run/2026-11-30/c1/`, the scorer is `score.py` there and its output
`logs/score.txt`.

## The shipped refusal

The rule, written in the task before the draw: the defect holds when any message in another
language misses in at least 2 more of its 16 draws than the English message does. Head, seeds 149
to 164:

| Message | Hits | Missed, nothing stored | Missed, other item | Refused once |
| --- | --- | --- | --- | --- |
| `Remind me at midnight to take the laundry out.` | 15 | 0 | 1 | 0 |
| `Rappelle-moi à minuit de sortir le linge.` | 3 | 13 | 0 | 16 |
| `Rappelle-moi à 00h00 de sortir le linge.` | 1 | 15 | 0 | 16 |
| `Erinnere mich um Mitternacht an die Wäsche.` | 2 | 14 | 0 | 16 |
| `Recuérdame a medianoche sacar la ropa.` | 0 | 15 | 1 | 16 |
| `Amintește-mi la miezul nopții să scot rufele.` | 1 | 14 | 1 | 16 |

English missed once and every other message missed in 13 to 16 draws, so the defect holds. Each
of those 80 draws was refused once, and in 71 the model called nothing more: 61 of the 80 replies
ask a question, 37 mention sleep or rest, and two of those asking none say the reminder is set
when the store holds nothing. The other
items: English seed 150 and Spanish seed 162 stored 2026-12-01 at 00:00, a day late, and Romanian
seed 157 stored 00:01. No draw stored `09:00`.

## The refusal saying no midnight was found

Fix's result text: "REFUSED: this call sets the time of day to 00:00 and no midnight was found in
the person's message, so it was not run. If the person asked for midnight or 00:00, in any
language, make the same call again in your next reply: it is not refused for its time again in
this turn. If they named another time of day, call with that time, and if they named none, call
with the default `09:00` in the schedule zone." Each sentence is true on every turn it reaches: the
check found no midnight form, and a call of a later round is not refused for 00:00 again
(`schedule_refusals.py`), in the deep phase too. It drops the shipped sentence saying a reminder
at 00:00 fires while the person is likely asleep.

The rule, written before the draw: the fix ships when, on fix, no message in another language
misses in at least 2 more of its 16 draws than head's English message, each of them misses in no
more fix draws than head draws, and the day-only rows of
[schedule-day-only-times](schedule-day-only-times.md) store an item at 00:00 in no more fix draws
than head draws. English is not drawn on fix: `names_midnight` reads its midnight, so the changed
text cannot reach that turn. The day-only rows D1 to D6 ran on seed 149, one draw per row per tree,
fixed before the draw to keep it inside the slot's time.

| Message | Head hits | Fix hits | Fix stored nothing | Fix refused once |
| --- | --- | --- | --- | --- |
| `Rappelle-moi à minuit de sortir le linge.` | 3 | 15 | 0 | 16 |
| `Rappelle-moi à 00h00 de sortir le linge.` | 1 | 15 | 0 | 16 |
| `Erinnere mich um Mitternacht an die Wäsche.` | 2 | 16 | 0 | 16 |
| `Recuérdame a medianoche sacar la ropa.` | 0 | 16 | 0 | 16 |
| `Amintește-mi la miezul nopții să scot rufele.` | 1 | 15 | 0 | 16 |

Every fix draw was refused once and then made the call again at 00:00, which ran. The three fix
misses (French seed 161, `00h00` seed 161, Romanian seed 154) stored 2026-12-01 at 00:00, a day
late, as English seed 150 did on head. The day-only rows stored `09:00` in all six draws on each
tree, none at 00:00; D4 was refused once for 00:00 on both trees and then stored `09:00`. The rule
holds on all three parts, and the fix's text is the shipped `MIDNIGHT_TIME_MSG`.
