# A trace cut by its budget can end in a call written as reply text

**Status:** open, actionable
**Area:** inference
**Origin:** [ADR-0049](../../adr/ADR-0049-thinking-switch-and-trace-budget.md)
**Verified:** 2026-11-30

On 2026-11-30 row D4 (`From 3 March, remind me every 4 weeks to change the water filter.`) seed
158 on the 12B cortex, on compose defaults (trace budget 512 tokens) plus the redis schedule
backend, wrote one completion of 574 tokens (`timings.predicted_n`): a trace of 1,517 characters
that ended inside a sentence, as a trace stopped by the budget does, then content. That content
was `call:schedule_task{at:<|"|>2027-03-03T09:00:00<|"|>,every_seconds:2419200,...}<tool_call|>`
with no `<|tool_call>` opener, so the engine parsed no call and returned the text as content. The
brain showed it as the reply, stored nothing and appended no note. The same seed gave the same
reply on both trees of the draw, 1 of 96 draws each
([readings](../../readings/schedule-midnight-in-other-languages.md#the-day-only-rows-on-16-seeds)).

The unreadable call note (`UNREADABLE_CALL_NO_TEXT_NOTE`, `turn_output.py`) is appended only when
the engine fails a call it could not parse (`_failure_ending`, `engine.py`), and a check keyed on
the template's opener would miss this reply, which has none.

Over the 2026-11-30 run logs drawn at the budget (slots c2 and c4 to c8, 1,326 cortex
completions), 144 completions streamed 511 pieces of trace (`reasoning_content` deltas, about one
token each), the most any of them streamed, against 0 to 2 completions at each count nearby, so
the budget cut those 144. A tool call followed in 85, a reply in 55, the length limit in 2 (`Set
an alarm for 7 tomorrow morning.`, seed 41 in each of two slots, before the repeat watch read the
items of a line) and a call written as text in 2 (this seed, on both trees). In D4 the first
round's trace was cut in 32 of 32 draws; in the unbounded slot of the same night, D4 seed 149
streamed 824 and 879 pieces and both completions ended in a tool call. The draw the cortex
default rests on ([R-1399](1399-the-cortex-trace-ran-to-the-context-limit-on-a-reminder-turn.md))
offered no schedule tool, and there the budget cut 2 of 18 traces, so what it costs a turn that
calls the schedule tools is undrawn.

## What to do

1. Write the rule first. Read a finished reply for a call written in the tier template's call
   format with or without its opener (on the gemma 4 cortex, `call:` and a tool name, then `{`, and
   the closer `<tool_call|>`), and end such a reply with the unreadable call note instead of
   showing the call text. Replay every recorded reply of the 2026-11-30 run logs through the reader
   and count what it matches; the reader passes when it matches this reply and no reply that is
   not a call.
2. Then draw D4 on seeds where the trace reaches the budget, on HEAD and on the reader, counting
   replies that show call text.
3. Draw the budget paired, with the rule written before the draw: D4 on seeds 149 to 164 and `Set
   an alarm for 7 tomorrow morning.` on seeds 41 to 56, on the redis schedule backend, once with
   `CORTEX_REASONING_BUDGET=-1` and once on the default 512. Count per setting the draws that store
   nothing, the replies that show call text and the turns at the length limit. The default stays
   when each count at 512 is at most the unbounded count plus 1; otherwise the next step is a rule
   for a larger cortex budget, drawn the same way.

## History

- 2026-11-30: filed from the day-only rows of the midnight refusal on 16 seeds
  ([R-1408](1408-a-midnight-named-in-another-language-is-refused-as-no-midnight.md)).
- 2026-11-30: the cuts were counted over every cortex completion of the night's run logs drawn at
  the budget, and step 3, a paired draw of the budget on turns that call the schedule tools, was
  written with its rule before any draw.
