# A call that outlives its stream leaves a stopping brain little grace

**Status:** open, actionable
**Area:** rpc-transport
**Origin:** [brain orchestrator](../../modules/brain-orchestrator.md)
**Verified:** 2026-11-30

`_stop` (`server.py`) waits up to `drain_s` (3 s) for the turns in flight, then `end_turns()`
cancels the rest and waits for each cancel, then waits up to `_SHUTDOWN_GRACE_SECONDS` (5 s) for
every `Converse` call to send its status, and only then calls `server.stop` with what is left of
the 8 s. The brain's `stop_grace_period` in `docker/docker-compose.yml` is 10 s, and the teardown
after `serve` returns (the closers in `run_from_env`, `wiring.py`) took 0.8 s on 2026-10-10
([readings](../../readings/store-and-process-restarts.md#a-turn-in-flight-when-the-brain-stops)).

The new stop costs margin only when a call does not end once its stream has, such as a call
whose client stops reading. The wait then takes the whole 5 s, so the brain exits 8 s after the
signal plus the time the cancel of the turns takes plus the teardown, which leaves that cancel
about 1.2 s. The old stop cancelled every call 5 s after the signal and left it about 6 s, and so
does the new one when every call ends with its stream. A cancel that waits, such as a turn stopped
in the middle of a handoff waiting for the restore
([R-024](024-disconnect-mid-handoff-teardown.md)), gets signal 9 on either stop once it passes
that, and nobody has drawn how long the restore takes on this path.

## What to do

1. Write the rule first, then stop the brain with `docker compose stop brain` in three cases: a
   turn in flight on the cortex, on plain defaults; a turn in the middle of a handoff (the driver
   in `~/.cache/cortex-run/2026-11-18/slot11/`), on defaults plus escalation and the deep tier's
   file, which plain defaults lack; and a `Converse` client that stops reading, on plain defaults.
   Read the exit code and the time from signal 15 to exit from `docker events`. The margin holds
   when every case exits 0 with no signal 9. The first case is drawn. A client that asked only for
   a small receive window did not hold its call, so the third needs one whose bytes stop on the
   wire, such as a TCP relay between the client and the brain that stops reading from the brain.
2. If one gets signal 9, either bound the call wait by the time left before the compose grace or
   raise `stop_grace_period` with its comment, whichever the draw shows costs less.

## History

- 2026-11-30: filed from the audit of the stop that ends every stream before the server stops
  ([R-1385](1385-the-drain-test-failed-once-in-the-full-brain-suite.md)).
- 2026-11-30: step 1 drawn in part on plain defaults: a turn in flight on the cortex exited 0
  4.66 s after signal 15 with no signal 9; a client asking for a 1 KiB receive window that never
  read did not hold its call, so that case decides nothing; the handoff case was not drawn
  ([readings](../../readings/store-and-process-restarts.md#a-turn-in-flight-when-the-brain-stops)).
- 2026-11-30: audited by reading the stop. A stream that sends no turn holds the drain until it
  ends, as a turn in flight does, and adds no time after it, since the drain is one wait over
  every stream. With the 4.66 s stop above, the slowest order, a turn cut at the end of the drain
  and a call that holds the whole call wait, comes to about 9.7 s after the signal, inside the
  10 s grace by about 0.3 s. A test now checks that the server stop gets only what the call wait
  left of the grace.
