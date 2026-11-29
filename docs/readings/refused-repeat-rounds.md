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
