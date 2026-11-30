# Nothing checks a new side call for the request-level trace zero

**Status:** open, waiting for its trigger
**Area:** inference
**Origin:** [ADR-0049](../../adr/ADR-0049-thinking-switch-and-trace-budget.md)
**Verified:** 2026-11-30
**Trigger:** a `GenerationBounds` call in `brain/packages/*/src` that writes `thinking=False` and no
`trace_tokens`, read with `grep -rn 'thinking=False' brain/packages/*/src --include=*.py`. Today
that grep prints three lines, one for each bound named below; `rank_bounds` writes one keyword a
line, so its `trace_tokens=0` is on the line after. A fourth line fires it when it is a call naming
no `trace_tokens`, whether a fourth side call or `PlacedAttempt`'s bound gaining the switch.

`RECAP_BOUNDS`, `TITLE_BOUNDS` and `rank_bounds(k)` each pair a cap with `thinking=False` and
`trace_tokens=0`, and the zero is the half that bounds the trace where the engine reads the key.
Each is asserted by its own test, so none can lose the zero silently. A fourth caller is what
nothing covers: it would arrive with its own test, and a test written beside a bound asserts what
that bound says rather than what it should have said.

A rule in the constructor is refuted by one caller each: `PlacedAttempt` names a cap with no
switch and relies on the flags its tier is started with, and `ReplyBoundsConfig` renders a
deployment's own cap with the switch it was given, so a `__post_init__` that raised on a cap without
a count would reject one caller that is safe and one configuration that is a person's choice.

**What would close it.** A scan over the bounds this tree writes: every `GenerationBounds` call in
`brain/packages/*/src/` that names `max_tokens` and `thinking=False` also names `trace_tokens`, read
out of the syntax rather than by importing anything, the way `moduleconstants.py` reads a module's
top level. That is a new check with everything a check needs, its line in the contract, the scan
list in the documentation index and the workflow comment, and a mutation table. A named constructor
for the shape would make the right thing easy and check nothing, so it is worth doing only alongside
the scan.

**A cheaper place for it, noted 2026-09-17.** The rule reads only brain sources, so a brain test can
hold it: a test under `brain/packages/core/tests/` that parses every file under
`brain/packages/*/src` with `ast` and fails on a `GenerationBounds` call passing `thinking=False`
without `trace_tokens`. It runs inside `just check` already and adds no line to `AGENTS.md`, the
documentation index or the workflow. What it gives up is the scan's place beside the other checks
that read the tree without importing it. The two readings agree on the three bounds today.

## History

- 2026-09-12: opened by the close of
  [R-466](466-nothing-holds-a-cap-to-a-bounded-trace.md), which was declined because the request now
  includes the bound the pairing rule needs and the tier flag a check would read is deliberately
  unbounded on the tier a user's reply shares. The reasoning is in
  [ADR-0049](../../adr/ADR-0049-thinking-switch-and-trace-budget.md), alternatives rejected. This is
  the narrower half: the shape is written by hand three times and checked nowhere.
- 2026-09-17: read against the tree and not fired. `GenerationBounds(` appears on six lines under
  `brain/packages/*/src`: the three bounds this entry names (`TITLE_BOUNDS` at
  `cortex_core/session_title.py:56`, `RECAP_BOUNDS` at `cortex_core/recap_prompt.py:49`, and
  `rank_bounds` at `cortex_core/rerank_judge.py:118`, whose keywords sit on the lines below), the
  cap-only bound in `SubagentAttempt` at `cortex_core/subagent_attempt.py:131`, the rendered bound
  in `ReplyBoundsConfig` at `cortex_orchestrator/config_reply.py:105`, which passes `thinking` as a
  variable, and one docstring line in `cortex_core/drain.py`. Each of the three is still asserted by
  its own test (`test_sessions.py:198`, `test_summarizing.py:650`, `test_rerank_judge.py:308`), and
  `drain_text` still has exactly those three callers. The trigger's second half, a cap added to a
  bound that has none, named no bound: every `thinking=False` bound in the tree already has a cap.
  The trigger is restated as the grep that decides it, and the test-shaped alternative is recorded
  beside the scan.
- 2026-09-24: read against the tree and not fired. The grep prints three lines, not the seven the
  trigger counted: the four prose lines are gone, and each remaining line is one of the three
  bounds, now at `session_title.py:16`, `recap_prompt.py:15` and `rerank_judge.py:47`, each still
  asserted in `test_sessions.py:183`, `test_summarizing.py:504` and `test_rerank_judge.py:252`.
  `GenerationBounds(` is on five lines, with the docstring line in `drain.py` gone.
- 2026-10-03: read against the tree and not fired. The grep prints the same three lines, at
  `recap_prompt.py:15`, `rerank_judge.py:49` and `session_title.py:16`; the rank's line has been 49
  since that file last changed on 2026-09-19, and the 47 recorded above is where its call opens.
  `GenerationBounds(` is on the same five lines, the other two now at `subagent_attempt.py:91` and
  `config_reply.py:33`, and the three tests still assert the zero at `test_sessions.py:185`,
  `test_summarizing.py:506` and `test_rerank_judge.py:254`. The class that names a cap with no
  switch is `PlacedAttempt`, as it has been since `subagent_attempt.py` was written; the body and
  trigger called it `SubagentAttempt`, a class this tree has never had.
- 2026-10-17: checked again and not fired. The grep still prints three lines, and `rank_bounds`
  still sets `trace_tokens=0` on the line after its `thinking=False`.
- 2026-10-25: checked again and not fired: `grep -rn 'thinking=False'` still prints the same three
  lines.
- 2026-10-28: checked again and not fired: the `thinking=False` grep still prints the three bounds.
- 2026-11-10: checked again and not fired: the grep prints the same three lines, in
  `session_title.py`, `rerank_judge.py` and `recap_prompt.py`, and `rank_bounds` still writes
  `trace_tokens=0` on the line after.
- 2026-11-27: checked again and not fired: the grep prints the same three lines, in
  `session_title.py`, `rerank_judge.py` and `recap_prompt.py`, and `rank_bounds` still writes
  `trace_tokens=0` on the line after.
- 2026-11-29: checked again and not fired: the grep prints the same three lines, in
  `session_title.py`, `rerank_judge.py` and `recap_prompt.py`, and `rank_bounds` still writes
  `trace_tokens=0` on the line after.
- 2026-11-30: checked again and not fired: the grep prints the same three lines. Since that day
  the cortex tier is started with `--reasoning-budget 512` by default, so a side call on the cortex
  naming no `trace_tokens` would trace at most 512 tokens rather than without a bound. A title or
  recap call sent to the cortex has a cap of 32 or 512 tokens, no larger than that budget, so the
  zero in the request is still required.
