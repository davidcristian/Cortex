# The cortex trace ran to the context limit on a reminder turn

**Status:** done 2026-11-30
**Area:** inference
**Origin:** [ADR-0049](../../adr/ADR-0049-thinking-switch-and-trace-budget.md)

On plain compose defaults the cortex has no server budget on its trace
(`CORTEX_REASONING_BUDGET` is `-1`). On 2026-11-29 the reminder messages `Rappelle-moi demain à
9 heures d'appeler le dentiste.` and `Remind me tomorrow at 9 to call the dentist.` were drawn
with memory empty ([readings](../../readings/refused-repeat-rounds.md)). In 4 of the first 32 turns
one completion wrote a trace of 15,180 to 15,859 tokens and stopped at the length limit with no
reply text, so the turn showed only the length note. On paired seeds 1 to 16 of both messages the
same night, that ending came in 1 of 32 turns on the tree before the date sentence and 3 of 32 on
the tree with it, so the date sentence is not the cause: English seed 4 ran away on the tree whose
request names no date
([readings](../../readings/refused-repeat-rounds.md#the-runaway-trace-with-and-without-the-date)).

Every runaway trace looks for a reminder tool, writes that it will check the tool list again, and
lists tools the cortex was never offered until the context is full: `gmail_send_message` line
after line, or invented names that grow one word at a time. Two of them followed rounds whose
traces planned a `set_reminder` call, a tool that does not exist on that stack, and whose calls
went out as `forget_memories`.

With `CORTEX_REASONING_BUDGET=512` (argv `--reasoning-budget 512`) on the tree with the date
sentence and every other setting on compose defaults, the same 32 seeds ended at the length limit
in 0 turns and at the round limit in 12, and flows 1 and 7 of
[the smoke flows](../../readings/plain-defaults-smoke-flows.md) answered Lisbon with no tool and
named the heap error line. That meets the rule this task wrote before the draw: 0 turns at the
length limit with no reply text and no flow losing its answer.

## What to do

1. Change the cortex tier's default `CORTEX_REASONING_BUDGET` to 512 on that draw, leaving the
   deep tier at `-1`: the compose default in `docker/docker-compose.gpu.yml`, the default of
   `ModelHostConfig.cortex_reasoning_budget`, the coupling in `scripts/modelhostcouplings.py` that
   holds both tiers at one value, the runbook table in `docs/runbooks/llamacpp-gpu.md`, decision 7
   of [ADR-0049](../../adr/ADR-0049-thinking-switch-and-trace-budget.md) and the model manager
   module doc. The change fires the triggers of
   [R-296](296-trace-budget-quality-floor.md) and
   [R-558](558-thinking-follows-the-tiers-name-and-not-its-shipped-budget.md).
2. The budget leaves the round limit endings as they are (12 of 32 with it, 13 of 32 without);
   those belong to [R-1397](1397-a-call-refused-as-already-run-is-repeated-until-the-round-limit.md).
   With the reminders off sentence after the date, as shipped, none of 64 turns reached either
   limit ([readings](../../readings/refused-repeat-rounds.md#the-reminders-off-sentence)).

## History

- 2026-11-29: filed from R-1397
  ([task](1397-a-call-refused-as-already-run-is-repeated-until-the-round-limit.md)), whose
  draws showed it. The paired draw and the budget draw followed the same night.
- 2026-11-30: done. The budget draw met the rule this file held before it, so the cortex default
  is `512` in `docker/docker-compose.gpu.yml`, `DEFAULT_CORTEX_REASONING_BUDGET`, the GPU runbook,
  decision 7 of [ADR-0049](../../adr/ADR-0049-thinking-switch-and-trace-budget.md) and the model
  manager doc, with a constant registry entry of its own; the deep tier stays at `-1`. That draw
  ran on the tree before the reminders off sentence, after which no unbounded reminder turn of 128
  reached the length limit, so the bound now covers the runaway on turns that sentence does not
  reach. [R-296](296-trace-budget-quality-floor.md) fired and is actionable;
  [R-558](558-thinking-follows-the-tiers-name-and-not-its-shipped-budget.md) fired and now waits
  on a zero budget.
- 2026-11-30: a draw on plain compose defaults, the budget coming from the default alone, met the
  rule written before it: 16 of 16 reminder turns replied, none at either limit, and flows 1 and 7
  answered ([readings](../../readings/refused-repeat-rounds.md#the-budget-as-the-shipped-default)).
