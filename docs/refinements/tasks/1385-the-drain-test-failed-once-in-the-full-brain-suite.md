# The drain test failed once in the full brain suite

**Status:** done 2026-11-30
**Area:** rpc-transport
**Origin:** [brain orchestrator](../../modules/brain-orchestrator.md)

`test_a_turn_that_ends_within_the_drain_is_stored_whole` in
`brain/packages/orchestrator/tests/test_server_shutdown.py` failed in one of three full `just check`
runs on 2026-11-28, all on the brain suite's fixed pytest-randomly seed (9973) and the same brain
sources. The client's read failed before `turn_complete` with `StatusCode.UNAVAILABLE` and the
details `Stream removed (recvmsg:Connection reset by peer (GOAWAY received; Error code: 0; Debug
Text: Server shutdown))`. The log of that run is `~/.cache/cortex-run/2026-11-28/c0/gc1.log`.

## What the failure shows

- The client's socket read returned a TCP reset. The last GOAWAY the client had received was the
  one gRPC sends when `server.stop` begins: error code 0, `Server shutdown`.
- The 5 s grace in `_stop` did not end the call. When a grace ends, gRPC cancels the open calls
  and sends a second GOAWAY with error code 2 and `Cancelling all calls`, which gRPC logs on the
  client as `Got goaway [2]`. That log shows the line for three other tests and none beside the
  failing one.
- The signal reaches the right server. In every probed suite run below, the `SIGTERM` handler at
  the signal was the running loop's own and two threads were alive.
- In every probed run the client read `turn_complete` between 0.47 and 0.60 s after the signal,
  and the server's stop ended no more than 1 ms after that read. That is the backend's 0.5 s
  pause, about a tenth of the grace.

## Reproduction runs

Each probed run wrote the time from the signal to each event, to the stream's end and to the end
of the server's stop. A run loses the stream's end when the stream fails or ends before
`turn_complete`.

| Condition | Runs | Lost the end |
| --- | --- | --- |
| brain suite on its seed, nothing beside it | 5 | 0 |
| brain suite on its seed, beside two spinning processes per core | 5 | 0 |
| the scenario alone in one process, repeated, nothing beside it | 20 | 0 |
| the same, beside two spinning processes per core | 300 | 0 |
| the same, four processes at once beside the spinning processes | 600 | 0 |
| the same, on two CPUs shared with eight spinning processes | 150 | 0 |
| the same, beside `just check-body` | 40 | 0 |

The scripts and records are in `~/.cache/cortex-run/2026-11-28/c3/`.

## The cause

gRPC closes a server connection as soon as its last call ends once a stop has begun, and the old
stop began at the signal: `server.stop` sent its GOAWAY and its ping round trip first, and the
turn's last frames went out 0.5 s later, right before the close. A close with a frame from the
peer still unread is a reset: the kernel's count of those (`TCPAbortOnClose`) rose in 6 of 20 runs
of the scenario, with no end lost, because a reset does not remove bytes already queued at the
client. The end is lost only when the reset reaches the client before those bytes.

A proxy in the test that delays what the brain sends by 0.2 s, and resets the client at once when
the brain closes, forces that ordering: the old stop failed with the same text, `Stream removed
(recvmsg:Connection reset by peer (GOAWAY received; Error code: 0; Debug Text: Server shutdown))`,
while the store held the turn whole.

## What changed

`BrainService.end_streams` now runs before `server.stop`: a `Converse` opened after the signal
gets `brain_stopping` at once, the turns in flight get the drain, every stream is ended, and the
stop waits until each stream's call has sent its status, within the grace. The GOAWAY's ping then
follows the last frames, so the close comes after the client has them. The worst case is 8 s
after the signal, where the old stop's was 5 s, plus the time the turns take to be cancelled. `test_the_end_of_a_turn_reaches_a_client_whose_link_is_slower_than_a_reset`
runs the proxy, and the old stop fails it.

## History

- 2026-11-28: filed from the pre-commit run of the micro-batch test's commit, where this test was
  the one failure of 14,585; the commit's next run passed.
- 2026-11-28: not reproduced in 1,120 probed runs. The failure's own text rules out the grace,
  and the probed suite runs found no other test's signal handler at the signal.
- 2026-11-30: done. The forced ordering above reproduced the failure's text on the old stop and
  passes on the new one; the brain now ends every stream before the server's stop begins.
- 2026-11-30: the stop's margin inside the brain's compose grace is
  [R-1413](1413-a-call-that-outlives-its-stream-leaves-a-stopping-brain-little-grace.md).
- 2026-11-30: a turn the pump reads after the stop begins ends with no event, filed as
  [R-1414](1414-a-turn-read-after-the-stop-begins-ends-with-no-event.md).
