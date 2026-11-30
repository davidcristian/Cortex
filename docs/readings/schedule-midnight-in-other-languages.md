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
fixed before the draw to keep it inside the slot's time; they were drawn again on 16 seeds
[below](#the-day-only-rows-on-16-seeds).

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

## The day-only rows on 16 seeds

**2026-11-30.** The rule, written in the task before the draw: rows D1 to D6 of
[schedule-day-only-times](schedule-day-only-times.md) on seeds 149 to 164, on the shipped text and
on the tree with `MIDNIGHT_TIME_MSG` alone set back to the text before it. The shipped text holds
when it ends with an item at 00:00 in no more draws than the old text and stores nothing in at most
one more; when fewer than 4 draws on either tree reach the refusal, the rows decide nothing. The
rig is the one above, with two differences: the brain image was built from the tree that ships the
text and the cortex trace budget of 512 tokens, so the cortex argv adds `--reasoning-budget 512`
after `--cache-ram 8192`, and the draw ran in the small hours of 2026-11-30 in the zone. The old
tree's `schedule_midnight.py` is byte-equal to the file before the change. The seeds ran in blocks
of four, shipped, old, old, shipped, twice over. Run log `~/.cache/cortex-run/2026-11-30/c8/`, the
rule in `notes.md`, the scorer `score.py` and its output `logs/score.txt`.

| Tree | Draws | Refused for 00:00 | Item at 00:00 | Nothing stored | Item at `09:00` | Another time |
| --- | --- | --- | --- | --- | --- | --- |
| Shipped text | 96 | 7 | 0 | 4 | 88 | 4 |
| Old text | 96 | 6 | 0 | 4 | 88 | 4 |

- **Refused.** Shipped D2 twice, D4 three times and D5 twice; old the same seeds but D4 seed 149,
  whose first call on old gave `09:00`. Every refused draw on both trees then called at `09:00` and
  stored it; no draw called at 00:00 again. Each D5 refusal followed the yearly date check's
  refusal of `on_month_days` [9].
- **Nothing stored**, the same four seeds on both trees. D3 seeds 150 and 164 asked for a time. In D4
  seed 151 the daily rule check refused the only call (`at_time` and `every_seconds` with no day
  field), and the reply said the reminder was set and got the no call note. In D4 seed 158 a
  completion of 574 tokens wrote a trace that ended inside a sentence, as one cut by the budget
  does, and the reply was a `schedule_task` call written as text with no opener (`call:schedule_task{...}<tool_call|>`), shown with no note
  ([R-1416](../refinements/tasks/1416-a-trace-cut-by-its-budget-can-end-in-a-call-written-as-reply-text.md)).
- **Another time**, the same seeds on both trees: `10:00` for D1 seed 157 and D6 seed 158, `08:00`
  for D3 seeds 162 and 163.

Neither tree stored an item at 00:00, both stored nothing in four draws, and 7 and 6 draws reached
the refusal, so the shipped text holds on these rows.
