# A forget call refused as unrequested is repeated until the round limit

**Status:** open, actionable
**Area:** tools-mcp
**Origin:** [ADR-0009](../../adr/ADR-0009-tools-mcp.md)
**Verified:** 2026-11-30

On plain compose defaults the cortex is offered `forget_memories` alone. On 2026-11-30 the message
`What do you remember about me?` was drawn on seeds 1 to 8 with memory empty
([readings](../../readings/refused-repeat-stop.md)). In 4 turns the cortex called
`forget_memories` and every call was refused as unrequested (`FORGET_UNREQUESTED`), and in 2 of
them (seeds 4 and 6) it called again in every round to the round limit, so the turn ended with the
rounds note, `No tool ran.`, and no answer. A refused call is not counted as dispatched, so the
salience limit never refuses the repeat: seed 4 asked for `list_memories` five times in a row.

Nothing was lost, since nothing was deleted. The cost is a question with no answer. The forget
readers are frozen, so the remedy is not a wider reader.

## What to do

1. Count it on 16 fresh seeds on HEAD first, with the answers given after a refused round.
2. A loop end after a round of refused repeats was drawn for R-1397 and dropped the answers the
   cortex wrote after them, so any remedy here counts answers in its rule. Seed 6 asked with a new
   text in most rounds (`memories`, `user`, `you`, `personal`, `me`), so a rule over repeated
   calls leaves it.

## History

- 2026-11-30: filed from the plain defaults search of R-1397
  ([task](1397-a-call-refused-as-already-run-is-repeated-until-the-round-limit.md)).
