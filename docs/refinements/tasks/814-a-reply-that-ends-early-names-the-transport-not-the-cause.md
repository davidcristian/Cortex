# A reply that ends early names the transport, not the cause

**Status:** open, waiting for its trigger
**Area:** body-overlay
**Origin:** [ADR-0011](../../adr/ADR-0011-body-v1.md) decision 2
**Trigger:** a History line in this file recording the maintainer's pick of the wording and of the
stopped reply's look.
**Verified:** 2026-11-30

Four replies that end before the brain finishes show text that does not tell a person what
happened ([readings](../../readings/overlay-turn-flows.md)):

- A brain that dies during a reply ends it with the tonic status verbatim,
  `Unknown: h2 protocol error: error reading a body from connection`, which `WireError::from` in
  `body/app/src-tauri/src/converse.rs` passes through as `{code}: {message}`. A brain that is
  stopped rather than killed ends a running turn with a typed `SeamError` whose code is
  `brain_stopping`, and refuses a call opened during the stop with the same code and a message
  saying it started no reply; the overlay shows either in the same `{code}: {message}` form.
- A turn sent while the brain is down ends with `no reply within 5s` when the dial times out, as it
  does on this machine, though no question reached the brain. A dial that is refused, which this
  machine does not produce, would show the connection error's own text instead.
- A Stop before any text leaves an empty reply bubble under `Thoughts`.
- A turn whose store write fails ends with `session_store_unavailable: append to session
  '<id>' failed`, the chat's id included, under a reply that is shown in full and not kept. A
  full Redis refuses every write until its limit is raised, so the words "unavailable" and
  the reply above them both mislead; after a handoff it is the deep model's answer that is lost
  ([readings](../../readings/overlay-swap-pressure-flows.md#redis-at-its-memory-limit)).

## Proposal

- **The words** (recommended): one sentence per `TransportError` kind, chosen in the overlay from
  the `kind` field the wire already has, with the detail kept for the dot's tooltip. For example
  "The brain stopped answering partway through." for an `rpc` or `protocol` error after text,
  "The brain could not be reached." for a `connection` error or a timeout before any event, and
  the timeout's own sentence otherwise.
- **The empty stopped reply**: drop the bubble, or show a dimmed "Stopped" in it.
- **A refused store write**: one sentence chosen from the `session_store_unavailable` code, for
  example "This reply could not be saved, so the chat will not show it when you open it again.",
  with the brain's message kept for the dot's tooltip.

## History

- 2026-10-07: filed from the outage and Stop flows on the Linux shell.
- 2026-10-11: Not fired, and corrected. Since 2026-10-10 a stopping brain ends a turn still
  running after its 3 s drain with `brain_stopping` (`ERROR_CODE_BRAIN_STOPPING` in
  `converse_stream.py`), so the h2 text now shows only when the brain is killed. The overlay still
  prints that code before the sentence
  ([readings](../../readings/store-and-process-restarts.md#a-turn-in-flight-when-the-brain-stops)).
- 2026-10-16: Not fired, and corrected: a refused store write shows the same `{code}: {message}`
  form with the chat's id, found with Redis at its memory limit during a handoff.
- 2026-10-28: checked again and not fired: no pick is recorded in this file's History.
- 2026-11-27: checked again and not fired: no pick is recorded in this file's History.
- 2026-11-30: checked again and not fired: no pick is recorded in this file's History. Corrected:
  since that day a `Converse` call opened while the brain is stopping is refused with the same
  `brain_stopping` code and a second message, `BRAIN_STOPPING_REFUSED_MESSAGE` in
  `converse_stream.py`, so the wording the pick chooses covers a reply that never started as well
  as one cut short.
