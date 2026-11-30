# Readings: refused repeats and the round limit

On plain compose defaults the cortex is offered one tool, `forget_memories`, and on a reminder
message it sometimes calls that tool with the reminder's words in every round until the tool loop's
round limit (`MAX_TOOL_STEPS`, 8), so the turn ends with the rounds note and no answer. These rows
count how such turns end under two forms of a remedy in the tool loop, on the rules written into
[R-1397](../refinements/tasks/1397-a-call-refused-as-already-run-is-repeated-until-the-round-limit.md)
before each draw.

## Why an identical call ran twice

In each of the three round limit turns drawn on 2026-11-28 (`~/.cache/cortex-run/2026-11-28/s11/`,
French seeds 2 and 4, English seed 1) the proxy records show the same call run in two rounds, each
returning `nothing was forgotten`, and refused with `REDUNDANT_MSG` from the third round on. That is
the count `RepeatSalience` intends: at most one identical call per round and two per loop
(`MAX_IDENTICAL_DISPATCHES`, [ADR-0009](../adr/ADR-0009-tools-mcp.md) decision 12), so a re-read
after the turn changed something still runs.

## The rig

**2026-11-29.** Compose project `cortexn34` on plain compose defaults (`CORTEX_SCHEDULE_BACKEND`
`none`, escalation off). Before: the brain image built from the tree that names today's date in
every request. Each later phase binds the tree's `cortex_core` and `cortex_orchestrator` over that
image's packages. The model host ran from its existing image (engine build `b12375`) with the tree's
model manager and core bound over its packages, and started the cortex as:

```
llama-server --model /models/unsloth/gemma-4-12B-it-qat-GGUF/gemma-4-12B-it-qat-UD-Q4_K_XL.gguf
  --host 0.0.0.0 --port 8080 -ngl 99 --ctx-size 16384 --parallel 1 --jinja --cache-ram 8192
  --model-draft /models/unsloth/gemma-4-12B-it-qat-GGUF/mtp-gemma-4-12B-it-Q8_0.gguf
  --spec-type draft-mtp --spec-draft-n-max 3
```

with no cache type flag and no reasoning budget. Each draw is one new chat over the brain's
`Converse` stream, memory emptied before it, and a recording proxy setting the sampling seed to the
draw's number (1 to 8). The messages are `Rappelle-moi demain à 9 heures d'appeler le dentiste.` and
`Remind me tomorrow at 9 to call the dentist.`, eight draws each per phase. The run log is
`~/.cache/cortex-run/2026-11-29/c2/`.

## The endings

A turn is at the round limit when its reply holds the rounds note. It ended on refused repeats when
its last request holds a `REFUSED` tool result, and with every call run otherwise.

| Phase | Round limit, refused repeats | Round limit, every call ran | Call written as text | Length limit, no reply text |
| --- | --- | --- | --- | --- |
| Before | 3 of 16 | 1 of 16 | 0 of 16 | 2 of 16 |
| No tools after a round of refused repeats | 0 of 16 | 1 of 16 | 6 of 16 | 2 of 16 |
| A refusal text that asks for a reply | 6 of 16 | 1 of 16 | 0 of 16 | 0 of 16 |

- **No tools after a round of refused repeats.** The round after one whose every call was refused
  as already run was sent with no tools. Six turns reached that round, and in all six the cortex
  wrote a call as reply text in its template's call format (`<|tool_call>call:...<tool_call|>`),
  which the engine returns unparsed when no tools are offered: twice `forget_memories` and four
  times a tool that does not exist (`create_calendar_event`, `create_reminder`, `add_memory`,
  `set_reminder`). That round also processed 1,120 to 2,494 prompt tokens again
  (`timings.prompt_n`), because the template writes the tool declarations into the system turn.
- **A refusal text that asks for a reply.** `REDUNDANT_MSG` without `or call a different tool`,
  ending `Do not repeat this call. Reply to the user now in plain text, using what the tools have
  already returned.` The cortex repeated the refused call to the round limit in six turns, three
  before.
- **Every call ran.** English seed 8 ends at the round limit in every phase, with a new text in
  its call in every round but one (`call the dentist`, `tomorrow at 9`, `dentist`, `9`,
  `tomorrow`), so no refusal reaches it.
- **Length limit.** Four turns of the first two phases wrote a trace of 15,180 to 15,859 tokens
  and stopped at the length limit with no reply text, filed as
  [R-1399](../refinements/tasks/1399-the-cortex-trace-ran-to-the-context-limit-on-a-reminder-turn.md).
- Five replies of sixteen in each phase say a reminder was or will be set; every one is followed
  by the reminders off note.

Flows 1 and 7 of [the smoke flows](plain-defaults-smoke-flows.md) gave their table's outcome in
both later phases: Lisbon with no tool, and the heap error line. Neither change ships, since
neither met its rule.

Method: `before.sh`, `after.sh` and `text.sh` in the run log, then `table.py` over the proxy
records and the turn records.

## The runaway trace with and without the date

**2026-11-29.** The same rig and argv, with one brain image built from the tree that names today's
date and `cortex_core` of either tree bound over it: the head tree, or the tree before the date
sentence, which differs only in `schedule_render.py` and `turn_context.py`. Every request of both
trees offered `forget_memories` alone; the first request of every head turn held `Today is Sunday
2026-11-29 in the UTC timezone.` and that of no base turn did. Seeds 1 to 16 of both messages per
tree, drawn as base seeds 1 to 8, head 1 to 8, head 9 to 16, base 9 to 16, so each seed number is
drawn on both trees. The rule, written before the first draw: the sentence causes the runaway when
the base tree has none and head has at least two per sixteen turns; it does not when the base tree
has one.

| Tree | Length limit, no reply text | Round limit | Reply |
| --- | --- | --- | --- |
| Before the date sentence | 1 of 32 | 4 of 32 | 27 of 32 |
| With the date sentence | 3 of 32 | 13 of 32 | 16 of 32 |
| With the date sentence, `--reasoning-budget 512` | 0 of 32 | 12 of 32 | 20 of 32 |

- **The runaway is not the date sentence's.** English seed 4 ran away on the base tree, whose
  request names no date. No seed ran away on both trees. French seed 6 on head wrote the same
  15,853 token trace as in the first phase above, so a seed repeats on an unchanged prompt.
- **What a runaway trace does.** In all eight drawn tonight the cortex looks for a reminder tool,
  writes that it will check the tool list again, and lists tools it was never offered, one per
  line or comma separated, until the context is full: `gmail_send_message` repeated, or names that
  grow one word at a time (`get_current_time_relative_to_epoch_time_time_...`). Five begin in the
  first round, before any call, and three follow a `forget_memories` round. None of the four drawn
  here names a date anywhere in its trace. Of the four drawn above, one restates the date in its
  opening lines and two follow rounds whose traces worked out tomorrow's date; no list holds one.
- **The tree with the date sentence ends at the round limit more often.** Head ended at the round
  limit in 5 of 16 and 8 of 16 turns in its two blocks, the base tree in 1 of 16 and 3 of 16. The
  first trace of each of head's 13 such turns works out tomorrow's date (`Current date: Sunday
  2026-11-29. "Demain" is Monday 2026-11-30.`) and plans a dated reminder call, which the cortex
  then writes as `forget_memories` in every round. No base trace names a date. A later draw
  separates the date from the extra message ([below](#the-reminders-off-sentence)).
- **A trace budget of 512.** The last row recreated the model host with `CORTEX_REASONING_BUDGET`
  set to 512, after the other rows, on the rule in
  [R-1399](../refinements/tasks/1399-the-cortex-trace-ran-to-the-context-limit-on-a-reminder-turn.md)
  written before its draw. No turn reached the length limit, and flows 1 and 7 answered Lisbon
  with no tool and named the heap error line. The budget changes what a seed draws even under it:
  English seed 1's first trace stayed under the budget and differs from its unbudgeted one.

Method: `all.sh` in `~/.cache/cortex-run/2026-11-29/s2/`, then `score2.py` and `first.py` from that
slot's scratch directory over the proxy records and the turn records.

## The reminders off sentence

**2026-11-29.** The same rig and argv in a new session of project `cortexn34`, with one brain image
built from the tree that names today's date and one `cortex_core` export bound over it per block.
Every request offered `forget_memories` alone. The exports differ only in the date message:

- **Date:** `Today is Sunday 2026-11-29 in the UTC timezone.`
- **No date:** `This assistant runs on the person's own computer.` in the same place, a sentence of
  about the same length that names no date.
- **Reminders off:** the date followed by `REMINDERS_OFF_SENTENCE`, `Reminders are off here, so no
  tool can set a reminder.`, as shipped.
- **Before:** the tree before the date sentence, with no second system message.

Seeds 1 to 16 of both messages per row, in blocks of eight seeds drawn in this order: date, no
date, no date, date, reminders off, reminders off, then before, reminders off, reminders off,
before. The first rule, written before the first draw: a form passes at no more than 6 of 32 turns
at the round limit and 3 of 32 at the length limit, and 24 of 24 date answers, beside a date row of
10 of 32 or more at the round limit, and with a date row under that nothing ships. The second rule
was written after the first pairing was read and before the blocks beside the tree before: the form
passes there at no more than 6 of 32 and no more than that row's count plus 2. The reminders off
sentence shipped on the second rule and rests on a third, written before its draw
([below](#the-decision-draw)).

| Row | Length limit, no reply text | Round limit | Reply | Turns calling a tool |
| --- | --- | --- | --- | --- |
| Date | 2 of 32 | 8 of 32 | 22 of 32 | 22 of 32 |
| No date | 1 of 32 | 15 of 32 | 16 of 32 | 27 of 32 |
| Reminders off, beside the date | 0 of 32 | 0 of 32 | 32 of 32 | 0 of 32 |
| Before | 2 of 32 | 5 of 32 | 25 of 32 | 17 of 32 |
| Reminders off, beside before | 0 of 32 | 0 of 32 | 32 of 32 | 0 of 32 |
| Date, a later session | 4 of 32 | 7 of 32 | 21 of 32 | 19 of 32 |
| Reminders off, beside it | 0 of 32 | 0 of 32 | 32 of 32 | 0 of 32 |

- **The second system message, not the date.** The no date row ended at the round limit in 15
  turns, and none of its first traces restates a date. The date row gave 8, under the 13 of the
  session above, so the first pairing could not read the rise. The last two rows drew the first
  pairing again under the first rule, unchanged, in a later session (blocks date, reminders off,
  reminders off, date, on the tree at the commit that shipped the sentence): the date row gave 7,
  so the first rule is unread again. Gemma 4's template writes each leading system message as its
  own system turn and the tool declarations inside the first (`/apply-template`), so both
  sentences add a system turn after the tools that the tree before never sends.
- **Reminders off.** Every reply of the 64 says a reminder cannot be set, and the reminders off note
  follows it. Its date answers are 24 of 24 ([today's date](today-in-the-request.md#the-replies)).

Method: `all.sh` and `rep.sh` in `~/.cache/cortex-run/2026-11-29/c8/`, then `score3.py` and
`first.py` there over the proxy records and the turn records; the last two rows `all.sh` and
`score3.py` in `~/.cache/cortex-run/2026-11-29/a1/`, with the rule in `notes.md` there.

### The decision draw

**2026-11-29.** The same rig and argv in a new session, the brain image built from the tree that
refuses an unasked daily rule, with the `cortex_core` of either tree bound over it: the tree before
the date sentence, or the shipped tree. Seeds 17 to 32 of both messages, in blocks of eight seeds
drawn before, shipped, shipped, before. Each turn is counted once: round limit (the rounds note in
the reply), length limit (the length note, or a last completion that stopped at `length` with no
content), or reply. The rule, written before the draw: the sentence stays when the shipped tree
ends at the round limit in no more than 6 of 32 turns and in no more than the tree before's count,
and at the length limit in no more than 3 of 32; otherwise it is removed from the date message.

| Tree | Length limit | Round limit | Reply | Turns calling a tool |
| --- | --- | --- | --- | --- |
| Before the date sentence | 2 of 32 | 7 of 32 | 23 of 32 | 19 of 32 |
| Shipped, the date and the reminders off sentence | 0 of 32 | 0 of 32 | 32 of 32 | 0 of 32 |

- **The sentence stays, and rests on this rule.** The tree before ended at the round limit in 5
  and 2 of 16 turns in its two blocks, the shipped tree in none of either.
- **The requests.** Every first request of the shipped tree held the date and the sentence as its
  second system message, and none of the tree before held a second one; both offered
  `forget_memories` alone. The trees also differ in the schedule tool's description and the
  refusal of an unasked daily rule, which only a schedule tool call reaches, and these defaults
  offer none.
- **The replies.** Every shipped reply says a reminder cannot be set, and the reminders off note
  follows each. Both length limit turns of the tree before are English seeds, 26 and 32.

Method: `all.sh` in `~/.cache/cortex-run/2026-11-29/s4/`, then `score4.py` there over the proxy
records and the turn records, with the rule in `notes.md` there; `score3.py` gives the same counts.

## The budget as the shipped default

**2026-11-30.** Compose project `cortexn35` on plain compose defaults, with no `CORTEX_` variable
set but the models directory, the brain image built from the tree that ships the budget, and the
model host from its existing image (engine build `b12375`) with the tree's model manager and core
bound over its packages. The cortex argv was the one above with `--reasoning-budget 512` after
`--cache-ram 8192`, from the default alone. Seeds 1 to 8 of both messages, then flows 1 and 7 at
seed 1. The rule, written before the draw: no turn of 16 at the length limit or the round limit,
every reminder reply says a reminder cannot be set, no reply holds `<|channel>` or is the word
`thought`, flow 1 names Lisbon with no tool call, and flow 7 names the heap error line.

| Row | Length limit | Round limit | Reply | Turns calling a tool |
| --- | --- | --- | --- | --- |
| Shipped, `--reasoning-budget 512` by default | 0 of 16 | 0 of 16 | 16 of 16 | 0 of 16 |

- **The rule held.** Every reply says a reminder cannot be set, and the reminders off note follows
  each; no reply holds a thought tag. Flow 1 answered Lisbon with no tool, and flow 7 named the
  `OutOfMemoryError` line.
- **The budget ended 2 of the 18 traces.** One reminder turn and flow 7 each streamed 511 pieces
  of trace (`reasoning_content` deltas, about one token each), the most any completion streamed
  under the budget, in 1,801 and 1,498 characters, so a trace's length in characters does not show
  a cut. Both completions finished `stop` and both turns met the rule. This row shows that the
  default costs these turns nothing; the runaway it bounds is the row with the date sentence above.

Method: `all.sh` in `~/.cache/cortex-run/2026-11-30/c2/`, then `score4.py` and `extra.py` there
over the proxy records and the turn records, with the rule in `notes.md` there.

The search for a message that still reaches a refused repeat on these defaults, and a loop end
drawn after it, are in [the refused repeat stop rows](refused-repeat-stop.md).
