# The cortex trace ran to the context limit on a reminder turn

**Status:** open, actionable
**Area:** inference
**Origin:** [ADR-0049](../../adr/ADR-0049-thinking-switch-and-trace-budget.md)
**Verified:** 2026-11-29

On plain compose defaults the cortex has no server budget on its trace
(`CORTEX_REASONING_BUDGET` is `-1`). On 2026-11-29 the reminder messages `Rappelle-moi demain à
9 heures d'appeler le dentiste.` and `Remind me tomorrow at 9 to call the dentist.` were drawn
sixteen times each with memory empty, on the tree that names today's date in every request
([readings](../../readings/refused-repeat-rounds.md)). In four of the 32 turns one completion wrote
a trace of 15,180 to 15,859 tokens and stopped at the length limit with no reply text, so the turn
showed only the length note. One trace listed tools the cortex was never offered
(`gmail_send_message`) line after line; another listed invented tool names that grew one word at a
time, after two rounds that called `set_reminder`, a tool that does not exist on that stack. No
turn stopped at the length limit in the 32 turns of the same messages drawn on 2026-11-28, before
the date was added (`~/.cache/cortex-run/2026-11-28/s11/`).

## What to do

1. Replicate first: the same messages eight times each on the current tree, and on the tree
   before the date sentence, counting turns that end at the length limit with no reply text.
2. If the count holds, write the rule before any change: the replicated messages and flows 1 and 7
   of [the smoke flows](../../readings/plain-defaults-smoke-flows.md) at the runbook's suggested
   cortex budget of 512, passing at 0 turns at the length limit with no reply text and no flow
   losing its answer. A default change goes in only on that draw.

## History

- 2026-11-29: filed from R-1397
  ([task](1397-a-call-refused-as-already-run-is-repeated-until-the-round-limit.md)), whose
  draws showed it.
