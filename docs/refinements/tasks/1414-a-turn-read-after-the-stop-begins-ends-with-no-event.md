# A turn read after the stop begins ends with no event

**Status:** open, actionable
**Area:** rpc-transport
**Origin:** [brain orchestrator](../../modules/brain-orchestrator.md)
**Verified:** 2026-11-30

`BrainService.end_streams` (`server.py`) starts one `drain_turns()` per open stream when the stop
begins. A stream whose `UserTurn` the pump has not read yet has no turn, so its waiter returns at
once, and when no other stream has a turn in flight `end_turns()` runs at once too. That stream's
`shut_down()` finds it idle and ends it with no event. The turn read a moment later never starts.
The body reads a `Converse` stream that ends before a `TurnComplete` as
`converse stream ended before the turn completed` (`body/crates/rpc/src/converse.rs`), so the
person sees a protocol error rather than `brain_stopping`. The old stop gave the pump the whole
3 s drain, so the same turn started and ended whole or with `brain_stopping`.

Reproduced on 2026-11-30 at unit level: a request iterator that yields its `UserTurn` 0.05 s after
`BrainService.Converse` starts, and `end_streams(3.0, 0.0)` called 0.01 s in. The stream ended with
no event and the store held nothing. The window in the stack is the time between the stream's
handler starting and the pump reading the first message, which is short because the body sends its
`UserTurn` as soon as it opens the stream.

## What to do

1. Within the drain, let a stream that has started no turn and whose input has not ended wait for
   its first turn, then end it as any other stream: the turn completes, or is cut with
   `brain_stopping`. A stream whose turn already completed ends with no event, as
   `test_an_open_stream_with_no_turn_ends_without_an_error` asserts.
2. Test it with the shape above, asserting the turn ends with `turn_complete` or `brain_stopping`,
   and prove the test fails on the current `end_streams`.

## History

- 2026-11-30: filed from the audit of the stop that ends every stream before the server stops
  ([R-1385](1385-the-drain-test-failed-once-in-the-full-brain-suite.md)).
